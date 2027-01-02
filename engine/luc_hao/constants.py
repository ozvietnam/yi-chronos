"""All data tables used across the Lục Hào package.

Pure data — no logic. Importing this module is cheap.
"""

from __future__ import annotations

import unicodedata


EARTHLY_BRANCHES = (
    "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
    "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
)

BRANCH_ELEMENT = {
    "Tý": "thủy",
    "Sửu": "thổ",
    "Dần": "mộc",
    "Mão": "mộc",
    "Thìn": "thổ",
    "Tỵ": "hỏa",
    "Ngọ": "hỏa",
    "Mùi": "thổ",
    "Thân": "kim",
    "Dậu": "kim",
    "Tuất": "thổ",
    "Hợi": "thủy",
}

TRIGRAM_BY_NUMBER = {
    1: ("Càn", "kim"),
    2: ("Đoài", "kim"),
    3: ("Ly", "hỏa"),
    4: ("Chấn", "mộc"),
    5: ("Tốn", "mộc"),
    6: ("Khảm", "thủy"),
    7: ("Cấn", "thổ"),
    8: ("Khôn", "thổ"),
}

TRIGRAM_ROLE_MAP = {
    "Càn": "chủ động dẫn hướng",
    "Đoài": "duyệt hòa và đối thoại",
    "Ly": "minh định và làm rõ",
    "Chấn": "khởi động và bứt tốc",
    "Tốn": "thẩm thấu và nhập cục",
    "Khảm": "vượt hiểm và quản trị rủi ro",
    "Cấn": "dừng đúng lúc, chặn sai số",
    "Khôn": "nâng đỡ và dưỡng nền",
}

PAIR_DYNAMICS_MAP = {
    ("Chấn", "Tốn"): "thunder_wind",
    ("Tốn", "Chấn"): "thunder_wind",
    ("Khảm", "Ly"): "water_fire",
    ("Ly", "Khảm"): "water_fire",
    ("Cấn", "Đoài"): "mountain_lake",
    ("Đoài", "Cấn"): "mountain_lake",
}

VIRTUE_ANCHOR_HEXAGRAMS = {
    "Lý": "Nền của Đức: giữ chuẩn mực và trật tự hành xử.",
    "Khiêm": "Cán của Đức: hạ mình đúng lúc để giữ vận bền.",
    "Phục": "Gốc của Đức: quay về nền tảng và tự chỉnh.",
    "Hằng": "Bền của Đức: duy trì nhịp đều, không dao động cực đoan.",
    "Tổn": "Sửa của Đức: bớt đúng chỗ để giữ cốt lõi.",
    "Ích": "Khoan của Đức: tăng trưởng có lợi cho toàn cục.",
    "Khốn": "Xét của Đức: cùng mà thông, giảm oán trách.",
    "Tỉnh": "Nơi của Đức: nuôi dưỡng nguồn gốc tại chỗ.",
    "Tốn": "Pháp của Đức: thẩm thấu, kín đáo và linh hoạt.",
}

ELEMENT_GENERATES = {
    "mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc",
}
ELEMENT_CONTROLS = {
    "mộc": "thổ", "thổ": "thủy", "thủy": "hỏa", "hỏa": "kim", "kim": "mộc",
}

RELATION_BY_ELEMENT = {
    "same": "Huynh Đệ",
    "generated_by_day": "Tử Tôn",
    "generates_day": "Phụ Mẫu",
    "controlled_by_day": "Thê Tài",
    "controls_day": "Quan Quỷ",
}

QUESTION_DOMAIN_RELATION_MAP = [
    (("tiền", "tien", "hợp đồng", "hop dong", "lương", "luong", "doanh thu", "chi phí", "chi phi"), "Thê Tài"),
    (
        (
            "công việc",
            "cong viec",
            "sự nghiệp",
            "su nghiep",
            "chức",
            "chuc",
            "kiện",
            "kien",
            "pháp lý",
            "phap ly",
            "dự án",
            "du an",
        ),
        "Quan Quỷ",
    ),
    (("sức khỏe", "suc khoe", "bệnh", "benh", "đau", "dau", "điều trị", "dieu tri"), "Quan Quỷ"),
    (("gia đình", "gia dinh", "nhà", "nha", "cha mẹ", "cha me", "hôn nhân", "hon nhan"), "Phụ Mẫu"),
    (("con cái", "con cai", "vui", "du lịch", "du lich", "an nhàn", "an nhan"), "Tử Tôn"),
]

CLASH_BRANCH = {
    "Tý": "Ngọ", "Sửu": "Mùi", "Dần": "Thân", "Mão": "Dậu",
    "Thìn": "Tuất", "Tỵ": "Hợi", "Ngọ": "Tý", "Mùi": "Sửu",
    "Thân": "Dần", "Dậu": "Mão", "Tuất": "Thìn", "Hợi": "Tỵ",
}

HARMONY_BRANCH = {
    "Tý": "Sửu", "Sửu": "Tý", "Dần": "Hợi", "Mão": "Tuất",
    "Thìn": "Dậu", "Tỵ": "Thân", "Ngọ": "Mùi", "Mùi": "Ngọ",
    "Thân": "Tỵ", "Dậu": "Thìn", "Tuất": "Mão", "Hợi": "Dần",
}

# Fixed cyclic order of Six Beasts (Lục Thú) from hào 1 (Sơ hào) to hào 6 (Thượng hào)
# per classical Lục Hào sources (Tăng San Bốc Dịch, Bốc Phệ Chính Tông, Hỏa Châu Lâm).
SIX_BEASTS: tuple[str, ...] = (
    "Thanh Long",
    "Chu Tước",
    "Câu Trần",
    "Đằng Xà",
    "Bạch Hổ",
    "Huyền Vũ",
)

# Starting index in SIX_BEASTS for hào 1 by day Heavenly Stem (Nhật Thần Thiên Can).
SIX_BEAST_START_BY_STEM: dict[str, int] = {
    "Giáp": 0, "Ất": 0,    # Thanh Long
    "Bính": 1, "Đinh": 1,  # Chu Tước
    "Mậu": 2,              # Câu Trần
    "Kỷ": 3,               # Đằng Xà
    "Canh": 4, "Tân": 4,   # Bạch Hổ
    "Nhâm": 5, "Quý": 5,   # Huyền Vũ
}

TIMING_FUNNEL_MATRIX_V2 = (
    {"trigger_type": "moving_to_harmony", "label_vi": "Hào động gặp Hợp", "condition": "dung_than_moving", "priority": 1},
    {"trigger_type": "static_to_clash", "label_vi": "Hào tĩnh gặp Xung", "condition": "dung_than_static", "priority": 1},
    {"trigger_type": "void_release", "label_vi": "Xuất Không (điền thực)", "condition": "dung_than_void", "priority": 1},
    {"trigger_type": "void_clash_activation", "label_vi": "Xung thực khi Tuần Không", "condition": "dung_than_void", "priority": 2},
    {"trigger_type": "break_recovery_by_harmony", "label_vi": "Gỡ phá bằng Hợp", "condition": "month_or_day_break", "priority": 2},
    {"trigger_type": "mai_hoa_formula", "label_vi": "Số thành quẻ Mai Hoa", "condition": "fallback_formula", "priority": 3},
)

VOID_BRANCHES_BY_DAY_STEM = {
    "Giáp": ("Tuất", "Hợi"),
    "Ất": ("Tuất", "Hợi"),
    "Bính": ("Thân", "Dậu"),
    "Đinh": ("Thân", "Dậu"),
    "Mậu": ("Ngọ", "Mùi"),
    "Kỷ": ("Ngọ", "Mùi"),
    "Canh": ("Thìn", "Tỵ"),
    "Tân": ("Thìn", "Tỵ"),
    "Nhâm": ("Dần", "Mão"),
    "Quý": ("Dần", "Mão"),
}

_STEM_INDEX = {
    "Giáp": 0, "Ất": 1, "Bính": 2, "Đinh": 3, "Mậu": 4,
    "Kỷ": 5, "Canh": 6, "Tân": 7, "Nhâm": 8, "Quý": 9,
}

_STEM_NORM_MAP: dict[str, str] = {
    unicodedata.normalize("NFC", s).casefold(): s for s in _STEM_INDEX
}
_BRANCH_NORM_MAP: dict[str, str] = {
    unicodedata.normalize("NFC", b).casefold(): b for b in EARTHLY_BRANCHES
}
_BRANCH_NORM_MAP["tị"] = "Tỵ"


def _norm_stem(raw: str) -> str:
    if not isinstance(raw, str):
        return raw
    return _STEM_NORM_MAP.get(unicodedata.normalize("NFC", raw).strip().casefold(), raw)


def _norm_branch(raw: str) -> str:
    if not isinstance(raw, str):
        return raw
    return _BRANCH_NORM_MAP.get(unicodedata.normalize("NFC", raw).strip().casefold(), raw)


def void_branches_for_day_pillar(day_stem: str, day_branch: str) -> tuple[str, str]:
    """Tuần Không (旬空 / 空亡) đúng chuẩn 60 Hoa Giáp theo 6 tuần Giáp.

    Mỗi tuần 10 ngày thiếu đúng 2 Địa Chi: `(chi_dau_tuan + 10) % 12` và `(chi_dau_tuan + 11) % 12`
    với `chi_dau_tuan = (chi_idx - can_idx) % 12`.
    (Bảng cũ chỉ tra theo Thiên Can nên chỉ khớp 10/60 ngày và thiếu hẳn Tuần Không Tý–Sửu.)
    """
    day_stem = _norm_stem(day_stem)
    day_branch = _norm_branch(day_branch)
    if day_stem not in _STEM_INDEX or day_branch not in EARTHLY_BRANCHES:
        return VOID_BRANCHES_BY_DAY_STEM.get(day_stem, ())
    xun_head_branch = (EARTHLY_BRANCHES.index(day_branch) - _STEM_INDEX[day_stem]) % 12
    return (
        EARTHLY_BRANCHES[(xun_head_branch + 10) % 12],
        EARTHLY_BRANCHES[(xun_head_branch + 11) % 12],
    )


def six_beasts_for_day_stem(day_stem: str | None) -> list[str]:
    """Khởi Lục Thú từ hào 1 (Sơ hào) lên hào 6 (Thượng hào) theo Nhật Thần Thiên Can.

    Trả về `[]` an toàn nếu không có hoặc không nhận diện được Thiên Can ngày.
    """
    if not day_stem:
        return []
    start_idx = SIX_BEAST_START_BY_STEM.get(_norm_stem(day_stem))
    if start_idx is None:
        return []
    return [SIX_BEASTS[(start_idx + offset) % 6] for offset in range(6)]
