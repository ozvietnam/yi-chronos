"""Constants for Bát Tự / Tứ Trụ engine.

Sources:
- 10 Thiên can + 12 Địa chi: canonical (周易, 滴天髓).
- Element mapping: 五行 standard.
- Thập thần rules: 子平真詮 / 三命通會.

Convention: All names in Vietnamese unless otherwise noted.
"""

from __future__ import annotations


# 10 Thiên Can (heavenly stems)
HEAVENLY_STEMS: tuple[str, ...] = (
    "Giáp", "Ất", "Bính", "Đinh", "Mậu",
    "Kỷ", "Canh", "Tân", "Nhâm", "Quý",
)

# 12 Địa Chi (earthly branches)
EARTHLY_BRANCHES: tuple[str, ...] = (
    "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
    "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
)

# Stem → element + polarity (yang/yin)
STEM_ELEMENT: dict[str, str] = {
    "Giáp": "mộc", "Ất": "mộc",
    "Bính": "hỏa", "Đinh": "hỏa",
    "Mậu": "thổ", "Kỷ": "thổ",
    "Canh": "kim", "Tân": "kim",
    "Nhâm": "thủy", "Quý": "thủy",
}

STEM_POLARITY: dict[str, str] = {
    "Giáp": "dương", "Ất": "âm",
    "Bính": "dương", "Đinh": "âm",
    "Mậu": "dương", "Kỷ": "âm",
    "Canh": "dương", "Tân": "âm",
    "Nhâm": "dương", "Quý": "âm",
}

# Branch → primary element
BRANCH_ELEMENT: dict[str, str] = {
    "Tý": "thủy", "Sửu": "thổ",
    "Dần": "mộc", "Mão": "mộc",
    "Thìn": "thổ", "Tỵ": "hỏa",
    "Ngọ": "hỏa", "Mùi": "thổ",
    "Thân": "kim", "Dậu": "kim",
    "Tuất": "thổ", "Hợi": "thủy",
}

BRANCH_POLARITY: dict[str, str] = {
    "Tý": "dương", "Sửu": "âm",
    "Dần": "dương", "Mão": "âm",
    "Thìn": "dương", "Tỵ": "âm",
    "Ngọ": "dương", "Mùi": "âm",
    "Thân": "dương", "Dậu": "âm",
    "Tuất": "dương", "Hợi": "âm",
}

# 12 Địa chi tàng can (hidden stems within each branch).
# Each branch contains 1-3 stems (本氣 / 中氣 / 餘氣). For now use the primary set.
# Source: 子平真詮 standard chart.
BRANCH_HIDDEN_STEMS: dict[str, tuple[str, ...]] = {
    "Tý":  ("Quý",),
    "Sửu": ("Kỷ", "Quý", "Tân"),
    "Dần": ("Giáp", "Bính", "Mậu"),
    "Mão": ("Ất",),
    "Thìn": ("Mậu", "Ất", "Quý"),
    "Tỵ":  ("Bính", "Mậu", "Canh"),
    "Ngọ": ("Đinh", "Kỷ"),
    "Mùi": ("Kỷ", "Đinh", "Ất"),
    "Thân": ("Canh", "Nhâm", "Mậu"),
    "Dậu": ("Tân",),
    "Tuất": ("Mậu", "Tân", "Đinh"),
    "Hợi": ("Nhâm", "Giáp"),
}

# 5 elements
FIVE_ELEMENTS: tuple[str, ...] = ("kim", "mộc", "thủy", "hỏa", "thổ")

# Sinh (生 generates) — A 生 B means A nourishes B.
ELEMENT_GENERATES: dict[str, str] = {
    "mộc": "hỏa",
    "hỏa": "thổ",
    "thổ": "kim",
    "kim": "thủy",
    "thủy": "mộc",
}

# Khắc (尅 controls) — A 尅 B means A dominates B.
ELEMENT_CONTROLS: dict[str, str] = {
    "mộc": "thổ",
    "thổ": "thủy",
    "thủy": "hỏa",
    "hỏa": "kim",
    "kim": "mộc",
}


# Thập Thần (10 Gods) — relations from Day Master (日干) to another stem.
#
# Rule:
#   - Same element + same polarity   → Tỷ Kiên (比肩)
#   - Same element + opposite polarity → Kiếp Tài (劫財)
#   - Day generates target + same polarity → Thực Thần (食神)
#   - Day generates target + opposite     → Thương Quan (傷官)
#   - Day controls target + same polarity → Thiên Tài (偏財)
#   - Day controls target + opposite     → Chính Tài (正財)
#   - Target controls Day + same polarity → Thất Sát (七殺)
#   - Target controls Day + opposite     → Chính Quan (正官)
#   - Target generates Day + same polarity → Thiên Ấn (偏印) [aka Kiêu Thần]
#   - Target generates Day + opposite     → Chính Ấn (正印)

THAP_THAN_NAMES: tuple[str, ...] = (
    "Tỷ Kiên",
    "Kiếp Tài",
    "Thực Thần",
    "Thương Quan",
    "Thiên Tài",
    "Chính Tài",
    "Thất Sát",
    "Chính Quan",
    "Thiên Ấn",
    "Chính Ấn",
)

THAP_THAN_SHORT: dict[str, str] = {
    "Tỷ Kiên": "比",
    "Kiếp Tài": "劫",
    "Thực Thần": "食",
    "Thương Quan": "傷",
    "Thiên Tài": "偏財",
    "Chính Tài": "正財",
    "Thất Sát": "七殺",
    "Chính Quan": "正官",
    "Thiên Ấn": "偏印",
    "Chính Ấn": "正印",
}

# Short character meaning for UX labels.
THAP_THAN_MEANING: dict[str, str] = {
    "Tỷ Kiên":   "Anh em ngang vai, đồng nghiệp, cạnh tranh trực diện",
    "Kiếp Tài":  "Cạnh tranh, chia sẻ nguồn lực, cần giữ ranh giới tài chính",
    "Thực Thần": "Tài năng sáng tạo, hưởng thụ, nuôi dưỡng",
    "Thương Quan": "Phá cách, phản biện, tài năng vượt khuôn khổ",
    "Thiên Tài":  "Cơ hội tài chính linh hoạt, nguồn thu biến động",
    "Chính Tài":  "Tài chính ổn định, lương cứng, vợ chính (Nam)",
    "Thất Sát":   "Chịu áp lực lớn, quyết đoán, xử lý thử thách mạnh",
    "Chính Quan": "Kỷ luật, vai trò chuẩn mực, chồng (Nữ)",
    "Thiên Ấn":  "Trí tuệ phi truyền thống, góc nhìn riêng, hỗ trợ gián tiếp",
    "Chính Ấn":  "Mẹ ruột, học vấn chính quy, nguồn nâng đỡ bền",
}


# Pillar position labels
PILLAR_NAMES: tuple[str, ...] = ("year", "month", "day", "hour")
PILLAR_NAMES_VI: dict[str, str] = {
    "year": "Trụ Năm",
    "month": "Trụ Tháng",
    "day": "Trụ Ngày",
    "hour": "Trụ Giờ",
}

# Bốn trụ ứng với ai, thời nào của đời người: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 149. Sách không chia tuổi
# (bản cũ của tệp này ghi 0–15, 16–30, 31–45, 46+ mà không có nguồn). Tr. 454 chép «phương pháp cổ», xếp trụ tháng
# là cha mẹ; hai chỗ của cùng một cuốn sách nói khác nhau nên nhãn ghi cả hai.
PILLAR_DOMAIN: dict[str, str] = {
    "year": "Cung tổ tiên, cha mẹ · thời niên thiếu",
    "month": "Cung anh chị em (phép cổ: cha mẹ) · thời trung niên",
    "day": "Mình; chi ngày là cung vợ, chồng · thời trung niên",
    "hour": "Cung con cái · tuổi già",
}
PILLAR_DOMAIN_NGUON: dict = {
    "cau": "trụ năm là cung tổ tiên, cha mẹ; trụ tháng là cung anh chị em; trụ ngày là mình, chi ngày là vợ "
           "(chi ngày của nữ là cung chồng); trụ giờ là con cái",
    "trang": 149,
    # Bản chữ máy đọc ghi «niên thiểu»; ảnh trang in «niên thiếu».
    "cau_thoi": "Ngoài ra trụ năm còn chủ về thời niên thiếu, trụ tháng, trụ ngày chủ thời trung niên, trụ giờ chỉ về tuổi già.",
    "trang_thoi": 149,
    "cau_phep_co": "trụ năm là tổ tiên, trụ tháng là cha mẹ, trụ ngày là mình và vợ, trụ giờ là con cái",
    "trang_phep_co": 454,
}
