"""Thấu kính Cái Tôi & Lợi ích theo năm xem và 4 nhóm tuổi × 2 giới tính (`decisions/0060`).

Mục tiêu:
- 0đ LLM, tất định, `< 1ms`: đưa thẳng điều sát sườn nhất với cuộc đời người đọc lên mặt tiền 3–5 giây đầu.
- Khớp hợp đồng `useLifeStageGenderLens.js`: `chung` (`< 18` hoặc thiếu tuổi), `khoi_lap` (`18–25`),
  `but_pha` (`26–39`), `giu_co_nghiep` (`40–55`), `an_hoa` (`56+`, `tu_dong_phong_chu = True`).
- Khóa cứng câu sách lệch giới tính / lệch lứa tuổi / từ đầy tớ phong kiến bằng cả kiểm tra nguyên câu
  (`khop_gioi_va_tuoi_0060`) lẫn lọc theo mệnh đề (`loc_cau_theo_gioi_tuoi_0060`) để giữ nguyên phần
  diễn giải chung và đồng thuận nhiều phái (`dong_dang`).
"""
from __future__ import annotations

import math
import re
import unicodedata

from engine.tu_vi._gender import norm_gender

NAM_XEM_MAC_DINH = 2027

_CAN_VI = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_CHI_VI = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_CHI_IDX: dict[str, int] = {
    "ty": 0, "suu": 1, "dan": 2, "mao": 3, "thin": 4, "ti": 5,
    "ngo": 6, "mui": 7, "than": 8, "dau": 9, "tuat": 10, "hoi": 11,
}


def _can_chi_nam(nam_xem: int) -> tuple[str, int]:
    """Trả về (tên Can Chi năm, chỉ số chi 0..11), vd 2027 -> ('Đinh Mùi', 7)."""
    n = int(nam_xem)
    return f"{_CAN_VI[(n - 4) % 10]} {_CHI_VI[(n - 4) % 12]}", (n - 4) % 12


# Bóc các cụm trung tính trước khi quét lệch giới để không loại nhầm câu nói chung cho cả hai giới.
_CUM_TRUNG_TINH = re.compile(
    r"(?:bất\s+kể|dù|kể\s+cả|cả)\s+(?:nam\s+mệnh\s+hay\s+nữ\s+mệnh|nữ\s+mệnh\s+hay\s+nam\s+mệnh|nam\s+hay\s+nữ|nữ\s+hay\s+nam)|"
    r"vợ\s*/\s*chồng|vợ\s*chồng|vợ\s*chổng|vợ\s*,\s*chồng|chồng\s*vợ|"
    r"con\s+(?:trai|gái)|anh\s+(?:em\s+)?trai|chị\s+em\s+gái|"
    r"nam\s+nữ|nam\s+hay\s+nữ|trai\s+gái|cha\s+mẹ|bố\s+mẹ|ông\s+bà|một\s+trai\s*,\s*một\s+gái|"
    r"(?:người\s+thân|bạn\s+bè|con\s+cái|cộng\s+sự|đồng\s+nghiệp|cấp\s+trên|đối\s+tác|họ\s+hàng)\s+phái\s+(?:nữ|nam)",
    re.I,
)

# Cụm so sánh/tham chiếu hoàn toàn hợp lệ trên hồ sơ Nữ dù có từ "đàn ông" hoặc "vợ hiền".
_CUM_NU_HOP_LE = re.compile(
    r"(?:không\s+dựa\s+vào|chỗ\s+dựa\s+của\s+người|quán\s+xuyến\s+hơn\s+cả|giỏi\s+hơn\s+cả|ngang\s+ngửa)\s+đàn\s+ông(?:\s+của\s+mình)?|"
    r"(?:là\s+mẫu|làm\s+mẫu|làm\s+người)\s+(?:người\s+)?vợ\s+hiền",
    re.I,
)

# Câu nói riêng cho NỮ — cấm xuất hiện trên hồ sơ NAM.
_LECH_TREN_NAM = re.compile(
    r"\b(?:nữ\s*mệnh|mệnh\s*nữ|nữ\s+nhân|nữ\s+số|phái\s+nữ|với\s+nữ\s+giới|phụ\s+nữ|đàn\s+bà|"
    r"phận\s+nữ|đời\s+nữ|nữ\s+có\s+bộ|đặc\s+biệt\s+(?:là\s+đối\s+với\s+)?(?:phái\s+)?nữ|"
    r"vượng\s+phu|ích\s+tử|khắc\s+phu|hình\s+phu|tái\s+giá|lấy\s+chồng|xuất\s+giá|"
    r"nhà\s+chồng|mẹ\s+chồng|bố\s+chồng|thê\s+thiếp|"
    r"chồng\s+(?:nên|lớn|ít|đứng\s+tuổi|tài\s+giỏi|giàu|sang|hiền)|"
    r"gái\s+lấy\s+(?:được\s+)?chồng|bầu\s+bí|sinh\s+nở|thai\s+sản|tiền\s+mãn\s+kinh|mãn\s+kinh)\b",
    re.I,
)

# Câu nói riêng cho NAM — cấm xuất hiện trên hồ sơ NỮ.
_LECH_TREN_NU = re.compile(
    r"\b(?:nam\s*mệnh|mệnh\s*nam|nam\s+nhân|nam\s+số|phái\s+nam|với\s+nam\s+giới|đàn\s+ông|"
    r"phận\s+nam|đời\s+nam|lấy\s+vợ|cưới\s+vợ|cuộc\s+đời\s+vợ|"
    r"vợ\s+(?:nên|về|hiền|đẹp|trẻ|có\s+nhan\s+sắc|cả|hai|sau|lẽ|kế)|"
    r"khắc\s+thê|hình\s+thê|tổn\s+thê|hại\s+thê|nhiều\s+vợ|"
    r"nhà\s+vợ|bố\s+vợ|mẹ\s+vợ|trai\s+lấy\s+(?:được\s+)?vợ)\b",
    re.I,
)

# Câu giải thích nguồn gốc từ vựng phong kiến (không phải gán ghép khách là đầy tớ).
_GIAI_THICH_TU_CU = re.compile(
    r"ngày\s+nay\s+không\s+còn\s+khái\s+niệm|từ\s+ngữ\s+phong\s+kiến\s+là|theo\s+nghĩa\s+cổ\s+là",
    re.I,
)

# Cụm phong kiến lỗi thời (tôi tớ / đầy tớ / nô tỳ) trên mặt tiền đời thường.
_PHONG_KIEN_CAM = re.compile(
    r"\b(?:tôi\s+tớ|đầy\s+tớ|người\s+hầu\s+hạ|nô\s+tỳ)\b",
    re.I,
)

# Khóa lệch lứa tuổi theo trẻ em < 18 và 4 nhóm trưởng thành decisions/0060.
_S = r"[\s\-\u2013\u2014]+"

# Miễn trừ đúng các cụm danh từ chỉ thân phận học sinh/con cái, tránh lọt "bỏ học sinh con sớm"
# hay "phụ nữ sinh con một".
_MIEN_TRU_SINH_CON = re.compile(
    rf"\b(?<!bỏ[\s\-\u2013\u2014])(?<!phụ[\s\-\u2013\u2014])"
    rf"(?:học|nam|nữ){_S}sinh{_S}con{_S}(?:nhà|ngoan|một)\b",
    re.I,
)

_LECH_TUOI: dict[str, re.Pattern[str]] = {
    "tre_em": re.compile(
        r"\b(?:"
        rf"hôn{_S}nhân|kết{_S}hôn|ngoại{_S}tình|l[iy]{_S}hôn|l[iy]{_S}dị|l[iy]{_S}thân|"
        rf"cưới{_S}muộn|cưới{_S}sớm|từ{_S}hôn|tảo{_S}hôn|ép{_S}duyên|"
        rf"yên{_S}bề{_S}gia{_S}thất|thành{_S}gia{_S}lập{_S}thất|"
        rf"vợ{_S}ch[ồổ]ng|phu{_S}thê|người{_S}hôn{_S}phối|(?:góa|goá){_S}(?:chồng|vợ)|"
        rf"lấy{_S}vợ|lấy{_S}chồng|đời{_S}vợ|đời{_S}chồng|tái{_S}giá|tái{_S}hôn|bạn{_S}đời|"
        rf"t[ìỳ]{_S}thiếp|thứ{_S}thất|thê{_S}thiếp|vợ{_S}(?:bé|lẽ|cả|hai|nhỏ)|"
        rf"chồng{_S}vũ{_S}phu|khắc{_S}phu|khắc{_S}thê|thất{_S}tiết|"
        rf"nhân{_S}tình|tình{_S}nhân|người{_S}tình|bồ{_S}bịch|bồ{_S}nhí|tiểu{_S}tam|"
        rf"tình{_S}một{_S}đêm|đào{_S}hoa|đa{_S}tình|lăng{_S}nhăng|trăng{_S}hoa|"
        rf"dâm{_S}dật|dâm{_S}loạn|dâm{_S}đãng|dâm{_S}ô|gian{_S}dâm|tư{_S}thông|mại{_S}dâm|hiếp{_S}dâm|"
        rf"sắc{_S}dục|dục{_S}tình|tửu{_S}sắc|xướng{_S}k[ĩỹ]|"
        rf"ân{_S}ái|chăn{_S}gối|phòng{_S}the|tình{_S}dục|chuyện{_S}giường{_S}chiếu|"
        rf"bầu{_S}bí|có{_S}bầu|mang{_S}thai|có{_S}thai|s[ảẩ]y{_S}thai|phá{_S}thai|thai{_S}sản|"
        rf"hiếm{_S}muộn|vô{_S}sinh|sinh{_S}nở|sinh{_S}hạ|đẻ{_S}con|có{_S}con{_S}riêng|"
        rf"sinh{_S}con(?!{_S}số\b)|"
        rf"tự{_S}tử|tự{_S}sát|tự{_S}làm{_S}hại{_S}bản{_S}thân|nghĩ{_S}quẩn|"
        rf"chết{_S}non|chết{_S}yểu|yểu{_S}mệnh|đoản{_S}thọ|"
        rf"vỡ{_S}nợ|phá{_S}sản|nợ{_S}nần|thế{_S}chấp|cờ{_S}bạc|cá{_S}độ|"
        rf"tù{_S}tội|ngồi{_S}tù|hình{_S}ngục|lừa{_S}đảo|mưu{_S}hại|"
        rf"nghỉ{_S}hưu|hưu{_S}trí|về{_S}già|tuổi{_S}già|xế{_S}chiều|xế{_S}bóng|chăm{_S}cháu|"
        rf"con{_S}cháu{_S}sum{_S}vầy|tiền{_S}mãn{_S}kinh|mãn{_S}kinh|"
        rf"hậu{_S}vận|vãn{_S}niên|văn{_S}niên|tuổi{_S}trung{_S}niên"
        r")\b",
        re.I,
    ),
    "khoi_lap": re.compile(
        r"(nghỉ\s+hưu|hưu\s+trí|về\s+già|tuổi\s+già|xế\s+chiều|chăm\s+cháu|"
        r"con\s+cháu\s+sum\s+vầy|sống\s+thọ|trường\s+thọ|lục\s+thập|ngũ\s+thập|"
        r"tiền\s+mãn\s+kinh|mãn\s+kinh|tuổi\s+trung\s+niên|tái\s+hôn|con\s+cái\s+lớn|"
        r"hướng\s+nghiệp\s+cho\s+con|vãn\s+niên|văn\s+niên|tuổi\s+xế\s+bóng)",
        re.I,
    ),
    "but_pha": re.compile(
        r"(còn\s+đi\s+học|ghế\s+nhà\s+trường|tuổi\s+vị\s+thành\s+niên|"
        r"nghỉ\s+hưu|hưu\s+trí|chăm\s+cháu|tuổi\s+lục\s+thập|xế\s+chiều)",
        re.I,
    ),
    "giu_co_nghiep": re.compile(
        r"(còn\s+đi\s+học|ghế\s+nhà\s+trường|tuổi\s+đôi\s+mươi|mới\s+ra\s+trường|"
        r"lần\s+đầu\s+đi\s+làm|những\s+rung\s+động\s+đầu\s+đời|chọn\s+ngành\s+đại\s+học|"
        r"thi\s+đại\s+học)",
        re.I,
    ),
    "an_hoa": re.compile(
        r"(còn\s+đi\s+học|ghế\s+nhà\s+trường|tuổi\s+đôi\s+mươi|mới\s+ra\s+trường|"
        r"lần\s+đầu\s+đi\s+làm|những\s+rung\s+động\s+đầu\s+đời|chọn\s+ngành\s+đại\s+học|"
        r"thi\s+đại\s+học|bầu\s+bí|sinh\s+nở|tuổi\s+lập\s+thân|thanh\s+xuân\s+mới)",
        re.I,
    ),
}

_KHOANG_NHAN: dict[str, tuple[str, str]] = {
    "chung": ("Góc nhìn chung", "Nền tảng bản mệnh"),
    "khoi_lap": ("18–25 tuổi", "Khởi lập"),
    "but_pha": ("26–39 tuổi", "Bứt phá & Dựng nghiệp"),
    "giu_co_nghiep": ("40–55 tuổi", "Giữ cơ nghiệp & Chuyển giao"),
    "an_hoa": ("56+ tuổi", "An hòa & Dưỡng sinh"),
}

_GOI_THEO_TUOI_GIOI: dict[tuple[str, str], dict] = {
    ("khoi_lap", "nam"): {
        "ba_diem_cham": [
            "Năng lực bẩm sinh giúp {x} bật nhanh nhất khi mới ra đời",
            "Hướng học và chọn nghề hợp khí chất thay vì chạy theo số đông",
            "Cách giữ nhịp trong những kết nối và rung động đầu đời",
        ],
        "loi_ich_nam": "Ưu tiên thử sức có chọn lọc trong năm {nam_am} {nam}, gom kỹ năng gốc thay vì dàn trải quá sớm.",
        "nuoc_di_tuan_nay": "Viết ra 1 kỹ năng lõi {x} làm giỏi hơn mức trung bình và dành 3 buổi tối tuần này mài sắc nó.",
        "tieu_de_4_the": {
            "cot_cach": "Năng lực bẩm sinh của bạn",
            "viec_tien": "Hướng nghề & Kỹ năng nên ưu tiên",
            "tinh_cam": "Rung động & Kết nối đầu đời",
            "nam_nay": "Lợi thế năm nay & Chặng 10 năm",
        },
    },
    ("khoi_lap", "nu"): {
        "ba_diem_cham": [
            "Điểm mạnh tự nhiên giúp {x} tự tin tạo dấu ấn riêng",
            "Cân bằng chọn ngành nghề hợp mình trước áp lực so sánh bạn bè",
            "Nhận diện rõ điều {x} cần trong những rung động và kết nối đầu đời",
        ],
        "loi_ich_nam": "Hợp để củng cố nội lực trong năm {nam_am} {nam} và mở rộng môi trường học hỏi an toàn, bền vững.",
        "nuoc_di_tuan_nay": "Dành 30 phút cuối tuần liệt kê 2 môi trường khiến {x} thấy tràn năng lượng để ưu tiên theo đuổi.",
        "tieu_de_4_the": {
            "cot_cach": "Điểm mạnh bẩm sinh của bạn",
            "viec_tien": "Hướng học, nghề & Tự chủ sớm",
            "tinh_cam": "Rung động & Ranh giới cảm xúc",
            "nam_nay": "Lợi thế năm nay & Chặng 10 năm",
        },
    },
    ("but_pha", "nam"): {
        "ba_diem_cham": [
            "Đòn bẩy sự nghiệp và tiền bạc tạo bước nhảy rõ nhất năm {nam}",
            "Điểm dễ cạn pin khi gồng cùng lúc nhiều mục tiêu công việc",
            "Nhịp phối hợp với bạn đời và xây nền gia đình nhỏ vững chắc",
        ],
        "loi_ich_nam": "Thuận cho việc gom sức vào một mũi nhọn tạo dòng tiền đều và giữ kỷ luật nghỉ ngơi trong năm {nam_am} {nam}.",
        "nuoc_di_tuan_nay": "Cắt 1 việc ngốn thời gian nhưng ít giá trị tuần này để dồn giờ vàng cho dự án tạo bước tiến chính.",
        "tieu_de_4_the": {
            "cot_cach": "Bản sắc & Đòn bẩy cá nhân",
            "viec_tien": "Sự nghiệp & Tiền bạc năm {nam}",
            "tinh_cam": "Bạn đời & Gia đình nhỏ",
            "nam_nay": "Chống cạn pin & Trọng tâm 10 năm",
        },
    },
    ("but_pha", "nu"): {
        "ba_diem_cham": [
            "Đòn bẩy nghề nghiệp và tài chính độc lập hợp khí chất của {x} năm {nam}",
            "Cơ chế chống cạn pin khi cân bằng nhiều vai trò trong tuần",
            "Cách giữ nhịp ấm áp với người đồng hành và gia đình nhỏ",
        ],
        "loi_ich_nam": "Hợp để chốt vai trò rõ ràng ở nơi làm việc và thiết lập quỹ dự phòng riêng vững vàng trong năm {nam_am} {nam}.",
        "nuoc_di_tuan_nay": "Khóa cố định 2 buổi tối không việc vặt tuần này để nạp lại sức và làm rõ ưu tiên số 1 quý tới.",
        "tieu_de_4_the": {
            "cot_cach": "Nội lực & Thế mạnh riêng",
            "viec_tien": "Đòn bẩy Sự nghiệp & Tài chính {nam}",
            "tinh_cam": "Bạn đời & Gia đình nhỏ",
            "nam_nay": "Chống cạn pin & Trọng tâm 10 năm",
        },
    },
    ("giu_co_nghiep", "nam"): {
        "ba_diem_cham": [
            "Cách giữ lộc, kiểm soát rủi ro và chọn đúng cộng sự đồng hành",
            "Nhịp gắn kết gia đạo và cách nâng đỡ con cái đúng mức",
            "Dấu hiệu sức khỏe chuyển vận cần chủ động bảo dưỡng sớm",
        ],
        "loi_ich_nam": "Đề cao giữ chắc thành quả đã gây dựng trong năm {nam_am} {nam}, siết rõ thỏa thuận trước khi mở rộng.",
        "nuoc_di_tuan_nay": "Rà lại 1 đầu việc đang phụ thuộc cộng sự và chốt rõ mốc giao nhận bằng văn bản ngay tuần này.",
        "tieu_de_4_the": {
            "cot_cach": "Bản lĩnh & Phong độ hiện tại",
            "viec_tien": "Giữ lộc & Quản trị cộng sự",
            "tinh_cam": "Gia đạo & Định hướng con cái",
            "nam_nay": "Sức khỏe chuyển vận & Chặng 10 năm",
        },
    },
    ("giu_co_nghiep", "nu"): {
        "ba_diem_cham": [
            "Giữ vững tài sản tích lũy và phân quyền khéo cho người đồng hành",
            "Cân bằng vai trò trong gia đạo, lắng nghe con cái đúng độ tuổi",
            "Chăm sóc sức khỏe chuyển vận và giấc ngủ để giữ sự sáng suốt",
        ],
        "loi_ich_nam": "Thích hợp tinh gọn việc ôm đồm trong năm {nam_am} {nam}, giữ nguồn lực bền và chăm nền sức khỏe dài hạn.",
        "nuoc_di_tuan_nay": "Bàn giao 1 việc lặp lại trong nhà hoặc công sở và đặt lịch khám sức khỏe định kỳ ngay tuần này.",
        "tieu_de_4_the": {
            "cot_cach": "Bản lĩnh & Điểm tựa tinh thần",
            "viec_tien": "Giữ lộc & Quản trị cộng sự",
            "tinh_cam": "Gia đạo & Đồng hành cùng con",
            "nam_nay": "Sức khỏe chuyển vận & Chặng 10 năm",
        },
    },
    ("an_hoa", "nam"): {
        "ba_diem_cham": [
            "Nhịp dưỡng sinh theo mùa giúp khí huyết ổn định và ngủ sâu",
            "Niềm vui phúc đức từ con cháu và cách chia sẻ kinh nghiệm nhẹ nhàng",
            "Điểm tựa an tâm cho tài chính và sinh hoạt tuổi an hòa",
        ],
        "loi_ich_nam": "Hợp nhịp chậm rãi trong năm {nam_am} {nam}, ưu tiên sức khỏe đều đặn và giữ không khí gia đình thuận hòa.",
        "nuoc_di_tuan_nay": "Duy trì thói quen đi bộ nhẹ 20 phút buổi sáng và gọi trò chuyện không bàn việc nặng với con cháu.",
        "tieu_de_4_the": {
            "cot_cach": "Khí chất & Điểm tựa an tâm",
            "viec_tien": "An toàn tài chính & Truyền kinh nghiệm",
            "tinh_cam": "Phúc đức gia đình & Con cháu",
            "nam_nay": "Dưỡng sinh {nam} & Chặng 10 năm",
        },
    },
    ("an_hoa", "nu"): {
        "ba_diem_cham": [
            "Dưỡng sinh nhẹ nhàng theo mùa để giữ giấc ngủ êm và tinh thần sáng",
            "Phúc đức sum vầy bên con cháu, giữ sự bình an làm gốc của nhà",
            "Điểm tựa an tâm giúp {x} thong dong tận hưởng nhịp sống hiện tại",
        ],
        "loi_ich_nam": "Thuận cho việc chăm thân tâm đều đặn trong năm {nam_am} {nam}, bớt lo thay chuyện ngoài tầm tay.",
        "nuoc_di_tuan_nay": "Chọn 1 buổi sáng nhẹ trong tuần để nghỉ ngơi trọn vẹn, thưởng trà ấm và giãn gân cốt vừa sức.",
        "tieu_de_4_the": {
            "cot_cach": "Tâm thế & Điểm tựa an tâm",
            "viec_tien": "Quản lý nhẹ & Bình an tuổi an hòa",
            "tinh_cam": "Phúc đức gia đạo & Con cháu",
            "nam_nay": "Dưỡng sinh {nam} & Chặng 10 năm",
        },
    },
}

_TIEU_DE_TRE_EM = {
    "cot_cach": "Năng khiếu & Tính nết nổi bật",
    "viec_tien": "Học tập & Nền tảng",
    "tinh_cam": "Gia đình & Bạn bè",
    "nam_nay": "Nhịp sống & Sức khỏe năm {nam}",
}

_TIEU_DE_CHUNG = {
    "cot_cach": "Tính cách & Điểm mạnh cốt lõi",
    "viec_tien": "Công việc & Tiền bạc",
    "tinh_cam": "Tình cảm & Gia đình",
    "nam_nay": "Trọng tâm năm {nam} & Chặng 10 năm",
}


def nhom_tuoi_0060(tuoi_mu: int | None) -> str:
    """Quy tuổi mụ về khóa chuẩn khớp `useLifeStageGenderLens.js` (`chung | khoi_lap | but_pha | giu_co_nghiep | an_hoa`)."""
    if tuoi_mu is None or isinstance(tuoi_mu, bool) or tuoi_mu < 18:
        return "chung"
    if tuoi_mu <= 25:
        return "khoi_lap"
    if tuoi_mu <= 39:
        return "but_pha"
    if tuoi_mu <= 55:
        return "giu_co_nghiep"
    return "an_hoa"


def _nhip_nam_xem(chi_sinh: str | None, nam_xem: int) -> str:
    """Mô tả ngắn, bình dân về mối nhịp chi sinh với chi năm xem (không hù dọa)."""
    idx = _CHI_IDX.get(str(chi_sinh or "").strip().lower())
    if idx is None:
        return ""
    nam_am, chi_nam = _can_chi_nam(nam_xem)
    if idx == chi_nam:
        return f"Đây là năm tuổi {nam_am}, hợp để rà lại nhịp sống và ưu tiên việc căn cốt."
    if (idx - chi_nam) % 12 == 6:
        return f"Năm {nam_am} mang nhịp đổi mới rõ, nên giữ phương án dự phòng cho quyết định lớn."
    tam_hop = ((idx - chi_nam) % 12) in (4, 8)
    luc_hop = ((idx + chi_nam) % 12) == 1
    if tam_hop or luc_hop:
        return f"Năm {nam_am} tương đối thuận nhịp với tuổi, dễ gặp người cùng hướng phối hợp."
    _TUONG_HINH = {
        (0, 3), (3, 0), (1, 7), (7, 1), (1, 10), (10, 1), (7, 10), (10, 7),
        (2, 5), (5, 2), (2, 8), (8, 2), (5, 8), (8, 5),
    }
    _TUONG_HAI = {
        (0, 7), (7, 0), (1, 6), (6, 1), (2, 5), (5, 2),
        (3, 4), (4, 3), (8, 11), (11, 8), (9, 10), (10, 9),
    }
    if (idx, chi_nam) in _TUONG_HINH or (idx, chi_nam) in _TUONG_HAI:
        return f"Năm {nam_am} nhắc chậm thêm một nhịp khi chốt giấy tờ hoặc cam kết mới."
    return ""


def _parse_birth_year(raw: object) -> int | None:
    if isinstance(raw, bool):
        return None
    if isinstance(raw, (int, float)):
        return int(raw)
    if isinstance(raw, str) and raw.strip().isdigit():
        return int(raw.strip())
    return None


def _la_so_huu_han(val: object) -> bool:
    """True nếu `val` là int/float hữu hạn (không bool, tránh `OverflowError` với int cực lớn)."""
    return (
        isinstance(val, (int, float))
        and not isinstance(val, bool)
        and (not isinstance(val, float) or math.isfinite(val))
    )


def _la_tuoi_tre_em_duong(tuoi_duong: object) -> bool:
    return _la_so_huu_han(tuoi_duong) and 0 <= tuoi_duong < 18


def xac_dinh_thau_kinh(la_so: dict, nam_xem: int = NAM_XEM_MAC_DINH) -> dict:
    """Trả về gói `thau_kinh_0060` cá nhân hóa từ `la_so_input` (0 câu hỏi phụ)."""
    nam_so = int(nam_xem)
    nam_am, _ = _can_chi_nam(nam_so)
    dv = la_so.get("dai_van_hien_tai") or {}
    tuoi_mu_raw = dv.get("age_mu")
    tuoi_mu: int | None = None
    if _la_so_huu_han(tuoi_mu_raw) and tuoi_mu_raw > 0:
        tuoi_mu = int(tuoi_mu_raw)
    else:
        by = _parse_birth_year(la_so.get("birth_year"))
        if by is not None and 1900 <= by <= nam_so:
            tuoi_mu = nam_so - by + 1

    la_tre_em_duong = _la_tuoi_tre_em_duong(la_so.get("tuoi_duong"))
    co_du_lieu_tuoi = tuoi_mu is not None or la_tre_em_duong
    la_tre_em = la_tre_em_duong or (tuoi_mu is not None and tuoi_mu < 18)
    nhom = "chung" if la_tre_em else nhom_tuoi_0060(tuoi_mu)
    g_norm = norm_gender(la_so.get("gender"), default="")
    if g_norm == "nữ":
        gioi, xung_ho, goi_key = "nu", "chị", "nu"
    elif g_norm == "nam":
        gioi, xung_ho, goi_key = "nam", "anh", "nam"
    else:
        gioi, xung_ho, goi_key = "chung", "bạn", "nam"

    nhip = _nhip_nam_xem(la_so.get("chi"), nam_so) if co_du_lieu_tuoi else ""

    if la_tre_em:
        khoang, ten_gd = "Dưới 18 tuổi", "Khởi lập sớm"
        ba_diem = [
            "Thế mạnh bẩm sinh nổi bật giúp bé học nhanh theo đúng tính nết",
            "Nhịp sinh hoạt và sức khỏe nền để lớn khỏe tự nhiên",
            "Cách gia đình đồng hành gợi mở thay vì ép khuôn so sánh",
        ]
        loi_ich = f"Ưu tiên nền sức khỏe, thói quen học tập vui và lắng nghe thế mạnh tự nhiên trong năm {nam_am} {nam_so}."
        nuoc_di = "Cùng gia đình chọn 1 hoạt động khám phá đúng sở thích và giữ giờ ngủ đều mỗi tối."
        tieu_de = {k: v.format(nam=nam_so) for k, v in _TIEU_DE_TRE_EM.items()}
        xung_hien_thi = "bé"
    elif not co_du_lieu_tuoi:
        khoang, ten_gd = _KHOANG_NHAN["chung"]
        ba_diem = [
            "Điểm mạnh tự nhiên và cách vận hành năng lực cốt lõi",
            "Hướng công việc và tài chính sát thực tế",
            "Nhịp phối hợp hài hòa trong gia đình và cộng sự",
        ]
        loi_ich = f"Ưu tiên rõ mục tiêu và giữ nhịp cân bằng trong năm {nam_am} {nam_so}."
        nuoc_di = "Chọn 1 việc quan trọng nhất tuần này để làm trọn vẹn thay vì ôm đồm nhiều đầu việc."
        tieu_de = {k: v.format(nam=nam_so) for k, v in _TIEU_DE_CHUNG.items()}
        xung_hien_thi = xung_ho
    else:
        goi = _GOI_THEO_TUOI_GIOI[(nhom, goi_key)]
        khoang, ten_gd = _KHOANG_NHAN[nhom]
        ba_diem = [s.format(x=xung_ho, nam=nam_so, nam_am=nam_am) for s in goi["ba_diem_cham"]]
        base_loi_ich = goi["loi_ich_nam"].format(x=xung_ho, nam=nam_so, nam_am=nam_am)
        loi_ich = f"{base_loi_ich} {nhip}".strip() if nhip else base_loi_ich
        nuoc_di = goi["nuoc_di_tuan_nay"].format(x=xung_ho, nam=nam_so, nam_am=nam_am)
        tieu_de = {k: v.format(nam=nam_so, nam_am=nam_am) for k, v in goi["tieu_de_4_the"].items()}
        xung_hien_thi = xung_ho

    return {
        "nhom_tuoi": nhom,
        "khoang_tuoi": khoang,
        "ten_giai_doan": ten_gd,
        "nhan_ngan": f"{khoang} · {ten_gd}" if co_du_lieu_tuoi else khoang,
        "tuoi_mu": tuoi_mu,
        "co_du_lieu_tuoi": co_du_lieu_tuoi,
        "gioi": gioi,
        "xung_ho": xung_hien_thi,
        "nam_xem": nam_so,
        "nam_am_xem": nam_am,
        "ba_diem_cham": ba_diem,
        "loi_ich_2027": loi_ich,
        "nuoc_di_tuan_nay": nuoc_di,
        "tieu_de_4_the": tieu_de,
        "tu_dong_phong_chu": bool(not la_tre_em and tuoi_mu is not None and tuoi_mu >= 56),
        "la_tre_em": la_tre_em,
    }


def _la_menh_de_hop_le(cau: str, g_norm: str, nhom_tuoi: str | None) -> bool:
    """Kiểm một câu/mệnh đề đã chuẩn hóa NFC."""
    if not cau:
        return False
    if _PHONG_KIEN_CAM.search(cau) and not _GIAI_THICH_TU_CU.search(cau):
        return False

    clean = _CUM_TRUNG_TINH.sub(" ", cau)
    if g_norm == "nam":
        if _LECH_TREN_NAM.search(clean):
            return False
    elif g_norm == "nữ":
        # Nếu câu vốn đang nói về nữ (vd: "Phụ nữ Thái Dương... không dựa vào đàn ông"),
        # bóc cụm tham chiếu hợp lệ để không loại nhầm chân dung đúng giới.
        clean_nu = _CUM_NU_HOP_LE.sub(" ", clean)
        if _LECH_TREN_NU.search(clean_nu):
            return False

    if nhom_tuoi and nhom_tuoi in _LECH_TUOI:
        cau_tuoi = _MIEN_TRU_SINH_CON.sub(" ", cau) if nhom_tuoi == "tre_em" else cau
        if _LECH_TUOI[nhom_tuoi].search(cau_tuoi):
            return False
    return True


def _chuan_hoa_dau_vao(
    cau: str,
    gender: str | None,
    tuoi_mu: int | float | None,
    tuoi_duong: int | float | None = None,
) -> tuple[str, str, str | None]:
    s = unicodedata.normalize("NFC", str(cau or "")).strip()
    g_norm = norm_gender(gender, default="")
    if _la_tuoi_tre_em_duong(tuoi_duong):
        return s, g_norm, "tre_em"
    nhom: str | None = None
    if _la_so_huu_han(tuoi_mu) and tuoi_mu > 0:
        t_int = int(tuoi_mu)
        if t_int < 18:
            nhom = "tre_em"
        else:
            n = nhom_tuoi_0060(t_int)
            nhom = n if n in _LECH_TUOI else None
    return s, g_norm, nhom


def khop_gioi_va_tuoi_0060(
    cau: str,
    gender: str | None = None,
    tuoi_mu: int | float | None = None,
    tuoi_duong: int | float | None = None,
) -> bool:
    """Khóa cứng câu/mệnh đề lệch giới tính, lệch lứa tuổi hoặc còn từ đầy tớ phong kiến."""
    s, g_norm, nhom = _chuan_hoa_dau_vao(cau, gender, tuoi_mu, tuoi_duong)
    return _la_menh_de_hop_le(s, g_norm, nhom)


_TACH_CAU = re.compile(r"(?<=[.!?])\s+")
_CAU_MO_COI = re.compile(
    r"^(?:ở\s+cung\b|nhưng\b|song\b|tuy\s+nhiên\b|vì\s+vậy\b|cho\s+nên\b|còn\b|ngoài\s+ra\b|ngược\s+lại\b|khi\s+đó\b|lúc\s+đó\b|đặc\s+biệt\s+ở\b)",
    re.I,
)


def loc_cau_theo_gioi_tuoi_0060(
    doan: str,
    gender: str | None = None,
    tuoi_mu: int | float | None = None,
    tuoi_duong: int | float | None = None,
) -> str:
    """Lọc theo từng câu để bỏ đúng câu lệch giới/lệch tuổi/đầy tớ mà vẫn giữ phần trung tính hữu ích."""
    s, g_norm, nhom = _chuan_hoa_dau_vao(doan, gender, tuoi_mu, tuoi_duong)
    if not s:
        return ""
    if _la_menh_de_hop_le(s, g_norm, nhom):
        return s
    cac_cau = [c.strip() for c in _TACH_CAU.split(s) if c.strip()]
    if len(cac_cau) <= 1:
        return ""
    first_dropped = not _la_menh_de_hop_le(cac_cau[0], g_norm, nhom)
    giu = [c for c in cac_cau if _la_menh_de_hop_le(c, g_norm, nhom)]
    out = " ".join(giu).strip()
    if not out:
        return ""
    if first_dropped and len(out) < 45 and _CAU_MO_COI.search(out):
        return ""
    return out
