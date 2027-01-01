"""Cầu nối Vòng 3 (`decisions/0055`): Hình tượng Mùa Bát Tự × Chu Dịch × Đông Y.

Đồng bộ trọn `10×12=120` tổ hợp (`ADR-0053`/`0054`) với:
1. **Chu Dịch — 12 Quẻ Tiêu Tức** (*Kinh Dịch*, phạm vi công cộng): nhịp tăng giảm âm dương theo tháng.
2. **Đông Y — nhịp sinh hoạt 4 mùa** (*Hoàng Đế Nội Kinh · Tứ Khí Điều Thần Đại Luận*, phạm vi công cộng):
   chỉ gợi ý thói quen ăn–ngủ–nghỉ thường ngày, **KHÔNG chẩn đoán hay tuyên bố chữa bệnh**.

Thuần tất định (0-LLM), không đoán vận hay xếp hạng hơn–kém (`ADR-0037`).
"""
from __future__ import annotations

import unicodedata
from typing import Any

from .constants import HEAVENLY_STEMS
from .seasonal_imagery import get_seasonal_imagery

# Ánh xạ 12 chi tháng sang 12 Quẻ Tiêu Tức kinh điển (khớp NGUYET_LENH_TABLE)
TWELVE_TIEU_TUC_BY_BRANCH: dict[str, dict[str, Any]] = {
    "Tý": {
        "lunar_month": 11,
        "hex_number": 24,
        "short_name": "Phục",
        "full_name_vi": "Địa Lôi Phục",
        "symbol": "䷗",
        "yang_lines": 1,
        "yin_lines": 5,
        "lesson_vi": "Một mầm sáng vừa quay lại trong mùa tĩnh — giữ nhịp nhỏ đều, tránh nôn nóng.",
    },
    "Sửu": {
        "lunar_month": 12,
        "hex_number": 19,
        "short_name": "Lâm",
        "full_name_vi": "Địa Trạch Lâm",
        "symbol": "䷒",
        "yang_lines": 2,
        "yin_lines": 4,
        "lesson_vi": "Khí ấm bắt đầu tiến lên — gần gũi, nâng đỡ nền tảng cũ trước khi mở rộng.",
    },
    "Dần": {
        "lunar_month": 1,
        "hex_number": 11,
        "short_name": "Thái",
        "full_name_vi": "Địa Thiên Thái",
        "symbol": "䷊",
        "yang_lines": 3,
        "yin_lines": 3,
        "lesson_vi": "Trên dưới giao hòa cân bằng — thuận nhịp khởi sự gọn gàng và phối hợp êm.",
    },
    "Mão": {
        "lunar_month": 2,
        "hex_number": 34,
        "short_name": "Đại Tráng",
        "full_name_vi": "Lôi Thiên Đại Tráng",
        "symbol": "䷡",
        "yang_lines": 4,
        "yin_lines": 2,
        "lesson_vi": "Sức bật mạnh dần — dùng sức đúng khuôn khổ và chừa đường lùi mềm.",
    },
    "Thìn": {
        "lunar_month": 3,
        "hex_number": 43,
        "short_name": "Quải",
        "full_name_vi": "Trạch Thiên Quải",
        "symbol": "䷪",
        "yang_lines": 5,
        "yin_lines": 1,
        "lesson_vi": "Khí dương sắp đầy — giải quyết dứt điểm việc tồn nhưng vẫn giữ lời nói ôn hòa.",
    },
    "Tỵ": {
        "lunar_month": 4,
        "hex_number": 1,
        "short_name": "Càn",
        "full_name_vi": "Thuần Càn",
        "symbol": "䷀",
        "yang_lines": 6,
        "yin_lines": 0,
        "lesson_vi": "Năng lượng vươn trọn vẹn — hành động bền bỉ, đi kèm tự nhắc giữ khoảng dừng.",
    },
    "Ngọ": {
        "lunar_month": 5,
        "hex_number": 44,
        "short_name": "Cấu",
        "full_name_vi": "Thiên Phong Cấu",
        "symbol": "䷫",
        "yang_lines": 5,
        "yin_lines": 1,
        "lesson_vi": "Một nét dịu vừa nhen dưới nắng đỉnh — chủ động hạ nhịp sớm để giữ sức bền.",
    },
    "Mùi": {
        "lunar_month": 6,
        "hex_number": 33,
        "short_name": "Độn",
        "full_name_vi": "Thiên Sơn Độn",
        "symbol": "䷠",
        "yang_lines": 4,
        "yin_lines": 2,
        "lesson_vi": "Biết thu gọn đúng lúc — bớt phân tán giúp bảo toàn lõi sức qua tháng oi.",
    },
    "Thân": {
        "lunar_month": 7,
        "hex_number": 12,
        "short_name": "Bĩ",
        "full_name_vi": "Thiên Địa Bĩ",
        "symbol": "䷋",
        "yang_lines": 3,
        "yin_lines": 3,
        "lesson_vi": "Khí ngoài lắng xuống — quay vào sắp xếp lại nội bộ thay vì gồng ép bên ngoài.",
    },
    "Dậu": {
        "lunar_month": 8,
        "hex_number": 20,
        "short_name": "Quan",
        "full_name_vi": "Phong Địa Quan",
        "symbol": "䷓",
        "yang_lines": 2,
        "yin_lines": 4,
        "lesson_vi": "Lúc quan sát sâu và rà soát — nhìn lại nề nếp để gạn bỏ phần thừa.",
    },
    "Tuất": {
        "lunar_month": 9,
        "hex_number": 23,
        "short_name": "Bác",
        "full_name_vi": "Sơn Địa Bác",
        "symbol": "䷖",
        "yang_lines": 1,
        "yin_lines": 5,
        "lesson_vi": "Lớp ngoài rụng bớt để giữ gốc — ưu tiên nền móng vững và nghỉ ngơi đủ.",
    },
    "Hợi": {
        "lunar_month": 10,
        "hex_number": 2,
        "short_name": "Khôn",
        "full_name_vi": "Thuần Khôn",
        "symbol": "䷁",
        "yang_lines": 0,
        "yin_lines": 6,
        "lesson_vi": "Thu liễm trọn vẹn — nuôi dưỡng nội lực trong tĩnh lặng, không vội tranh tiến.",
    },
}

# Quy chiếu nhịp sinh hoạt theo mùa & hành Nhật chủ (Nội Kinh — thuần dưỡng sinh thường ngày)
_SEASON_DONG_Y: dict[str, dict[str, str]] = {
    "xuân": {
        "title_vi": "Phát triển nhẹ nhàng theo mùa Xuân",
        "organ_ref_vi": "Can (quy chiếu văn hóa hành Mộc)",
        "routine_vi": "Ngủ đêm vừa đủ, dậy sớm vận động thoáng vai ngực, giữ tâm thế thư giãn tránh cáu gắt.",
    },
    "hạ": {
        "title_vi": "Điều nhiệt và giữ nước theo mùa Hạ",
        "organ_ref_vi": "Tâm (quy chiếu văn hóa hành Hỏa)",
        "routine_vi": "Chợp mắt trưa ngắn, uống đủ nước ấm mát đều, giảm gắng sức giữa khung trưa nắng gắt.",
    },
    "thu": {
        "title_vi": "Thu gọn và giữ ẩm đường thở theo mùa Thu",
        "organ_ref_vi": "Phế (quy chiếu văn hóa hành Kim)",
        "routine_vi": "Ngủ sớm hơn mùa hè, hít thở chậm nơi thoáng gió, ưu tiên món mềm ấm chống khô hanh.",
    },
    "đông": {
        "title_vi": "Tích trữ và giữ ấm theo mùa Đông",
        "organ_ref_vi": "Thận (quy chiếu văn hóa hành Thủy)",
        "routine_vi": "Ngủ sớm dậy muộn hơn lúc sáng rét, giữ ấm cổ – lưng – chân và tránh thức khuya kéo dài.",
    },
}

_ELEMENT_HABIT_NOTE: dict[str, str] = {
    "mộc": "giữ nhịp giãn cơ và khoảng thoáng sáng tạo mỗi ngày",
    "hỏa": "để ý nhịp tim, nghỉ xen kẽ khi nói chuyện hoặc tập trung lâu",
    "thổ": "ăn đúng giờ, nhai chậm và giữ lịch sinh hoạt ổn định",
    "kim": "sắp xếp phòng ốc gọn sạch và tập thở đều sâu",
    "thủy": "giữ giấc ngủ đêm liền mạch và uống nước từng ngụm nhỏ đều",
}

_MONTH_ORDER = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")


def _clean_nfc(val: str) -> str:
    return unicodedata.normalize("NFC", str(val or "")).strip()


def get_seasonal_bridge(day_stem: str, month_branch: str) -> dict[str, Any]:
    """Trả về gói liên thông 3 môn: Bát Tự (tự nhiên + hiện đại) × Chu Dịch × Đông Y."""
    stem = _clean_nfc(day_stem)
    branch = _clean_nfc(month_branch)
    base = get_seasonal_imagery(stem, branch)
    hex_info = dict(TWELVE_TIEU_TUC_BY_BRANCH[branch])
    dy_season = _SEASON_DONG_Y[base["season_group"]]
    el_habit = _ELEMENT_HABIT_NOTE[base["day_element"]]

    lesson_inline = hex_info["lesson_vi"].rstrip(".")
    lesson_inline = lesson_inline[0].lower() + lesson_inline[1:] if lesson_inline else ""
    tong_hop = (
        f"{base['title_vi']}; theo Chu Dịch ứng nhịp quẻ {hex_info['full_name_vi']} "
        f"({lesson_inline}); về nếp sống gợi ý {el_habit}."
    )

    return {
        "day_stem": stem,
        "month_branch": branch,
        "day_element": base["day_element"],
        "season_group": base["season_group"],
        "bat_tu_imagery": {
            "title_vi": base["title_vi"],
            "scene_vi": base["scene_vi"],
            "tuong_doi_song_hien_dai": base["tuong_doi_song_hien_dai"],
            "co_che_can_bang_vi": base["co_che_can_bang_vi"],
        },
        "chu_dich": hex_info,
        "dong_y_nhip_song": {
            "title_vi": dy_season["title_vi"],
            "organ_ref_vi": dy_season["organ_ref_vi"],
            "routine_vi": dy_season["routine_vi"],
            "element_habit_vi": f"Thói quen hỗ trợ nhóm {base['day_element'].capitalize()}: {el_habit}.",
            "medical_guard_vi": (
                "Chỉ là gợi ý nhịp sinh hoạt dưỡng sinh truyền thống — "
                "không thay thế tư vấn, chẩn đoán hay điều trị y khoa."
            ),
        },
        "tong_hop_vong_3_vi": tong_hop,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "sources_tier3": [
            "Kinh Dịch — 12 Quẻ Tiêu Tức (phạm vi công cộng)",
            "Hoàng Đế Nội Kinh · Tứ Khí Điều Thần Đại Luận (phạm vi công cộng)",
            "Cùng Thông Bảo Giám & Trích Thiên Tủy (phạm vi công cộng)",
        ],
    }


def list_all_seasonal_bridges() -> list[dict[str, Any]]:
    """Xuất trọn bộ 120 cầu nối liên thông 3 môn."""
    return [
        get_seasonal_bridge(stem, branch)
        for stem in HEAVENLY_STEMS
        for branch in _MONTH_ORDER
    ]


__all__ = [
    "TWELVE_TIEU_TUC_BY_BRANCH",
    "get_seasonal_bridge",
    "list_all_seasonal_bridges",
]
