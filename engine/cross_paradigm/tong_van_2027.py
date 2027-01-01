"""Tổng Vận Đinh Mùi 2027 liên thông **Bát Tự – Hà Lạc – Mai Hoa** (`decisions/0057` mục 3).

Bộ điều phối tất định (`0`-LLM, Zero-PII trong phần diễn giải) tái dùng trọn vẹn
các lõi đã kiểm định:
- `engine.bat_tu.cast_bat_tu` + `analyze_luu_nien(target_year=2027)` + `verify_holistic_bat_tu`
- `engine.ha_lac.cast.cast_ha_lac` + `tuoi_ha_lac(hl, "2027-06-15T12:00:00")`
- `engine.mai_hoa.cast.cast_mai_hoa_hourly("2027-02-06T12:00:00")` (Mồng 1 Tết Đinh Mùi 2027)
"""
from __future__ import annotations

import re
import unicodedata
from typing import Any

from core import doi_gio
from engine.bat_tu import cast_bat_tu
from engine.bat_tu.holistic_verifier import verify_holistic_bat_tu
from engine.bat_tu.luu_nien import analyze_luu_nien
from engine.bat_tu.thap_than_plain import thap_than_plain_pair, thien_can_plain_pair
from engine.ha_lac.cast import cast_ha_lac, tuoi_ha_lac
from engine.mai_hoa.cast import cast_mai_hoa_hourly

TARGET_YEAR = 2027
TET_DINH_MUI_2027_ISO = "2027-02-06T12:00:00"
MIDYEAR_2027_ISO = "2027-06-15T12:00:00"
METHOD_ID = "tong_van_dinh_mui_2027_v1"

_FRAMING_NOTE_VI = (
    "Khung tham chiếu liên thông ba môn (Bát Tự – Hà Lạc – Mai Hoa) nhằm giúp tự soi nhịp năm Đinh Mùi 2027; "
    "không phải tiên đoán cố định và không thay thế tư vấn pháp lý, tài chính hay y khoa."
)

_VERDICT_PLAIN_VI = {
    "thuận": "nhịp năm mang hành dụng thần (nhóm lực cần bồi đắp chính)",
    "thuận nhẹ": "nhịp năm mang hành hỉ thần (nhóm lực hỗ trợ nhẹ nhàng)",
    "hỗn tạp": "nhịp năm có cả hành thuận lợi lẫn hành gây tải — hợp chọn lọc và đi từng bước",
    "thử thách": "nhịp năm có hành gây tải thêm (kỵ thần), hợp giảm nhịp và giữ biên an toàn",
    "trung tính": "nhịp năm ở mức trung hòa, dễ chủ động điều chỉnh theo mục tiêu thực tế",
    "nghịch": "nhịp năm có hành gây tải thêm (kỵ thần), hợp giảm nhịp và giữ biên an toàn",
    "bình": "nhịp năm ở mức trung hòa, dễ chủ động điều chỉnh theo mục tiêu thực tế",
}


_PUBLIC_DOMAIN_CHU_DICH = "Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)"

_THANH_TROC_PLAIN_BY_LEVEL = {
    "thanh": "Rõ ràng, thuận nhịp",
    "hon": "Đan xen, cần điều tiết",
    "troc": "Nhiều lực kéo ngược, cần sắp xếp",
}

_THANH_TROC_SUFFIX_RE = re.compile(r"\s*\((?:Thanh|Hỗn|Trọc)\)\s*$", re.IGNORECASE)


def _clean_thanh_troc_label(level: Any, raw_label: Any) -> str | None:
    lvl = str(level or "").strip().lower()
    if lvl in _THANH_TROC_PLAIN_BY_LEVEL:
        return _THANH_TROC_PLAIN_BY_LEVEL[lvl]
    s = unicodedata.normalize("NFC", str(raw_label or "")).strip()
    if not s:
        return None
    cleaned = _THANH_TROC_SUFFIX_RE.sub("", s).strip()
    return cleaned or None


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _lc_first(text: str) -> str:
    s = str(text or "").strip()
    if not s:
        return ""
    return s[0].lower() + s[1:]


def _fmt_pct_vi(value: Any) -> str | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return f"{float(value):.1f}".replace(".", ",") + "%"


def _build_battu_2027(
    birth_datetime_local: str,
    gender: str,
    tz_birth: str,
    tz_now: str,
    birth_province: str | None = None,
    birth_longitude: float | None = None,
    birth_mien: str | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    from core.true_solar_time import province_longitude, province_mien

    resolved_lon = birth_longitude if birth_longitude is not None else province_longitude(birth_province)
    resolved_mien = birth_mien if birth_mien is not None else province_mien(birth_province)
    bt = cast_bat_tu(
        birth_datetime_local=birth_datetime_local,
        timezone=tz_birth,
        gender=gender,
        birth_longitude=resolved_lon,
        birth_mien=resolved_mien,
    )
    ln = analyze_luu_nien(
        bt,
        target_year=TARGET_YEAR,
        timezone=tz_now,
        include_luu_nguyet=False,
    )
    tu_tru = _dict(bt.get("tu_tru"))
    pillars = _dict(tu_tru.get("pillars"))
    day_pillar = _dict(pillars.get("day"))
    dma = _dict(_dict(bt.get("ngu_hanh")).get("day_master_assessment"))
    dung_than = _dict(bt.get("dung_than"))
    hv = verify_holistic_bat_tu(
        pillars,
        do_vuong_info=dma,
        include_imagery=False,
    )
    ln_year = _dict(ln.get("luu_nien"))
    verdict_obj = _dict(ln.get("overall_verdict"))
    vs_dv = _dict(ln.get("vs_dai_van"))
    cur_dv = _dict(vs_dv.get("current_dai_van"))
    thanh_troc = _dict(hv.get("thanh_troc"))
    combo = _dict(hv.get("combo_checks"))
    verdict_code = str(verdict_obj.get("verdict") or "bình").strip().lower()
    tt_code = ln_year.get("thap_than_vs_dm")
    tt_pair = thap_than_plain_pair(tt_code)
    day_stem = str(day_pillar.get("stem") or "").strip()
    can_pair = thien_can_plain_pair(day_stem)
    thanh_troc_plain = _clean_thanh_troc_label(thanh_troc.get("level"), thanh_troc.get("label_vi"))
    dv_clean = {
        "stem": cur_dv.get("stem"),
        "branch": cur_dv.get("branch"),
        "start_age": cur_dv.get("start_age"),
        "end_age": cur_dv.get("end_age"),
    } if cur_dv else None

    public = {
        "year_can_chi": f"{ln_year.get('stem') or ''} {ln_year.get('branch') or ''}".strip(),
        "stem_element": ln_year.get("stem_element"),
        "branch_element": ln_year.get("branch_element"),
        "thap_than_vs_dm": tt_code,
        "thap_than_plain_vi": tt_pair["plain_label"] if tt_pair else None,
        "verdict": verdict_code,
        "verdict_label_vi": _VERDICT_PLAIN_VI.get(verdict_code, _VERDICT_PLAIN_VI["bình"]),
        "matches_dung_than": bool(verdict_obj.get("matches_dung_than")),
        "matches_hy_than": bool(verdict_obj.get("matches_hy_than")),
        "matches_ky_than": bool(verdict_obj.get("matches_ky_than")),
        "current_dai_van": dv_clean,
        "thanh_troc_label_vi": thanh_troc_plain,
        "combo_summary_vi": combo.get("summary_vi"),
        "phe_minh_pct": dma.get("ty_le_phe_minh"),
    }
    ctx = {
        "day_stem": day_stem,
        "day_element": str(dma.get("day_master_element") or "").strip().lower(),
        "can_plain": can_pair,
        "tt_plain": tt_pair,
        "dung_el": str(dung_than.get("dung_than_element") or "").strip().lower(),
        "hy_el": str(dung_than.get("hy_than_element") or "").strip().lower(),
        "ky_el": str(dung_than.get("ky_than_element") or "").strip().lower(),
        "thanh_troc_level": str(thanh_troc.get("level") or "").strip().lower(),
    }
    return public, ctx


_MODERN_COPYRIGHT_RE = re.compile(
    r"ngô\s+tất\s+tố|kinh\s+dịch\s+trọn\s+bộ|xuân\s+cang|nguyễn\s+hiến\s+lê|\bnhl\b|"
    r"học\s+năng|bát\s+tự\s+hà\s+lạc|tám\s+chữ\s+hà\s+lạc|hoàng\s+tuấn|thiệu\s+vĩ\s+hoa|"
    r"trần\s+viên|thái\s+thứ\s+lang|kim\s+thuyết|đàm\s+liên|khoahoctamlinh|thư\s+viện\s+sách|"
    r"\.pdf\b|\btr\.\s*\d+|\bp\.\s*\d+",
    re.IGNORECASE,
)


def _safe_loi_hao_source(raw: Any) -> str | None:
    s = unicodedata.normalize("NFC", str(raw or "")).strip()
    if not s:
        return None
    if _MODERN_COPYRIGHT_RE.search(s):
        return _PUBLIC_DOMAIN_CHU_DICH
    return s


def _build_ha_lac_2027(
    birth_datetime_local: str,
    gender: str,
    tz_name: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    hl = cast_ha_lac(
        birth_datetime_local=birth_datetime_local,
        timezone=tz_name,
        gender=gender,
    )
    age_2027 = tuoi_ha_lac(hl, MIDYEAR_2027_ISO)
    trajectory = hl.get("decade_trajectory") if isinstance(hl.get("decade_trajectory"), list) else []
    active_stage = next(
        (
            s for s in trajectory
            if isinstance(s, dict)
            and isinstance(s.get("age_start"), int)
            and isinstance(s.get("age_end"), int)
            and s["age_start"] <= age_2027 <= s["age_end"]
        ),
        None,
    )
    tt = _dict(hl.get("tien_thien_quai"))
    ht = _dict(hl.get("hau_thien_quai"))
    stage_summary = None
    loi_kinh_nay = ""
    if active_stage is not None:
        lh = _dict(active_stage.get("loi_hao"))
        hex_side = active_stage.get("hexagram")
        stage_quai = tt.get("name_vi") if hex_side == "tien" else ht.get("name_vi")
        loi_kinh_nay = str(lh.get("loi_kinh_nay") or "").strip()
        stage_summary = {
            "hexagram": hex_side,
            "quai_name_vi": stage_quai,
            "line_position": active_stage.get("line_position"),
            "age_start": active_stage.get("age_start"),
            "age_end": active_stage.get("age_end"),
            "label": active_stage.get("label"),
            "loi_hao_text": lh.get("loi_kinh") or None,
            "loi_hao_source": _safe_loi_hao_source(lh.get("source")),
        }
    public = {
        "age_2027": age_2027,
        "tien_thien_quai": tt.get("name_vi"),
        "hau_thien_quai": ht.get("name_vi"),
        "active_stage": stage_summary,
    }
    return public, {"loi_kinh_nay": loi_kinh_nay}


def _build_mai_hoa_tet_2027(tz_name: str, tet_moment_iso: str) -> dict[str, Any]:
    mh = cast_mai_hoa_hourly(tet_moment_iso, timezone=tz_name)
    chanh = _dict(mh.get("chanh"))
    ho = _dict(mh.get("ho"))
    bien = _dict(mh.get("bien"))
    td = _dict(mh.get("the_dung_relation"))
    return {
        "moment_iso": mh.get("moment_iso"),
        "lunar_date": mh.get("lunar_date"),
        "chanh_quai": chanh.get("name_vi"),
        "ho_quai": ho.get("name_vi"),
        "bien_quai": bien.get("name_vi"),
        "moving_line": mh.get("moving_line"),
        "the_dung_code": td.get("code"),
        "the_dung_summary_vi": td.get("summary_vi"),
    }


def _compose_plain_summary_vi(
    bt_2027: dict[str, Any],
    bt_ctx: dict[str, Any],
    hl_2027: dict[str, Any],
    hl_ctx: dict[str, Any],
    mh_tet: dict[str, Any],
) -> str:
    """Dựng tóm tắt thuần Việt gắn dữ liệu riêng từng hồ sơ, tránh câu mẫu rập khuôn."""
    day_el = bt_ctx.get("day_element") or ""
    day_stem = bt_ctx.get("day_stem") or ""
    can_plain = bt_ctx.get("can_plain") or {}
    tt_plain = bt_ctx.get("tt_plain") or {}
    dung_el = bt_ctx.get("dung_el") or ""
    hy_el = bt_ctx.get("hy_el") or ""
    ky_el = bt_ctx.get("ky_el") or ""
    stem_el = str(bt_2027.get("stem_element") or "").strip().lower()
    branch_el = str(bt_2027.get("branch_element") or "").strip().lower()
    year_els = {stem_el, branch_el} - {""}
    pct_txt = _fmt_pct_vi(bt_2027.get("phe_minh_pct"))
    balance_txt = _lc_first(bt_2027.get("thanh_troc_label_vi") or "")
    dv = bt_2027.get("current_dai_van") or {}
    dv_span = (
        f"{dv['stem']} {dv['branch']} ({dv['start_age']}–{dv['end_age']} tuổi)"
        if dv.get("stem") and dv.get("branch") and dv.get("start_age") is not None and dv.get("end_age") is not None
        else ""
    )
    can_label = _lc_first(can_plain.get("plain_label") or "")
    tt_label = _lc_first(tt_plain.get("plain_label") or "")
    tt_tip = _lc_first(str(tt_plain.get("dieu_tiet") or "").rstrip("."))
    verdict_code = str(bt_2027.get("verdict") or "bình").strip().lower()

    # Câu 1: Nền bản chất & cân bằng lực (đổi cách diễn theo hành ngày sinh để giảm trùng cụm)
    el_openers = {
        "kim": (
            f"Bản sắc {day_stem} kim thiên về {can_label}",
            f"nội lực {pct_txt}" if pct_txt else "",
            f"nhịp nền {balance_txt}" if balance_txt else "",
        ),
        "mộc": (
            f"Khí chất {day_stem} mộc vốn {can_label}",
            f"độ tự chủ {pct_txt}" if pct_txt else "",
            f"bố cục {balance_txt}" if balance_txt else "",
        ),
        "hỏa": (
            f"Nền {day_stem} hỏa mang nét {can_label}",
            f"lực gốc {pct_txt}" if pct_txt else "",
            f"thế {balance_txt}" if balance_txt else "",
        ),
        "thủy": (
            f"Đặc trưng {day_stem} thủy hướng tới {can_label}",
            f"mức tự lực {pct_txt}" if pct_txt else "",
            f"cấu trúc {balance_txt}" if balance_txt else "",
        ),
        "thổ": (
            f"Chất {day_stem} thổ nổi rõ ở {can_label}",
            f"tỷ lệ tự thân {pct_txt}" if pct_txt else "",
            f"mạch {balance_txt}" if balance_txt else "",
        ),
    }
    head, p_part, b_part = el_openers.get(
        day_el,
        (
            f"Nền {day_stem} {day_el}".strip(),
            f"nội lực {pct_txt}" if pct_txt else "",
            f"nhịp {balance_txt}" if balance_txt else "",
        ),
    )
    meta = ", ".join(x for x in (p_part, b_part) if x)
    s1 = f"{head} ({meta})." if meta else f"{head}."

    # Câu 2: Vai trò riêng & hành cần bồi/giảm tải + hướng hành động
    matched_dung = dung_el if dung_el in year_els else ""
    matched_hy = hy_el if hy_el in year_els else ""
    matched_ky = ky_el if ky_el in year_els else ""
    if tt_label:
        if verdict_code == "thuận" and matched_dung:
            if day_el == "kim":
                yr_clause = f"năm mang sắc thái {tt_label}, khớp hướng hành {matched_dung} nên bồi đắp"
                lead_in = f"Bước vào Đinh Mùi ở quãng {dv_span}," if dv_span else "Bước vào Đinh Mùi,"
                tip_lead = f"trọng tâm là {tt_tip}" if tt_tip else ""
            else:
                yr_clause = f"nổi bật {tt_label} cùng lực nâng {matched_dung} đang mở"
                lead_in = f"Vào chặng {dv_span}," if dv_span else "Trong kỳ này,"
                tip_lead = f"nên {tt_tip}" if tt_tip else ""
        elif verdict_code == "thuận nhẹ" and matched_hy:
            lead_in = f"Đi cùng {dv_span}," if dv_span else "Qua dịp này,"
            yr_clause = f"sắc thái {tt_label} được hành {matched_hy} đỡ nhẹ"
            tip_lead = f"hợp {tt_tip}" if tt_tip else ""
        elif verdict_code in ("thử thách", "nghịch") and matched_ky:
            lead_in = f"Giữa chu kỳ {dv_span}," if dv_span else "Giữa nhịp hiện tại,"
            yr_clause = f"chủ đề {tt_label} chạm vùng {matched_ky} dễ gây tải"
            tip_lead = f"cách điều phối là {tt_tip}" if tt_tip else ""
        elif verdict_code == "hỗn tạp":
            lead_in = f"Ở vận {dv_span}," if dv_span else "Ở nhịp này,"
            yr_clause = f"màu sắc {tt_label} đan xen cả phần nâng lẫn phần dễ mỏi"
            tip_lead = f"ưu tiên {tt_tip}" if tt_tip else ""
        else:
            lead_in = f"Đứng ở giai đoạn {dv_span}," if dv_span else "Ở thế cân bằng,"
            yr_clause = f"mọi việc xoay quanh {tt_label} ở mức trung hòa"
            tip_lead = f"gợi ý ứng xử: {tt_tip}" if tt_tip else ""
    else:
        lead_in = f"Đứng ở giai đoạn {dv_span}," if dv_span else "Ở thế cân bằng,"
        yr_clause = _lc_first(bt_2027.get("verdict_label_vi") or "")
        tip_lead = ""
    yr_core = f"{lead_in} {yr_clause}".strip()
    s2 = f"{yr_core}; {tip_lead}." if tip_lead else f"{yr_core}."

    # Câu 3: Chặng Hà Lạc & lời khuyên thực tiễn của chính hào đó
    stage = hl_2027.get("active_stage") or {}
    gloss = _lc_first(str(hl_ctx.get("loi_kinh_nay") or "").rstrip("."))
    if stage.get("quai_name_vi") and stage.get("line_position"):
        span = f"{stage['age_start']}–{stage['age_end']} tuổi"
        if stage.get("hexagram") == "hau":
            s3_head = f"Nhánh về sau {stage['quai_name_vi']} hào {stage['line_position']} ({span}) nêu ý"
        elif day_el in ("mộc", "thổ"):
            s3_head = f"Chặng {stage['quai_name_vi']} hào {stage['line_position']} ({span}) dặn dò"
        elif day_el == "thủy":
            s3_head = f"Đoạn đường {stage['quai_name_vi']} hào {stage['line_position']} ({span}) nhắn"
        else:
            s3_head = f"Đoạn Hà Lạc {stage['quai_name_vi']} hào {stage['line_position']} ({span}) gợi nhắc"
        s3 = f"{s3_head}: {gloss}." if gloss else f"{s3_head}."
    else:
        s3 = f"Chặng Hà Lạc (tuổi âm {hl_2027['age_2027']}) đang nằm ngoài dải chặng mẫu."

    # Câu 4: Kết nối ngắn Mai Hoa Tết + hành cân bằng (tránh chép nguyên khối 27 chữ giống hệt nhau)
    chanh = mh_tet.get("chanh_quai") or ""
    bien = mh_tet.get("bien_quai") or ""
    pair_mh = f"{chanh} → {bien}" if chanh and bien else chanh
    closers = {
        "kim": f"Đầu xuân {pair_mh} gợi giữ kỷ luật chắc, bớt phần {ky_el}." if ky_el else f"Đầu xuân {pair_mh} gợi giữ kỷ luật chắc.",
        "mộc": f"Nền Tết {pair_mh} hợp gom lực đều, hạn chế {ky_el}." if ky_el else f"Nền Tết {pair_mh} hợp gom lực đều.",
        "hỏa": f"Khí chung {pair_mh} khuyên chậm lại, bồi thêm {dung_el}." if dung_el else f"Khí chung {pair_mh} khuyên chậm lại.",
        "thủy": f"Nhịp xuân {pair_mh} nên cân bằng, ưu tiên {dung_el} hơn {ky_el}." if (dung_el and ky_el) else f"Nhịp xuân {pair_mh} nên giữ cân bằng.",
        "thổ": f"Sắc Tết {pair_mh} hợp củng cố nền, dưỡng {dung_el}." if dung_el else f"Sắc Tết {pair_mh} hợp củng cố nền.",
    }
    s4 = closers.get(day_el, f"Khí Tết {pair_mh} khuyến khích ổn định mục tiêu." if pair_mh else "")

    return " ".join(x for x in (s1, s2, s3, s4) if x)


def build_tong_van_dinh_mui_2027(
    *,
    birth_datetime_local: str,
    gender: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_province: str | None = None,
    birth_longitude: float | None = None,
    birth_mien: str | None = None,
    tet_moment_iso: str = TET_DINH_MUI_2027_ISO,
) -> dict[str, Any]:
    """Dựng báo cáo liên thông Tổng Vận Đinh Mùi 2027 (Bát Tự – Hà Lạc – Mai Hoa).

    Không chứa ngày sinh hay thông tin định danh cá nhân trong `synthesis.plain_summary_vi`.
    """
    from datetime import datetime as _dt
    from core.true_solar_time import province_mien

    tz_birth = str(timezone or "Asia/Ho_Chi_Minh").strip() or "Asia/Ho_Chi_Minh"
    tz_now = doi_gio.mui_hien_tai(tz_birth)
    bdt_norm = doi_gio.norm_iso_z(birth_datetime_local)
    mien_clean = str(birth_mien or "").strip().lower()
    resolved_mien = mien_clean if mien_clean in doi_gio.MIEN else province_mien(birth_province)
    try:
        dt_birth = _dt.fromisoformat(bdt_norm)
        tz_hl = doi_gio.mui_theo_mien(dt_birth, tz_birth, resolved_mien) if dt_birth.tzinfo is None else tz_birth
    except ValueError:
        tz_hl = tz_birth
    bt_2027, bt_ctx = _build_battu_2027(
        birth_datetime_local=bdt_norm,
        gender=gender,
        tz_birth=tz_birth,
        tz_now=tz_now,
        birth_province=birth_province,
        birth_longitude=birth_longitude,
        birth_mien=resolved_mien,
    )
    hl_2027, hl_ctx = _build_ha_lac_2027(
        birth_datetime_local=bdt_norm,
        gender=gender,
        tz_name=tz_hl,
    )
    mh_tet = _build_mai_hoa_tet_2027(tz_now, tet_moment_iso)

    elements = [
        el
        for el in (bt_2027.get("stem_element"), bt_2027.get("branch_element"))
        if isinstance(el, str) and el
    ]
    plain_summary = _compose_plain_summary_vi(bt_2027, bt_ctx, hl_2027, hl_ctx, mh_tet)

    return {
        "method_id": METHOD_ID,
        "target_year": TARGET_YEAR,
        "year_can_chi": bt_2027["year_can_chi"] or "Đinh Mùi",
        "timezone": tz_now,
        "bat_tu": bt_2027,
        "ha_lac": hl_2027,
        "mai_hoa_tet": mh_tet,
        "synthesis": {
            "elements_highlighted": list(dict.fromkeys(elements)),
            "schools_linked": ["bat_tu", "ha_lac", "mai_hoa"],
            "plain_summary_vi": plain_summary,
            "framing_note_vi": _FRAMING_NOTE_VI,
        },
    }


__all__ = [
    "METHOD_ID",
    "TARGET_YEAR",
    "TET_DINH_MUI_2027_ISO",
    "build_tong_van_dinh_mui_2027",
]
