"""Thấu kính Cái Tôi & Lợi ích 2027 theo 4 nhóm tuổi × 2 giới tính (`decisions/0060`).

Mục tiêu:
- 0đ LLM, tất định, `< 1ms`: đưa thẳng điều sát sườn nhất với cuộc đời người đọc lên mặt tiền 3–5 giây đầu.
- KHÔNG xẻ nhiều ứng dụng: giữ 1 khung dữ liệu thống nhất cho 4 nhóm tuổi (`18–25`, `26–39`, `40–55`, `56+`) × 2 giới (`nam`, `nu`).
- Khóa cứng `0%` câu sách lệch giới tính / lệch lứa tuổi / lời phong kiến đầy tớ khi hiển thị Tầng 1.
- Cỡ chữ thoáng (`+15%`) tự động đề xuất khi `tuoi_mu >= 56` (`tu_dong_phong_chu = True`).
"""
from __future__ import annotations

import re

from engine.tu_vi._gender import norm_gender

NAM_XEM_MAC_DINH = 2027
NAM_AM_XEM_MAC_DINH = "Đinh Mùi"

_CHI_IDX: dict[str, int] = {
    "ty": 0, "suu": 1, "dan": 2, "mao": 3, "thin": 4, "ti": 5,
    "ngo": 6, "mui": 7, "than": 8, "dau": 9, "tuat": 10, "hoi": 11,
}

# Bóc các cụm trung tính trước khi quét lệch giới để không loại nhầm câu nói chung cho cả hai giới.
_CUM_TRUNG_TINH = re.compile(
    r"(vợ\s*/\s*chồng|vợ\s*chồng|vợ\s*chổng|chồng\s*vợ|con\s+(?:trai|gái)|"
    r"anh\s+(?:em\s+)?trai|chị\s+em\s+gái|nam\s+nữ|nam\s+hay\s+nữ|trai\s+gái|"
    r"cha\s+mẹ|bố\s+mẹ|ông\s+bà|một\s+trai,?\s*một\s+gái|"
    r"(?:là\s+mẫu|làm\s+mẫu|làm\s+người|mẫu|người)\s+vợ\s+hiền)",
    re.I,
)

# Câu nói riêng cho NỮ — cấm xuất hiện trên hồ sơ NAM.
_LECH_TREN_NAM = re.compile(
    r"(nữ\s*mệnh|với\s+nữ\s+giới|phụ\s+nữ|đàn\s+bà|phận\s+nữ|đời\s+nữ|"
    r"vượng\s+phu|ích\s+tử|khắc\s+phu|hình\s+phu|tái\s+giá|lấy\s+chồng|"
    r"xuất\s+giá|nhà\s+chồng|mẹ\s+chồng|bố\s+chồng|thê\s+thiếp|"
    r"chồng\s+(?:nên|lớn|ít|đứng\s+tuổi|tài\s+giỏi|giàu|sang|hiện)|"
    r"gái\s+lấy\s+chồng|bầu\s+bí|sinh\s+nở|thai\s+sản|tiền\s+mãn\s+kinh|mãn\s+kinh)",
    re.I,
)

# Câu nói riêng cho NAM — cấm xuất hiện trên hồ sơ NỮ.
_LECH_TREN_NU = re.compile(
    r"(nam\s*mệnh|với\s+nam\s+giới|đàn\s+ông|nam\s+nhân|phận\s+nam|đời\s+nam|"
    r"lấy\s+vợ|cưới\s+vợ|vợ\s+(?:hiền|đẹp|trẻ|có\s+nhan\s+sắc|cả|hai|sau|lẽ|kế)|"
    r"khắc\s+thê|hình\s+thê|tổn\s+thê|hại\s+thê|nhiều\s+vợ|"
    r"nhà\s+vợ|bố\s+vợ|mẹ\s+vợ|trai\s+lấy\s+vợ)",
    re.I,
)

# Lọc cụm phong kiến lỗi thời (tôi tớ / đầy tớ) trên mặt tiền đời thường.
_PHONG_KIEN_CAM = re.compile(
    r"(tôi\s+tớ\s+trong\s+nhà|đầy\s+tớ|người\s+hầu\s+hạ|nô\s+tỳ)",
    re.I,
)

# Khóa lệch lứa tuổi theo 4 nhóm decisions/0060.
_LECH_TUOI: dict[str, re.Pattern[str]] = {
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
    "khoi_lap": ("18–25 tuổi", "Khởi lập"),
    "but_pha": ("26–39 tuổi", "Bứt phá & Dựng nghiệp"),
    "giu_co_nghiep": ("40–55 tuổi", "Giữ cơ nghiệp & Chuyển giao"),
    "an_hoa": ("56+ tuổi", "An hòa & Dưỡng sinh"),
}

_GOI_THEO_TUOI_GIOI: dict[tuple[str, str], dict] = {
    ("khoi_lap", "nam"): {
        "ba_diem_cham": [
            "Năng lực bẩm sinh nào giúp bạn bật nhanh nhất khi mới ra đời",
            "Hướng học và chọn nghề hợp khí chất thay vì chạy theo số đông",
            "Cách giữ nhịp trong những kết nối và rung động đầu đời",
        ],
        "loi_ich_2027": "Năm Đinh Mùi 2027 ưu tiên thử sức có chọn lọc, gom kỹ năng gốc thay vì dàn trải quá sớm.",
        "nuoc_di_tuan_nay": "Viết ra 1 kỹ năng lõi bạn làm giỏi hơn mức trung bình và dành 3 buổi tối tuần này mài sắc nó.",
        "tieu_de_4_the": {
            "cot_cach": "Năng lực bẩm sinh của bạn",
            "viec_tien": "Hướng nghề & Kỹ năng nên ưu tiên",
            "tinh_cam": "Rung động & Kết nối đầu đời",
            "nam_nay": "Lợi thế 2027 & Chặng 10 năm",
        },
    },
    ("khoi_lap", "nu"): {
        "ba_diem_cham": [
            "Điểm mạnh tự nhiên giúp bạn tự tin tạo dấu ấn riêng",
            "Cân bằng chọn ngành nghề hợp mình trước áp lực so sánh bạn bè",
            "Nhận diện rõ điều mình cần trong những rung động và kết nối đầu đời",
        ],
        "loi_ich_2027": "Năm Đinh Mùi 2027 hợp để củng cố nội lực và mở rộng môi trường học hỏi an toàn, bền vững.",
        "nuoc_di_tuan_nay": "Dành 30 phút cuối tuần liệt kê 2 môi trường khiến bạn thấy tràn năng lượng để ưu tiên theo đuổi.",
        "tieu_de_4_the": {
            "cot_cach": "Điểm mạnh bẩm sinh của bạn",
            "viec_tien": "Hướng học, nghề & Tự chủ sớm",
            "tinh_cam": "Rung động & Ranh giới cảm xúc",
            "nam_nay": "Lợi thế 2027 & Chặng 10 năm",
        },
    },
    ("but_pha", "nam"): {
        "ba_diem_cham": [
            "Đòn bẩy sự nghiệp và tiền bạc tạo bước nhảy rõ nhất năm 2027",
            "Điểm dễ cạn pin khi gồng cùng lúc nhiều mục tiêu công việc",
            "Nhịp phối hợp với bạn đời và xây nền gia đình nhỏ vững chắc",
        ],
        "loi_ich_2027": "Năm Đinh Mùi 2027 thuận cho việc gom sức vào một mũi nhọn tạo dòng tiền đều và giữ kỷ luật nghỉ ngơi.",
        "nuoc_di_tuan_nay": "Cắt 1 việc ngốn thời gian nhưng ít giá trị tuần này để dồn giờ vàng cho dự án tạo bước tiến chính.",
        "tieu_de_4_the": {
            "cot_cach": "Bản sắc & Đòn bẩy cá nhân",
            "viec_tien": "Sự nghiệp & Tiền bạc năm 2027",
            "tinh_cam": "Bạn đời & Gia đình nhỏ",
            "nam_nay": "Chống cạn pin & Trọng tâm 10 năm",
        },
    },
    ("but_pha", "nu"): {
        "ba_diem_cham": [
            "Đòn bẩy nghề nghiệp và tài chính độc lập hợp khí chất của bạn năm 2027",
            "Cơ chế chống cạn pin khi cân bằng nhiều vai trò trong tuần",
            "Cách giữ nhịp ấm áp với người đồng hành và gia đình nhỏ",
        ],
        "loi_ich_2027": "Năm Đinh Mùi 2027 hợp để chốt vai trò rõ ràng ở nơi làm việc và thiết lập quỹ dự phòng riêng vững vàng.",
        "nuoc_di_tuan_nay": "Khóa cố định 2 buổi tối không việc vặt tuần này để nạp lại sức và làm rõ ưu tiên số 1 quý tới.",
        "tieu_de_4_the": {
            "cot_cach": "Nội lực & Thế mạnh riêng",
            "viec_tien": "Đòn bẩy Sự nghiệp & Tài chính 2027",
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
        "loi_ich_2027": "Năm Đinh Mùi 2027 đề cao giữ chắc thành quả đã gây dựng, siết rõ thỏa thuận trước khi mở rộng.",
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
        "loi_ich_2027": "Năm Đinh Mùi 2027 thích hợp để tinh gọn việc ôm đồm, giữ nguồn lực bền và chăm nền sức khỏe dài hạn.",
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
        "loi_ich_2027": "Năm Đinh Mùi 2027 hợp nhịp chậm rãi, ưu tiên sức khỏe đều đặn và giữ không khí gia đình thuận hòa.",
        "nuoc_di_tuan_nay": "Duy trì thói quen đi bộ nhẹ 20 phút buổi sáng và gọi trò chuyện không bàn việc nặng với con cháu.",
        "tieu_de_4_the": {
            "cot_cach": "Khí chất & Điểm tựa an tâm",
            "viec_tien": "An toàn tài chính & Truyền kinh nghiệm",
            "tinh_cam": "Phúc đức gia đình & Con cháu",
            "nam_nay": "Dưỡng sinh 2027 & Chặng 10 năm",
        },
    },
    ("an_hoa", "nu"): {
        "ba_diem_cham": [
            "Dưỡng sinh nhẹ nhàng theo mùa để giữ giấc ngủ êm và tinh thần sáng",
            "Phúc đức sum vầy bên con cháu, giữ sự bình an làm gốc của nhà",
            "Điểm tựa an tâm giúp bạn thong dong tận hưởng nhịp sống hiện tại",
        ],
        "loi_ich_2027": "Năm Đinh Mùi 2027 thuận cho việc chăm thân tâm đều đặn, bớt lo thay chuyện ngoài tầm tay.",
        "nuoc_di_tuan_nay": "Chọn 1 buổi sáng nhẹ trong tuần để nghỉ ngơi trọn vẹn, thưởng trà ấm và giãn gân cốt vừa sức.",
        "tieu_de_4_the": {
            "cot_cach": "Tâm thế & Điểm tựa an tâm",
            "viec_tien": "Quản lý nhẹ & Bình an tuổi an hòa",
            "tinh_cam": "Phúc đức gia đạo & Con cháu",
            "nam_nay": "Dưỡng sinh 2027 & Chặng 10 năm",
        },
    },
}


def nhom_tuoi_0060(tuoi_mu: int | None) -> str:
    """Quy tuổi mụ về 1 trong 4 nhóm chuẩn `decisions/0060`."""
    if tuoi_mu is None:
        return "but_pha"
    if tuoi_mu <= 25:
        return "khoi_lap"
    if tuoi_mu <= 39:
        return "but_pha"
    if tuoi_mu <= 55:
        return "giu_co_nghiep"
    return "an_hoa"


def _nhip_nam_2027(chi_sinh: str | None) -> str:
    """Mô tả ngắn, bình dân về mối nhịp năm sinh với năm Đinh Mùi 2027 (không hù dọa)."""
    idx = _CHI_IDX.get(str(chi_sinh or "").strip().lower())
    if idx is None:
        return ""
    mui = _CHI_IDX["mui"]
    if idx == mui:
        return "Đây là năm tuổi Đinh Mùi, hợp để bạn rà lại nhịp sống và ưu tiên việc căn cốt."
    if (idx - mui) % 12 == 6:
        return "Năm Đinh Mùi mang nhịp đổi mới rõ, nên giữ phương án dự phòng cho quyết định lớn."
    if idx in (_CHI_IDX["hoi"], _CHI_IDX["mao"], _CHI_IDX["ngo"]):
        return "Năm Đinh Mùi tương đối thuận nhịp với tuổi của bạn, dễ gặp người cùng hướng phối hợp."
    if idx in (_CHI_IDX["ty"], _CHI_IDX["tuat"]):
        return "Năm Đinh Mùi nhắc bạn chậm thêm một nhịp khi chốt giấy tờ hoặc cam kết mới."
    return ""


def xac_dinh_thau_kinh(la_so: dict, nam_xem: int = NAM_XEM_MAC_DINH) -> dict:
    """Trả về gói `thau_kinh_0060` cá nhân hóa từ `la_so_input` (0 câu hỏi phụ)."""
    dv = la_so.get("dai_van_hien_tai") or {}
    tuoi_mu_raw = dv.get("age_mu")
    tuoi_mu: int | None = None
    if isinstance(tuoi_mu_raw, (int, float)) and not isinstance(tuoi_mu_raw, bool) and tuoi_mu_raw > 0:
        tuoi_mu = int(tuoi_mu_raw)
    else:
        by = la_so.get("birth_year")
        if isinstance(by, (int, float)) and not isinstance(by, bool) and 1900 <= int(by) <= nam_xem:
            tuoi_mu = int(nam_xem) - int(by) + 1

    co_du_lieu_tuoi = tuoi_mu is not None
    nhom = nhom_tuoi_0060(tuoi_mu)
    g_norm = norm_gender(la_so.get("gender"), default="nam")
    gioi = "nu" if g_norm == "nữ" else "nam"
    xung_ho = "chị" if gioi == "nu" else "anh"

    goi = _GOI_THEO_TUOI_GIOI[(nhom, gioi)]
    khoang, ten_gd = _KHOANG_NHAN[nhom]
    if co_du_lieu_tuoi and tuoi_mu < 18:
        khoang = "Dưới 18 tuổi"
        ten_gd = "Khởi lập sớm"
        loi_ich = "Năm Đinh Mùi 2027 ưu tiên nền sức khỏe, thói quen học tập vui và lắng nghe thế mạnh tự nhiên."
        nuoc_di = "Cùng gia đình chọn 1 hoạt động khám phá đúng sở thích và giữ giờ ngủ đều mỗi tối."
        ba_diem = [
            "Thế mạnh bẩm sinh nổi bật giúp bé học nhanh theo đúng tính nết",
            "Nhịp sinh hoạt và sức khỏe nền để lớn khỏe tự nhiên",
            "Cách đồng hành gợi mở thay vì ép khuôn so sánh",
        ]
    else:
        nhip = _nhip_nam_2027(la_so.get("chi"))
        loi_ich = f"{goi['loi_ich_2027']} {nhip}".strip() if nhip else goi["loi_ich_2027"]
        nuoc_di = goi["nuoc_di_tuan_nay"]
        ba_diem = list(goi["ba_diem_cham"])

    return {
        "nhom_tuoi": nhom,
        "khoang_tuoi": khoang,
        "ten_giai_doan": ten_gd,
        "nhan_ngan": f"{khoang} · {ten_gd}" if co_du_lieu_tuoi else f"Thấu kính {ten_gd}",
        "tuoi_mu": tuoi_mu,
        "co_du_lieu_tuoi": co_du_lieu_tuoi,
        "gioi": gioi,
        "xung_ho": xung_ho,
        "nam_xem": int(nam_xem),
        "nam_am_xem": NAM_AM_XEM_MAC_DINH,
        "ba_diem_cham": ba_diem,
        "loi_ich_2027": loi_ich,
        "nuoc_di_tuan_nay": nuoc_di,
        "tieu_de_4_the": dict(goi["tieu_de_4_the"]),
        "tu_dong_phong_chu": bool(co_du_lieu_tuoi and tuoi_mu >= 56),
    }


def khop_gioi_va_tuoi_0060(
    cau: str,
    gender: str | None = None,
    tuoi_mu: int | None = None,
) -> bool:
    """Khóa cứng `0%` câu sách lệch giới tính, lệch lứa tuổi hoặc còn từ đầy tớ phong kiến."""
    s = str(cau or "").strip()
    if not s:
        return False
    if _PHONG_KIEN_CAM.search(s):
        return False

    clean = _CUM_TRUNG_TINH.sub(" ", s)
    g_norm = norm_gender(gender, default="")
    if g_norm == "nam" and _LECH_TREN_NAM.search(clean):
        return False
    if g_norm == "nữ" and _LECH_TREN_NU.search(clean):
        return False

    if tuoi_mu is not None and isinstance(tuoi_mu, (int, float)) and tuoi_mu > 0:
        nhom = nhom_tuoi_0060(int(tuoi_mu))
        pat = _LECH_TUOI.get(nhom)
        if pat and pat.search(clean):
            return False
    return True
