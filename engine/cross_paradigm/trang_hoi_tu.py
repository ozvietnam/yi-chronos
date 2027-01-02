# -*- coding: utf-8 -*-
"""Động cơ Trang Hội Tụ 12 Môn × 3 Trục (schema `v2.0.0`, 0-LLM, `< 450ms`, Zero-PII).

Gom tín hiệu thật và câu trích cổ thư đã kiểm duyệt (`strata12`, `is_paid_reading=True`)
trên 3 trục thời gian độc lập:
- `t_0` (Mệnh lý khởi sinh): Tử Vi (hỗ trợ `zi_convention='auto'|'early'|'late'` cho Dạ Tý
  `23:00–00:00`), Bát Tự (giữ nguyên hợp đồng `ADR-0042` khi phe mình `>= 80%`), Hà Lạc,
  Thiết Bản (lưu niên theo tuổi mụ năm hiện tại), Thần Số (năm cá nhân).
- `t_now` (Thực tại hiện trường): Hoàng Cực (quẻ năm), Đông Y Ngũ Vận Lục Khí, Phong Thủy
  & Trạch Nhật (3 ngày thuận nhất trong 14 ngày tới), Nhân Tướng (khi hồ sơ có dữ liệu).
- `t_query` (Chiêm sự biến dịch — chỉ bật khi `query_topic` có nội dung): Kỳ Môn, Lục Hào,
  Mai Hoa, Đại Lục Nhâm.

Mọi trường phái chạy độc lập trong lớp cô lập lỗi: 1 môn lỗi không làm sập toàn trang.
Mọi ngày giờ nội địa đi qua `core.doi_gio` (`ADR-0040`). Không lưu dữ liệu cá nhân ra git.
"""
from __future__ import annotations

import hashlib
import logging
import re
import time
from collections import Counter
from datetime import datetime
from functools import lru_cache
from typing import Any, Callable, Mapping, Optional
from zoneinfo import ZoneInfo

from engine.cross_paradigm._common import is_finite_num
from engine.cross_paradigm._common import norm_gender as _common_norm_gender
from engine.cross_paradigm._common import reframe_check as _reframe_check

logger = logging.getLogger(__name__)

SCHEMA_VERSION = "2.0.0"

PARADIGM_GUARD = (
    "Trang Hội Tụ 12 môn là bản đồ đồng dạng đa phái để tự soi và chủ động ra quyết định: "
    "giữ độc lập từng trường phái, KHÔNG tiên tri định mệnh, "
    "KHÔNG thay thế tư vấn y tế, pháp lý hay tài chính chuyên môn."
)

def _palace_summary_vi(la: Any, palace_name: str, *, include_opposite_if_vcd: bool = True) -> Optional[str]:
    """Tóm tắt ngắn gọn một cung Tử Vi cụ thể (`Quan Lộc`, `Tài Bạch`, `Phu Thê`...) bằng dữ liệu lá thật."""
    if not isinstance(la, Mapping):
        return None
    raw_palaces = la.get("palaces")
    palaces = raw_palaces if isinstance(raw_palaces, (list, tuple)) else ()
    target = next((pl for pl in palaces if isinstance(pl, Mapping) and pl.get("name") == palace_name), None)
    if not target:
        return None
    idx = target.get("branch_index")
    branch = target.get("branch") or "?"
    if not isinstance(idx, int) or isinstance(idx, bool):
        return None
    raw_ct = la.get("chinh_tinh")
    chinh_tinh = raw_ct if isinstance(raw_ct, Mapping) else {}
    raw_th = la.get("tu_hoa")
    tu_hoa = raw_th if isinstance(raw_th, Mapping) else {}
    hoa_by_star: dict[str, str] = {
        star: f"Hóa {kind}" for kind, star in tu_hoa.items() if isinstance(star, str) and isinstance(kind, str)
    }
    stars = [s for s, pos in chinh_tinh.items() if pos == idx]
    if stars:
        star_txt = ", ".join(f"{s} ({hoa_by_star[s]})" if s in hoa_by_star else s for s in stars)
    else:
        star_txt = "Vô Chính Diệu"
        if include_opposite_if_vcd:
            opp_idx = (idx + 6) % 12
            opp_pal = next((pl for pl in palaces if isinstance(pl, Mapping) and pl.get("branch_index") == opp_idx), None)
            opp_stars = [s for s, pos in chinh_tinh.items() if pos == opp_idx]
            opp_branch = (opp_pal or {}).get("branch") or "?"
            if opp_stars:
                opp_fmt = ", ".join(f"{s} ({hoa_by_star[s]})" if s in hoa_by_star else s for s in opp_stars)
                star_txt += f" (xung chiếu {opp_fmt} ở {opp_branch})"
    notes: list[str] = []
    raw_sat = la.get("sat_tinh")
    sat_map = raw_sat if isinstance(raw_sat, Mapping) else {}
    if sat_map.get("Lộc Tồn") == idx:
        notes.append("có Lộc Tồn")
    sat_here = sorted(s for s, pos in sat_map.items() if pos == idx and s in _LUC_SAT)
    if sat_here:
        notes.append(f"gặp {', '.join(sat_here)}")
    raw_tuan = la.get("tuan")
    raw_triet = la.get("triet")
    tuan_pos = raw_tuan if isinstance(raw_tuan, (list, tuple, set, frozenset)) else ()
    triet_pos = raw_triet if isinstance(raw_triet, (list, tuple, set, frozenset)) else ()
    if idx in tuan_pos and idx in triet_pos:
        notes.append("đồng Tuần–Triệt")
    elif idx in tuan_pos:
        notes.append("gặp Tuần")
    elif idx in triet_pos:
        notes.append("gặp Triệt")
    tail = (" · " + ", ".join(notes)) if notes else ""
    return f"Cung {palace_name} ({branch}): {star_txt}{tail}"


_AXIS_LABELS_VI: dict[str, str] = {
    "t_0": "Bản đồ gốc lúc sinh",
    "t_now": "Bối cảnh hiện tại",
    "t_query": "Câu hỏi đang xét",
}

DOMAIN_TABS: dict[str, tuple[str, str]] = {
    "su_nghiep": ("Sự nghiệp & định hướng", "bat-tu"),
    "tai_chinh": ("Tài chính & nguồn lực", "tu-vi"),
    "tinh_cam_gia_dao": ("Tình cảm & gia đạo", "gieo-duyen"),
    "suc_khoe": ("Sức khỏe & nhịp năng lượng", "health"),
    "thoi_diem_phuong_vi": ("Thời điểm & phương vị", "phong-thuy"),
}

_VALID_ZI: frozenset[str] = frozenset({"auto", "early", "late"})
_ELEMENTS_ORDER: tuple[str, ...] = ("Mộc", "Hỏa", "Thổ", "Kim", "Thủy")
_ELEMENT_CANON: dict[str, str] = {
    "mộc": "Mộc", "moc": "Mộc",
    "hỏa": "Hỏa", "hoả": "Hỏa", "hoa": "Hỏa",
    "thổ": "Thổ", "tho": "Thổ",
    "kim": "Kim",
    "thủy": "Thủy", "thuỷ": "Thủy", "thuy": "Thủy",
}
_LUC_SAT: frozenset[str] = frozenset({
    "Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp",
})
_ACTION_BY_ELEMENT: dict[str, tuple[str, str]] = {
    "Thủy": (
        "Giữ nhịp làm việc sâu, ưu tiên linh hoạt có kiểm soát và duy trì khoảng nghỉ hồi phục đều.",
        "Tránh ôm dồn quá nhiều đầu việc song song mà thiếu điểm chốt kiểm tra tiến độ.",
    ),
    "Mộc": (
        "Mở rộng học hỏi và kết nối theo lộ trình từng bước, nuôi dưỡng kế hoạch dài hạn bền vững.",
        "Tránh đổi hướng vội khi nền tảng hiện tại chưa kịp bám rễ.",
    ),
    "Hỏa": (
        "Truyền thông thẳng thắn, chọn đúng 1–2 việc tạo giá trị nổi bật mỗi tuần để giữ nhiệt.",
        "Tránh quyết định bộc phát khi áp lực hoặc cảm xúc đang lên đỉnh.",
    ),
    "Thổ": (
        "Củng cố quy trình chuẩn, kỷ luật tài chính/sinh hoạt và giữ cam kết ổn định theo chu kỳ.",
        "Tránh trì trệ bảo thủ hoặc gánh thay phần việc không rõ ranh giới.",
    ),
    "Kim": (
        "Làm rõ tiêu chí nghiệm thu, rà soát kỹ trước khi ký/chốt và cắt bớt hạng mục thừa.",
        "Tránh cứng nhắc quá mức hoặc tự phê bình khắt khe làm giảm đà hành động.",
    ),
}


def _canon_element(raw: Any) -> Optional[str]:
    if not raw:
        return None
    tok = str(raw).strip().lower().split()[0]
    return _ELEMENT_CANON.get(tok)


def _norm_gender(gender: str) -> str:
    return _common_norm_gender(gender, default="nam")


def _resolve_zi_convention(zi_convention: str) -> tuple[str, str]:
    """Trả `(requested, selected)` trong `('auto'|'early'|'late', 'early'|'late')`."""
    req = str(zi_convention or "auto").strip().lower()
    if req not in _VALID_ZI:
        raise ValueError(
            f"zi_convention không hợp lệ: {zi_convention!r} (chỉ nhận 'auto', 'early', hoặc 'late')"
        )
    if req == "auto":
        from core.chronos import _default_early_zi
        return req, ("early" if _default_early_zi() else "late")
    return req, req


def _ast_specificity(node: Any) -> int:
    """Đếm số điều kiện cụ thể (bỏ `school_active`) để ưu tiên thẻ khớp riêng cho lá số."""
    if not isinstance(node, Mapping):
        return 0
    if "field" in node:
        return 0 if node.get("field") == "school_active" else 1
    total = 0
    for key in ("all", "any"):
        children = node.get(key)
        if isinstance(children, (list, tuple)):
            total += sum(_ast_specificity(ch) for ch in children)
    if "not" in node:
        total += _ast_specificity(node.get("not"))
    return total


def compute_cache_input_digest(
    *,
    user_id: int,
    person_key: str,
    birth_datetime_local: str,
    timezone: str,
    birth_province: Optional[str] = None,
    birth_mien: Optional[str] = None,
    birth_longitude: Optional[float] = None,
    gender: str = "nam",
    zi_convention: str = "auto",
    resolved_zi: str = "late",
    as_of_date: str = "",
) -> str:
    """Băm khóa đệm thống nhất giữa `precompute` và `trang_hoi_tu_routes` (theo tháng `YYYY-MM`, khớp `HH:mm`)."""
    from core.true_solar_time import province_longitude, province_mien

    bp_clean = (birth_province or "").strip()
    eff_mien = ((birth_mien or "").strip().lower() or (province_mien(bp_clean) if bp_clean else "") or "").lower()
    eff_lon = (
        birth_longitude
        if birth_longitude is not None
        else (province_longitude(bp_clean) if bp_clean else None)
    )
    lon_str = f"{float(eff_lon):.3f}" if is_finite_num(eff_lon) else ""
    birth_norm = str(birth_datetime_local or "").strip().replace(" ", "T")[:16]
    tz_norm = str(timezone or "").strip()
    canon_gender = _norm_gender(gender)
    as_of_month = str(as_of_date or "").strip()[:7]
    geo_sig = hashlib.sha256(f"{eff_mien}|{lon_str}".encode("utf-8")).hexdigest()[:12] if (eff_mien or lon_str) else ""
    return hashlib.sha256(
        f"{int(user_id)}|{str(person_key).strip()}|{birth_norm}|{tz_norm}|{geo_sig}|{canon_gender}|{zi_convention}|{resolved_zi}|{as_of_month}".encode("utf-8")
    ).hexdigest()[:16]


@lru_cache(maxsize=1)
def _cached_cards_by_school() -> dict[str, tuple[dict[str, Any], ...]]:
    from engine.yi_wiki.strata12_packs import load_all_published_cards

    grouped: dict[str, list[dict[str, Any]]] = {}
    for card in load_all_published_cards():
        sc = card.get("school")
        if isinstance(sc, str) and sc:
            grouped.setdefault(sc, []).append(card)
    return {k: tuple(v) for k, v in grouped.items()}


_RAW_DEV_SHORTHAND_RE = re.compile(r"\bQ[1-9]\b")
_VOLATILE_FACT_PREFIXES = ("birth_tz_", "timezone", "birth_datetime", "as_of", "timestamp")


def _pull_citations(
    school: str,
    facts: Optional[Mapping[str, Any]] = None,
    limit: int = 2,
    soat_dk: Optional[Mapping[str, Any]] = None,
) -> list[dict[str, Any]]:
    from engine.yi_wiki.strata12 import SCHOOL_PROJECTION_REGISTRY, route_progressive_reading

    if school not in SCHOOL_PROJECTION_REGISTRY:
        return []
    cards = _cached_cards_by_school().get(school, ())
    if not cards:
        return []
    spec_by_id = {c.get("card_id"): _ast_specificity(c.get("when_ast")) for c in cards}
    merged_facts = {"school_active": True}
    if isinstance(facts, Mapping):
        merged_facts.update(facts)
    routed = route_progressive_reading(school, merged_facts, cards, is_paid_reading=True)
    # Chỉ băm các thuộc tính bất biến của lá số (bỏ cờ múi giờ 1943–1975 để bảo toàn đối xứng ADR-0040)
    invariant_items = [
        f"{k}={merged_facts[k]}"
        for k in sorted(merged_facts)
        if not any(k.startswith(p) for p in _VOLATILE_FACT_PREFIXES)
    ]
    facts_sig = hashlib.sha256("|".join(invariant_items).encode("utf-8")).hexdigest()[:12]
    tim_loi_fn = None
    if soat_dk is not None:
        from engine.tu_vi.soat_bai import tim_loi as _tim_loi
        tim_loi_fn = _tim_loi
    clean_candidates = []
    for c in routed.get("tier1_cards", []):
        stmt = str(c.get("active_statement_vi") or "")
        if _RAW_DEV_SHORTHAND_RE.search(stmt):
            continue
        if not _reframe_check(stmt)[0]:
            continue
        if tim_loi_fn is not None and tim_loi_fn(stmt, soat_dk):
            continue
        clean_candidates.append(c)
    ranked = sorted(
        clean_candidates,
        key=lambda c: (
            0 if c.get("is_reversed") else 1,
            -spec_by_id.get(c.get("card_id"), 0),
            hashlib.sha256(f"{facts_sig}|{c.get('card_id')}".encode("utf-8")).hexdigest()[:8],
        ),
    )
    from engine.yi_wiki.urn_labels import is_internal_urn, parse_urn_to_book

    out: list[dict[str, Any]] = []
    for c in ranked[:limit]:
        raw_urn = c.get("cts_urn")
        book_title_vi: Optional[str] = None
        book_slug: Optional[str] = None
        public_urn: Optional[str] = None
        if isinstance(raw_urn, str) and raw_urn.strip():
            if is_internal_urn(raw_urn):
                public_urn = None
            elif raw_urn.strip().lower().startswith("urn:yi:"):
                label, slug = parse_urn_to_book(raw_urn)
                book_title_vi = label or None
                book_slug = slug
                public_urn = None
            else:
                public_urn = raw_urn
        out.append({
            "card_id": c.get("card_id"),
            "school": school,
            "cts_urn": public_urn,
            "book_title_vi": book_title_vi,
            "book_slug": book_slug,
            "epistemic_tier": c.get("epistemic_tier"),
            "statement_vi": c.get("active_statement_vi"),
            "is_reversed": bool(c.get("is_reversed")),
            "source_license_spdx": c.get("source_license_spdx"),
        })
    return out


def _summarize_bt_short(bt: Mapping[str, Any]) -> dict[str, Any]:
    pillars = (bt.get("tu_tru") or {}).get("pillars") or {}
    day_p = pillars.get("day") or {}
    hour_p = pillars.get("hour") or {}
    nh = (bt.get("ngu_hanh") or {}).get("day_master_assessment") or {}
    pct = nh.get("ty_le_phe_minh")
    if pct is None:
        pct = (nh.get("do_vuong") or {}).get("ty_le_phe_minh")
    dt_el = _canon_element((bt.get("dung_than") or {}).get("dung_than_element"))
    return {
        "day_pillar": f"{day_p.get('stem', '?')} {day_p.get('branch', '?')}",
        "hour_pillar": f"{hour_p.get('stem', '?')} {hour_p.get('branch', '?')}",
        "self_party_pct": round(float(pct), 1) if is_finite_num(pct) else None,
        "dung_than_element": dt_el,
        "convention": (bt.get("tu_tru") or {}).get("day_pillar_convention"),
    }


def _summarize_tv_short(la_so: Mapping[str, Any]) -> dict[str, Any]:
    menh_idx = la_so.get("menh_index")
    chinh = la_so.get("chinh_tinh") or {}
    sat = la_so.get("sat_tinh") or {}
    if menh_idx is not None:
        menh_stars = [s for s, idx in chinh.items() if idx == menh_idx]
        sat_at_menh = [s for s, idx in sat.items() if idx == menh_idx and s in _LUC_SAT]
    else:
        cung_chinh = la_so.get("cung_chinh") or {}
        menh_stars = list(cung_chinh.get("Mệnh") or [])
        sat_at_menh = []
    return {
        "ngay_am": la_so.get("ngay_am") or f"{la_so.get('lunar_day', '?')}/{la_so.get('lunar_month', '?')}",
        "cuc_name": la_so.get("cuc_name"),
        "cuc_element": _canon_element(la_so.get("cuc_name")),
        "menh_branch": la_so.get("menh_branch"),
        "menh_stars": menh_stars,
        "sat_count_at_menh": len(sat_at_menh),
        "sat_at_menh": sat_at_menh,
    }


def _run_school(
    school_id: str,
    fn: Callable[[], dict[str, Any]],
    errors: dict[str, str],
) -> Optional[dict[str, Any]]:
    try:
        return fn()
    except Exception as exc:  # chịu lỗi từng môn độc lập; không lộ chi tiết nội bộ/đường dẫn ra API
        logger.warning("Trường phái %s gặp lỗi %s", school_id, type(exc).__name__)
        errors[school_id] = type(exc).__name__
        return None


def _lunar_year_for_convention(dt_iso: str, tz_name: str, *, early_zi: bool) -> int:
    from core.doi_gio import gio_chuan
    from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

    d = datetime.fromisoformat(gio_chuan(dt_iso, tz_name))
    return solar_to_lunar(
        SolarDateTime(year=d.year, month=d.month, day=d.day, hour=d.hour, minute=d.minute),
        early_zi=early_zi,
    ).lunar_year


def _hash_short(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def build_trang_hoi_tu(
    *,
    birth_datetime_local: str,
    gender: str = "nam",
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_longitude: Optional[float] = None,
    birth_province: Optional[str] = None,
    birth_mien: Optional[str] = None,
    display_name: str = "",
    zi_convention: str = "auto",
    query_topic: Optional[str] = None,
    as_of_datetime_local: Optional[str] = None,
    facing_deg: Optional[float] = None,
    nhan_tuong_profile: Optional[Mapping[str, Any]] = None,
    nhan_tuong_6d: Optional[Mapping[str, Any]] = None,
    ung_nghiem_saved: Optional[list[dict[str, Any]]] = None,
    case_label: str = "ho_so_tham_chieu",
) -> dict[str, Any]:
    """Dựng phản hồi Trang Hội Tụ 12 Môn × 3 Trục (schema `v2.0.0`, 0-LLM, Zero-PII)."""
    t_start = time.perf_counter()
    from core import doi_gio
    from core.doi_gio import gio_chuan
    from core.true_solar_time import province_longitude, province_mien
    from engine.tu_vi.from_birth import nam_am_lich

    requested_zi, selected_zi = _resolve_zi_convention(zi_convention)
    gender_norm = _norm_gender(gender)
    tz_now_name = doi_gio.mui_hien_tai(timezone)
    tz_info = ZoneInfo(doi_gio.mui_hien_tai(timezone))
    resolved_lon = birth_longitude if birth_longitude is not None else (
        province_longitude(birth_province) if birth_province else None
    )
    resolved_mien = birth_mien if birth_mien is not None else (
        province_mien(birth_province) if birth_province else None
    )
    birth_raw_dt = datetime.fromisoformat(birth_datetime_local.replace("Z", "+00:00").replace(" ", "T"))
    tz_birth = doi_gio.mui_theo_mien(birth_raw_dt, timezone, resolved_mien)
    chuan_birth = gio_chuan(birth_datetime_local, tz_birth, mien=resolved_mien)
    if as_of_datetime_local:
        raw_as_of = datetime.fromisoformat(as_of_datetime_local.replace("Z", "+00:00").replace(" ", "T"))
        as_of_dt = raw_as_of.astimezone(tz_info) if raw_as_of.tzinfo is not None else raw_as_of.replace(tzinfo=tz_info)
    else:
        as_of_dt = datetime.now(tz_info)
    as_of_naive_iso = as_of_dt.replace(tzinfo=None).isoformat(timespec="seconds")

    query_clean = (query_topic or "").strip()
    is_query_active = bool(query_clean)
    early_zi_flag = selected_zi == "early"
    bt_conv = "early_zi" if early_zi_flag else "late_zi"
    alt_bt_conv = "late_zi" if early_zi_flag else "early_zi"

    errors: dict[str, str] = {}
    school_details: dict[str, dict[str, Any]] = {}
    citations_by_school: dict[str, list[dict[str, Any]]] = {}
    elements_seen: list[str] = []
    directions: list[str] = []
    direction_schools: list[str] = []

    # ── Kiểm tra khung giờ Dạ Tý 23:00–00:00 ──
    from engine.tu_vi.song_la_gio_ty import la_khung_da_ty

    try:
        is_early_zi_window = bool(la_khung_da_ty(
            birth_datetime_local,
            timezone=tz_birth,
            birth_longitude=resolved_lon,
            birth_province=birth_province,
        ))
    except Exception as exc:
        logger.warning("Không kiểm tra được khung Dạ Tý (%s)", type(exc).__name__)
        is_early_zi_window = False

    # ── Trục t_0: Bát Tự, Tử Vi, Hà Lạc, Thiết Bản, Thần Số ──
    bt_raw: Optional[dict[str, Any]] = None
    bt_alt_short: Optional[dict[str, Any]] = None

    def _run_bat_tu() -> dict[str, Any]:
        nonlocal bt_raw, bt_alt_short
        from engine.bat_tu import cast_bat_tu
        from engine.yi_wiki.chart_facts_bat_tu import extract_bat_tu_facts

        bt_raw = cast_bat_tu(
            birth_datetime_local=birth_datetime_local,
            timezone=tz_birth,
            gender=gender_norm,
            birth_mien=resolved_mien,
            birth_longitude=resolved_lon,
            day_pillar_convention=bt_conv,
        )
        short = _summarize_bt_short(bt_raw)
        if is_early_zi_window:
            bt_alt = cast_bat_tu(
                birth_datetime_local=birth_datetime_local,
                timezone=tz_birth,
                gender=gender_norm,
                birth_mien=resolved_mien,
                birth_longitude=resolved_lon,
                day_pillar_convention=alt_bt_conv,
            )
            bt_alt_short = _summarize_bt_short(bt_alt)
        dm_el = _canon_element(((bt_raw.get("tu_tru") or {}).get("day_master") or {}).get("element"))
        dt_el = short["dung_than_element"]
        mua_el = _canon_element((bt_raw.get("dung_than") or {}).get("climate_dung_than"))
        pct = short["self_party_pct"]
        is_pct = is_finite_num(pct)
        adr0042_active = is_pct and pct >= 80.0
        adr0042_weak_zone = is_pct and pct < 40.0
        direction: Optional[str] = (
            None
            if not is_pct
            else (
                "can_bang"
                if 40.0 <= pct <= 55.0
                else ("can_tiet_giam" if pct > 55.0 else "can_boi_duong")
            )
        )
        facts = extract_bat_tu_facts(bt_raw)
        citations_by_school["bat_tu"] = _pull_citations("bat_tu", facts, limit=4)
        if dt_el:
            elements_seen.append(dt_el)
        if dm_el:
            elements_seen.append(dm_el)
        if direction is not None:
            directions.append(direction)
            direction_schools.append("bat_tu")
        return {
            **short,
            "dm_element": dm_el,
            "climate_element": mua_el,
            "direction": direction,
            "adr0042_extreme": adr0042_active,
            "adr0042_weak_zone": adr0042_weak_zone,
            "summary_vi": (
                f"Trụ ngày {short['day_pillar']}, giờ {short['hour_pillar']}, tỷ lệ lực nâng đỡ bản mệnh "
                f"{pct if pct is not None else '?'}%"
                + (f", hành điều tiết gợi ý: {dt_el}" if dt_el else "")
                + (" (lưu ý biên cực vượng >= 80%, giữ đối chiếu song song)" if adr0042_active else (" (vùng yếu < 40%, đối chiếu song song)" if adr0042_weak_zone else ""))
            ),
        }

    bt_sum = _run_school("bat_tu", _run_bat_tu, errors)
    if bt_sum:
        school_details["bat_tu"] = bt_sum

    la_a_full: Optional[dict[str, Any]] = None
    la_b_full: Optional[dict[str, Any]] = None

    def _run_tu_vi() -> dict[str, Any]:
        nonlocal la_a_full, la_b_full
        from engine.tu_vi.from_birth import cast_la_so_from_birth
        from engine.yi_wiki.chart_facts_tu_vi import extract_tu_vi_facts

        if is_early_zi_window:
            la_a_full = cast_la_so_from_birth(
                birth_datetime_local=birth_datetime_local,
                timezone=tz_birth,
                gender=gender_norm,
                birth_longitude=resolved_lon,
                birth_province=birth_province,
                early_zi=True,
            )
            la_b_full = cast_la_so_from_birth(
                birth_datetime_local=birth_datetime_local,
                timezone=tz_birth,
                gender=gender_norm,
                birth_longitude=resolved_lon,
                birth_province=birth_province,
                early_zi=False,
            )
            chosen_la = la_a_full if early_zi_flag else la_b_full
        else:
            chosen_la = cast_la_so_from_birth(
                birth_datetime_local=birth_datetime_local,
                timezone=tz_birth,
                gender=gender_norm,
                birth_longitude=resolved_lon,
                birth_province=birth_province,
                early_zi=early_zi_flag,
            )
        short = _summarize_tv_short(chosen_la)
        facts = extract_tu_vi_facts({"tu_vi": chosen_la})
        from engine.tu_vi.soat_bai import DuKien
        citations_by_school["tu_vi"] = _pull_citations("tu_vi", facts, limit=4, soat_dk=DuKien(ls=dict(chosen_la)))
        if short["cuc_element"]:
            elements_seen.append(short["cuc_element"])
        direction = "can_boi_duong" if short["sat_count_at_menh"] else "can_bang"
        directions.append(direction)
        direction_schools.append("tu_vi")
        sat_txt = f", có {short['sat_count_at_menh']} Lục Sát tại Mệnh" if short["sat_count_at_menh"] else ", không có Lục Sát"
        ctx_parts: list[str] = []
        if is_early_zi_window:
            conv_lbl = "chuyển ngày 23:00" if early_zi_flag else "giữ ngày gốc 00:00"
            if la_a_full and la_b_full:
                sa = _summarize_tv_short(la_a_full)
                sb = _summarize_tv_short(la_b_full)
                diff_note = (
                    "2 lá đổi cấu trúc Mệnh/chính tinh/Cục"
                    if (
                        la_a_full.get("chinh_tinh") != la_b_full.get("chinh_tinh")
                        or sa["menh_branch"] != sb["menh_branch"]
                        or sa["cuc_name"] != sb["cuc_name"]
                    )
                    else "2 lá cùng chính tinh & Cục (khác ngày âm/phụ tinh)"
                )
            else:
                diff_note = "nên đối chiếu song song hai lá"
            ctx_parts.append(f"Giờ Dạ Tý 23:00–23:59 (đang xem: {conv_lbl}; {diff_note})")
        elif short.get("ngay_am"):
            ctx_parts.append(f"sinh ngày {short['ngay_am']} âm lịch")
        if isinstance(as_of_dt, datetime):
            ctx_parts.append(f"mốc soi năm {as_of_dt.year}")
        ctx_suffix = (" · " + " · ".join(ctx_parts)) if ctx_parts else ""
        domain_palaces = {
            "quan_loc": _palace_summary_vi(chosen_la, "Quan Lộc"),
            "tai_bach": _palace_summary_vi(chosen_la, "Tài Bạch"),
            "phu_the": _palace_summary_vi(chosen_la, "Phu Thê"),
        }
        return {
            **short,
            "direction": direction,
            "domain_palaces": domain_palaces,
            "summary_vi": (
                f"Mệnh ({short['menh_branch'] or '?'}) tọa {', '.join(short['menh_stars']) or 'Vô Chính Diệu'}, "
                f"{short['cuc_name'] or '?'}"
                + sat_txt
                + ctx_suffix
            ),
        }

    tv_sum = _run_school("tu_vi", _run_tu_vi, errors)
    if tv_sum:
        school_details["tu_vi"] = tv_sum

    # Hồ sơ song lá active_convention (dùng lá đầy đủ từ cast_la_so_from_birth để giữ đúng sat_at_menh!)
    la_a_summary: Optional[dict[str, Any]] = None
    la_b_summary: Optional[dict[str, Any]] = None
    if is_early_zi_window:
        bt_a = bt_sum if early_zi_flag else bt_alt_short
        bt_b = bt_alt_short if early_zi_flag else bt_sum
        tv_a = _summarize_tv_short(la_a_full) if la_a_full else None
        tv_b = _summarize_tv_short(la_b_full) if la_b_full else None
        la_a_summary = {"convention": "early", "label": "Lá A — Sang ngày mới (23:00)", "tu_vi": tv_a, "bat_tu": bt_a}
        la_b_summary = {"convention": "late", "label": "Lá B — Giữ ngày gốc (00:00)", "tu_vi": tv_b, "bat_tu": bt_b}
        conv_note_vi = (
            f"Giờ sinh nằm trong khung Dạ Tý (23:00–23:59). Đang hiển thị theo quy ước "
            f"{'sang ngày mới (Lá A)' if early_zi_flag else 'giữ ngày gốc (Lá B)'}; "
            "giữ song song cả hai lá để bạn tự đối chiếu quy ước gần đời thực hơn."
        )
    else:
        cur_pair = {
            "convention": selected_zi,
            "label": "Quy ước đang chọn",
            "tu_vi": {k: tv_sum[k] for k in ("ngay_am", "cuc_name", "menh_branch", "menh_stars", "sat_count_at_menh", "sat_at_menh")} if tv_sum else None,
            "bat_tu": {k: bt_sum[k] for k in ("day_pillar", "hour_pillar", "self_party_pct", "dung_than_element")} if bt_sum else None,
        }
        if early_zi_flag:
            la_a_summary = cur_pair
        else:
            la_b_summary = cur_pair
        conv_note_vi = "Giờ sinh ngoài khung Dạ Tý (23:00–23:59); hai quy ước Tý sớm / Tý muộn cho cùng một lá số."

    lunar_birth_year = _lunar_year_for_convention(chuan_birth, tz_birth, early_zi=early_zi_flag)
    as_of_lunar_year = nam_am_lich(as_of_naive_iso, tz_now_name)
    tuoi_mu = max(1, as_of_lunar_year - lunar_birth_year + 1)

    def _run_ha_lac() -> dict[str, Any]:
        from engine.ha_lac.cast import cast_ha_lac
        from engine.yi_wiki.chart_facts_tq_tnow import extract_tq_tnow_facts

        hl = cast_ha_lac(birth_datetime_local=chuan_birth, timezone=tz_birth, gender=gender_norm)
        facts = extract_tq_tnow_facts("ha_lac", {"ha_lac": hl})
        citations_by_school["ha_lac"] = _pull_citations("ha_lac", facts, limit=2)
        tien = (hl.get("tien_thien_quai") or {}).get("name_vi", "?")
        hau = (hl.get("hau_thien_quai") or {}).get("name_vi", "?")
        return {
            "tien_thien": tien,
            "hau_thien": hau,
            "menh_hop_cach": (hl.get("menh_hop_cach") or {}).get("grade"),
            "summary_vi": f"Tiên thiên {tien} · Hậu thiên {hau}.",
        }

    hl_sum = _run_school("ha_lac", _run_ha_lac, errors)
    if hl_sum:
        school_details["ha_lac"] = hl_sum

    def _run_thiet_ban() -> dict[str, Any]:
        from engine.thiet_ban.van_nien import loc_va_chuyen_khung_dieu_van, luu_nien_thu_so

        tb = luu_nien_thu_so(
            chuan_birth,
            from_age=tuoi_mu,
            to_age=tuoi_mu,
            timezone=tz_birth,
            gender=gender_norm,
        )
        row = (tb.get("luu_nien") or [{}])[0]
        clauses = row.get("dieu_van") or []
        vi_texts: list[str] = []
        clause_ids: list[Any] = []
        for c in clauses:
            if not isinstance(c, dict):
                continue
            vi_clean, lech_gioi = loc_va_chuyen_khung_dieu_van(
                c.get("vi"),
                gender=gender_norm,
                zh=c.get("dieu_van"),
            )
            if lech_gioi:
                continue
            if c.get("so") is not None:
                clause_ids.append(c.get("so"))
            if vi_clean:
                vi_texts.append(vi_clean)
        citations_by_school["thiet_ban"] = _pull_citations("thiet_ban", {"thieu_ban_in_goc": len(vi_texts) == 0}, limit=1)
        return {
            "tuoi_mu": tuoi_mu,
            "year": row.get("nam", as_of_dt.year),
            "clause_ids": clause_ids,
            "dieu_van_vi": vi_texts,
            "has_vi_translation": bool(vi_texts),
            "summary_vi": (
                f"Lưu niên {tuoi_mu} tuổi mụ ({row.get('nam', as_of_dt.year)}): "
                + (" · ".join(vi_texts[:2]) if vi_texts else "điều văn cổ bản này đang được đối chiếu chữ Hán; tạm tham chiếu trục Tử Vi & Hà Lạc.")
            ),
        }

    tb_sum = _run_school("thiet_ban", _run_thiet_ban, errors)
    if tb_sum:
        school_details["thiet_ban"] = tb_sum

    def _run_than_so() -> dict[str, Any]:
        from engine.than_so.cast import cast_than_so

        bdate = birth_datetime_local.replace(" ", "T").split("T")[0]
        ts = cast_than_so(
            name=(display_name or "").strip() or "Ho So",
            birth_date=bdate,
            target_year=as_of_dt.year,
            as_of=as_of_dt.date().isoformat(),
        )
        lp = ((ts.get("core") or {}).get("life_path") or {}).get("value")
        py_info = (ts.get("cycles") or {}).get("personal_year") or {}
        py = py_info.get("value")
        return {
            "life_path": lp,
            "personal_year": py,
            "target_year": py_info.get("target_year", as_of_dt.year),
            "summary_vi": f"Đường đời {lp} · Năm cá nhân {py_info.get('target_year', as_of_dt.year)}: số {py}.",
        }

    ts_sum = _run_school("than_so", _run_than_so, errors)
    if ts_sum:
        school_details["than_so"] = ts_sum

    # ── Trục t_now: Hoàng Cực, Đông Y Ngũ Vận Lục Khí, Phong Thủy & Trạch Nhật, (Nhân Tướng) ──
    from core.chronos import calculate_chronos_state

    now_chronos = calculate_chronos_state(as_of_naive_iso, tz_now_name)
    now_y_parts = now_chronos.ganzhi.year.split()
    now_y_stem = now_y_parts[0] if now_y_parts else "Bính"
    now_y_branch = now_y_parts[1] if len(now_y_parts) > 1 else "Ngọ"

    def _run_hoang_cuc() -> dict[str, Any]:
        from engine.hoang_cuc.cast import cast_hoang_cuc
        from engine.yi_wiki.chart_facts_tq_tnow import extract_tq_tnow_facts

        hc = cast_hoang_cuc(as_of_dt.year, with_atoms=False)
        facts = extract_tq_tnow_facts("hoang_cuc", {"hoang_cuc": hc})
        citations_by_school["hoang_cuc"] = _pull_citations("hoang_cuc", facts, limit=1)
        nq = hc.get("nam_que") or {}
        return {
            "year": as_of_dt.year,
            "nam_que_vi": nq.get("viet"),
            "nam_trong_the": nq.get("nam_trong_the"),
            "summary_vi": f"Quẻ năm {as_of_dt.year}: {nq.get('viet') or '?'}, năm thứ {nq.get('nam_trong_the') or '?'} trong thế.",
        }

    hc_sum = _run_school("hoang_cuc", _run_hoang_cuc, errors)
    if hc_sum:
        school_details["hoang_cuc"] = hc_sum

    def _run_dong_y() -> dict[str, Any]:
        from engine.dong_y.ngu_van_luc_khi import compute_ngu_van_luc_khi

        dm_el = (bt_sum or {}).get("dm_element") or ""
        nv = compute_ngu_van_luc_khi(now_y_stem, now_y_branch, as_of_dt.year, day_master_element=dm_el)
        tv_el = _canon_element(nv.trung_van_hanh)
        if tv_el:
            elements_seen.append(tv_el)
        dy_facts: dict[str, Any] = {
            "xet_nam_van_khi": True,
            "tham_chieu_van_khi_nam": True,
        }
        if dm_el:
            dy_facts["dm_element"] = dm_el
        if nv.trung_van_hanh:
            dy_facts["trung_van"] = nv.trung_van_hanh
        from core.tiet_khi import tiet_khi_hien_tai

        t_idx, _ = tiet_khi_hien_tai(as_of_dt)
        if 3 <= t_idx <= 8:
            dy_facts["mua_xuan_sinh_khi"] = True
        elif 9 <= t_idx <= 14:
            dy_facts["mua_ha_nang_luong_cao"] = True
        elif 15 <= t_idx <= 20:
            dy_facts["mua_thu_chuyen_se"] = True
        else:
            dy_facts["mua_dong_sang_ngan"] = True
        if "thái quá" in str(nv.thai_qua_bat_cap or "").lower():
            dy_facts["yeu_to_thai_qua"] = True
        citations_by_school["dong_y_van_khi"] = _pull_citations("dong_y_van_khi", dy_facts, limit=2)
        return {
            "year": as_of_dt.year,
            "trung_van": nv.trung_van_hanh,
            "luc_khi": nv.luc_khi_name,
            "thai_qua_bat_cap": nv.thai_qua_bat_cap,
            "cross_dm": nv.cross_dm_element,
            "summary_vi": f"Trung vận {nv.trung_van_hanh} ({nv.thai_qua_bat_cap}) · Lục khí {nv.luc_khi_name}. {nv.cross_dm_element}",
        }

    dy_sum = _run_school("dong_y_van_khi", _run_dong_y, errors)
    if dy_sum:
        school_details["dong_y_van_khi"] = dy_sum

    auspicious_windows: list[dict[str, Any]] = []
    pt_phys_score: Optional[float] = None
    pt_bt_group: Optional[str] = None

    def _run_phong_thuy() -> dict[str, Any]:
        nonlocal auspicious_windows, pt_phys_score, pt_bt_group
        from engine.phong_thuy import analyze_duong_trach, scan_trach_nhat_range

        tn = scan_trach_nhat_range(
            as_of_dt.date().isoformat(),
            14,
            timezone=tz_now_name,
            birth_year=lunar_birth_year,
        )
        items = list(tn.get("items") or [])
        _owner_rank = {"binh_hoa": 0, "luc_xung_chi": -1, "thien_khac_dia_xung": -2}
        ranked = sorted(
            items,
            key=lambda it: (
                -len(it.get("flags_ky") or []),
                _owner_rank.get((it.get("owner_compatibility") or {}).get("loai"), 0),
                int(it.get("summary_score") or 0),
                1 if (it.get("hoang_hac") or {}).get("is_hoang_dao") else 0,
            ),
            reverse=True,
        )
        auspicious_windows = [
            {
                "date": it.get("date"),
                "lunar_label": (it.get("lunar") or {}).get("label"),
                "can_chi_day": (it.get("can_chi") or {}).get("day"),
                "truc": (it.get("truc") or {}).get("ten"),
                "truc_hop": (it.get("truc") or {}).get("hop"),
                "hoang_hac": (it.get("hoang_hac") or {}).get("ten"),
                "is_hoang_dao": bool((it.get("hoang_hac") or {}).get("is_hoang_dao")),
                "flags_ky": list(it.get("flags_ky") or []),
                "owner_note": (it.get("owner_compatibility") or {}).get("ghi_chu"),
                "score": int(it.get("summary_score") or 0),
                "base_rate_note": it.get("base_rate_note"),
            }
            for it in ranked[:3]
        ]
        dt_info: Optional[dict[str, Any]] = None
        if facing_deg is not None:
            dt_res = analyze_duong_trach(
                facing_deg,
                year_or_birth=chuan_birth,
                gender=gender_norm,
                survey_year=as_of_dt.year,
            )
            metrics = (dt_res.get("vat_ly_kien_truc") or {}).get("metrics") or {}
            pt_phys_score = float(metrics.get("climate_score") or 0.0)
            pt_bt_group = ((dt_res.get("bat_trach") or {}).get("du_nien") or {}).get("nhom")
            directions.append("can_bang" if pt_phys_score >= 60.0 else "can_boi_duong")
            direction_schools.append("phong_thuy")
            dt_info = {
                "facing_deg": facing_deg,
                "climate_score": round(pt_phys_score, 1),
                "bat_trach_group": pt_bt_group,
            }
        from engine.bat_tu.gieo_duyen import cung_phi as _cung_phi
        from engine.phong_thuy.bat_trach import BITS_TO_QUAI, QUAI_BITS, du_nien_star

        cp = _cung_phi(chuan_birth, gender_norm)
        menh_quai = str(cp.get("quai") or "")
        menh_group = str(cp.get("menh_group") or "")
        cat_dirs: list[str] = []
        if menh_quai in QUAI_BITS:
            for d_quai in BITS_TO_QUAI.values():
                dn = du_nien_star(menh_quai, d_quai)
                if dn.get("ten") in ("Sinh Khí", "Thiên Y"):
                    cat_dirs.append(f"{dn['ten']} {dn['phuong_vi']}")
        # Lưu ý: các thẻ `phong_thuy` trong `pack_hien_truong_tnow.json` hiện đều dùng
        # `when_ast: HAS_KEY school_active`, nên `pt_facts` chỉ xoay vòng tất định các nguyên lý
        # Hình Thế chung theo `cung_phi`/`east_west_group` (chưa gắn khớp ngữ nghĩa Bát Trạch).
        pt_facts: dict[str, Any] = {}
        if menh_quai:
            pt_facts["cung_phi"] = menh_quai
        if menh_group:
            pt_facts["east_west_group"] = menh_group
        citations_by_school["phong_thuy"] = _pull_citations("phong_thuy", pt_facts, limit=1)
        top_dates = ", ".join(w["date"] for w in auspicious_windows if w.get("date"))
        first_w = auspicious_windows[0] if auspicious_windows else None
        first_detail = ""
        if first_w and first_w.get("date"):
            cc_d = first_w.get("can_chi_day") or "?"
            tr_d = first_w.get("truc") or "?"
            own_note_low = (first_w.get("owner_note") or "").lower()
            own_tag = "lục xung" if "lục xung" in own_note_low else ("khắc xung" if "khắc xung" in own_note_low else "bình hòa")
            first_detail = f" Chọn {first_w['date']} ({cc_d}, Trực {tr_d}, {own_tag})."
        _menh_group_vi = {"dong": "Đông Tứ Mệnh", "tay": "Tây Tứ Mệnh"}.get(menh_group, menh_group)
        group_lbl = f"{_menh_group_vi}: " if _menh_group_vi else ""
        return {
            "auspicious_count": len(auspicious_windows),
            "hoang_dao_rate": tn.get("hoang_dao_rate"),
            "duong_trach": dt_info,
            "cung_phi": menh_quai or None,
            "primary_cat_directions": cat_dirs,
            "summary_vi": (
                (f"Cung {menh_quai} ({group_lbl}{', '.join(cat_dirs)}). " if menh_quai and cat_dirs else "")
                + f"3 ngày thuận gần nhất: {top_dates or 'chưa đủ dữ liệu'}."
                + first_detail
                + (f" Dương Trạch khí hậu {pt_phys_score:.1f}/100 ({'cát' if pt_bt_group == 'cat' else ('hung' if pt_bt_group == 'hung' else (pt_bt_group or 'chưa rõ'))})." if dt_info else "")
            ),
        }

    pt_sum = _run_school("phong_thuy", _run_phong_thuy, errors)
    if pt_sum:
        school_details["phong_thuy"] = pt_sum

    nt_6d_synthesis: Optional[dict[str, Any]] = None
    if nhan_tuong_6d is not None:
        from engine.cross_paradigm.nhan_tuong_6d import build_nhan_tuong_6d_synthesis

        nt_6d_synthesis = build_nhan_tuong_6d_synthesis(
            nhan_tuong_6d,
            tu_vi_summary=tv_sum,
            bat_tu_summary=bt_sum,
            than_so_summary=ts_sum,
        )

    if (isinstance(nhan_tuong_profile, Mapping) and nhan_tuong_profile) or nt_6d_synthesis is not None:
        def _run_nhan_tuong() -> dict[str, Any]:
            if isinstance(nhan_tuong_profile, Mapping) and nhan_tuong_profile:
                from engine.nhan_tuong.cross_ref import (
                    build_everyday_t0_bridge_15s,
                    evaluate_strata12_cards,
                    summarize_profile_for_convergence,
                )
                from engine.nhan_tuong.thuoc_chuyen_hoa_4_nac import build_thuoc_chuyen_hoa_4_nac

                nt_profile = dict(nhan_tuong_profile)
                nt_cards = evaluate_strata12_cards(nt_profile)
                nt_bridge = build_everyday_t0_bridge_15s(
                    nt_profile,
                    birth_element=(bt_sum or {}).get("dm_element"),
                    birth_balance=(bt_sum or {}).get("direction"),
                )
                nt_ruler = build_thuoc_chuyen_hoa_4_nac(
                    nt_profile,
                    birth_element=(bt_sum or {}).get("dm_element"),
                    birth_balance=(bt_sum or {}).get("direction"),
                )
                citations_by_school["nhan_tuong_hoc"] = _pull_citations("nhan_tuong_hoc", nt_profile, limit=1)
                res_nt: dict[str, Any] = {
                    "cards_matched": len(nt_cards),
                    "summary_vi": summarize_profile_for_convergence(nt_profile, nt_cards),
                    "doi_chieu_doi_thuong_15s": nt_bridge,
                    "thuoc_chuyen_hoa_4_nac": nt_ruler,
                }
            else:
                res_nt = {
                    "cards_matched": 0,
                    "summary_vi": (nt_6d_synthesis or {}).get("tong_hop_6d_vi") or "",
                    "doi_chieu_doi_thuong_15s": None,
                    "thuoc_chuyen_hoa_4_nac": None,
                }
            if nt_6d_synthesis is not None:
                res_nt["nhan_tuong_6d_synthesis"] = nt_6d_synthesis
            return res_nt

        nt_sum = _run_school("nhan_tuong_hoc", _run_nhan_tuong, errors)
        if nt_sum:
            school_details["nhan_tuong_hoc"] = nt_sum

    # ── Trục t_query: bật thêm Kỳ Môn, Lục Hào, Mai Hoa, Đại Lục Nhâm khi có query_topic ──
    if is_query_active:
        def _run_ky_mon() -> dict[str, Any]:
            from engine.ky_mon.cast import cast as qm_cast
            from engine.yi_wiki.chart_facts_tq_tnow import extract_tq_tnow_facts

            local_now = as_of_dt.replace(tzinfo=None)
            km = qm_cast(local_now.year, local_now.month, local_now.day, local_now.hour, local_now.minute, method="chabu")
            facts = extract_tq_tnow_facts("ky_mon", {"ky_mon": km})
            citations_by_school["ky_mon"] = _pull_citations("ky_mon", facts, limit=1)
            bc = km.get("bai_cuc") or {}
            return {
                "bai_cuc": f"{bc.get('duong_am', '?')} {bc.get('cuc_so', '?')} ({bc.get('nguyen', '?')})",
                "tiet_khi": km.get("tiet_khi_vn"),
                "cach_cuc_count": len(km.get("cach_cuc_detected") or []),
                "summary_vi": f"{bc.get('duong_am', '?')} {bc.get('cuc_so', '?')} ({km.get('tiet_khi_vn') or '?'}), {len(km.get('cach_cuc_detected') or [])} cách cục.",
            }

        km_sum = _run_school("ky_mon", _run_ky_mon, errors)
        if km_sum:
            school_details["ky_mon"] = km_sum

        def _run_luc_hao() -> dict[str, Any]:
            from engine.luc_hao.cast import cast_luc_hao
            from engine.luc_hao.casting import InteractionSignal
            from engine.yi_wiki.chart_facts_tq_tnow import extract_tq_tnow_facts

            digest = hashlib.sha256(f"{query_clean}|{as_of_dt.date().isoformat()}".encode("utf-8")).digest()
            sig = InteractionSignal(
                hold_duration_ms=300 + int.from_bytes(digest[:2], "big") % 1200,
                move_event_count=4 + digest[2] % 18,
                path_length_px=float(80 + digest[3] % 300),
                release_timestamp_ms=int(as_of_dt.timestamp() * 1000),
            )
            lh = cast_luc_hao(
                datetime_local=as_of_naive_iso,
                timezone=tz_now_name,
                question_text=query_clean,
                interaction=sig,
            )
            facts = extract_tq_tnow_facts("luc_hao", {"luc_hao": lh})
            citations_by_school["luc_hao"] = _pull_citations("luc_hao", facts, limit=1)
            p_name = (lh.get("primary_hexagram") or {}).get("name_vi") or "?"
            t_name = (lh.get("transformed_hexagram") or {}).get("name_vi") or p_name
            mv = lh.get("moving_lines") or []
            return {
                "primary_hexagram": p_name,
                "transformed_hexagram": t_name,
                "moving_lines": mv,
                "summary_vi": f"Quẻ {p_name}" + (f" biến {t_name} (động hào {mv})" if mv else " (tĩnh quẻ)."),
            }

        lh_sum = _run_school("luc_hao", _run_luc_hao, errors)
        if lh_sum:
            school_details["luc_hao"] = lh_sum

        def _run_mai_hoa() -> dict[str, Any]:
            from engine.yi_wiki.cast import cast_by_time

            l_parts = now_chronos.almanac.lunar_date.split("/")
            l_day, l_month = int(l_parts[0]), int(l_parts[1])
            now_h_branch = now_chronos.ganzhi.hour.split()[1]
            mh = cast_by_time(now_y_branch, l_month, l_day, now_h_branch)
            citations_by_school["mai_hoa"] = _pull_citations("mai_hoa", {}, limit=1)
            return {
                "chinh_quai": mh.chinh_quai.name,
                "bien_quai": mh.bien_quai.name if mh.bien_quai else None,
                "moving_line": mh.moving_line,
                "summary_vi": f"Chính quái {mh.chinh_quai.name}, động hào {mh.moving_line}, biến {mh.bien_quai.name if mh.bien_quai else '?'}.",
            }

        mh_sum = _run_school("mai_hoa", _run_mai_hoa, errors)
        if mh_sum:
            school_details["mai_hoa"] = mh_sum

        def _run_dai_luc_nham() -> dict[str, Any]:
            from engine.tam_thuc.dai_luc_nham import cast_dai_luc_nham_from_datetime

            dln = cast_dai_luc_nham_from_datetime(
                as_of_naive_iso,
                timezone=tz_now_name,
            )
            tam = dln.get("tam_truyen") or []
            so_el = _canon_element(tam[0].get("ngu_hanh")) if tam else None
            if so_el:
                elements_seen.append(so_el)
            so_str = f"{tam[0].get('chi', '?')} ({tam[0].get('luc_than', '?')})" if tam else "?"
            return {
                "tong_mon": dln.get("tong_mon"),
                "so_truyen": so_str,
                "tam_truyen": [f"{t.get('bac')}: {t.get('chi')}" for t in tam],
                "summary_vi": f"Tông môn {dln.get('tong_mon') or '?'}, Sơ truyền {so_str}.",
            }

        dln_sum = _run_school("dai_luc_nham", _run_dai_luc_nham, errors)
        if dln_sum:
            school_details["dai_luc_nham"] = dln_sum

    # ── Thống kê đồng thuận & hành cộng hưởng ──
    el_counts = Counter(elements_seen)
    resonant_elements = [
        el for el, cnt in sorted(el_counts.items(), key=lambda kv: (-kv[1], _ELEMENTS_ORDER.index(kv[0])))
        if cnt >= 2
    ]
    concordance_tied = False
    concordance_tied_directions: list[str] = []
    concordance_tie_note_vi: Optional[str] = None
    if directions:
        dir_counts = Counter(directions)
        dom_dir, dom_cnt = dir_counts.most_common(1)[0]
        tied_dirs = sorted(d for d, c in dir_counts.items() if c == dom_cnt)
        if len(tied_dirs) > 1:
            concordance_tied = True
            concordance_tied_directions = tied_dirs
            concordance_tie_note_vi = (
                "Các môn đang hòa phiếu — giữ song song nhiều góc nhìn, "
                "không tự chọn một trường phái."
            )
        concordance_pct = round(100.0 * dom_cnt / len(directions), 1)
    else:
        dom_dir, concordance_pct = "can_bang", 0.0

    tempo_map = {
        "can_bang": "Nhịp cân bằng — ưu tiên giữ đà ổn định và tối ưu từng bước.",
        "can_boi_duong": "Nhịp bồi dưỡng — ưu tiên củng cố nền tảng, nghỉ ngơi và giảm quá tải.",
        "can_tiet_giam": "Nhịp tiết giảm — ưu tiên tinh gọn đầu việc và giải phóng năng lượng dư.",
    }
    axes_active = ["t_0", "t_now"] + (["t_query"] if is_query_active else [])
    schools_included = list(school_details.keys())

    # ── Divergences (giữ cả 2 góc nhìn — Iron Rule #3) ──
    divergences: list[dict[str, str]] = []
    if is_early_zi_window and la_a_summary and la_b_summary:
        divergences.append({
            "chu_de": "Quy ước giờ Dạ Tý (23:00–23:59)",
            "goc_nhin_a": (
                f"Lá A (sang ngày mới): Bát Tự {((la_a_summary.get('bat_tu') or {}).get('day_pillar') or '?')} "
                f"({((la_a_summary.get('bat_tu') or {}).get('self_party_pct'))}%)"
                f" · Tử Vi {((la_a_summary.get('tu_vi') or {}).get('cuc_name') or '?')}"
            ),
            "goc_nhin_b": (
                f"Lá B (giữ ngày gốc): Bát Tự {((la_b_summary.get('bat_tu') or {}).get('day_pillar') or '?')} "
                f"({((la_b_summary.get('bat_tu') or {}).get('self_party_pct'))}%)"
                f" · Tử Vi {((la_b_summary.get('tu_vi') or {}).get('cuc_name') or '?')}"
            ),
            "ly_do": "Cổ thư tồn tại hai quy ước cắt ngày lúc 23:00 và lúc 00:00.",
            "cach_dung": "Đổi qua lại công tắc Tý sớm / Tý muộn và đối chiếu với mốc sự kiện quá khứ đã xảy ra.",
        })

    adr0042_note: Optional[str] = None
    if bt_sum and bt_sum.get("adr0042_extreme"):
        adr0042_note = (
            f"Lưu ý biên cực vượng: lực nâng đỡ bản mệnh đạt {bt_sum['self_party_pct']}% (>= 80%). "
            "Nêu song song lẽ thuận thế của Nhậm Thiết Tiều; giữ nguyên hành điều tiết đã tính của máy chủ."
        )
        divergences.append({
            "chu_de": "Ngưỡng cực vượng Bát Tự (>= 80%, đối chiếu song song)",
            "goc_nhin_a": f"Phù ức (máy chủ giữ nguyên): điều tiết hành {bt_sum.get('dung_than_element') or '?'}",
            "goc_nhin_b": f"Thuận thế (Nhậm Thiết Tiều): nương theo hành vượng {bt_sum.get('dm_element') or '?'}",
            "ly_do": "Vùng cực biên (>= 80%) có độ bất định cao giữa ghìm cứng và nương dòng.",
            "cach_dung": "Đọc song song hai góc nhìn, tự kiểm chứng bằng trải nghiệm thực tế từng chặng đại vận.",
        })
    elif bt_sum and bt_sum.get("adr0042_weak_zone"):
        adr0042_note = (
            f"Lưu ý vùng lá yếu: lực nâng đỡ bản mệnh {bt_sum['self_party_pct']}% (< 40%, có độ nhiễu thống kê cao). "
            "Giữ nguyên hành điều tiết của máy chủ và đọc song song bối cảnh mùa sinh / đại vận."
        )

    if bt_sum and bt_sum.get("climate_element") and bt_sum.get("dung_than_element") and bt_sum["climate_element"] != bt_sum["dung_than_element"]:
        divergences.append({
            "chu_de": "Phù ức ↔ Điều hầu mùa sinh (Bát Tự)",
            "goc_nhin_a": f"Phù ức (Tử Bình): ưu tiên hành {bt_sum['dung_than_element']}",
            "goc_nhin_b": f"Điều hầu (Cùng Thông Bảo Giám): ưu tiên hành {bt_sum['climate_element']}",
            "ly_do": "Một bên xét cân bằng lực 8 chữ, một bên xét nóng–lạnh của mùa sinh.",
            "cach_dung": "Xem hành nào thiếu hơn trong từng giai đoạn thực tế để điều tiết sinh hoạt.",
        })

    if (
        bt_sum
        and tv_sum
        and bt_sum["direction"] is not None
        and tv_sum["direction"] is not None
        and bt_sum["direction"] != tv_sum["direction"]
    ):
        divergences.append({
            "chu_de": "Nhịp năng lượng nền (Bát Tự ↔ Tử Vi)",
            "goc_nhin_a": f"Bát Tự: {bt_sum['summary_vi']}",
            "goc_nhin_b": f"Tử Vi: {tv_sum['summary_vi']}",
            "ly_do": "Bát Tự tính tỷ trọng 5 hành quanh Can ngày, Tử Vi đọc tổ hợp chính/sát tinh tại cung Mệnh.",
            "cach_dung": "Giữ cả hai làm lớp tham chiếu bổ sung thay vì ép một môn phủ nhận môn kia.",
        })

    if pt_phys_score is not None and pt_bt_group and ((pt_phys_score >= 60.0) != (pt_bt_group == "cat")):
        divergences.append({
            "chu_de": "Không gian sống (Vật lý khí hậu ↔ Bát Trạch)",
            "goc_nhin_a": f"Vật lý kiến trúc (đo thực tế): {pt_phys_score:.1f}/100",
            "goc_nhin_b": f"Bát Trạch (quy ước truyền thống): {'cát' if pt_bt_group == 'cat' else ('hung' if pt_bt_group == 'hung' else pt_bt_group)}",
            "ly_do": "Ánh sáng/gió đo được khác với quy ước phương vị truyền thống.",
            "cach_dung": "Ưu tiên giải pháp thông gió và che nắng thực đo trước khi bố trí phong thủy biểu trưng.",
        })

    # ── 5 mặt đời sống (`domains`) kèm trích dẫn sách cổ thật từ strata12 (chia suất theo phái, tránh lặp card) ──
    used_card_ids: set[str] = set()

    def _gather_plan(plan: tuple[tuple[str, int], ...], limit: int = 3) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        fallback: list[dict[str, Any]] = []
        seen_local: set[str] = set()
        for school, quota in plan:
            taken = 0
            for c in citations_by_school.get(school, []):
                cid = str(c.get("card_id") or "")
                if cid and cid in seen_local:
                    continue
                if cid:
                    seen_local.add(cid)
                if cid and cid in used_card_ids:
                    fallback.append(c)
                    continue
                out.append(c)
                if cid:
                    used_card_ids.add(cid)
                taken += 1
                if len(out) >= limit:
                    return out
                if taken >= quota:
                    break
        if not out:
            for c in fallback[:limit]:
                out.append(c)
        return out

    domains: dict[str, dict[str, Any]] = {
        "su_nghiep": {
            "title_vi": DOMAIN_TABS["su_nghiep"][0],
            "target_tab": DOMAIN_TABS["su_nghiep"][1],
            "agreeing_schools": [s for s in ("bat_tu", "tu_vi", "hoang_cuc", "than_so", "ky_mon") if s in school_details],
            "summary_vi": " · ".join(
                p for p in (
                    (bt_sum or {}).get("summary_vi"),
                    ((tv_sum or {}).get("domain_palaces") or {}).get("quan_loc"),
                    (ts_sum or {}).get("summary_vi"),
                ) if p
            ) or "Chưa đủ dữ liệu đầu vào.",
            "citations": _gather_plan((("bat_tu", 2), ("hoang_cuc", 1), ("ky_mon", 1), ("tu_vi", 1))),
        },
        "tai_chinh": {
            "title_vi": DOMAIN_TABS["tai_chinh"][0],
            "target_tab": DOMAIN_TABS["tai_chinh"][1],
            "agreeing_schools": [s for s in ("tu_vi", "bat_tu", "ha_lac", "luc_hao") if s in school_details],
            "summary_vi": " · ".join(
                p for p in (
                    ((tv_sum or {}).get("domain_palaces") or {}).get("tai_bach") or (tv_sum or {}).get("summary_vi"),
                    (hl_sum or {}).get("summary_vi"),
                    (school_details.get("luc_hao") or {}).get("summary_vi"),
                ) if p
            ) or "Chưa đủ dữ liệu đầu vào.",
            "citations": _gather_plan((("tu_vi", 2), ("ha_lac", 1), ("luc_hao", 1))),
        },
        "tinh_cam_gia_dao": {
            "title_vi": DOMAIN_TABS["tinh_cam_gia_dao"][0],
            "target_tab": DOMAIN_TABS["tinh_cam_gia_dao"][1],
            "agreeing_schools": [s for s in ("tu_vi", "thiet_ban", "ha_lac", "mai_hoa", "nhan_tuong_hoc") if s in school_details],
            "summary_vi": " · ".join(
                p for p in (
                    (tb_sum or {}).get("summary_vi") if (tb_sum or {}).get("has_vi_translation") else (((tv_sum or {}).get("domain_palaces") or {}).get("phu_the") or (tv_sum or {}).get("summary_vi")),
                    (school_details.get("mai_hoa") or {}).get("summary_vi"),
                    (school_details.get("nhan_tuong_hoc") or {}).get("summary_vi"),
                ) if p
            ) or "Giữ nhịp giao tiếp minh bạch trong gia đình và đối chiếu thêm hồ sơ song phương khi cần.",
            "citations": _gather_plan((("tu_vi", 1), ("thiet_ban", 1), ("ha_lac", 1), ("mai_hoa", 1), ("nhan_tuong_hoc", 1))),
        },
        "suc_khoe": {
            "title_vi": DOMAIN_TABS["suc_khoe"][0],
            "target_tab": DOMAIN_TABS["suc_khoe"][1],
            "agreeing_schools": [s for s in ("dong_y_van_khi", "bat_tu", "nhan_tuong_hoc") if s in school_details],
            "summary_vi": (
                (dy_sum or {}).get("summary_vi")
                or "Theo dõi nhịp ngủ, ăn uống và vận động theo mùa; có triệu chứng thực tế cần khám bác sĩ."
            ),
            "citations": _gather_plan((("dong_y_van_khi", 1), ("bat_tu", 2), ("nhan_tuong_hoc", 1))),
        },
        "thoi_diem_phuong_vi": {
            "title_vi": DOMAIN_TABS["thoi_diem_phuong_vi"][0],
            "target_tab": DOMAIN_TABS["thoi_diem_phuong_vi"][1],
            "agreeing_schools": [s for s in ("phong_thuy", "ky_mon", "dai_luc_nham", "luc_hao") if s in school_details],
            "summary_vi": " · ".join(
                p for p in (
                    (pt_sum or {}).get("summary_vi"),
                    (school_details.get("ky_mon") or {}).get("summary_vi"),
                    (school_details.get("dai_luc_nham") or {}).get("summary_vi"),
                ) if p
            ) or "Ưu tiên thông thoáng tự nhiên và chọn khung ngày thuận theo lịch làm việc thực tế.",
            "citations": _gather_plan((("phong_thuy", 1), ("ky_mon", 1), ("luc_hao", 1))),
        },
    }

    # ── 3 đòn bẩy hành động thực tế (gắn trực tiếp tín hiệu riêng của lá số t_0) ──
    el_primary = (bt_sum or {}).get("dung_than_element") or (resonant_elements[0] if resonant_elements else "Thổ")
    nen_1, tranh_1 = _ACTION_BY_ELEMENT.get(el_primary, _ACTION_BY_ELEMENT["Thổ"])
    top_day = auspicious_windows[0]["date"] if auspicious_windows else "khung ngày thuận kế tiếp"
    bt_day = (bt_sum or {}).get("day_pillar") or "?"
    tv_menh = (tv_sum or {}).get("menh_branch") or "?"
    tv_stars = ", ".join((tv_sum or {}).get("menh_stars") or []) or "Vô Chính Diệu"
    ts_lp = (ts_sum or {}).get("life_path")
    ts_py = (ts_sum or {}).get("personal_year")
    dy_tv = (dy_sum or {}).get("trung_van") or "vận khí năm"
    dy_cross = (dy_sum or {}).get("cross_dm") or ""
    actions = [
        {
            "so": 1,
            "can_cu_phai": f"Bát Tự trụ {bt_day} & hành điều tiết ({el_primary})",
            "viec_nen_lam": f"Với trụ ngày {bt_day}: {nen_1}",
            "viec_nen_tranh": tranh_1,
        },
        {
            "so": 2,
            "can_cu_phai": f"Tử Vi Mệnh {tv_menh} ({tv_stars})" + (f" · Thần Số {ts_lp}/{ts_py}" if ts_lp is not None else ""),
            "viec_nen_lam": (
                f"Đối chiếu cung Mệnh {tv_menh} tọa {tv_stars}"
                + (f" và năm cá nhân số {ts_py}" if ts_py is not None else "")
                + " khi chốt mục tiêu quý, lưu phản hồi vào Dấu Ấn Ứng Nghiệm."
            ),
            "viec_nen_tranh": f"Tránh suy diễn riêng một chỉ báo ở cung {tv_menh} thành kết luận cố định cho cả năm.",
        },
        {
            "so": 3,
            "can_cu_phai": f"Đông Y ({dy_tv}) · {tuoi_mu} tuổi mụ · Trạch Nhật",
            "viec_nen_lam": (
                f"Ở mốc {tuoi_mu} tuổi mụ, ưu tiên xếp việc lớn gần ngày thuận ({top_day})"
                + (f"; lưu ý tương quan vận khí: {dy_cross}" if dy_cross else ".")
            ),
            "viec_nen_tranh": "Tránh lo lắng quá mức trước nhãn ngày kỵ đại trà hoặc bỏ qua thăm khám y tế khi có triệu chứng.",
        },
    ]

    # ── Kiểm tra ngôn ngữ sạch bói toán trên toàn bộ văn bản tổng hợp ──
    texts_to_check: list[str] = [PARADIGM_GUARD, conv_note_vi, tempo_map[dom_dir]]
    if concordance_tie_note_vi:
        texts_to_check.append(concordance_tie_note_vi)
    for d in domains.values():
        texts_to_check.append(d["summary_vi"])
    for dv in divergences:
        texts_to_check.extend([dv["chu_de"], dv["goc_nhin_a"], dv["goc_nhin_b"], dv["ly_do"], dv["cach_dung"]])
    for act in actions:
        texts_to_check.extend([act["can_cu_phai"], act["viec_nen_lam"], act["viec_nen_tranh"]])
    if nt_6d_synthesis is not None:
        texts_to_check.extend([
            nt_6d_synthesis["tong_hop_6d_vi"],
            nt_6d_synthesis["duong_than_7_ngay_vi"],
            nt_6d_synthesis["mien_tru_phi_y_te_vi"],
        ])
        for dim in nt_6d_synthesis["dimensions"]:
            texts_to_check.extend([dim["reading_vi"], dim["cross_ref_vi"]])

    flags_all: list[str] = []
    for txt in texts_to_check:
        ok, fl = _reframe_check(txt)
        if not ok:
            flags_all.extend(fl)

    chuan_birth_key = chuan_birth.replace(" ", "T")[:19]
    snapshot_digest = _hash_short(
        f"{_hash_short(chuan_birth_key)}|{selected_zi}|{_hash_short(query_clean)}|"
        f"{as_of_dt.date().isoformat()}|{','.join(sorted(schools_included))}"
    )
    latency_ms = round((time.perf_counter() - t_start) * 1000.0, 2)

    return {
        "schema_version": SCHEMA_VERSION,
        "case_label": case_label,
        "zero_pii": True,
        "snapshot_digest": snapshot_digest,
        "latency_ms": latency_ms,
        "adr0042_note": adr0042_note,
        "active_convention": {
            "is_early_zi_window": is_early_zi_window,
            "requested": requested_zi,
            "selected": selected_zi,
            "la_a_summary": la_a_summary,
            "la_b_summary": la_b_summary,
            "note_vi": conv_note_vi,
        },
        "overview": {
            "schools_count": len(schools_included),
            "schools_included": schools_included,
            "concordance_pct": concordance_pct,
            "concordance_denominator": len(directions),
            "concordance_basis_schools": direction_schools,
            "concordance_tied": concordance_tied,
            "concordance_tied_directions": concordance_tied_directions,
            "concordance_tie_note_vi": concordance_tie_note_vi,
            "dominant_tempo_vi": tempo_map[dom_dir],
            "resonant_elements": resonant_elements,
            "axes_active": axes_active,
            "axes_active_labels_vi": [_AXIS_LABELS_VI.get(a, a) for a in axes_active],
            "nhan_tuong_status": "included" if "nhan_tuong_hoc" in school_details else "opt_in_required",
            "nhan_tuong_doi_chieu_15s": (
                (school_details.get("nhan_tuong_hoc") or {}).get("doi_chieu_doi_thuong_15s")
                if "nhan_tuong_hoc" in school_details
                else None
            ),
            "nhan_tuong_thuoc_4_nac": (
                (school_details.get("nhan_tuong_hoc") or {}).get("thuoc_chuyen_hoa_4_nac")
                if "nhan_tuong_hoc" in school_details
                else None
            ),
            "nhan_tuong_6d_synthesis": (
                (school_details.get("nhan_tuong_hoc") or {}).get("nhan_tuong_6d_synthesis")
                if "nhan_tuong_hoc" in school_details
                else None
            ),
            "nhan_tuong_note_vi": (
                None
                if "nhan_tuong_hoc" in school_details
                else "Chưa có quan sát hôm nay — soi nhanh 15 giây sắc mặt, ánh mắt và giọng nói (không lưu ảnh hay dữ liệu riêng)."
            ),
        },
        "domains": domains,
        "divergences": divergences,
        "actions": actions,
        "auspicious_windows": auspicious_windows,
        "ung_nghiem_saved": list(ung_nghiem_saved or []),
        "school_details": school_details,
        "errors_by_school": errors,
        "paradigm_guard": PARADIGM_GUARD,
        "paradigm_ok": len(flags_all) == 0,
        "paradigm_flags": flags_all,
    }


__all__ = ["DOMAIN_TABS", "PARADIGM_GUARD", "SCHEMA_VERSION", "build_trang_hoi_tu", "compute_cache_input_digest"]
