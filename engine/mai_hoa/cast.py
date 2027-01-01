"""Mai Hoa Dịch Số — gieo quẻ theo giờ & 12 canh giờ trong ngày (v3-roadmap #13/#20).

Tái sử dụng trọn vẹn:
- `core.chronos.calculate_chronos_state` (đã xử lý ADR-0040 & lịch âm/tiết khí)
- `core.yi64.derivations.mai_hoa_nntt.derivation_summary` (Niên–Nguyệt–Nhật–Thời)
- `core.hexagram` (`compose_hexagram_binary`, `flip_line`) & `engine.lien_hoa.quai_ops` (`ho_binary`, `hexagram_info`)

Đọc đồng dạng 2027 (ADR-0052/0054): thuần tất định, 0 LLM, không gán nhãn Hung/Cát hù dọa.
"""

from __future__ import annotations

from datetime import datetime
import re
from typing import Any

from core.chronos import calculate_chronos_state
from core.hexagram import compose_hexagram_binary, flip_line
from core.yi64.derivations.mai_hoa_nntt import derivation_summary
from engine.bat_tu.ngu_hanh_plain import ngu_hanh_plain_pair, ngu_hanh_relation
from engine.lien_hoa.constants import ELEMENT_CONTROLS, ELEMENT_GENERATES, TRIGRAM_ELEMENT
from engine.lien_hoa.quai_ops import hexagram_info, ho_binary

METHOD_ID = "mai_hoa_hourly_v1"
SOURCE_REF = "Thiệu Khang Tiết — Mai Hoa Dịch Số Toàn Tập (Niên Nguyệt Nhật Thời & Thể Dụng)"
_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# 12 mốc giờ đại diện cho 12 địa chi (Tý bắt đầu 00:30, Sửu 02:00 ... Hợi 22:00).
_CANH_GIO_MAU: tuple[tuple[str, str], ...] = (
    ("Tý", "00:30:00"),
    ("Sửu", "02:00:00"),
    ("Dần", "04:00:00"),
    ("Mão", "06:00:00"),
    ("Thìn", "08:00:00"),
    ("Tỵ", "10:00:00"),
    ("Ngọ", "12:00:00"),
    ("Mùi", "14:00:00"),
    ("Thân", "16:00:00"),
    ("Dậu", "18:00:00"),
    ("Tuất", "20:00:00"),
    ("Hợi", "22:00:00"),
)

_RELATION_COPY: dict[str, str] = {
    "bi_hoa": "Thể và Dụng đồng hành — nhịp tương đồng, dễ giữ ổn định khi thống nhất mục tiêu.",
    "dung_sinh_the": "Dụng sinh Thể — bối cảnh hỗ trợ thuận nhịp, thích hợp tiếp nhận và củng cố nền tảng.",
    "the_sinh_dung": "Thể sinh Dụng — cần chủ động phân bổ sức vì dễ chi nhiều năng lượng ra ngoài.",
    "the_khac_dung": "Thể khắc Dụng — giữ thế chủ động điều phối, nhưng cần kiên nhẫn đặt khung rõ ràng.",
    "dung_khac_the": "Dụng khắc Thể — bối cảnh nhiều lực cản ngược chiều, nên chậm nhịp kiểm chứng trước khi quyết.",
}


def _evaluate_the_dung(the_el: str, dung_el: str) -> dict[str, Any]:
    if the_el == dung_el:
        code = "bi_hoa"
    elif ELEMENT_GENERATES.get(dung_el) == the_el:
        code = "dung_sinh_the"
    elif ELEMENT_GENERATES.get(the_el) == dung_el:
        code = "the_sinh_dung"
    elif ELEMENT_CONTROLS.get(the_el) == dung_el:
        code = "the_khac_dung"
    else:
        code = "dung_khac_the"
    rel_plain = ngu_hanh_relation(the_el, dung_el) or ngu_hanh_relation(dung_el, the_el)
    return {
        "code": code,
        "summary_vi": _RELATION_COPY[code],
        "relation_plain": rel_plain,
    }


def cast_mai_hoa_hourly(moment_iso: str, *, timezone: str = "Asia/Ho_Chi_Minh") -> dict[str, Any]:
    """Lập một quẻ Mai Hoa theo thời điểm `moment_iso` (Chánh / Hổ / Biến / Thể–Dụng)."""
    state = calculate_chronos_state(moment_iso, timezone)
    raw = derivation_summary(state)

    upper = str(raw["upper_trigram"])
    lower = str(raw["lower_trigram"])
    moving_line = int(raw["moving_line"])

    chanh_bin = compose_hexagram_binary(upper, lower)
    ho_bin = ho_binary(chanh_bin)
    bien_bin = flip_line(chanh_bin, moving_line)

    # Quy tắc Thể/Dụng chuẩn Mai Hoa: hào động ở quẻ nào thì quẻ đó là Dụng, quẻ còn lại là Thể.
    if moving_line <= 3:
        dung_side, dung_trigram = "lower", lower
        the_side, the_trigram = "upper", upper
    else:
        dung_side, dung_trigram = "upper", upper
        the_side, the_trigram = "lower", lower

    the_el = TRIGRAM_ELEMENT[the_trigram]
    dung_el = TRIGRAM_ELEMENT[dung_trigram]
    rel = _evaluate_the_dung(the_el, dung_el)

    chanh = hexagram_info(chanh_bin)
    ho = hexagram_info(ho_bin)
    bien = hexagram_info(bien_bin)

    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "moment_iso": moment_iso,
        "timezone": timezone,
        "ganzhi": {
            "year": state.ganzhi.year,
            "month": state.ganzhi.month,
            "day": state.ganzhi.day,
            "hour": state.ganzhi.hour,
        },
        "lunar_date": state.almanac.lunar_date,
        "inputs": raw,
        "moving_line": moving_line,
        "chanh": chanh,
        "ho": ho,
        "bien": bien,
        "the": {
            "side": the_side,
            "trigram": the_trigram,
            "element": the_el,
            "plain_dual": ngu_hanh_plain_pair(the_el),
        },
        "dung": {
            "side": dung_side,
            "trigram": dung_trigram,
            "element": dung_el,
            "plain_dual": ngu_hanh_plain_pair(dung_el),
        },
        "the_dung_relation": rel,
        "plain_summary_vi": (
            f"Quẻ giờ {chanh['name_vi']} (hỗ {ho['name_vi']}, biến {bien['name_vi']}, "
            f"hào động {moving_line}): {rel['summary_vi']}"
        ),
        "framing_note_vi": (
            "Đọc đồng dạng cấu trúc quẻ giờ theo Mai Hoa Dịch Số — không đoán trước sự cố, "
            "không thay thế quyết định thực tế."
        ),
    }


def cast_mai_hoa_day_hours(date_iso: str, *, timezone: str = "Asia/Ho_Chi_Minh") -> list[dict[str, Any]]:
    """Lập trọn 12 quẻ Mai Hoa cho 12 canh giờ (Tý → Hợi) của ngày `YYYY-MM-DD`."""
    d_str = str(date_iso or "").strip()
    if not _DATE_RE.fullmatch(d_str):
        raise ValueError("Ngày phải đúng định dạng YYYY-MM-DD.")
    datetime.strptime(d_str, "%Y-%m-%d")
    results: list[dict[str, Any]] = []
    for chi, hhmmss in _CANH_GIO_MAU:
        entry = cast_mai_hoa_hourly(f"{d_str}T{hhmmss}", timezone=timezone)
        results.append({"hour_branch": chi, **entry})
    return results
