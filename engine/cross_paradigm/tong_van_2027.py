"""Tổng Vận Đinh Mùi 2027 liên thông **Bát Tự – Hà Lạc – Mai Hoa** (`decisions/0057` mục 3, `decisions/0059`).

Bộ điều phối tất định (`0`-LLM, Zero-PII trong phần diễn giải) tái dùng trọn vẹn
các lõi đã kiểm định:
- `engine.bat_tu.cast_bat_tu` + `analyze_luu_nien(target_year=...)` + `verify_holistic_bat_tu`
- `engine.ha_lac.cast.cast_ha_lac` + `tuoi_ha_lac(hl, "<target_year>-06-15T12:00:00")`
- `engine.mai_hoa.cast.cast_mai_hoa_hourly(tet_moment_iso)` (mặc định Mồng 1 Tết Đinh Mùi 2027)
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from functools import lru_cache
import math
import re
import unicodedata
from typing import Any

from core import doi_gio
from core.chronos import _lunar_via_sxtwl
from engine.bat_tu import cast_bat_tu
from engine.bat_tu.holistic_verifier import verify_holistic_bat_tu
from engine.bat_tu.luu_nien import analyze_luu_nien, tuoi_trong_nam
from engine.bat_tu.thap_than_plain import thap_than_plain_pair, thien_can_plain_pair
from engine.ha_lac.cast import cast_ha_lac, tuoi_ha_lac
from engine.mai_hoa.cast import cast_mai_hoa_hourly

TARGET_YEAR = 2027
TET_DINH_MUI_2027_ISO = "2027-02-06T12:00:00"
MIDYEAR_2027_ISO = "2027-06-15T12:00:00"
METHOD_ID = "tong_van_dinh_mui_2027_v1"

_VERDICT_PLAIN_VI = {
    "thuận": "nhịp năm mang nhóm lực cần bồi đắp chính",
    "thuận nhẹ": "nhịp năm mang nhóm lực hỗ trợ nhẹ nhàng",
    "hỗn tạp": "nhịp năm có cả hành thuận lợi lẫn hành gây tải — hợp chọn lọc và đi từng bước",
    "thử thách": "nhịp năm có nhóm lực dễ gây quá tải, hợp giảm nhịp và giữ biên an toàn",
    "trung tính": "nhịp năm ở mức trung hòa, dễ chủ động điều chỉnh theo mục tiêu thực tế",
    "nghịch": "nhịp năm có nhóm lực dễ gây quá tải, hợp giảm nhịp và giữ biên an toàn",
    "bình": "nhịp năm ở mức trung hòa, dễ chủ động điều chỉnh theo mục tiêu thực tế",
}

_PUBLIC_DOMAIN_CHU_DICH = "Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)"

_THANH_TROC_PLAIN_BY_LEVEL = {
    "thanh": "Rõ ràng, thuận nhịp",
    "hon": "Đan xen, cần điều tiết",
    "troc": "Nhiều lực kéo ngược, cần sắp xếp",
}

_THANH_TROC_SUFFIX_RE = re.compile(r"\((?:Thanh|Hỗn|Trọc)\)$", re.IGNORECASE)

_EL_TRAIT_VI: dict[str, str] = {
    "mộc": "vươn mở",
    "hỏa": "ấm sáng",
    "thổ": "vững nền",
    "kim": "gọn sắc",
    "thủy": "lắng sâu",
}

_EL_RESTRAIN_VI: dict[str, str] = {
    "mộc": "dàn trải",
    "hỏa": "nóng vội",
    "thổ": "trì trệ",
    "kim": "quá gắt",
    "thủy": "nghĩ quẩn",
}

_ROLE_PLAIN_VI: dict[str, str] = {
    "self": "tự chủ",
    "output": "sáng tạo",
    "wealth": "nguồn lực",
    "pressure": "kỷ luật",
    "seal": "nền học",
}

_PILLAR_SHORT_VI: dict[str, str] = {
    "year": "gốc năm",
    "month": "gốc tháng",
    "day": "gốc ngày",
    "hour": "gốc giờ",
}

_CHI_INTERACTION_VI: dict[str, str] = {
    "lục hợp": "bắt nhịp ăn ý",
    "tam hợp": "hội thế đồng lòng",
    "bán hợp": "nối mạch hỗ trợ",
    "lục xung": "kéo ngược hướng",
    "tương hình": "cọ xát âm thầm",
    "lục hại": "lệch pha nhỏ",
    "lục phá": "xáo nhịp cũ",
    "đồng chi": "cộng hưởng trực diện",
}

_STEM_INTERACTION_VI: dict[str, str] = {
    "sinh ta": "tiếp thêm lực",
    "ta sinh": "chủ động tỏa lực",
    "ta khắc": "cầm nhịp điều tiết",
    "khắc ta": "tạo sức ép rèn giũa",
    "tỷ hòa": "cùng tần số",
    "đồng can": "nhân đôi tính chất",
}

_NIEN_MENH_TT_PLAIN_VI: dict[str, str] = {
    "bi_hoa": "đồng điệu với quẻ đầu đời",
    "đồng_hành": "đồng điệu với quẻ đầu đời",
    "tỷ_hòa": "đồng điệu với quẻ đầu đời",
    "sinh_nhập": "được quẻ đầu đời nâng đỡ",
    "sinh_xuất": "dễ hao sức cho quẻ đầu đời",
    "khắc_xuất": "chủ động điều phối quẻ đầu đời",
    "khắc_nhập": "gặp lực cản bước đầu từ quẻ đầu đời",
}

_TRIGRAM_PLAIN_VI: dict[str, str] = {
    "Càn": "trời rộng",
    "Kiền": "trời rộng",
    "Khôn": "đất dày",
    "Chấn": "sấm chuyển",
    "Tốn": "gió êm",
    "Khảm": "nước sâu",
    "Ly": "lửa sáng",
    "Cấn": "núi yên",
    "Đoài": "hồ thoáng",
}

_LINE_ORDINAL_VI: dict[int, str] = {
    1: "thứ nhất",
    2: "thứ hai",
    3: "thứ ba",
    4: "thứ tư",
    5: "thứ năm",
    6: "thứ sáu",
}

_THE_DUNG_PLAIN_VI: dict[str, str] = {
    "bi_hoa": "Phần gốc và hoàn cảnh bên ngoài thuận nhau, cùng nhịp — dễ giữ ổn định khi thống nhất mục tiêu.",
    "dung_sinh_the": "Hoàn cảnh bên ngoài đang nâng đỡ phần gốc — thuận nhịp để tiếp nhận và củng cố nền tảng.",
    "the_sinh_dung": "Phần gốc dễ phải chi sức ra cho hoàn cảnh bên ngoài — nên chủ động phân bổ lực cho bền.",
    "the_khac_dung": "Phần gốc giữ thế chủ động điều phối hoàn cảnh bên ngoài — nhưng cần kiên nhẫn đặt khung rõ ràng.",
    "dung_khac_the": "Hoàn cảnh bên ngoài tạo lực cản ngược chiều với phần gốc — nên chậm nhịp kiểm chứng trước khi quyết.",
}

_THE_DUNG_CORE_VI: dict[str, str] = {
    "bi_hoa": "Phần gốc và hoàn cảnh bên ngoài thuận nhau, cùng nhịp",
    "dung_sinh_the": "Hoàn cảnh bên ngoài nâng đỡ phần gốc",
    "the_sinh_dung": "Phần gốc dễ chi sức ra cho hoàn cảnh bên ngoài",
    "the_khac_dung": "Phần gốc giữ thế chủ động điều phối hoàn cảnh bên ngoài",
    "dung_khac_the": "Hoàn cảnh bên ngoài tạo lực cản ngược chiều với phần gốc",
}

_THE_DUNG_FALLBACK_SUBS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"Thể\s+và\s+Dụng\s+đồng\s+hành", re.IGNORECASE), "Phần gốc và hoàn cảnh bên ngoài thuận nhau, cùng nhịp"),
    (re.compile(r"Dụng\s+sinh\s+Thể", re.IGNORECASE), "Hoàn cảnh bên ngoài đang nâng đỡ phần gốc"),
    (re.compile(r"Thể\s+sinh\s+Dụng", re.IGNORECASE), "Phần gốc dễ phải chi sức ra cho hoàn cảnh bên ngoài"),
    (re.compile(r"Thể\s+khắc\s+Dụng", re.IGNORECASE), "Phần gốc giữ thế chủ động điều phối hoàn cảnh bên ngoài"),
    (re.compile(r"Dụng\s+khắc\s+Thể", re.IGNORECASE), "Hoàn cảnh bên ngoài tạo lực cản ngược chiều với phần gốc"),
    (re.compile(r"Thể\s+và\s+Dụng", re.IGNORECASE), "phần gốc và hoàn cảnh bên ngoài"),
)

_MODERN_COPYRIGHT_RE = re.compile(
    r"ngô\s+tất\s+tố|kinh\s+dịch\s+trọn\s+bộ|xuân\s+cang|nguyễn\s+hiến\s+lê|\bnhl\b|"
    r"học\s+năng|bát\s+tự\s+hà\s+lạc|tám\s+chữ\s+hà\s+lạc|hoàng\s+tuấn|thiệu\s+vĩ\s+hoa|"
    r"trần\s+viên|thái\s+thứ\s+lang|kim\s+thuyết|đàm\s+liên|khoahoctamlinh|thư\s+viện\s+sách|"
    r"\.pdf\b|\btr\.\s*\d+|\bp\.\s*\d+",
    re.IGNORECASE,
)


def _clean_thanh_troc_label(level: Any, raw_label: Any) -> str | None:
    lvl = str(level or "").strip().lower()
    if lvl in _THANH_TROC_PLAIN_BY_LEVEL:
        return _THANH_TROC_PLAIN_BY_LEVEL[lvl]
    s = unicodedata.normalize("NFC", str(raw_label or "")).strip()
    if not s:
        return None
    cleaned = _THANH_TROC_SUFFIX_RE.sub("", s).rstrip()
    return cleaned or None


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _lc_first(text: str) -> str:
    s = str(text or "").strip()
    if not s:
        return ""
    return s[0].lower() + s[1:]


def _ensure_period(text: str) -> str:
    s = str(text or "").strip()
    if not s:
        return ""
    return s if s[-1] in ".!?" else f"{s}."


def _join_list_vi(items: list[str]) -> str:
    vals = [x for x in items if x]
    if not vals:
        return ""
    if len(vals) == 1:
        return vals[0]
    if len(vals) == 2:
        return f"{vals[0]} và {vals[1]}"
    return f"{', '.join(vals[:-1])} và {vals[-1]}"


def _phe_minh_tier_vi(value: Any) -> str | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    pct = float(value)
    if not math.isfinite(pct):
        return None
    if pct < 20.0:
        return "nền mềm, hợp dưỡng sức"
    if pct < 45.0:
        return "nền vừa nhẹ"
    if pct < 70.0:
        return "nền vững vừa"
    return "nền rất vững"


def _moving_line_plain_vi(moving: Any) -> str:
    if isinstance(moving, bool) or not isinstance(moving, int):
        return ""
    ord_vi = _LINE_ORDINAL_VI.get(moving)
    return f"điểm chuyển ở bước {ord_vi}" if ord_vi else ""


def _plain_the_dung_summary_vi(code: Any, raw_summary: Any) -> str | None:
    key = str(code or "").strip().lower()
    if key in _THE_DUNG_PLAIN_VI:
        return _THE_DUNG_PLAIN_VI[key]
    s = unicodedata.normalize("NFC", str(raw_summary or "")).strip()
    if not s:
        return None
    for pat, repl in _THE_DUNG_FALLBACK_SUBS:
        s = pat.sub(repl, s)
    return s or None


def _safe_loi_hao_source(raw: Any) -> str | None:
    s = unicodedata.normalize("NFC", str(raw or "")).strip()
    if not s:
        return None
    if _MODERN_COPYRIGHT_RE.search(s):
        return _PUBLIC_DOMAIN_CHU_DICH
    return s


def _hexagram_que_nay(king_wen_index: Any) -> str:
    if not isinstance(king_wen_index, int) or not (1 <= king_wen_index <= 64):
        return ""
    try:
        from core.loi_kinh import bang

        rec = bang().get(king_wen_index) or {}
        return str(_dict(rec.get("que")).get("nay") or "").strip()
    except (ImportError, OSError, ValueError, KeyError, TypeError):
        return ""


@lru_cache(maxsize=256)
def _tet_moment_iso_for_year(year: int) -> str:
    """Tìm đúng ngày Mùng 1 Tết âm lịch (12:00) theo lịch thiên văn `core.chronos._lunar_via_sxtwl`.

    Đồng nhất nguồn lịch với `engine.mai_hoa.cast.cast_mai_hoa_hourly` và số liệu
    `docs/nghien-cuu-tet-2027/so-lieu-tet-150y.json` (1901..2050).
    """
    if not (1 <= year <= 9999):
        raise ValueError(f"Năm mục tiêu ngoài dải hỗ trợ: {year}")
    d0 = date(year, 1, 20)
    for off in range(36):
        cand = d0 + timedelta(days=off)
        l_day, l_month, l_year, is_leap = _lunar_via_sxtwl(
            datetime(cand.year, cand.month, cand.day, 12, 0),
            early_zi=False,
        )
        if l_day == 1 and l_month == 1 and l_year == year and not is_leap:
            return f"{cand.isoformat()}T12:00:00"
    raise ValueError(f"Không tìm thấy Mùng 1 Tết âm lịch cho năm {year}")


def _default_tet_moment_iso(target_year: int) -> str:
    return _tet_moment_iso_for_year(int(target_year))


def _default_midyear_iso(target_year: int) -> str:
    if int(target_year) == TARGET_YEAR:
        return MIDYEAR_2027_ISO
    return f"{int(target_year):04d}-06-15T12:00:00"


def _extract_el_extremes(thanh_troc: dict[str, Any]) -> tuple[str, str, int | None]:
    shares = _dict(thanh_troc.get("element_shares_pct"))
    numeric = [
        (str(k).strip().lower(), float(v))
        for k, v in shares.items()
        if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v))
    ]
    present = thanh_troc.get("present_elements")
    present_int = int(present) if isinstance(present, int) and not isinstance(present, bool) else None
    if not numeric:
        return "", "", present_int
    numeric.sort(key=lambda kv: (-kv[1], kv[0]))
    return numeric[0][0], numeric[-1][0], present_int


def _polarity_plain_vi(combo: dict[str, Any]) -> str:
    """Dựng mô tả âm/dương thuần định tính từ số lượng trụ (không rò ký tự `%`)."""
    pb = _dict(combo.get("polarity_balance"))
    duong = pb.get("duong_count")
    am = pb.get("am_count")
    if isinstance(duong, int) and isinstance(am, int) and not isinstance(duong, bool) and not isinstance(am, bool):
        if duong >= 4:
            return "bốn trụ nghiêng hẳn hướng chủ động"
        if am >= 4:
            return "bốn trụ nghiêng hẳn hướng lắng sâu"
        return f"nhịp {duong} chủ động, {am} trầm lắng"
    return ""


def _extract_natal_combo_facts(combo: dict[str, Any]) -> tuple[list[str], str]:
    """Rút mô tả thuần Việt các mối ghép/đối trọng riêng trong 4 trụ (không lộ can/chi năm, không `%`)."""
    facts: list[str] = []
    if combo.get("tam_hop"):
        els = [str(_dict(x).get("element") or "").strip().lower() for x in combo["tam_hop"] if isinstance(x, dict)]
        els = [e for e in els if e]
        facts.append(f"ba trụ gom thế {' và '.join(dict.fromkeys(els))}" if els else "ba trụ gom thành một cục rõ")
    if combo.get("tam_hoi"):
        facts.append("ba mùa nối dải thành mảng khí liền")
    if combo.get("ban_tam_hop"):
        els = [str(_dict(x).get("element") or "").strip().lower() for x in combo["ban_tam_hop"] if isinstance(x, dict)]
        els = [e for e in els if e]
        facts.append(f"hai trụ kề tạo bán thế {'/'.join(dict.fromkeys(els))}" if els else "hai trụ nối bán thế")
    if combo.get("luc_hop"):
        pos_list = [str(_dict(x).get("positions") or "").strip() for x in combo["luc_hop"] if isinstance(x, dict)]
        pos_list = [p for p in pos_list if p]
        facts.append(f"cặp {pos_list[0]} bắt nhịp chặt" if pos_list else "có cặp trụ bắt nhịp chặt")
    if combo.get("ngu_hop_can"):
        pos_list = [str(_dict(x).get("positions") or "").strip() for x in combo["ngu_hop_can"] if isinstance(x, dict)]
        pos_list = [p for p in pos_list if p]
        facts.append(f"mặt nổi ({pos_list[0]}) hướng hòa hợp" if pos_list else "mặt nổi có nét hòa hợp")
    if combo.get("repeated_pillars"):
        pos_names: list[str] = []
        for rp in combo["repeated_pillars"]:
            if isinstance(rp, dict) and isinstance(rp.get("positions"), list):
                pos_names.extend(str(p).strip() for p in rp["positions"] if p)
        pos_clean = list(dict.fromkeys(pos_names))
        facts.append(
            f"trụ {'–'.join(pos_clean[:2])} lặp lại, bền nhưng chậm đổi"
            if len(pos_clean) >= 2
            else "có trụ lặp lại, giữ nếp bền"
        )
    if combo.get("adjacent_clashes"):
        facts.append("cặp trụ liền kề mang lực kéo ngược")
    elif combo.get("non_adjacent_clashes"):
        facts.append("hai trụ cách xa có độ vênh hướng")
    if combo.get("luc_hai"):
        pos_list = [str(_dict(x).get("positions") or "").strip() for x in combo["luc_hai"] if isinstance(x, dict)]
        pos_list = [p for p in pos_list if p]
        facts.append(f"trụ ({pos_list[0]}) hơi lệch pha nhỏ" if pos_list else "có độ lệch pha nhỏ")
    if combo.get("tam_hinh") or combo.get("tu_hinh"):
        facts.append("nội bộ có ma sát ngầm cần gỡ dần")
    if combo.get("luc_pha"):
        facts.append("dễ đứt đoạn nhỏ nếu đổi kế hoạch vội")
    if combo.get("thien_can_xung"):
        facts.append("bề nổi có hai lực can ngược chiều")

    return facts, _polarity_plain_vi(combo)


def _build_combo_summary_vi(
    combo: dict[str, Any],
    present_elements: int | None,
    dominant_el: str,
    weakest_el: str,
) -> str:
    facts, pol_label = _extract_natal_combo_facts(combo)
    parts: list[str] = []
    if present_elements is not None and dominant_el:
        el_note = f"{present_elements}/5 hành, nghiêng {dominant_el}"
        if weakest_el and weakest_el != dominant_el:
            el_note += f", mỏng {weakest_el}"
        parts.append(el_note)
    if pol_label:
        parts.append(pol_label)
    if facts:
        parts.append("; ".join(facts[:2]))
    else:
        parts.append("bốn trụ đứng tách bạch, ít vướng chéo")
    joined = "; ".join(parts)
    return _ensure_period(joined[0].upper() + joined[1:])


def _summarize_dv_and_ln_hits(
    vs_pillars: dict[str, Any],
    tam_hop_detected: list[Any],
    vs_dai_van: dict[str, Any],
    nam_han: list[Any],
    khong_vong_hit: bool,
) -> str:
    """Ưu tiên tương tác động giữa lưu niên và chu kỳ 10 năm + điểm nhấn chi nổi bật ở 4 trụ."""
    bits: list[str] = []

    dv_chi = vs_dai_van.get("chi_interactions") or []
    dv_stem_t = str(_dict(vs_dai_van.get("stem_interaction")).get("type") or "").strip().lower()
    dv_parts: list[str] = []
    for item in dv_chi[:2]:
        if isinstance(item, dict):
            phrase = _CHI_INTERACTION_VI.get(str(item.get("type") or "").strip().lower())
            if phrase and phrase not in dv_parts:
                dv_parts.append(phrase)
    if dv_stem_t in _STEM_INTERACTION_VI:
        dv_parts.append(f"phần nổi {_STEM_INTERACTION_VI[dv_stem_t]}")
    if dv_parts:
        bits.append(f"đối chiếu chặng 10 năm: {', '.join(dv_parts)}")

    if any(isinstance(h, dict) and str(h.get("ma") or "") == "giao_van" for h in nam_han):
        bits.append("đúng khúc giao chặng mới, nhịp dễ rung")

    if tam_hop_detected:
        th0 = _dict(tam_hop_detected[0])
        th_el = str(th0.get("element") or "").strip().lower()
        bits.append(f"dựng thế gom {th_el}" if th_el else "hội mạch tạm thời")
    else:
        chi_groups: dict[str, list[str]] = {}
        for pos_key in ("year", "month", "day", "hour"):
            pv = _dict(vs_pillars.get(pos_key))
            for ci in pv.get("chi_interactions") or []:
                if isinstance(ci, dict):
                    phrase = _CHI_INTERACTION_VI.get(str(ci.get("type") or "").strip().lower())
                    if phrase:
                        chi_groups.setdefault(phrase, []).append(_PILLAR_SHORT_VI[pos_key])
        if chi_groups:
            phrase, positions = max(chi_groups.items(), key=lambda kv: (len(kv[1]), kv[0]))
            bits.append(f"{phrase} ở {_join_list_vi(positions)}")

    if khong_vong_hit:
        bits.append("đi qua khoảng lắng, hợp thử nhỏ")

    if not bits:
        return "Nhịp năm lướt qua khá êm, ít xáo trộn."
    joined = "; ".join(bits)
    return _ensure_period(joined[0].upper() + joined[1:])


def _personalize_verdict_label(
    verdict_code: str,
    dv_tag: str,
    year_in_dv: int | None,
) -> str:
    """Giữ đúng cụm nhãn chuẩn an toàn (không Hán-Việt) và gắn mốc chu kỳ riêng của từng hồ sơ."""
    base = _VERDICT_PLAIN_VI.get(verdict_code, _VERDICT_PLAIN_VI["bình"])
    suffix = ""
    if dv_tag and year_in_dv is not None:
        suffix = f" ({dv_tag}, năm {year_in_dv}/10)"
    elif dv_tag:
        suffix = f" ({dv_tag})"
    if verdict_code == "thuận":
        return f"nhịp năm mang nhóm lực bồi đắp chính{suffix}"
    if verdict_code == "thuận nhẹ":
        return f"nhịp năm mang nhóm lực hỗ trợ nhẹ{suffix}"
    if verdict_code in ("thử thách", "nghịch"):
        return f"nhịp năm có nhóm lực dễ gây quá tải{suffix}"
    if verdict_code == "hỗn tạp":
        return f"nhịp năm đan xen thuận và tải{suffix}"
    return f"nhịp năm trung hòa{suffix}" if suffix else base


def _personalize_the_dung_summary(
    td_code: str,
    raw_summary: Any,
    stage_quai: str,
    yrs_left: int | None,
    nm_grade_vi: str,
) -> str | None:
    """Giữ lõi bắt buộc cho Mai Hoa Tết và gắn riêng bối cảnh Hà Lạc (tránh từ thể/dụng/sinh/khắc)."""
    key = str(td_code or "").strip().lower()
    core = _THE_DUNG_CORE_VI.get(key)
    if not core:
        return _plain_the_dung_summary_vi(td_code, raw_summary)
    bits: list[str] = []
    if stage_quai:
        q_note = f"đang đi quẻ {stage_quai}"
        if yrs_left == 0:
            q_note += " (năm cuối hào)"
        elif yrs_left is not None and yrs_left > 0:
            q_note += f" (còn {yrs_left} năm)"
        bits.append(q_note)
    if nm_grade_vi:
        safe_grade = re.sub(r"\b(thể|dụng|sinh|khắc)\b", "", nm_grade_vi, flags=re.IGNORECASE).strip()
        if safe_grade:
            bits.append(safe_grade)
    if not bits:
        return f"{core}."
    return f"{core} — {', '.join(bits)}."


def _compose_framing_note(
    target_year: int,
    year_cc: str,
    stage_quai: str,
    stage_line: Any,
    dv_tag: str,
) -> str:
    ctx_bits: list[str] = []
    if stage_quai and stage_line:
        ctx_bits.append(f"{stage_quai} hào {stage_line}")
    elif stage_quai:
        ctx_bits.append(stage_quai)
    if dv_tag:
        ctx_bits.append(dv_tag)
    lead = f"Đối chiếu {year_cc} {target_year}" + (f" ({', '.join(ctx_bits)})" if ctx_bits else "")
    return f"{lead}: không phải tiên đoán cố định hay tư vấn pháp lý, y tế."


def _build_battu_2027(
    birth_datetime_local: str,
    gender: str,
    tz_birth: str,
    tz_now: str,
    target_year: int = TARGET_YEAR,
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
        target_year=target_year,
        timezone=tz_now,
        include_luu_nguyet=False,
    )
    tu_tru = _dict(bt.get("tu_tru"))
    pillars = _dict(tu_tru.get("pillars"))
    day_pillar = _dict(pillars.get("day"))
    dma = _dict(_dict(bt.get("ngu_hanh")).get("day_master_assessment"))
    dung_than = _dict(bt.get("dung_than"))
    khong_vong = _dict(bt.get("khong_vong"))
    hv = verify_holistic_bat_tu(
        pillars,
        do_vuong_info=dma,
        include_imagery=False,
    )
    ln_year = _dict(ln.get("luu_nien"))
    verdict_obj = _dict(ln.get("overall_verdict"))
    vs_chart = _dict(ln.get("vs_chart"))
    vs_dv = _dict(ln.get("vs_dai_van"))
    cur_dv = _dict(vs_dv.get("current_dai_van"))
    thanh_troc = _dict(hv.get("thanh_troc"))
    combo = _dict(hv.get("combo_checks"))
    dominant_el, weakest_el, present_els = _extract_el_extremes(thanh_troc)

    verdict_code = str(verdict_obj.get("verdict") or "bình").strip().lower()
    tt_code = ln_year.get("thap_than_vs_dm")
    tt_pair = thap_than_plain_pair(tt_code)
    day_stem = str(day_pillar.get("stem") or "").strip()
    can_pair = thien_can_plain_pair(day_stem)
    dung_el = str(dung_than.get("dung_than_element") or "").strip().lower()
    hy_el = str(dung_than.get("hy_than_element") or "").strip().lower()
    ky_el = str(dung_than.get("ky_than_element") or "").strip().lower()

    kv_list = khong_vong.get("chi") if isinstance(khong_vong.get("chi"), list) else []
    ln_branch = str(ln_year.get("branch") or "").strip()
    khong_vong_hit = bool(ln_branch and ln_branch in {str(x).strip() for x in kv_list})
    nam_han = ln.get("nam_han") if isinstance(ln.get("nam_han"), list) else []
    tam_hop_det = vs_chart.get("tam_hop_detected") if isinstance(vs_chart.get("tam_hop_detected"), list) else []

    dv_clean = {
        "stem": cur_dv.get("stem"),
        "branch": cur_dv.get("branch"),
        "start_age": cur_dv.get("start_age"),
        "end_age": cur_dv.get("end_age"),
    } if cur_dv else None
    dv_tag = (
        f"{dv_clean['stem']} {dv_clean['branch']}".strip()
        if dv_clean and dv_clean.get("stem") and dv_clean.get("branch")
        else ""
    )

    cur_age = tuoi_trong_nam(bt, ln_year, target_year)
    year_in_dv = None
    dv_yrs_left = None
    if (
        dv_clean
        and isinstance(dv_clean.get("start_age"), int)
        and isinstance(dv_clean.get("end_age"), int)
        and cur_age is not None
        and dv_clean["start_age"] <= cur_age <= dv_clean["end_age"]
    ):
        year_in_dv = cur_age - dv_clean["start_age"] + 1
        dv_yrs_left = max(0, dv_clean["end_age"] - cur_age)

    thanh_troc_plain = _clean_thanh_troc_label(thanh_troc.get("level"), thanh_troc.get("label_vi"))
    combo_summary_vi = _build_combo_summary_vi(combo, present_els, dominant_el, weakest_el)
    verdict_label_vi = _personalize_verdict_label(verdict_code, dv_tag, year_in_dv)

    public = {
        "year_can_chi": f"{ln_year.get('stem') or ''} {ln_year.get('branch') or ''}".strip(),
        "stem_element": ln_year.get("stem_element"),
        "branch_element": ln_year.get("branch_element"),
        "thap_than_vs_dm": tt_code,
        "thap_than_plain_vi": tt_pair["plain_label"] if tt_pair else None,
        "verdict": verdict_code,
        "verdict_label_vi": verdict_label_vi,
        "matches_dung_than": bool(verdict_obj.get("matches_dung_than")),
        "matches_hy_than": bool(verdict_obj.get("matches_hy_than")),
        "matches_ky_than": bool(verdict_obj.get("matches_ky_than")),
        "current_dai_van": dv_clean,
        "thanh_troc_label_vi": thanh_troc_plain,
        "combo_summary_vi": combo_summary_vi,
        "phe_minh_pct": dma.get("ty_le_phe_minh"),
    }
    ctx = {
        "day_stem": day_stem,
        "day_element": str(dma.get("day_master_element") or "").strip().lower(),
        "can_plain": can_pair,
        "tt_plain": tt_pair,
        "dung_el": dung_el,
        "hy_el": hy_el,
        "ky_el": ky_el,
        "dung_role": str(dung_than.get("dung_than_role") or "").strip().lower(),
        "dv_tag": dv_tag,
        "year_in_dv": year_in_dv,
        "dv_yrs_left": dv_yrs_left,
        "ln_interaction_line": _summarize_dv_and_ln_hits(
            _dict(vs_chart.get("vs_pillars")),
            tam_hop_det,
            vs_dv,
            nam_han,
            khong_vong_hit,
        ),
    }
    return public, ctx


def _build_ha_lac_2027(
    birth_datetime_local: str,
    gender: str,
    tz_name: str,
    midyear_iso: str = MIDYEAR_2027_ISO,
) -> tuple[dict[str, Any], dict[str, Any]]:
    hl = cast_ha_lac(
        birth_datetime_local=birth_datetime_local,
        timezone=tz_name,
        gender=gender,
    )
    age_target = tuoi_ha_lac(hl, midyear_iso)
    trajectory = hl.get("decade_trajectory") if isinstance(hl.get("decade_trajectory"), list) else []
    active_idx = next(
        (
            idx for idx, s in enumerate(trajectory)
            if isinstance(s, dict)
            and isinstance(s.get("age_start"), int)
            and isinstance(s.get("age_end"), int)
            and s["age_start"] <= age_target <= s["age_end"]
        ),
        None,
    )
    active_stage = trajectory[active_idx] if active_idx is not None else None
    next_stage = (
        trajectory[active_idx + 1]
        if active_idx is not None and (active_idx + 1) < len(trajectory) and isinstance(trajectory[active_idx + 1], dict)
        else None
    )
    tt = _dict(hl.get("tien_thien_quai"))
    ht = _dict(hl.get("hau_thien_quai"))
    nm_vs_tt = _dict(hl.get("nien_menh_vs_que_TT"))
    nm_grade = str(nm_vs_tt.get("grade") or "").strip().lower()
    nm_grade_vi = _NIEN_MENH_TT_PLAIN_VI.get(nm_grade, "")
    stage_summary = None
    loi_kinh_nay = ""
    stage_quai_idx = None
    stage_upper = ""
    stage_lower = ""
    yrs_left: int | None = None
    if active_stage is not None:
        lh = _dict(active_stage.get("loi_hao"))
        hex_side = active_stage.get("hexagram")
        stage_quai_obj = tt if hex_side == "tien" else ht
        stage_quai = stage_quai_obj.get("name_vi")
        stage_quai_idx = stage_quai_obj.get("king_wen_index")
        stage_upper = str(stage_quai_obj.get("upper_trigram") or "").strip()
        stage_lower = str(stage_quai_obj.get("lower_trigram") or "").strip()
        loi_kinh_nay = str(lh.get("loi_kinh_nay") or "").strip()
        yrs_left = max(0, int(active_stage["age_end"]) - int(age_target))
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

    next_info: dict[str, Any] = {}
    if next_stage is not None:
        nx_side = next_stage.get("hexagram")
        nx_quai_obj = tt if nx_side == "tien" else ht
        nx_lh = _dict(next_stage.get("loi_hao"))
        next_info = {
            "quai_name_vi": str(nx_quai_obj.get("name_vi") or "").strip(),
            "line_position": next_stage.get("line_position"),
            "age_start": next_stage.get("age_start"),
            "age_end": next_stage.get("age_end"),
            "loi_kinh_nay": str(nx_lh.get("loi_kinh_nay") or "").strip(),
        }

    public = {
        "age_2027": age_target,
        "tien_thien_quai": tt.get("name_vi"),
        "hau_thien_quai": ht.get("name_vi"),
        "active_stage": stage_summary,
    }
    ctx = {
        "loi_kinh_nay": loi_kinh_nay,
        "quai_index": stage_quai_idx,
        "upper_trigram": stage_upper,
        "lower_trigram": stage_lower,
        "yrs_left": yrs_left,
        "nm_grade_vi": nm_grade_vi,
        "next_info": next_info,
    }
    return public, ctx


def _build_mai_hoa_tet_2027(
    tz_name: str,
    tet_moment_iso: str,
    stage_quai: str = "",
    yrs_left: int | None = None,
    nm_grade_vi: str = "",
) -> dict[str, Any]:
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
        "the_dung_summary_vi": _personalize_the_dung_summary(
            td.get("code"),
            td.get("summary_vi"),
            stage_quai=stage_quai,
            yrs_left=yrs_left,
            nm_grade_vi=nm_grade_vi,
        ),
    }


def _compose_plain_summary_vi(
    bt_2027: dict[str, Any],
    bt_ctx: dict[str, Any],
    hl_2027: dict[str, Any],
    hl_ctx: dict[str, Any],
    mh_tet: dict[str, Any],
    target_year: int = TARGET_YEAR,
) -> str:
    """Dựng tóm tắt thuần Việt giàu dữ liệu động riêng của từng hồ sơ (0-LLM, Zero-PII)."""
    day_el = bt_ctx.get("day_element") or ""
    day_stem = bt_ctx.get("day_stem") or ""
    can_plain = _dict(bt_ctx.get("can_plain"))
    tt_plain = _dict(bt_ctx.get("tt_plain"))
    dung_el = bt_ctx.get("dung_el") or ""
    hy_el = bt_ctx.get("hy_el") or ""
    ky_el = bt_ctx.get("ky_el") or ""
    dung_role = _ROLE_PLAIN_VI.get(bt_ctx.get("dung_role") or "", "")
    stem_el = str(bt_2027.get("stem_element") or "").strip().lower()
    branch_el = str(bt_2027.get("branch_element") or "").strip().lower()
    year_els = {stem_el, branch_el} - {""}
    strength_txt = _phe_minh_tier_vi(bt_2027.get("phe_minh_pct"))
    balance_txt = _lc_first(bt_2027.get("thanh_troc_label_vi") or "")
    year_cc = bt_2027.get("year_can_chi") or "Đinh Mùi"

    # Câu 1: Gọn sắc, không lặp câu tĩnh dài từ bảng 10-phần-tử
    can_label = _lc_first(can_plain.get("plain_label") or "")
    meta = "; ".join(x for x in (strength_txt or "", balance_txt or "") if x)
    subject = f"Bản chất gốc {day_stem} {day_el}".strip()
    head = f"{subject} ({can_label}; {meta})" if (can_label and meta) else (f"{subject}: {can_label}" if can_label else subject)
    s1 = f"{head}."

    # Câu 2: Chu kỳ 10 năm + năm + tương tác động (tách biệt rõ nam/nữ cùng ngày sinh!)
    dv = _dict(bt_2027.get("current_dai_van"))
    dv_can_pair = thien_can_plain_pair(dv.get("stem")) if dv.get("stem") else None
    dv_can_label = _lc_first((dv_can_pair or {}).get("plain_label") or "")
    year_in_dv = bt_ctx.get("year_in_dv")
    if dv.get("stem") and dv.get("branch") and dv.get("start_age") is not None and dv.get("end_age") is not None:
        yr_tag = f", năm thứ {year_in_dv}/10" if year_in_dv is not None else ""
        dv_note = f", {dv_can_label}" if dv_can_label else ""
        dv_span = f"chu kỳ 10 năm {dv['stem']} {dv['branch']} ({dv['start_age']}–{dv['end_age']} tuổi{yr_tag}{dv_note})"
    else:
        dv_span = ""

    tt_label = _lc_first(tt_plain.get("plain_label") or "")
    verdict_code = str(bt_2027.get("verdict") or "bình").strip().lower()
    if verdict_code == "thuận" and dung_el in year_els:
        rel_txt = f"{dung_el} ({_EL_TRAIT_VI.get(dung_el, '')}) thuận chiều{f' mảng {dung_role}' if dung_role else ''}"
    elif verdict_code == "thuận nhẹ" and hy_el in year_els:
        rel_txt = f"{hy_el} ({_EL_TRAIT_VI.get(hy_el, '')}) đỡ nhẹ"
    elif verdict_code in ("thử thách", "nghịch") and ky_el in year_els:
        rel_txt = f"{ky_el} dễ tạo tải, tránh {_EL_RESTRAIN_VI.get(ky_el, 'quá sức')}"
    elif verdict_code == "hỗn tạp":
        rel_txt = "thuận nghịch xen kẽ"
    else:
        rel_txt = "khá quân bình"

    year_lead = f"Năm {year_cc} {target_year}"
    if dv_span:
        year_lead = f"{year_lead} qua {dv_span}"
    s2 = f"{year_lead}: chủ đề {tt_label}, {rel_txt}." if tt_label else f"{year_lead}: {rel_txt}."
    ln_line = str(bt_ctx.get("ln_interaction_line") or "").strip()
    if ln_line:
        s2 = f"{s2} {ln_line}"

    # Câu 3: Hà Lạc đầy đủ (quẻ Tiên→Hậu, chặng hiện tại + thượng/hạ quái + lời quẻ + lời hào + chặng kế tiếp!)
    stage = _dict(hl_2027.get("active_stage"))
    tt_q = hl_2027.get("tien_thien_quai") or ""
    ht_q = hl_2027.get("hau_thien_quai") or ""
    if stage.get("quai_name_vi") and stage.get("line_position"):
        pair_hl = f"{tt_q} → {ht_q}" if (tt_q and ht_q) else stage["quai_name_vi"]
        side_txt = "chặng đầu" if stage.get("hexagram") == "tien" else "chặng sau"
        span = f"{stage['age_start']}–{stage['age_end']} tuổi"
        yrs_left = hl_ctx.get("yrs_left")
        if yrs_left == 0:
            left_note = ", năm cuối hào"
        elif yrs_left is not None:
            left_note = f", còn {yrs_left} năm"
        else:
            left_note = ""
        tri_u = _TRIGRAM_PLAIN_VI.get(hl_ctx.get("upper_trigram") or "", "")
        tri_l = _TRIGRAM_PLAIN_VI.get(hl_ctx.get("lower_trigram") or "", "")
        tri_note = f" ({tri_u}/{tri_l})" if (tri_u and tri_l) else ""
        nm_grade = hl_ctx.get("nm_grade_vi") or ""
        nm_note = f" — {nm_grade}" if nm_grade else ""
        s3 = f"Hà Lạc {pair_hl}, {side_txt} ở quẻ {stage['quai_name_vi']} hào {stage['line_position']} ({span}{left_note}){tri_note}{nm_note}."
        que_nay = _ensure_period(_hexagram_que_nay(hl_ctx.get("quai_index")))
        hao_nay = _ensure_period(str(hl_ctx.get("loi_kinh_nay") or ""))
        if que_nay:
            s3 = f"{s3} Ý quẻ {stage['quai_name_vi']}: {que_nay}"
        if hao_nay:
            s3 = f"{s3} Hào {stage['line_position']}: {hao_nay}"
        nxt = _dict(hl_ctx.get("next_info"))
        if nxt.get("quai_name_vi") and nxt.get("line_position"):
            nx_head = f"Chặng kế {nxt['quai_name_vi']} hào {nxt['line_position']} ({nxt['age_start']}–{nxt['age_end']} tuổi)"
            nx_hao = _ensure_period(str(nxt.get("loi_kinh_nay") or ""))
            s3 = f"{s3} {nx_head}: {nx_hao}" if nx_hao else f"{s3} {nx_head}."
    else:
        s3 = f"Chặng Hà Lạc (tuổi âm {hl_2027['age_2027']}) nằm ngoài dải chặng mẫu."

    # Câu 4: Nền Tết Mai Hoa siêu gọn (phân biệt rõ trước/sau mồng 1 Tết âm lịch!) + cặp hành điều tiết riêng
    chanh = mh_tet.get("chanh_quai") or ""
    bien = mh_tet.get("bien_quai") or ""
    pair_mh = f"{chanh} → {bien}" if chanh and bien else chanh
    moving = mh_tet.get("moving_line")
    lunar_date = str(mh_tet.get("lunar_date") or "").strip()
    is_tet_day = lunar_date.startswith("01/01/") or not lunar_date
    s4 = ""
    if pair_mh:
        moving_txt = _moving_line_plain_vi(moving)
        lead_mh = (
            f"Nền Tết {target_year} {pair_mh}"
            if is_tet_day
            else f"Mốc {lunar_date} trước giao thừa {target_year}: {pair_mh}"
        )
        mh_head = lead_mh + (f" ({moving_txt})" if moving_txt else "")
        mh_core = (
            f"{mh_head}: dứt khoát mà giữ đường giữa"
            if chanh == "Quải" and bien == "Đại Tráng"
            else mh_head
        )
        tips: list[str] = []
        if dung_el:
            tips.append(f"bồi {dung_el}")
        if ky_el:
            tips.append(f"tiết {ky_el}")
        dv_yrs_left = bt_ctx.get("dv_yrs_left")
        dv_tag = bt_ctx.get("dv_tag") or ""
        tail = " và ".join(tips)
        if dv_tag and dv_yrs_left is not None:
            dv_left_note = f"năm cuối chặng {dv_tag}" if dv_yrs_left == 0 else f"chặng {dv_tag} còn {dv_yrs_left} năm"
            tail = f"{tail}; {dv_left_note}" if tail else dv_left_note
        s4 = f"{mh_core}; {tail}." if tail else f"{mh_core}."

    return " ".join(x for x in (s1, s2, s3, s4) if x)


def build_tong_van_dinh_mui_2027(
    *,
    birth_datetime_local: str,
    gender: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_province: str | None = None,
    birth_longitude: float | None = None,
    birth_mien: str | None = None,
    tet_moment_iso: str | None = None,
    target_year: int = TARGET_YEAR,
) -> dict[str, Any]:
    """Dựng báo cáo liên thông Tổng Vận theo năm (mặc định Đinh Mùi 2027, Bát Tự – Hà Lạc – Mai Hoa).

    An toàn đồng hồ: tuyệt đối không đọc đồng hồ hệ thống; mặc định `target_year=2027`.
    Không chứa ngày sinh hay thông tin định danh cá nhân trong `synthesis.plain_summary_vi`.
    """
    from datetime import datetime as _dt
    from core.true_solar_time import province_mien

    year_val = int(target_year)
    resolved_tet = tet_moment_iso if tet_moment_iso is not None else _default_tet_moment_iso(year_val)
    midyear_iso = _default_midyear_iso(year_val)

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
        target_year=year_val,
        birth_province=birth_province,
        birth_longitude=birth_longitude,
        birth_mien=resolved_mien,
    )
    hl_2027, hl_ctx = _build_ha_lac_2027(
        birth_datetime_local=bdt_norm,
        gender=gender,
        tz_name=tz_hl,
        midyear_iso=midyear_iso,
    )
    stage_obj = _dict(hl_2027.get("active_stage"))
    stage_quai = str(stage_obj.get("quai_name_vi") or "")
    mh_tet = _build_mai_hoa_tet_2027(
        tz_now,
        resolved_tet,
        stage_quai=stage_quai,
        yrs_left=hl_ctx.get("yrs_left"),
        nm_grade_vi=hl_ctx.get("nm_grade_vi") or "",
    )

    elements = [
        el
        for el in (bt_2027.get("stem_element"), bt_2027.get("branch_element"))
        if isinstance(el, str) and el
    ]
    plain_summary = _compose_plain_summary_vi(
        bt_2027, bt_ctx, hl_2027, hl_ctx, mh_tet, target_year=year_val
    )
    year_cc = bt_2027["year_can_chi"] or ("Đinh Mùi" if year_val == TARGET_YEAR else "")
    framing_note = _compose_framing_note(
        target_year=year_val,
        year_cc=year_cc,
        stage_quai=stage_quai,
        stage_line=stage_obj.get("line_position"),
        dv_tag=bt_ctx.get("dv_tag") or "",
    )

    return {
        "method_id": METHOD_ID,
        "target_year": year_val,
        "year_can_chi": year_cc or "Đinh Mùi",
        "timezone": tz_now,
        "bat_tu": bt_2027,
        "ha_lac": hl_2027,
        "mai_hoa_tet": mh_tet,
        "synthesis": {
            "elements_highlighted": list(dict.fromkeys(elements)),
            "schools_linked": ["bat_tu", "ha_lac", "mai_hoa"],
            "plain_summary_vi": plain_summary,
            "framing_note_vi": framing_note,
        },
    }


__all__ = [
    "METHOD_ID",
    "TARGET_YEAR",
    "TET_DINH_MUI_2027_ISO",
    "build_tong_van_dinh_mui_2027",
]
