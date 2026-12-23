"""Tên Việt chuẩn cho sao + cung + can + chi — dùng cho render output user-facing."""
from __future__ import annotations

STAR_VI: dict[str, str] = {
    "tu_vi": "Tử Vi", "thien_co": "Thiên Cơ", "thai_duong": "Thái Dương",
    "vu_khuc": "Vũ Khúc", "thien_dong": "Thiên Đồng", "liem_trinh": "Liêm Trinh",
    "lien_trinh": "Liêm Trinh",
    "thien_phu": "Thiên Phủ", "thai_am": "Thái Âm", "tham_lang": "Tham Lang",
    "cu_mon": "Cự Môn", "thien_tuong": "Thiên Tướng", "thien_luong": "Thiên Lương",
    "that_sat": "Thất Sát", "pha_quan": "Phá Quân",
    # Phụ tinh thông dụng
    "van_xuong": "Văn Xương", "van_khuc": "Văn Khúc",
    "ta_phu": "Tả Phụ", "huu_bat": "Hữu Bật",
    "thien_khoi": "Thiên Khôi", "thien_viet": "Thiên Việt",
    "loc_ton": "Lộc Tồn", "thien_ma": "Thiên Mã",
    "kinh_duong": "Kình Dương", "da_la": "Đà La",
    "hoa_tinh": "Hỏa Tinh", "linh_tinh": "Linh Tinh",
    "dia_khong": "Địa Không", "dia_kiep": "Địa Kiếp",
    "hoa_loc": "Hóa Lộc", "hoa_quyen": "Hóa Quyền",
    "hoa_khoa": "Hóa Khoa", "hoa_ky": "Hóa Kỵ",
    # Sao nhỏ và các vòng sao (thiếu thì màn hình hiện mã không dấu: "Co Than")
    "an_quang": "Ân Quang", "bac_si": "Bác Sĩ", "bach_ho": "Bạch Hổ", "bat_toa": "Bát Tọa",
    "benh_phu": "Bệnh Phù", "chi_boi": "Chỉ Bối", "co_than": "Cô Thần", "dai_hao": "Đại Hao", "dai_hao_nien": "Đại Hao",
    "dao_hoa": "Đào Hoa", "dieu_khach": "Điếu Khách", "duong_phu": "Đường Phù", "giai_than": "Giải Thần",
    "ham_tri": "Hàm Trì", "hoa_cai": "Hoa Cái", "hong_loan": "Hồng Loan", "hy_than": "Hỷ Thần",
    "kiep_sat": "Kiếp Sát", "long_duc": "Long Đức", "long_tri": "Long Trì", "luc_si": "Lực Sĩ",
    "luu_ha": "Lưu Hà", "nguyet_duc": "Nguyệt Đức", "nguyet_sat": "Nguyệt Sát", "pha_toai": "Phá Toái",
    "phan_an": "Phan An", "phi_liem": "Phi Liêm", "phong_cao": "Phong Cáo", "phuc_binh": "Phục Binh",
    "phuc_duc_sao": "Phúc Đức", "phuong_cac": "Phượng Các", "qua_tu": "Quả Tú", "quan_phu": "Quan Phù",
    "quoc_an": "Quốc Ấn", "tai_sat": "Tai Sát", "tam_thai": "Tam Thai", "tang_mon": "Tang Môn",
    "tau_thu": "Tấu Thư", "thai_phu": "Thai Phụ", "thai_tue": "Thái Tuế", "thanh_long": "Thanh Long",
    "thien_duc": "Thiên Đức", "thien_giai": "Thiên Giải", "thien_hinh": "Thiên Hình", "thien_hu": "Thiên Hư",
    "thien_hy": "Thiên Hỷ", "thien_khoc": "Thiên Khốc", "thien_khong": "Thiên Không",
    "thien_phuc": "Thiên Phúc", "thien_quan": "Thiên Quan", "thien_quy": "Thiên Quý",
    "thien_rieu": "Thiên Diêu", "thien_sat": "Thiên Sát", "thien_su": "Thiên Sứ", "thien_tai": "Thiên Tài",
    "thien_tho": "Thiên Thọ", "thien_thuong": "Thiên Thương", "thien_tru": "Thiên Trù", "thien_y": "Thiên Y",
    "thieu_am": "Thiếu Âm", "thieu_duong": "Thiếu Dương", "tieu_hao": "Tiểu Hao", "triet": "Triệt",
    "truc_phu": "Trực Phù", "ts_de_vuong": "Đế Vượng", "ts_trang_sinh": "Tràng Sinh", "tu_phu": "Tử Phù",
    "tuan": "Tuần", "tuc_than": "Tức Thần", "tue_dich": "Tuế Dịch", "tue_pha": "Tuế Phá",
    "tuong_quan": "Tướng Quân", "tuong_tinh": "Tướng Tinh", "vong_than": "Vong Thần",
}

CHI_VI: dict[str, str] = {
    "ty": "Tý", "suu": "Sửu", "dan": "Dần", "mao": "Mão",
    "thin": "Thìn", "ti": "Tỵ", "ngo": "Ngọ", "mui": "Mùi",
    "than": "Thân", "dau": "Dậu", "tuat": "Tuất", "hoi": "Hợi",
}

CAN_VI: dict[str, str] = {
    "giap": "Giáp", "at": "Ất", "binh": "Bính", "dinh": "Đinh",
    "mau": "Mậu", "ky": "Kỷ", "canh": "Canh", "tan": "Tân",
    "nham": "Nhâm", "quy": "Quý",
}

PALACE_VI: dict[str, str] = {
    "menh": "Mệnh", "phu_mau": "Phụ Mẫu", "phuc_duc": "Phúc Đức",
    "dien_trach": "Điền Trạch", "quan_loc": "Quan Lộc", "no_boc": "Nô Bộc",
    "thien_di": "Thiên Di", "tat_ach": "Tật Ách", "tai_bach": "Tài Bạch",
    "tu_tuc": "Tử Tức", "phu_the": "Phu Thê", "huynh_de": "Huynh Đệ",
    # chi-based palaces dùng CHI_VI
    **CHI_VI,
}

CUC_VI: dict[str, str] = {
    "thuy_nhi_cuc": "Thủy Nhị Cục", "moc_tam_cuc": "Mộc Tam Cục",
    "kim_tu_cuc": "Kim Tứ Cục", "tho_ngu_cuc": "Thổ Ngũ Cục",
    "hoa_luc_cuc": "Hỏa Lục Cục",
}


def vi_star(s: str) -> str:
    return STAR_VI.get(s.lower().strip(), s.replace("_", " ").title())


def vi_chi(c: str) -> str:
    return CHI_VI.get(c.lower().strip(), c.title())


def vi_can(c: str) -> str:
    return CAN_VI.get(c.lower().strip(), c.title())


def vi_palace(p: str) -> str:
    return PALACE_VI.get(p.lower().strip(), p.replace("_", " ").title())


def vi_cuc(c: str) -> str:
    return CUC_VI.get(c.lower().strip(), c.replace("_", " ").title())
