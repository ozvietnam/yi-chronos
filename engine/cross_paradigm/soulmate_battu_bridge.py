"""Cầu nối Hồ sơ Bạn Tri Kỷ Sống: Bát Tự × Nghề nghiệp × Họ tên Thần Số × Trăn trở hiện tại.

Thiết kế theo ADR-0060 & định hướng 0061:
- 0-LLM, tất định 100%, không chạm cơ sở dữ liệu hay tệp khách hàng.
- Zero-PII: không lưu hay phát lại họ tên thô / ngày sinh thô trong kết quả JSON.
- 0 chữ Hán (CJK) ở lớp đời thường, 0 từ hù dọa, 0 định kiến giới, 0 chuỗi bản quyền thô.
- Gọi lại `engine.than_so.cast_than_so` (Pythagoras + Chaldean), không viết lại thuật toán.
"""
from __future__ import annotations

import json
import re
import unicodedata
from datetime import date
from pathlib import Path
from typing import Any, Sequence

from engine.cross_paradigm._common import is_strict_int, norm, reframe_check
from engine.than_so import cast_than_so
from engine.than_so.name_calculator import letter_value, letters_only

SCHEMA_VERSION = "soulmate_battu_bridge.v1"
DEFAULT_REFERENCE_YEAR = 2027

# Đường dẫn kho sách công sản đã phục dựng (kiểm thật bằng Path.is_dir()).
_REPO_ROOT = Path(__file__).resolve().parents[2]
_RESTORED_BOOKS_DIR = _REPO_ROOT / "data" / "restored_books"

ELEMENTS: tuple[str, ...] = ("Mộc", "Hỏa", "Thổ", "Kim", "Thủy")
_ELEMENT_BY_NORM: dict[str, str] = {norm(e): e for e in ELEMENTS}
_ELEMENT_BY_NORM.update({"moc": "Mộc", "hoa": "Hỏa", "tho": "Thổ", "kim": "Kim", "thuy": "Thủy"})

# Ngũ hành tương sinh & tương khắc: _SINH[a] == b nghĩa là a sinh b; _KHAC[a] == b nghĩa là a khắc b.
_SINH: dict[str, str] = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
_KHAC: dict[str, str] = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}

# Chu kỳ 60 Hoa Giáp: gốc năm 4 SCN là Giáp Tý (chỉ số 0).
_HEAVENLY_STEMS: tuple[tuple[str, str], ...] = (
    ("Giáp", "Mộc"),
    ("Ất", "Mộc"),
    ("Bính", "Hỏa"),
    ("Đinh", "Hỏa"),
    ("Mậu", "Thổ"),
    ("Kỷ", "Thổ"),
    ("Canh", "Kim"),
    ("Tân", "Kim"),
    ("Nhâm", "Thủy"),
    ("Quý", "Thủy"),
)
_EARTHLY_BRANCHES: tuple[tuple[str, str], ...] = (
    ("Tý", "Thủy"),
    ("Sửu", "Thổ"),
    ("Dần", "Mộc"),
    ("Mão", "Mộc"),
    ("Thìn", "Thổ"),
    ("Tỵ", "Hỏa"),
    ("Ngọ", "Hỏa"),
    ("Mùi", "Thổ"),
    ("Thân", "Kim"),
    ("Dậu", "Kim"),
    ("Tuất", "Thổ"),
    ("Hợi", "Thủy"),
)

CAREER_ROLES: tuple[str, ...] = (
    "chu_dn",
    "quan_ly",
    "chuyen_gia",
    "nhan_vien_vp",
    "sinh_vien",
    "tu_do",
)

CAREER_SECTORS: tuple[str, ...] = (
    "thuong_mai_xnk",
    "tai_chinh_bds",
    "cong_nghe_san_xuat",
    "y_duoc_giao_duc",
    "nghe_thuat_truyen_thong",
    "dich_vu_doi_song",
)

ACTIVE_DILEMMAS: tuple[str, ...] = (
    "ky_hop_dong",
    "hun_von",
    "doi_viec",
    "mua_nha",
    "tinh_cam",
    "can_pin",
)

DISCIPLINES: frozenset[str] = frozenset({
    "mai_hoa",
    "luc_hao",
    "ky_mon",
    "trach_nhat",
    "bat_tu",
    "dong_y",
})

# Danh sách từ lệch giới tuyệt đối không xuất hiện trong lời diễn giải.
_GENDER_BIAS_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b(?:nu menh|nam menh|phai nu|phai nam|phai yeu|phai manh)\b"),
    re.compile(r"\b(?:khac chong|khac vo|sat phu|sat the|tai gia|co qua|dan ba|dan ong)\b"),
)

_BIRTH_DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")

_STAGE_SPECS: dict[str, dict[str, Any]] = {
    "nen_tang": {
        "label_vi": "Học tập & Nền tảng",
        "age_band": "<18",
        "tone": "nhe_nhang_khuyen_khich",
        "top_priorities": [
            "Rèn thói quen học và ngủ đều đặn",
            "Nhận diện sở thích tự nhiên qua trải nghiệm nhỏ",
            "Giữ niềm vui khám phá cùng gia đình và thầy cô",
        ],
        "focus_note": "Giai đoạn gieo hạt kiến thức và tính cách, ưu tiên an toàn tinh thần hơn áp lực thành tích.",
        "concern_order": ["suc_khoe", "su_nghiep", "tinh_cam", "quyet_dinh", "tien_bac"],
        "auto_large_text": False,
        "font_scale_pct": 100,
    },
    "khoi_lap": {
        "label_vi": "Khởi lập",
        "age_band": "18-25",
        "tone": "goi_mo_thu_nghiem",
        "top_priorities": [
            "Năng lực bẩm sinh",
            "Hướng nghề và học tập",
            "Rung động và kết nối",
        ],
        "focus_note": "Chặng đặt móng kỹ năng, thử sớm ở quy mô nhỏ để hiểu rõ điểm mạnh thực tế của bản thân.",
        "concern_order": ["su_nghiep", "tinh_cam", "tien_bac", "quyet_dinh", "suc_khoe"],
        "auto_large_text": False,
        "font_scale_pct": 100,
    },
    "but_pha": {
        "label_vi": "Bứt phá & Dựng nghiệp",
        "age_band": "26-39",
        "tone": "thuc_te_tap_trung",
        "top_priorities": [
            "Đòn bẩy sự nghiệp và tài chính",
            "Chống cạn pin và giữ sức bền",
            "Đồng hành gia đình nhỏ",
        ],
        "focus_note": "Chặng tăng tốc chọn lọc: dồn lực vào mũi nhọn tạo giá trị thật thay vì dàn trải nhiều mặt trận.",
        "concern_order": ["su_nghiep", "tien_bac", "quyet_dinh", "tinh_cam", "suc_khoe"],
        "auto_large_text": False,
        "font_scale_pct": 100,
    },
    "giu_co_nghiep": {
        "label_vi": "Giữ cơ nghiệp & Chuyển giao",
        "age_band": "40-55",
        "tone": "chac_chan_diem_tinh",
        "top_priorities": [
            "Giữ lộc và quản trị cộng sự",
            "Gia đạo và đồng hành con cái",
            "Sức khỏe chuyển vận",
        ],
        "focus_note": "Chặng củng cố hệ thống: chuyển từ tự gánh mọi khâu sang phân quyền rõ ràng và bảo vệ nền vốn.",
        "concern_order": ["tien_bac", "suc_khoe", "quyet_dinh", "su_nghiep", "tinh_cam"],
        "auto_large_text": False,
        "font_scale_pct": 100,
    },
    "an_hoa": {
        "label_vi": "An hòa & Dưỡng sinh",
        "age_band": "56+",
        "tone": "am_ap_thu_thai",
        "top_priorities": [
            "Dưỡng sinh theo mùa",
            "Phúc đức và gắn kết con cháu",
            "Điểm tựa an tâm",
        ],
        "focus_note": "Chặng thưởng trà và truyền kinh nghiệm: ưu tiên giấc ngủ sâu, chữ dễ đọc và nhịp sống ung dung.",
        "concern_order": ["suc_khoe", "tinh_cam", "quyet_dinh", "tien_bac", "su_nghiep"],
        "auto_large_text": True,
        "font_scale_pct": 115,
    },
    "chua_xac_dinh": {
        "label_vi": "Góc nhìn chung",
        "age_band": "unknown",
        "tone": "trung_tinh",
        "top_priorities": [
            "Nhịp sống tổng quan",
            "Điểm mạnh tự nhiên",
            "Cân bằng sinh hoạt",
        ],
        "focus_note": "Chưa có ngày sinh hợp lệ nên giữ góc nhìn trung tính, chưa xếp thứ tự theo độ tuổi.",
        "concern_order": ["su_nghiep", "tien_bac", "tinh_cam", "suc_khoe", "quyet_dinh"],
        "auto_large_text": False,
        "font_scale_pct": 100,
    },
}

_ROLE_SPECS: dict[str, dict[str, str]] = {
    "chu_dn": {
        "label_vi": "Chủ doanh nghiệp",
        "angle": "điều phối nguồn lực, chốt biên an toàn dòng tiền và chọn người cộng sự tin cậy",
        "rhythm": "tách bạch quyết định tăng trưởng với quỹ dự phòng",
    },
    "quan_ly": {
        "label_vi": "Quản lý",
        "angle": "cầu nối mục tiêu cấp trên với năng lực thật của đội ngũ bên dưới",
        "rhythm": "làm rõ tiêu chí bàn giao thay vì ôm đồm chi tiết",
    },
    "chuyen_gia": {
        "label_vi": "Chuyên gia",
        "angle": "chiều sâu chuyên môn, chuẩn mực đầu ra và uy tín nghề nghiệp dài hạn",
        "rhythm": "đóng gói kinh nghiệm thành tài sản tri thức dùng lại",
    },
    "nhan_vien_vp": {
        "label_vi": "Nhân viên văn phòng",
        "angle": "hiệu suất công việc đều đặn, phối hợp phòng ban và bước tiến tay nghề",
        "rhythm": "chủ động ghi lại kết quả đo được sau từng quý",
    },
    "sinh_vien": {
        "label_vi": "Sinh viên",
        "angle": "xây nền kiến thức lõi, thực tập sớm và tích lũy kỹ năng giao tiếp",
        "rhythm": "chọn một dự án nhỏ làm tới cùng trước khi mở thêm",
    },
    "tu_do": {
        "label_vi": "Làm việc tự do",
        "angle": "tự chủ lịch trình, giữ khách quen và duy trì dòng thu đều qua các tháng",
        "rhythm": "chuẩn hóa phạm vi nhận việc để tránh hao sức",
    },
}

_SECTOR_SPECS: dict[str, dict[str, Any]] = {
    "thuong_mai_xnk": {
        "label_vi": "Thương mại & XNK",
        "primary_element": "Thủy",
        "secondary_element": "Mộc",
        "trait": "luồng hàng, tốc độ vòng quay vốn và nhịp đàm phán xuyên biên giới",
        "leverage": "lợi thế chuỗi cung ứng, thông tin tuyến vận chuyển và chữ tín giao hẹn",
    },
    "tai_chinh_bds": {
        "label_vi": "Tài chính & BĐS",
        "primary_element": "Thổ",
        "secondary_element": "Kim",
        "trait": "định giá tài sản, thanh khoản và kỷ luật quản trị rủi ro pháp lý",
        "leverage": "chữ rõ trong hợp đồng, tỷ lệ vay vừa sức và tầm nhìn nắm giữ",
    },
    "cong_nghe_san_xuat": {
        "label_vi": "Công nghệ & Sản xuất",
        "primary_element": "Kim",
        "secondary_element": "Hỏa",
        "trait": "quy trình chuẩn hóa, độ chính xác kỹ thuật và nhịp vận hành dây chuyền",
        "leverage": "tự động hóa khâu lặp, kiểm tra lỗi sớm và cải tiến hiệu suất",
    },
    "y_duoc_giao_duc": {
        "label_vi": "Y dược & Giáo dục",
        "primary_element": "Mộc",
        "secondary_element": "Hỏa",
        "trait": "sự kiên nhẫn nuôi dưỡng, truyền đạt dễ hiểu và đạo đức chăm sóc con người",
        "leverage": "giáo trình thực tế, lắng nghe cá nhân và bồi đắp niềm tin bền bỉ",
    },
    "nghe_thuat_truyen_thong": {
        "label_vi": "Nghệ thuật & Truyền thông",
        "primary_element": "Hỏa",
        "secondary_element": "Mộc",
        "trait": "ngôn ngữ hình ảnh, nhịp lan tỏa thông điệp và bản sắc sáng tạo riêng",
        "leverage": "câu chuyện chân thật, tần suất xuất bản đều và thẩm mỹ tinh gọn",
    },
    "dich_vu_doi_song": {
        "label_vi": "Dịch vụ & Đời sống",
        "primary_element": "Thổ",
        "secondary_element": "Thủy",
        "trait": "sự chu đáo hậu cần, trải nghiệm khách quay lại và nhịp phục vụ linh hoạt",
        "leverage": "quy trình đón tiếp ấm áp, giữ chất lượng ổn định giờ cao điểm",
    },
}

_WEALTH_ROLE_LABELS: dict[str, str] = {
    "nguoi_mo_duong": "Người mở đường",
    "nguoi_giu_kho": "Người giữ kho",
    "co_van_chuyen_mon": "Cố vấn chuyên môn",
}

_RELATION_LABELS: dict[str, str] = {
    "ho_tro": "Hỗ trợ",
    "bo_tro": "Bổ trợ",
    "tiet_che": "Tiết chế",
}

# Lời phản tư riêng theo từng ngũ hành Dụng Thần (để gắn với năm Đinh Mùi Hỏa/Thổ).
_ELEMENT_2027_NOTES: dict[str, str] = {
    "Mộc": "Năng lượng cây xanh gặp năm Đinh Mùi thiên ấm nên dễ bung ý tưởng mới nhưng cần giữ rễ ẩm bằng kế hoạch tài chính chặt.",
    "Hỏa": "Khí ấm gặp đồng nhịp trong năm Đinh Mùi giúp sức thuyết phục tăng rõ; điều cốt lõi là biết hạ nhiệt để tránh nóng vội ký kết.",
    "Thổ": "Năm Đinh Mùi tiếp thêm nền đất vững, thuận lợi để gom kinh nghiệm rời rạc thành tài sản, quy trình hoặc vị thế lâu dài.",
    "Kim": "Hơi ấm năm Đinh Mùi giúp Kim được rèn thành hình sắc nét hơn; hãy ưu tiên chuẩn mực, kiểm toán kỹ và lọc bỏ hạng mục dư thừa.",
    "Thủy": "Đất ấm năm Đinh Mùi nhắc hành Thủy giữ đường dẫn rõ ràng thay vì lan rộng; tập trung vào nhóm khách và dự án sinh dòng tiền thật.",
}

_PY_THEMES: dict[int, tuple[str, str, str]] = {
    1: ("khởi phát hướng mới", "Mộc", "mở thử một đầu việc độc lập nhỏ nhưng rõ chỉ tiêu"),
    2: ("điều phối và lắng nghe", "Thủy", "củng cố đồng minh và tránh thúc ép câu trả lời vội"),
    3: ("diễn đạt và lan tỏa", "Hỏa", "viết ra, chia sẻ công khai giá trị chuyên môn mình làm tốt"),
    4: ("đóng khung nền móng", "Thổ", "siết quy trình, sổ sách và lịch nghỉ ngơi thành nếp"),
    5: ("dịch chuyển và đổi góc", "Mộc", "giữ phương án dự phòng trước khi đổi môi trường làm việc"),
    6: ("chăm lo và trách nhiệm", "Thổ", "sắp lại ranh giới giúp đỡ để gia đạo và công việc cùng nhẹ"),
    7: ("chiêm nghiệm và chuyên sâu", "Thủy", "học sâu một kỹ năng lõi thay vì chạy theo tin tức ồn ào"),
    8: ("quản trị hiệu quả", "Kim", "đo bằng biên an toàn và tỷ suất thật trên từng nguồn lực"),
    9: ("khép lại chu kỳ cũ", "Hỏa", "dọn sạch tồn đọng cũ để nhường chỗ cho dự định năm tiếp"),
}

_CHALDEAN_REDUCED_TONE: dict[int, str] = {
    1: "sắc thái tự chủ và tiên phong trong cách tạo dựng dấu ấn",
    2: "sắc thái mềm dẻo, dễ tạo thiện cảm qua hợp tác đôi bên",
    3: "sắc thái biểu đạt linh hoạt, có sức kéo từ ngôn từ và ý tưởng",
    4: "sắc thái thực tế, đề cao cấu trúc và nhịp làm việc bền bỉ",
    5: "sắc thái nhanh nhạy, hợp môi trường nhiều chuyển động mới",
    6: "sắc thái điều hòa, coi trọng cam kết và giá trị gắn bó",
    7: "sắc thái trầm lắng, thích kiểm chứng gốc rễ trước khi tin",
    8: "sắc thái trọng lượng, gắn với bài học cân bằng công sức và kết quả",
    9: "sắc thái rộng mở, dễ chạm lòng người bằng tầm nhìn vị tha",
}

_CHALDEAN_LABEL_VI: dict[str, str] = {
    "expression": "chỉ số tên gọi tổng",
    "soul_urge": "chỉ số nguyên âm nội tâm",
    "personality": "chỉ số phụ âm biểu hiện",
}

_BOOK_CATALOG: dict[str, dict[str, Any]] = {
    "lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd": {
        "title_vi": "Khâm Định Hiệp Kỷ Biện Phương Thư — Bản Nguyên & Nghĩa Lệ",
        "discipline": "trach_nhat",
    },
    "ky-mon-don-giap-dien-nghia-pd": {
        "title_vi": "Độn Giáp Diễn Nghĩa Toàn Tập",
        "discipline": "ky_mon",
    },
    "ky-mon-don-giap-thong-tong-yen-ba-pd": {
        "title_vi": "Kỳ Môn Độn Giáp Thống Tông & Yên Ba Điếu Tẩu Ca",
        "discipline": "ky_mon",
    },
    "luc-hao-tang-san-boc-dich-kinh-dien-pd": {
        "title_vi": "Tăng San Bốc Dịch — Nhập Môn Nạp Giáp Lục Hào",
        "discipline": "luc_hao",
    },
    "bat-tu-tam-menh-thong-hoi-quyen-1-2-pd": {
        "title_vi": "Tam Mệnh Thông Hội — Quyển 1 & 2",
        "discipline": "bat_tu",
    },
    "bat-tu-cung-thong-bao-giam-lan-giang-vong-pd": {
        "title_vi": "Cùng Thông Bảo Giám",
        "discipline": "bat_tu",
    },
    "bat-tu-trich-thien-tuy-nguyen-ban-pd": {
        "title_vi": "Trích Thiên Tủy — Bản Nguyên Văn & Cổ Chú",
        "discipline": "bat_tu",
    },
    "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd": {
        "title_vi": "Mai Hoa Dịch Số — Nguyên Bản Thể Dụng Quái Khí",
        "discipline": "mai_hoa",
    },
    "mai-hoa-dich-so-quyen-3-doan-chiem-tong-quyet-pd": {
        "title_vi": "Mai Hoa Dịch Số Quyển Ba — Đoán Chiêm Tổng Quyết",
        "discipline": "mai_hoa",
    },
    "phong-thuy-hoang-de-trach-kinh-pd": {
        "title_vi": "Hoàng Đế Trạch Kinh",
        "discipline": "trach_nhat",
    },
    "dong-y-hoang-de-noi-kinh-to-van-di-thien-pd": {
        "title_vi": "Hoàng Đế Nội Kinh Tố Vấn Di Thiên",
        "discipline": "dong_y",
    },
}

_DILEMMA_ROUTES: dict[str, dict[str, Any]] = {
    "ky_hop_dong": {
        "label_vi": "Ký hợp đồng & chốt điều khoản",
        "primary": "trach_nhat",
        "cross_check": "ky_mon",
        "books": ("lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd", "ky-mon-don-giap-dien-nghia-pd"),
        "reason": "Soi nhịp ngày giờ ký kết bằng Trạch Nhật, đồng thời rà tương quan chủ-khách và điều khoản mở bằng Kỳ Môn.",
        "action_core": "Lập bảng 3 điều khoản thoát hiểm trước khi đặt bút và chọn khung giờ tỉnh táo nhất trong tuần để đọc lại bản cuối.",
    },
    "hun_von": {
        "label_vi": "Hùn vốn & hợp tác kinh doanh",
        "primary": "luc_hao",
        "cross_check": "bat_tu",
        "books": ("luc-hao-tang-san-boc-dich-kinh-dien-pd", "bat-tu-tam-menh-thong-hoi-quyen-1-2-pd"),
        "reason": "Dùng Lục Hào quan sát cấu trúc giao dịch hiện thời và đối chiếu Bát Tự để hiểu nhịp làm việc dài hạn giữa các bên.",
        "action_core": "Viết rõ vai trò, trần góp vốn và mốc rà soát 90 ngày trên một trang giấy trước khi chuyển khoản đợt đầu.",
    },
    "doi_viec": {
        "label_vi": "Đổi việc & chuyển hướng nghề",
        "primary": "bat_tu",
        "cross_check": "mai_hoa",
        "books": ("bat-tu-cung-thong-bao-giam-lan-giang-vong-pd", "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd"),
        "reason": "Xét thế gốc khí chất và đại vận bằng Bát Tự trước, sau đó dùng Mai Hoa kiểm tra tín hiệu thời điểm dịch chuyển.",
        "action_core": "Ghi 3 điều bạn rời đi và 3 điều môi trường mới thật sự giải quyết, rồi trao đổi thử với một người đang làm vị trí đó.",
    },
    "mua_nha": {
        "label_vi": "Mua nhà & an cư",
        "primary": "ky_mon",
        "cross_check": "trach_nhat",
        "books": ("ky-mon-don-giap-thong-tong-yen-ba-pd", "phong-thuy-hoang-de-trach-kinh-pd"),
        "reason": "Kỳ Môn giúp cân đối hướng đi, dòng tiền và vị thế thương lượng; Trạch Nhật rà nhịp xem nhà, đặt cọc và nhập trạch.",
        "action_core": "Ghé khảo sát bất động sản vào cả buổi sáng lẫn tối trong tuần này để nghe ánh sáng, độ ồn và lối đi thực tế.",
    },
    "tinh_cam": {
        "label_vi": "Tình cảm & gắn kết gia đạo",
        "primary": "mai_hoa",
        "cross_check": "bat_tu",
        "books": ("mai-hoa-dich-so-quyen-3-doan-chiem-tong-quyet-pd", "bat-tu-trich-thien-tuy-nguyen-ban-pd"),
        "reason": "Mai Hoa phản chiếu nhịp tương tác nóng-lạnh ngay lúc này, còn Bát Tự soi nhu cầu lắng nghe gốc rễ của từng người.",
        "action_core": "Dành 20 phút trò chuyện không cầm điện thoại, chỉ chia sẻ cảm giác của mình thay vì quy kết lỗi cho người đối diện.",
    },
    "can_pin": {
        "label_vi": "Cạn pin & phục hồi sức bền",
        "primary": "dong_y",
        "cross_check": "bat_tu",
        "books": ("dong-y-hoang-de-noi-kinh-to-van-di-thien-pd", "bat-tu-cung-thong-bao-giam-lan-giang-vong-pd"),
        "reason": "Đông Y soi nhịp ngủ-ăn-thở theo mùa, kết hợp Bát Tự nhìn điểm hao khí trong lịch làm việc để nạp lại bền vững.",
        "action_core": "Cắt 1 việc không khẩn cấp khỏi lịch tuần này và giữ cố định giờ tắt màn hình sớm hơn 45 phút suốt 3 tối liên tiếp.",
    },
}

_DISCIPLINE_LABELS: dict[str, str] = {
    "mai_hoa": "Mai Hoa Dịch Số",
    "luc_hao": "Lục Hào",
    "ky_mon": "Kỳ Môn Độn Giáp",
    "trach_nhat": "Trạch Nhật",
    "bat_tu": "Bát Tự",
    "dong_y": "Đông Y dưỡng sinh",
}

_MISSING_PROMPT_SPECS: tuple[tuple[str, str, str], ...] = (
    (
        "birth_date_iso",
        "Bạn sinh ngày tháng năm nào?",
        "Mở ngay góc nhìn đúng chặng tuổi, cỡ chữ phù hợp và nhịp Năm Cá Nhân {ref_year}.",
    ),
    (
        "dung_than_element",
        "Bạn đã biết hành bổ trợ chính (Dụng Thần) trong lá số Bát Tự chưa?",
        "Ghép thẳng với ngành nghề và nhịp năm {year_label} {ref_year} để thấy đâu là điểm sinh lộc bền.",
    ),
    (
        "active_dilemma",
        "Tuần này điều gì khiến bạn cân nhắc nhiều nhất?",
        "Chọn đúng bộ môn ưu tiên, môn đối chiếu và một việc nhỏ làm được ngay trong tuần.",
    ),
    (
        "career_role",
        "Hiện bạn đang ở vị thế công việc nào (chủ doanh nghiệp, quản lý, chuyên gia, nhân viên, sinh viên hay tự do)?",
        "Xác định vai trò tạo giá trị hợp nhất: mở đường, giữ kho hay cố vấn chuyên môn.",
    ),
    (
        "career_sector",
        "Lĩnh vực chính bạn đang làm thuộc nhóm ngành nào?",
        "Đo xem môi trường nghề hằng ngày đang tiếp sức, bổ trợ hay cần tiết chế so với hành gốc.",
    ),
    (
        "full_birth_name",
        "Bạn có muốn đối chiếu thêm họ tên khai sinh qua Thần Số Học không?",
        "Phân tích song song Pythagoras và Chaldean cùng độ lệch giữa Khát Tâm và Nhân Cách (không lưu tên thô).",
    ),
    (
        "current_name",
        "Hằng ngày bạn thường được gọi bằng tên nào khác hoặc tên ngắn không?",
        "Kiểm xem tên đang dùng có giúp bù đắp chữ số còn khuyết trong ngày sinh hay không.",
    ),
    (
        "gender",
        "Bạn muốn hệ thống xưng hô theo giới tính nam, nữ hay giữ trung tính?",
        "Cá nhân hóa cách xưng hô tôn trọng và kích hoạt rào chắn ngôn từ trung lập.",
    ),
)

_WEIGHTS: dict[str, int] = {
    "birth_date_iso": 18,
    "gender": 8,
    "dung_than_element": 14,
    "career_role": 10,
    "career_sector": 10,
    "full_birth_name": 15,
    "current_name": 10,
    "active_dilemma": 15,
}


def _clean_ref_year(reference_year: Any) -> int:
    if is_strict_int(reference_year) and 1900 <= reference_year <= 2200:
        return reference_year
    return DEFAULT_REFERENCE_YEAR


def _parse_birth_date(value: Any, reference_year: int) -> date | None:
    if not isinstance(value, str):
        return None
    raw = value.strip()
    if not _BIRTH_DATE_RX.match(raw):
        return None
    try:
        parsed = date.fromisoformat(raw)
    except ValueError:
        return None
    if parsed.year < 1900 or parsed.year > reference_year:
        return None
    return parsed


def _normalize_gender_strict(value: Any) -> tuple[str | None, bool]:
    """Trả (canonical_gender, provided_invalid). Không tự ép giá trị lạ về 'nam'."""
    if value is None:
        return None, False
    if isinstance(value, bool) or not isinstance(value, str):
        return None, True
    raw = unicodedata.normalize("NFC", value).strip().lower()
    if not raw:
        return None, False
    if raw in ("nam", "male", "m"):
        return "nam", False
    if raw in ("nữ", "nu", "female", "f"):
        return "nữ", False
    return None, True


def _normalize_element(value: Any) -> str | None:
    if isinstance(value, bool) or not isinstance(value, str):
        return None
    key = norm(value.strip())
    return _ELEMENT_BY_NORM.get(key)


def _normalize_element_list(values: Any) -> tuple[str, ...]:
    if values is None or isinstance(values, (str, bytes, bool)):
        return ()
    if not isinstance(values, Sequence):
        return ()
    seen: list[str] = []
    for item in values:
        el = _normalize_element(item)
        if el and el not in seen:
            seen.append(el)
    return tuple(seen)


def _normalize_enum(value: Any, allowed: tuple[str, ...]) -> tuple[str | None, bool]:
    if value is None:
        return None, False
    if isinstance(value, bool) or not isinstance(value, str):
        return None, True
    raw = unicodedata.normalize("NFC", value).strip().lower()
    if not raw:
        return None, False
    if raw in allowed:
        return raw, False
    return None, True


def _clean_name_input(value: Any) -> tuple[str | None, bool]:
    """Chuẩn hóa nhẹ đầu vào tên mà KHÔNG phát lại chuỗi gốc ở output."""
    if value is None:
        return None, False
    if isinstance(value, bool) or not isinstance(value, str):
        return None, True
    stripped = unicodedata.normalize("NFC", value).strip()
    if not stripped:
        return None, False
    if len(stripped) > 120:
        return None, True
    letters = letters_only(stripped)
    if len(letters) < 2:
        return None, True
    return stripped, False


def _reduce_single(n: int) -> int:
    val = abs(int(n))
    while val > 9:
        val = sum(int(ch) for ch in str(val))
    return val


def _has_gender_bias(text: str) -> bool:
    folded = norm(text)
    return any(rx.search(folded) for rx in _GENDER_BIAS_PATTERNS)


def _guard_text(text: str) -> str:
    """Bảo vệ nhẹ trước khi xuất văn bản đời thường."""
    ok, _flags = reframe_check(text)
    if not ok or _has_gender_bias(text):
        return "Gợi ý được giữ ở góc độ tham chiếu, tôn trọng nhịp tự chủ của người đọc."
    return text


def _pronoun_for(gender: str | None, stage: str) -> str:
    if stage == "nen_tang":
        return "bạn"
    if gender == "nam":
        return "anh"
    if gender == "nữ":
        return "chị"
    return "bạn"


def _year_context(reference_year: int) -> tuple[str, str, str]:
    """Tính Can–Chi và ngũ hành thiên can/địa chi tất định theo chu kỳ 60 Hoa Giáp."""
    stem_name, stem_el = _HEAVENLY_STEMS[(reference_year - 4) % 10]
    branch_name, branch_el = _EARTHLY_BRANCHES[(reference_year - 4) % 12]
    return f"{stem_name} {branch_name}", stem_el, branch_el


def _stem_branch_relation_phrase(stem_el: str, branch_el: str) -> str:
    if stem_el == branch_el:
        return f"đồng hành {stem_el}"
    if _SINH[stem_el] == branch_el:
        return f"{stem_el} sinh {branch_el}"
    if _SINH[branch_el] == stem_el:
        return f"{branch_el} sinh {stem_el}"
    return f"{stem_el} và {branch_el}"


def _dynamic_element_year_note(
    dung_than: str,
    ref_year: int,
    year_label: str,
    stem_el: str,
    branch_el: str,
) -> str:
    if ref_year == 2027:
        return _ELEMENT_2027_NOTES[dung_than]
    rel_pair = _stem_branch_relation_phrase(stem_el, branch_el)
    if dung_than in (stem_el, branch_el):
        return (
            f"Năm {year_label} ({rel_pair}) đồng điệu trực tiếp với hành {dung_than}, "
            f"thuận lợi củng cố năng lực lõi nhưng vẫn nên giữ biên an toàn."
        )
    if _SINH[stem_el] == dung_than or _SINH[branch_el] == dung_than:
        return (
            f"Khí {year_label} ({rel_pair}) tiếp sức sinh dưỡng cho hành {dung_than}, "
            f"thích hợp bồi đắp nền tảng và nâng chất lượng đầu ra."
        )
    if _KHAC[stem_el] == dung_than or _KHAC[branch_el] == dung_than:
        return (
            f"Năm {year_label} ({rel_pair}) tạo lực tiết chế lên hành {dung_than}, "
            f"ưu tiên chia nhỏ mục tiêu và kiểm soát rủi ro trước khi mở rộng."
        )
    return (
        f"Năm {year_label} ({rel_pair}) đặt hành {dung_than} vào thế chủ động điều phối, "
        f"rất hợp chuyển kinh nghiệm tích lũy thành kết quả đo được."
    )


def _read_book_public_domain(book_dir: Path) -> bool:
    """Đọc thật cờ `public_domain` trong `manifest.json`; fail-closed nếu thiếu hoặc lỗi."""
    manifest = book_dir / "manifest.json"
    if not manifest.is_file():
        return False
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(data, dict) and data.get("public_domain") is True


def resolve_life_stage_gender_lens(
    birth_date_iso: str | None,
    gender: str | None,
    *,
    reference_year: int = DEFAULT_REFERENCE_YEAR,
) -> dict[str, Any]:
    """Xác định thấu kính 4 độ tuổi (+ nhánh dưới 18) × 2 giới tính chuẩn (Zero-PII)."""
    ref_year = _clean_ref_year(reference_year)
    birth = _parse_birth_date(birth_date_iso, ref_year)
    canon_gender, invalid_gender = _normalize_gender_strict(gender)

    if birth is None:
        stage = "chua_xac_dinh"
        age: int | None = None
    else:
        age = ref_year - birth.year
        if age < 18:
            stage = "nen_tang"
        elif age <= 25:
            stage = "khoi_lap"
        elif age <= 39:
            stage = "but_pha"
        elif age <= 55:
            stage = "giu_co_nghiep"
        else:
            stage = "an_hoa"

    spec = _STAGE_SPECS[stage]
    pronoun = _pronoun_for(canon_gender, stage)
    year_label, _stem_el, _branch_el = _year_context(ref_year)

    gender_note = (
        f"Lời đọc xưng '{pronoun}' lịch sự, giữ nguyên chuẩn bình đẳng và không gắn khuôn mẫu giới."
        if canon_gender in ("nam", "nữ")
        else "Chưa chọn giới tính nên lời đọc giữ xưng hô trung tính, không mặc định theo khuôn mẫu."
    )
    if age is not None:
        headline = f"Ở mốc {age} tuổi ({year_label}), chặng {spec['label_vi']} ưu tiên {spec['top_priorities'][0].lower()}."
    else:
        headline = f"Khi bổ sung ngày sinh hợp lệ, góc nhìn năm {ref_year} sẽ sắp xếp đúng chặng đời."

    return {
        "valid": birth is not None and not invalid_gender,
        "has_birth_date": birth is not None,
        "reference_year": ref_year,
        "age": age,
        "stage": stage,
        "age_band": spec["age_band"],
        "label_vi": spec["label_vi"],
        "tone": spec["tone"],
        "gender": canon_gender,
        "gender_invalid": invalid_gender,
        "pronoun_vi": pronoun,
        "bias_guard_active": True,
        "gender_neutral_mode": canon_gender is None,
        "auto_large_text": bool(spec["auto_large_text"]),
        "font_scale_pct": int(spec["font_scale_pct"]),
        "top_priorities": list(spec["top_priorities"]),
        "concern_order": list(spec["concern_order"]),
        "headline": _guard_text(headline),
        "focus_note": _guard_text(str(spec["focus_note"])),
        "gender_note": _guard_text(gender_note),
    }


def _element_relation(
    sector_primary: str,
    sector_secondary: str,
    dung_than: str,
    hy_than: tuple[str, ...],
    ky_than: tuple[str, ...],
) -> tuple[str, str]:
    """Xác định quan hệ hỗ trợ / bổ trợ / tiết chế giữa ngành và Dụng Thần."""
    if sector_primary == dung_than:
        return "ho_tro", f"ngành cùng hành {dung_than} giúp khí gốc vào việc trực diện"
    if sector_primary in hy_than:
        return "ho_tro", f"hành chính {sector_primary} nằm trong nhóm hành hỗ trợ (Hỷ Thần)"
    if _SINH[sector_primary] == dung_than:
        return "ho_tro", f"hành {sector_primary} của ngành tương sinh tiếp sức cho {dung_than}"
    if sector_primary in ky_than:
        return "tiet_che", f"hành chính {sector_primary} trùng nhóm cần tiết chế nên cần van kỷ luật"
    if _KHAC[sector_primary] == dung_than:
        return "tiet_che", f"hành {sector_primary} tiết chế trực diện {dung_than}, đòi hỏi chia nhịp rõ"
    if _SINH[dung_than] == sector_primary:
        return "bo_tro", f"hành {dung_than} nuôi ngược lại {sector_primary}, hợp mài sản phẩm dài hơi"
    if sector_secondary == dung_than or sector_secondary in hy_than:
        return "bo_tro", f"nhánh phụ {sector_secondary} của ngành nâng đỡ tốt cho {dung_than}"
    return "bo_tro", f"hành {dung_than} làm chủ được nhịp {sector_primary}, biến áp lực thành kỹ năng"


def _resolve_wealth_role(role: str, relation: str, dung_than: str) -> str:
    if role == "chuyen_gia":
        return "co_van_chuyen_mon"
    if role == "chu_dn":
        if relation == "tiet_che":
            return "co_van_chuyen_mon"
        return "nguoi_mo_duong" if dung_than in ("Mộc", "Hỏa", "Thủy") else "nguoi_giu_kho"
    if role == "tu_do":
        return "nguoi_mo_duong" if relation == "ho_tro" else "co_van_chuyen_mon"
    if role == "quan_ly":
        if dung_than in ("Thổ", "Kim") or relation == "tiet_che":
            return "nguoi_giu_kho"
        return "nguoi_mo_duong" if dung_than in ("Mộc", "Hỏa") else "co_van_chuyen_mon"
    if role == "nhan_vien_vp":
        if dung_than in ("Thổ", "Kim") or relation == "tiet_che":
            return "nguoi_giu_kho"
        return "nguoi_mo_duong" if (dung_than == "Hỏa" and relation == "ho_tro") else "co_van_chuyen_mon"
    # sinh_vien
    if relation == "ho_tro":
        return "nguoi_mo_duong"
    return "co_van_chuyen_mon" if relation == "bo_tro" else "nguoi_giu_kho"


def analyze_career_dung_than(
    career_role: str | None,
    career_sector: str | None,
    dung_than_element: str | None,
    hy_than_elements: Sequence[str] | None = None,
    ky_than_elements: Sequence[str] | None = None,
    *,
    reference_year: int = DEFAULT_REFERENCE_YEAR,
) -> dict[str, Any]:
    """Đối chiếu vị thế nghề nghiệp × nhóm ngành Ngũ hành × Dụng Thần Bát Tự."""
    ref_year = _clean_ref_year(reference_year)
    role, bad_role = _normalize_enum(career_role, CAREER_ROLES)
    sector, bad_sector = _normalize_enum(career_sector, CAREER_SECTORS)
    dung_than = _normalize_element(dung_than_element)
    bad_el = dung_than_element is not None and not (
        isinstance(dung_than_element, str) and not dung_than_element.strip()
    ) and dung_than is None
    hy_than = _normalize_element_list(hy_than_elements)
    ky_than = _normalize_element_list(ky_than_elements)

    if role is None or sector is None or dung_than is None:
        return {
            "valid": False,
            "career_role": role,
            "career_sector": sector,
            "dung_than_element": dung_than,
            "invalid_fields": [
                k for k, bad in (
                    ("career_role", bad_role),
                    ("career_sector", bad_sector),
                    ("dung_than_element", bad_el),
                ) if bad
            ],
            "relation": None,
            "relation_label_vi": None,
            "wealth_role": None,
            "wealth_role_label_vi": None,
            "reflection_2027": None,
        }

    role_spec = _ROLE_SPECS[role]
    sector_spec = _SECTOR_SPECS[sector]
    sec_primary = str(sector_spec["primary_element"])
    sec_secondary = str(sector_spec["secondary_element"])

    relation, relation_reason = _element_relation(
        sec_primary, sec_secondary, dung_than, hy_than, ky_than
    )
    wealth_role = _resolve_wealth_role(role, relation, dung_than)
    year_label, _stem_el, _branch_el = _year_context(ref_year)

    secondary_match = (
        "có giao điểm thuận với nhóm hành hỗ trợ"
        if (sec_secondary == dung_than or sec_secondary in hy_than)
        else (
            "cần giữ chừng mực với nhóm hành tiết chế"
            if sec_secondary in ky_than
            else f"mang sắc thái bổ sung từ hành {sec_secondary}"
        )
    )
    summary = (
        f"Vai {role_spec['label_vi']} trong {sector_spec['label_vi']} "
        f"({sec_primary}/{sec_secondary}) ở thế {_RELATION_LABELS[relation]} với hành gốc {dung_than}: "
        f"{relation_reason}; mảng phụ {secondary_match}."
    )
    reflection_2027 = (
        f"Trong năm {year_label} {ref_year}, đặt vai {_WEALTH_ROLE_LABELS[wealth_role]} vào "
        f"{sector_spec['leverage']}: {role_spec['angle']}, đồng thời {role_spec['rhythm']}. "
        f"{_dynamic_element_year_note(dung_than, ref_year, year_label, _stem_el, _branch_el)}"
    )
    if relation == "tiet_che":
        safeguard = (
            f"Do {sec_primary} tạo lực ma sát với {dung_than}, hãy đặt ngưỡng khối lượng và "
            f"đọc kỹ {sector_spec['trait']} trước khi cam kết dài."
        )
    elif relation == "ho_tro":
        safeguard = (
            f"Khi đang thuận dòng {dung_than}, ưu tiên nâng chất lượng {sector_spec['trait']} "
            f"thay vì mở quá nhanh."
        )
    else:
        safeguard = (
            f"Ở nhịp bổ trợ, tận dụng {sector_spec['trait']} như sân luyện giúp {dung_than} "
            f"lớn dần theo từng quý."
        )

    return {
        "valid": True,
        "reference_year": ref_year,
        "career_role": role,
        "career_role_label_vi": role_spec["label_vi"],
        "career_sector": sector,
        "career_sector_label_vi": sector_spec["label_vi"],
        "sector_elements": [sec_primary, sec_secondary],
        "dung_than_element": dung_than,
        "hy_than_elements": list(hy_than),
        "ky_than_elements": list(ky_than),
        "relation": relation,
        "relation_label_vi": _RELATION_LABELS[relation],
        "wealth_role": wealth_role,
        "wealth_role_label_vi": _WEALTH_ROLE_LABELS[wealth_role],
        "summary": _guard_text(summary),
        "reflection_2027": _guard_text(reflection_2027),
        "safeguard": _guard_text(safeguard),
    }


def _digits_in_text_name(raw_name: str, system: str) -> list[int]:
    digits = {letter_value(ch, system) for ch in letters_only(raw_name)}
    return sorted(d for d in digits if d > 0)


def _birth_date_missing_digits(birth: date) -> tuple[list[int], list[int]]:
    present = sorted({int(ch) for ch in birth.strftime("%Y%m%d") if ch != "0"})
    missing = [d for d in range(1, 10) if d not in present]
    return present, missing


def _soul_personality_comparison(soul_urge: int, personality: int) -> dict[str, Any]:
    s = _reduce_single(soul_urge)
    p = _reduce_single(personality)
    gap = abs(s - p)
    if gap == 0:
        code = "dong_dieu"
        note = f"Khát Tâm {soul_urge} và Nhân Cách {personality} đồng điệu: bên trong mong sao, bên ngoài thể hiện khá sát nhau."
    elif gap <= 2:
        code = "hai_hoa_gan"
        note = f"Khát Tâm {soul_urge} lệch nhẹ {gap} bậc so với Nhân Cách {personality}, dễ chỉnh giọng theo từng hoàn cảnh."
    elif gap <= 4:
        code = "bo_sung_hai_lop"
        note = f"Khát Tâm {soul_urge} và Nhân Cách {personality} cách {gap} bậc: vẻ ngoài đóng vai lớp đệm bảo vệ nhu cầu sâu bên trong."
    else:
        code = "hai_chieu_tuong_phan"
        note = f"Khát Tâm {soul_urge} cách Nhân Cách {personality} tới {gap} bậc: người mới gặp dễ đọc lệch nhịp cảm xúc thật nếu không nói rõ."
    return {
        "soul_urge": soul_urge,
        "personality": personality,
        "bridge_gap": gap,
        "alignment": code,
        "interpretation": _guard_text(note),
    }


def _personal_year_dung_than_note(
    personal_year_val: int,
    dung_than: str | None,
    reference_year: int,
) -> dict[str, Any]:
    theme, py_el, tip = _PY_THEMES.get(personal_year_val, _PY_THEMES[1])
    year_label, stem_el, branch_el = _year_context(reference_year)
    rel_pair = _stem_branch_relation_phrase(stem_el, branch_el)
    lap_xuan_mark = " (04/02/2027)" if reference_year == 2027 else f" đầu tháng 2/{reference_year}"
    boundary_note = (
        f"Năm Cá Nhân tính từ 01/01/{reference_year}; năm Bát Tự đổi sang {year_label} sau Lập Xuân{lap_xuan_mark}."
    )
    if dung_than is None:
        harmony = "chua_doi_chieu"
        note = (
            f"Năm Cá Nhân {personal_year_val} (dương lịch {reference_year}, tiết khí {year_label}) nhấn vào nhịp {theme}; "
            f"ưu tiên {tip}."
        )
    elif py_el == dung_than or _SINH[py_el] == dung_than:
        harmony = "cong_huong_thuan"
        note = (
            f"Năm Cá Nhân {personal_year_val} mang khí {py_el} nâng đỡ {dung_than} giữa năm {year_label} "
            f"({rel_pair}): thích hợp {tip}."
        )
    elif _KHAC[py_el] == dung_than:
        harmony = "can_dieu_nhip"
        note = (
            f"Năm Cá Nhân {personal_year_val} thiên khí {py_el} tạo nhịp đối trọng với {dung_than} trong năm {year_label}: "
            f"nên {tip} với tốc độ chậm mà chắc."
        )
    else:
        harmony = "bo_tro_chuyen_hoa"
        note = (
            f"Năm Cá Nhân {personal_year_val} (sắc {py_el}) phối hợp với {dung_than} trong năm {year_label} "
            f"({rel_pair}): giữ trọng tâm {tip}."
        )
    return {
        "personal_year": personal_year_val,
        "year_theme": theme,
        "year_element_tone": py_el,
        "nien_can_chi": year_label,
        "personal_year_basis": "duong_lich_tu_01_01",
        "solar_term_boundary_note": _guard_text(boundary_note),
        "harmony_with_dung_than": harmony,
        "interpretation": _guard_text(note),
    }


def analyze_name_numerology_bridge(
    full_birth_name: str | None,
    current_name: str | None = None,
    birth_date_iso: str | None = None,
    dung_than_element: str | None = None,
    *,
    reference_year: int = DEFAULT_REFERENCE_YEAR,
) -> dict[str, Any]:
    """Gọi `engine.than_so.cast_than_so` (Pythagoras + Chaldean), bảo vệ Zero-PII tuyệt đối."""
    ref_year = _clean_ref_year(reference_year)
    clean_birth, bad_birth_name = _clean_name_input(full_birth_name)
    clean_curr, bad_curr_name = _clean_name_input(current_name)
    birth = _parse_birth_date(birth_date_iso, ref_year)
    dung_than = _normalize_element(dung_than_element)

    has_birth_name = clean_birth is not None
    has_curr_name = clean_curr is not None

    if birth is None or (not has_birth_name and not has_curr_name):
        return {
            "available": False,
            "has_full_birth_name": has_birth_name,
            "has_current_name": has_curr_name,
            "invalid_inputs": [
                k for k, bad in (
                    ("full_birth_name", bad_birth_name),
                    ("current_name", bad_curr_name),
                    ("birth_date_iso", birth_date_iso is not None and birth is None),
                ) if bad
            ],
            "source_basis": None,
            "pythagorean": None,
            "chaldean": None,
            "soul_vs_personality": None,
            "current_name_compensation": None,
            "personal_year_bridge": None,
        }

    # Gọi cast_than_so thật với as_of cố định theo dương lịch 02/01/{ref_year} để tất định 100%.
    # Lưu ý: Năm Cá Nhân dùng năm dương lịch (từ 01/01), khác mốc năm tiết khí Bát Tự (sau Lập Xuân).
    primary_name = clean_birth if clean_birth is not None else str(clean_curr)
    cast_current = clean_curr if (clean_birth is not None and clean_curr is not None) else None
    chart = cast_than_so(
        name=primary_name,
        birth_date=birth.isoformat(),
        system="pythagorean",
        include_chaldean=True,
        include_dong_phuong=False,
        target_year=ref_year,
        target_month=1,
        target_day=2,
        current_name=cast_current,
        name_order="vn",
        as_of=f"{ref_year:04d}-01-02",
    )

    core = chart["core"]
    extended = chart["extended"]
    cycles = chart["cycles"]
    xref = chart.get("cross_reference") or {}

    life_path = int(core["life_path"]["value"])
    expression = int(core["expression"]["value"])
    soul_urge = int(core["soul_urge"]["value"])
    personality = int(core["personality"]["value"])
    birthday_val = int(core["birthday"]["value"])
    maturity_val = int(core["maturity"]["value"])
    lessons = [int(x) for x in extended.get("karmic_lessons", {}).get("values", [])]
    hidden_passion = [int(x) for x in extended.get("hidden_passion", {}).get("values", [])]

    minor_block = extended.get("minor")
    minor_summary: dict[str, int] | None = None
    if isinstance(minor_block, dict):
        minor_summary = {
            "expression": int(minor_block["expression"]["value"]),
            "soul_urge": int(minor_block["soul_urge"]["value"]),
            "personality": int(minor_block["personality"]["value"]),
        }

    flat = xref.get("name_compound_flat") or {}
    ch_expr = int(xref.get("expression", 0) or 0)
    ch_soul = int(xref.get("soul_urge", 0) or 0)
    ch_pers = int(xref.get("personality", 0) or 0)
    ch_raw = int(flat.get("raw", 0) or 0)
    ch_reduced = int(flat.get("reduced", 0) or 0)
    ch_resolved_raw = (flat.get("compound_reading") or {}).get("resolved")
    ch_resolved = int(ch_resolved_raw) if is_strict_int(ch_resolved_raw) else None
    ch_tone_key = _reduce_single(ch_reduced or ch_expr or 1)
    ch_tone = _CHALDEAN_REDUCED_TONE.get(ch_tone_key, _CHALDEAN_REDUCED_TONE[1])

    expr_py_single = _reduce_single(expression)
    expr_ch_single = _reduce_single(ch_expr)
    aligned_systems = expr_py_single == expr_ch_single
    ch_note = (
        f"Pythagoras ({expression}) và Chaldean ({ch_expr}) đồng trục về {_CHALDEAN_LABEL_VI['expression']}, "
        f"tổng tên Chaldean rút gọn {ch_reduced} gợi {ch_tone}."
        if aligned_systems
        else (
            f"Pythagoras ({expression}) nhấn nhịp rèn năng lực công khai, còn Chaldean ({ch_expr}, tổng {ch_raw}) "
            f"gợi góc nhìn bổ sung về {ch_tone}."
        )
    )

    # Kiểm chứng bù chữ số khuyết ngày sinh bằng tên đang dùng (không giữ chữ cái hay tên gốc).
    bdate_present, bdate_missing = _birth_date_missing_digits(birth)
    compensation: dict[str, Any] | None = None
    if clean_curr is not None:
        curr_pyth_digits = _digits_in_text_name(clean_curr, "pythagorean")
        curr_ch_digits = _digits_in_text_name(clean_curr, "chaldean")
        filled_birth_date = [d for d in bdate_missing if d in curr_pyth_digits]
        unfilled_birth_date = [d for d in bdate_missing if d not in curr_pyth_digits]
        filled_lessons = [d for d in lessons if d in curr_pyth_digits] if has_birth_name else []
        comp_note = (
            f"Tên đang dùng bù được {len(filled_birth_date)} chữ số khuyết của ngày sinh "
            f"({', '.join(str(d) for d in filled_birth_date)}), giúp nhịp biểu đạt cân hơn."
            if filled_birth_date
            else (
                "Tên đang dùng củng cố thêm các số đã có trong ngày sinh thay vì bù số khuyết; "
                "có thể bù phần còn thiếu qua thói quen sống."
            )
        )
        compensation = {
            "checked": True,
            "birth_date_present_digits": bdate_present,
            "birth_date_missing_digits": bdate_missing,
            "current_name_pythagorean_digits": curr_pyth_digits,
            "current_name_chaldean_digits": curr_ch_digits,
            "filled_birth_date_digits": filled_birth_date,
            "unfilled_birth_date_digits": unfilled_birth_date,
            "filled_birth_name_lessons": filled_lessons,
            "fills_any_missing_birth_digit": bool(filled_birth_date),
            "minor_pythagorean": minor_summary,
            "interpretation": _guard_text(comp_note),
        }

    py_val = int(cycles["personal_year"]["value"])
    py_bridge = _personal_year_dung_than_note(py_val, dung_than, ref_year)

    return {
        "available": True,
        "has_full_birth_name": has_birth_name,
        "has_current_name": has_curr_name,
        "source_basis": "full_birth_name" if has_birth_name else "current_name_only",
        "zero_pii_applied": True,
        "invalid_inputs": [
            k for k, bad in (
                ("full_birth_name", bad_birth_name),
                ("current_name", bad_curr_name),
            ) if bad
        ],
        "pythagorean": {
            "life_path": life_path,
            "expression": expression,
            "soul_urge": soul_urge,
            "personality": personality,
            "birthday": birthday_val,
            "maturity": maturity_val,
            "karmic_lessons": lessons,
            "hidden_passion": hidden_passion,
            "minor": minor_summary,
        },
        "chaldean": {
            "expression": ch_expr,
            "soul_urge": ch_soul,
            "personality": ch_pers,
            "compound_raw": ch_raw,
            "compound_reduced": ch_reduced,
            "compound_resolved": ch_resolved,
            "aligned_with_pythagorean_expression": aligned_systems,
            "note": _guard_text(ch_note),
        },
        "soul_vs_personality": _soul_personality_comparison(soul_urge, personality),
        "current_name_compensation": compensation,
        "personal_year_bridge": py_bridge,
    }


def route_active_dilemma(
    active_dilemma: str | None,
    *,
    life_stage: str | None = None,
    dung_than_element: str | None = None,
    career_role: str | None = None,
) -> dict[str, Any]:
    """Định tuyến trăn trở hiện tại sang bộ môn ưu tiên, đối chiếu và sách gốc công sản."""
    key, bad_dilemma = _normalize_enum(active_dilemma, ACTIVE_DILEMMAS)
    if key is None:
        return {
            "active": False,
            "valid": not bad_dilemma,
            "dilemma_key": None,
            "primary_discipline": None,
            "cross_check_discipline": None,
            "weekly_action": None,
            "source_books": [],
        }

    route = _DILEMMA_ROUTES[key]
    books_out: list[dict[str, Any]] = []
    for book_id in route["books"]:
        meta = _BOOK_CATALOG[book_id]
        book_dir = _RESTORED_BOOKS_DIR / book_id
        exists = book_dir.is_dir()
        is_pd = _read_book_public_domain(book_dir) if exists else False
        books_out.append({
            "book_id": book_id,
            "title_vi": meta["title_vi"],
            "discipline": meta["discipline"],
            "is_public_domain": is_pd,
            "book_dir_exists": exists,
        })

    tail_bits: list[str] = []
    stage_spec = _STAGE_SPECS.get(life_stage or "")
    if stage_spec and life_stage != "chua_xac_dinh":
        tail_bits.append(f"Giữ nhịp chặng {stage_spec['label_vi']}")
    el = _normalize_element(dung_than_element)
    if el:
        tail_bits.append(f"ưu tiên chất {el}")
    role, _ = _normalize_enum(career_role, CAREER_ROLES)
    if role:
        tail_bits.append(f"theo góc nhìn {_ROLE_SPECS[role]['label_vi'].lower()}")

    suffix = f" ({'; '.join(tail_bits)})." if tail_bits else "."
    weekly_action = f"{str(route['action_core']).rstrip('.')}{suffix}"

    return {
        "active": True,
        "valid": True,
        "dilemma_key": key,
        "label_vi": route["label_vi"],
        "primary_discipline": route["primary"],
        "primary_label_vi": _DISCIPLINE_LABELS[route["primary"]],
        "cross_check_discipline": route["cross_check"],
        "cross_check_label_vi": _DISCIPLINE_LABELS[route["cross_check"]],
        "routing_reason": _guard_text(str(route["reason"])),
        "weekly_action": _guard_text(weekly_action),
        "source_books": books_out,
    }


def _next_missing_prompt(
    provided: dict[str, bool],
    *,
    reference_year: int = DEFAULT_REFERENCE_YEAR,
) -> dict[str, str] | None:
    year_label, _stem_el, _branch_el = _year_context(reference_year)
    for field, question, benefit in _MISSING_PROMPT_SPECS:
        if not provided.get(field):
            return {
                "field": field,
                "question": question,
                "benefit_now": benefit.format(ref_year=reference_year, year_label=year_label),
            }
    return None


def build_soulmate_battu_context(
    birth_date_iso: str | None = None,
    gender: str | None = None,
    dung_than_element: str | None = None,
    hy_than_elements: Sequence[str] | None = None,
    ky_than_elements: Sequence[str] | None = None,
    career_role: str | None = None,
    career_sector: str | None = None,
    full_birth_name: str | None = None,
    current_name: str | None = None,
    active_dilemma: str | None = None,
    *,
    reference_year: int = DEFAULT_REFERENCE_YEAR,
) -> dict[str, Any]:
    """Hợp nhất hồ sơ Bạn Tri Kỷ Sống cho Bát Tự (0-LLM, Zero-PII, tất định)."""
    ref_year = _clean_ref_year(reference_year)
    life_lens = resolve_life_stage_gender_lens(
        birth_date_iso, gender, reference_year=ref_year
    )
    career = analyze_career_dung_than(
        career_role,
        career_sector,
        dung_than_element,
        hy_than_elements,
        ky_than_elements,
        reference_year=ref_year,
    )
    numerology = analyze_name_numerology_bridge(
        full_birth_name,
        current_name,
        birth_date_iso=birth_date_iso,
        dung_than_element=dung_than_element,
        reference_year=ref_year,
    )
    dilemma = route_active_dilemma(
        active_dilemma,
        life_stage=life_lens["stage"],
        dung_than_element=dung_than_element,
        career_role=career["career_role"],
    )

    dung_el = _normalize_element(dung_than_element)
    provided = {
        "birth_date_iso": bool(life_lens["has_birth_date"]),
        "gender": life_lens["gender"] in ("nam", "nữ"),
        "dung_than_element": dung_el is not None,
        "career_role": _normalize_enum(career_role, CAREER_ROLES)[0] is not None,
        "career_sector": _normalize_enum(career_sector, CAREER_SECTORS)[0] is not None,
        "full_birth_name": bool(numerology["has_full_birth_name"]),
        "current_name": bool(numerology["has_current_name"]),
        "active_dilemma": bool(dilemma["active"]),
    }
    understanding_pct = sum(_WEIGHTS[k] for k, ok in provided.items() if ok)

    return {
        "schema_version": SCHEMA_VERSION,
        "reference_year": ref_year,
        "zero_pii": True,
        "understanding_pct": understanding_pct,
        "next_missing_prompt": _next_missing_prompt(provided, reference_year=ref_year),
        "provided_signals": provided,
        "life_stage_gender_lens": life_lens,
        "career_context": career,
        "name_numerology": numerology,
        "dilemma_routing": dilemma,
    }
