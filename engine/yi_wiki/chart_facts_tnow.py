# -*- coding: utf-8 -*-
"""Rút trích sự thật thuần cho 3 môn trục hiện trường `t_now` (0-LLM, fail-closed).

Phạm vi độc quyền: `phong_thuy`, `dong_y_van_khi`, `nhan_tuong_hoc`.

Nguyên tắc trung thực & an toàn dữ liệu:
- `dong_y_van_khi`: chỉ tự suy 4 cờ mùa (`mua_xuan_sinh_khi`, `mua_ha_nang_luong_cao`,
  `mua_thu_chuyen_se`, `mua_dong_sang_ngan`) từ dữ liệu mùa / tháng dương lịch / ngày ISO /
  tiết khí có thật (ưu tiên `core.tiet_khi.tiet_khi_hien_tai` cho ngày ISO trong 1900..2100),
  và 2 cờ năm (`xet_nam_van_khi`, `tham_chieu_van_khi_nam`) chỉ từ năm nguyên hợp lệ 1900..2100.
  Mọi cờ hành vi / y khoa còn lại CHỈ chuyển tiếp khi caller truyền `bool` tường minh —
  0 bịa dữ liệu, 0 chẩn đoán y khoa.
- `nhan_tuong_hoc`: giữ tương thích ngược `than_khi_on_dinh` (từ `diamond_tnow_nhan_tuong_hoc.json`,
  hỗ trợ cả lồng trong `chart_data["nhan_tuong_hoc"]` lẫn top-level) cùng 18 cờ AST của
  `pack_hien_truong_tnow.json` CHỈ khi caller truyền `bool` tường minh (0 PII, 0 suy đoán sinh trắc).
- `phong_thuy`: 15 cờ AST của `pack_hien_truong_tnow.json` CHỈ khi caller truyền `bool` tường minh
  từ bối cảnh hiện trường (0 bịa mặt bằng).
"""
from __future__ import annotations

import unicodedata
from datetime import date, datetime
from typing import Any, Mapping

TNOW_SCHOOLS: frozenset[str] = frozenset(
    {"phong_thuy", "dong_y_van_khi", "nhan_tuong_hoc"}
)

# Allowlist chính xác 100% cờ AST (ngoài `school_active`) của 3 môn trong `pack_hien_truong_tnow.json`.
TNOW_PACK_AST_FLAGS: dict[str, frozenset[str]] = {
    "dong_y_van_khi": frozenset({
        "ap_dung_binh_khi_nam_giai_doan",
        "ap_dung_can_bang_dong_quyen_hanh",
        "ap_dung_canh_bao_thien_dia_tu_tac",
        "ap_dung_canh_bao_tich_luy_mot_vi_keo_dai",
        "ap_dung_dao_huong_khi_gap_gia_tuong",
        "ap_dung_khung_mua_on_dinh_nhung_khong_tat_dinh",
        "ap_dung_linh_hoat_khi_thoi_tiet_trai_mua",
        "ap_dung_nguong_dung_theo_muc_do_tac_nhan",
        "ap_dung_nhac_lai_than_trong_giu_hoa_khi",
        "ap_dung_nhan_dien_tich_tu_truoc_diem_chuyen_mua",
        "ap_dung_phan_chia_chinh_tri_va_phan_tri",
        "ap_dung_phan_dinh_ro_ngon_tieu_va_goc_ban",
        "ap_dung_phoi_hop_vai_tro_quan_than_ta_su",
        "ap_dung_phong_am_thap_khi_mua_mua_keo_dai",
        "ap_dung_quan_sat_nam_moc_vuong_lan_tho",
        "ap_dung_song_hanh_noi_luc_va_moi_truong",
        "ap_dung_tach_nhieu_bien_dong_nhat_thoi",
        "ap_dung_tham_sat_co_che_gan_voi_khi_nghi",
        "ap_dung_theo_doi_chu_ky_thuong_le",
        "ap_dung_ton_trong_thoi_gian_hoi_phuc",
        "ap_dung_xet_thuan_nghich_thien_khi_va_dia_khi",
        "dat_dao_vi_duoi_lan_tren",
        "de_roi_loan_thanh_hinh",
        "di_nguoc_nhip_dong",
        "di_nguoc_nhip_ha",
        "di_nguoc_nhip_thu",
        "di_nguoc_nhip_xuan",
        "dung_van_khi_thay_chan_doan",
        "mat_luc_kiem_che",
        "mua_dong_sang_ngan",
        "mua_ha_nang_luong_cao",
        "mua_thu_chuyen_se",
        "mua_xuan_sinh_khi",
        "ngoai_le_ap_dung_thuan_vo_khi_chua_xac_minh_that_gia",
        "ngoai_le_bien_dong_keo_dai_thanh_xu_the",
        "ngoai_le_bien_dong_vuot_nguong_tu_hoi_quy",
        "ngoai_le_bieu_hien_be_mat_trung_ban_chat",
        "ngoai_le_chi_nhin_mot_ve_bo_qua_ve_con_lai",
        "ngoai_le_chi_xet_mot_tang_bo_qua_tang_con_lai",
        "ngoai_le_co_ep_triet_de_vuot_qua_nguong",
        "ngoai_le_con_kha_nang_thang_bu_tro_lai",
        "ngoai_le_da_giai_toa_cang_thang_tu_som",
        "ngoai_le_dieu_chinh_qua_tay_gay_lech_moi",
        "ngoai_le_ep_cung_ket_qua_theo_lich_co_dinh",
        "ngoai_le_hieu_nham_la_thu_bac_cao_thap_hoac_don_chat",
        "ngoai_le_khong_gian_song_kho_rao_thoang_khi",
        "ngoai_le_luan_chuyen_da_dang_ngu_vi_vua_phai",
        "ngoai_le_mot_pha_lan_at_can_tiet_che",
        "ngoai_le_mua_gio_on_hoa_tieu_hoa_binh_on",
        "ngoai_le_nham_bieu_hien_ngon_la_nguyen_nhan_goc",
        "ngoai_le_suc_nen_suy_yeu_khong_chiu_duoc",
        "ngoai_le_suy_giam_cap_tinh_hoac_keo_dai",
        "ngoai_le_tach_roi_dau_hieu_khoi_boi_canh_mua",
        "ngoai_le_vi_khi_hau_thuc_dia_dao_nguoc",
        "tham_chieu_van_khi_nam",
        "tin_hieu_moi_som",
        "xet_nam_van_khi",
        "yeu_to_thai_qua",
    }),
    "nhan_tuong_hoc": frozenset({
        "ap_dung_bac_bo_me_tin_van_so_trong_dich_benh",
        "ap_dung_bac_bo_thien_kien_voc_dang_cao_lon",
        "ap_dung_can_bang_on_hoa_va_nguyen_tac",
        "ap_dung_can_bang_suc_ben_the_chat_va_than_thai",
        "ap_dung_canh_bao_hep_hoi_nong_nay",
        "ap_dung_canh_bao_tai_nang_di_kem_co_chap",
        "ap_dung_canh_giac_thoi_do_loi_trong_hop_tac",
        "ap_dung_dat_tam_lam_goc_dien_mao",
        "ap_dung_doc_khi_sac_bien_dong",
        "ap_dung_doi_chieu_doi_xung_hinh_va_than",
        "ap_dung_kiem_soat_quyet_dinh_khoi_dau",
        "ap_dung_kiem_tra_tinh_nhat_quan_loi_noi",
        "ap_dung_nhan_dien_thoi_quen_tho_bao",
        "ap_dung_nhan_ra_thoi_xau_va_kien_quyet_dung",
        "ap_dung_nuoi_duong_chat_khi_than_tuan_hoan",
        "ap_dung_phan_biet_biet_du_va_tu_man",
        "ap_dung_phan_biet_thuc_tai_va_pho_truong",
        "ap_dung_phan_tach_duong_net_tinh_va_khi_sac",
        "ap_dung_tam_chi_dan_dat_nang_luong",
        "ap_dung_tam_dieu_phoi_chu_y_va_phan_tu",
        "ap_dung_tu_soi_xet_ban_than_de_tich_luy",
        "bieu_hien_nhat_thoi_lech",
        "chi_nghe_xa_hoac_sa_da_vun",
        "chi_soi_tinh_thai_be_ngoai",
        "co_phuong_phap_ren_luyen",
        "dan_dat_tap_the",
        "dong_dinh_ca_doi_nguoi",
        "du_lieu_lich_su_roi_rac",
        "dung_mao_dep_thieu_dao_ly",
        "gan_khoa_cu_phu_quy_cu",
        "kiem_tra_phong_cach_lam_viec",
        "loi_noi_sac_ben",
        "ngoai_hinh_khac_biet",
        "ngoai_le_biet_lang_nghe_phan_bien_va_dieu_chinh_kip_thoi",
        "ngoai_le_bo_qua_nhip_nghi_ngoi_suc_khoe_co_the",
        "ngoai_le_cap_nhat_ke_hoach_minh_bach_khi_du_lieu_doi",
        "ngoai_le_chi_nhin_ngoai_hinh_to_cao_de_tin_cay",
        "ngoai_le_do_loi_dich_benh_y_khoa_cho_nhan_qua_sieu_nhien",
        "ngoai_le_do_loi_hoan_toan_cho_so_phan_tinh",
        "ngoai_le_dong_hoa_duong_net_tinh_thanh_dinh_menh",
        "ngoai_le_giu_nhan_dang_cap_phong_kien_hoac_xem_ngoai_hinh",
        "ngoai_le_gop_y_thang_than_co_chung_cu_va_sua_cung",
        "ngoai_le_kiet_suc_the_chat_hoac_phan_xet_tuoi_tho",
        "ngoai_le_ne_tranh_phan_bien_bao_ve_su_that",
        "ngoai_le_nguoi_moi_thieu_trai_nghiem_vo_doan",
        "ngoai_le_nham_biet_du_thanh_luoi_bieng_ngung_hoc",
        "ngoai_le_nham_on_hoa_thanh_ba_phai_ne_tranh",
        "ngoai_le_phan_biet_tuyen_chon_theo_chieu_cao",
        "ngoai_le_quy_tinh_cach_tho_bao_tu_ngoai_hinh",
        "ngoai_le_suy_dien_dao_duc_nguoc_tu_guong_mat_tinh",
        "ngoai_le_tach_roi_tam_an_va_nhip_sinh_hoat",
        "ngoai_le_thay_the_cham_soc_y_khoa_khi_suy_nhuoc",
        "ngoai_le_tin_so_menh_bat_bien_khong_the_chuyen_hoa",
        "ngoai_le_trinh_bay_ro_rang_kem_ket_qua_kiem_chung",
        "nhan_xet_do_ngay_thang",
        "quan_sat_nang_luong_tnow",
        "than_sac_tinh_tai_nhat_quan",
        "thieu_ky_luat_ban_than",
        "tu_bien_thieu_goc_that",
        "ve_ngoai_thanh_nha_nhung_lech",
    }),
    "phong_thuy": frozenset({
        "ap_dung_bac_bo_thuoc_so_cung_cuu_tinh",
        "ap_dung_canh_bao_hai_chieu_xung_cuong_ep",
        "ap_dung_chuoi_tuong_sinh_dat_khi_nuoc",
        "ap_dung_chuyen_bac_dia_hinh_tu_doc_sang_em",
        "ap_dung_de_cao_thuc_dia_hon_ly_thuyet_suong",
        "ap_dung_dieu_chinh_nong_sau_theo_nen_dat",
        "ap_dung_doc_tam_xa_the_va_tam_gan_hinh",
        "ap_dung_doc_vi_cao_do_dong_bang_chong_ung",
        "ap_dung_dong_bang_co_nuoc_chan_ngang",
        "ap_dung_hinh_the_hoi_tu_giu_am_thong_thoang",
        "ap_dung_hinh_the_uoc_le_khong_cau_ne",
        "ap_dung_kiem_dinh_co_ly_nen_dat_min_chat",
        "ap_dung_lien_ket_ngoai_canh_va_noi_that",
        "ap_dung_nhan_hinh_sat_khi_thuc_chung",
        "ap_dung_phan_biet_da_min_am_tuoi_va_da_du",
        "ap_dung_phan_biet_go_da_va_suon_dat",
        "ap_dung_quy_uoc_toa_do_bon_phia_cuc_bo",
        "ap_dung_sinh_khi_trong_nen_dat_tu_nhien",
        "ap_dung_tim_diem_dung_tich_tu_trong_dong_lon",
        "ap_dung_tuy_bien_theo_hien_truong_khong_khuon_mau",
        "ap_dung_uu_tien_thuy_gioi_truoc_chan_gio",
        "bit_kin_thieu_doi_luu",
        "chan_duong_xa_hoac_hut_nguoc",
        "chi_khao_sat_mot_khung_gio",
        "chuyen_pha_can_giao_dien",
        "co_cua_thoat_hiem_phan_cap",
        "co_mat_nuoc_lon_doi_ung",
        "dia_diem_suon_nui_thuc",
        "doan_eo_hep_dot_ngot",
        "dong_nuoc_xa_thang_quay_lung",
        "hai_mo_hai_kin_co_loc",
        "kieu_chan_huong_don_sang",
        "nghieng_cuc_doan_mot_phe",
        "ngoai_le_chi_nhin_mau_dat_bo_qua_khoan_tham",
        "ngoai_le_co_giai_phap_dieu_tiet_vi_khi_hau",
        "ngoai_le_co_tieu_chuan_ky_thuat_ket_cau",
        "ngoai_le_cot_nen_thap_hon_muc_trieu_hoac_mua_lu",
        "ngoai_le_da_phong_hoa_vo_vun_de_sat_lo",
        "ngoai_le_dat_cat_roi_mat_giu_am_hoac_ngap_bun",
        "ngoai_le_diem_dung_bi_xoi_lo_hoac_ngap_ung",
        "ngoai_le_dut_gay_truot_lo_dia_chat",
        "ngoai_le_gio_lu_xoc_thang_khong_che",
        "ngoai_le_khoang_cach_xay_dung_toi_thieu",
        "ngoai_le_kin_bit_tu_khi_gay_am_moc",
        "ngoai_le_nen_dat_o_nhiem_hoac_tho_can",
        "ngoai_le_nuoc_dong_tu_gay_ung_ngap",
        "ngoai_le_san_lap_tho_bao_pha_vo_thuy_van",
        "ngoai_le_suy_dien_cam_tinh_bo_qua_thuc_dia",
        "ngoai_le_tach_roi_khong_gian_trong_va_ngoai",
        "ngoai_le_tang_dat_yeu_hoac_ngam_cao",
        "ngoai_le_than_bi_hoa_hoac_che_kin_thong_gio",
        "ngoai_le_tu_duy_chu_quan_thieu_do_dac",
        "ngoai_le_vach_doc_dut_gay_hoac_tai_tao_gia",
        "ngoai_le_xung_dot_vi_mo_va_vi_mo",
        "quy_dat_do_thi_hep",
        "thieu_cach_am_rieng_tu",
        "thieu_xet_ly_khi",
    }),
}

# Cờ bổ sung từ `diamond_tnow_nhan_tuong_hoc.json`, `diamond_seeds_upgrade.json` và `pack_w4_rule_cards_full_12_schools.json`.
TNOW_DIAMOND_EXTRA_FLAGS: dict[str, frozenset[str]] = {
    "dong_y_van_khi": frozenset({
        "lam_dung_tac_nhan_manh_qua_nguong",
        "xuat_hien_gia_tuong_dao_nguoc",
        "thien_dia_tu_tac_mat_nhip_bu",
        "bien_dong_dot_ngot_ngoai_chu_ky",
        "thoi_tiet_thuc_te_trai_mua_lich",
        "tich_tu_mot_chieu_keo_dai",
        "ap_cung_phan_hoi_khi_co_dinh",
        "ap_dung_dy_dseed_tiet_che_khi_cuc_thinh",
        "ap_dung_dy_dseed_giu_hoa_khi_mua",
        "ngoai_le_dy_dseed_tu_co_lap_che_mat",
    }),
    "nhan_tuong_hoc": frozenset({
        "than_khi_on_dinh",
        "chi_xet_khi_sac_thieu_tinh_than_tam",
        "voc_dang_to_lon_nhung_than_khi_yeu",
        "mat_nen_noi_tam_nong_nay",
        "hanh_vi_tho_bao_thieu_can_trong",
        "do_loi_cho_nguoi_nhe_loi_minh",
        "do_dich_benh_cho_van_so_ngoai_duong",
        "nhan_ra_dieu_xau_va_kien_quyet_sua",
    }),
    "phong_thuy": frozenset({
        "thuoc_sach_vo_thieu_khao_sat_thuc_dia",
        "can_thiep_cuong_ep_trai_tu_nhien",
        "da_gion_min_am_tuoi_ngoai_le",
        "dong_bang_co_mat_nuoc_chan_giu",
        "do_cung_ngan_tram_thuoc_may_moc",
        "ap_thuoc_cuu_tinh_cung_cho_moi_dia_hinh",
        "am_duong_doi_khang_sai_the",
        "ap_dung_pt_dseed_tang_phong_tu_khi",
        "ap_dung_pt_dseed_ngoai_khi_giu_sinh_khi",
        "ap_dung_pt_dseed_hanh_khi_theo_dia_the",
        "ngoai_le_pt_dseed_kin_bit_tu_dong_khi",
        "ngoai_le_pt_dseed_huy_dong_nuoc_mat_tu",
    }),
}

# Các trường được kiểm bằng `HAS_KEY` trong `when_ast` (giá trị `False` phải vắng mặt để không kích hoạt nhầm).
_HAS_KEY_WHEN_FLAGS: dict[str, frozenset[str]] = {
    "dong_y_van_khi": frozenset({
        "mua_xuan_sinh_khi",
        "mua_ha_nang_luong_cao",
        "mua_thu_chuyen_se",
        "mua_dong_sang_ngan",
        "tin_hieu_moi_som",
        "yeu_to_thai_qua",
        "xet_nam_van_khi",
        "tham_chieu_van_khi_nam",
    }),
    "nhan_tuong_hoc": frozenset({
        "ngoai_hinh_khac_biet",
        "loi_noi_sac_ben",
        "dan_dat_tap_the",
        "du_lieu_lich_su_roi_rac",
        "nhan_xet_do_ngay_thang",
        "kiem_tra_phong_cach_lam_viec",
        "bieu_hien_nhat_thoi_lech",
        "quan_sat_nang_luong_tnow",
    }),
    "phong_thuy": frozenset(),
}

_SEASON_FLAGS: tuple[str, ...] = (
    "mua_xuan_sinh_khi",
    "mua_ha_nang_luong_cao",
    "mua_thu_chuyen_se",
    "mua_dong_sang_ngan",
)

_YEAR_FLAGS: tuple[str, ...] = (
    "xet_nam_van_khi",
    "tham_chieu_van_khi_nam",
)

# Thứ tự 24 tiết khí theo `core.tiet_khi.TEN_TIET_KHI`: 0 Đông chí .. 23 Đại tuyết.
_TIET_IDX_TO_SEASON_FLAG: tuple[str, ...] = (
    "mua_dong_sang_ngan",     # 0 Đông chí
    "mua_dong_sang_ngan",     # 1 Tiểu hàn
    "mua_dong_sang_ngan",     # 2 Đại hàn
    "mua_xuan_sinh_khi",      # 3 Lập xuân
    "mua_xuan_sinh_khi",      # 4 Vũ thủy
    "mua_xuan_sinh_khi",      # 5 Kinh trập
    "mua_xuan_sinh_khi",      # 6 Xuân phân
    "mua_xuan_sinh_khi",      # 7 Thanh minh
    "mua_xuan_sinh_khi",      # 8 Cốc vũ
    "mua_ha_nang_luong_cao",  # 9 Lập hạ
    "mua_ha_nang_luong_cao",  # 10 Tiểu mãn
    "mua_ha_nang_luong_cao",  # 11 Mang chủng
    "mua_ha_nang_luong_cao",  # 12 Hạ chí
    "mua_ha_nang_luong_cao",  # 13 Tiểu thử
    "mua_ha_nang_luong_cao",  # 14 Đại thử
    "mua_thu_chuyen_se",      # 15 Lập thu
    "mua_thu_chuyen_se",      # 16 Xử thử
    "mua_thu_chuyen_se",      # 17 Bạch lộ
    "mua_thu_chuyen_se",      # 18 Thu phân
    "mua_thu_chuyen_se",      # 19 Hàn lộ
    "mua_thu_chuyen_se",      # 20 Sương giáng
    "mua_dong_sang_ngan",     # 21 Lập đông
    "mua_dong_sang_ngan",     # 22 Tiểu tuyết
    "mua_dong_sang_ngan",     # 23 Đại tuyết
)

# Dự phòng theo tháng dương lịch Đông phương (Lập Xuân ~T2, Lập Hạ ~T5, Lập Thu ~T8, Lập Đông ~T11).
_MONTH_TO_SEASON_FLAG: dict[int, str] = {
    2: "mua_xuan_sinh_khi",
    3: "mua_xuan_sinh_khi",
    4: "mua_xuan_sinh_khi",
    5: "mua_ha_nang_luong_cao",
    6: "mua_ha_nang_luong_cao",
    7: "mua_ha_nang_luong_cao",
    8: "mua_thu_chuyen_se",
    9: "mua_thu_chuyen_se",
    10: "mua_thu_chuyen_se",
    11: "mua_dong_sang_ngan",
    12: "mua_dong_sang_ngan",
    1: "mua_dong_sang_ngan",
}


def _norm_ascii(raw: Any) -> str:
    if not isinstance(raw, str):
        return ""
    s = raw.strip().lower().replace("đ", "d")
    s = "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
    return " ".join(s.split())


_TIET_NAME_TO_SEASON_FLAG: dict[str, str] = {
    _norm_ascii(name): _TIET_IDX_TO_SEASON_FLAG[idx]
    for idx, name in enumerate((
        "Đông chí", "Tiểu hàn", "Đại hàn", "Lập xuân", "Vũ thủy", "Kinh trập",
        "Xuân phân", "Thanh minh", "Cốc vũ", "Lập hạ", "Tiểu mãn", "Mang chủng",
        "Hạ chí", "Tiểu thử", "Đại thử", "Lập thu", "Xử thử", "Bạch lộ",
        "Thu phân", "Hàn lộ", "Sương giáng", "Lập đông", "Tiểu tuyết", "Đại tuyết",
    ))
}

_SEASON_ALIAS_TO_FLAG: dict[str, str] = {
    "xuan": "mua_xuan_sinh_khi",
    "mua xuan": "mua_xuan_sinh_khi",
    "spring": "mua_xuan_sinh_khi",
    "ha": "mua_ha_nang_luong_cao",
    "he": "mua_ha_nang_luong_cao",
    "mua ha": "mua_ha_nang_luong_cao",
    "mua he": "mua_ha_nang_luong_cao",
    "summer": "mua_ha_nang_luong_cao",
    "thu": "mua_thu_chuyen_se",
    "mua thu": "mua_thu_chuyen_se",
    "autumn": "mua_thu_chuyen_se",
    "fall": "mua_thu_chuyen_se",
    "dong": "mua_dong_sang_ngan",
    "mua dong": "mua_dong_sang_ngan",
    "winter": "mua_dong_sang_ngan",
}


def _valid_year(val: Any) -> int | None:
    if isinstance(val, int) and not isinstance(val, bool) and 1900 <= val <= 2100:
        return val
    return None


def _valid_month(val: Any) -> int | None:
    if isinstance(val, int) and not isinstance(val, bool) and 1 <= val <= 12:
        return val
    return None


def _parse_iso_dt(raw: Any) -> datetime | None:
    if not isinstance(raw, str):
        return None
    s = raw.strip()
    if not s:
        return None
    if len(s) == 10:
        try:
            d = date.fromisoformat(s)
            return datetime(d.year, d.month, d.day, 12, 0)
        except ValueError:
            return None
    norm = s.replace(" ", "T")
    if norm.endswith(("Z", "z")):
        norm = norm[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(norm)
    except ValueError:
        return None


def _season_flag_from_iso_dt(dt: datetime) -> str | None:
    if not (1900 <= dt.year <= 2100):
        return None
    try:
        from core.tiet_khi import tiet_khi_hien_tai

        idx, _ = tiet_khi_hien_tai(dt)
        if 0 <= idx < len(_TIET_IDX_TO_SEASON_FLAG):
            return _TIET_IDX_TO_SEASON_FLAG[idx]
    except Exception:
        pass
    return _MONTH_TO_SEASON_FLAG.get(dt.month)


def _copy_explicit_bools(
    school: str,
    payload: Mapping[str, Any],
    out: dict[str, Any],
) -> set[str]:
    """Sao chép chỉ các cờ `bool` tường minh trong allowlist; trả tập khóa caller đã khai."""
    allowed = TNOW_PACK_AST_FLAGS[school] | TNOW_DIAMOND_EXTRA_FLAGS.get(school, frozenset())
    has_key_fields = _HAS_KEY_WHEN_FLAGS[school]
    explicit_keys: set[str] = set()
    for key, val in payload.items():
        if not isinstance(key, str) or key not in allowed or not isinstance(val, bool):
            continue
        explicit_keys.add(key)
        if key in has_key_fields:
            if val is True:
                out[key] = True
        else:
            out[key] = val
    return explicit_keys


def _extract_dong_y_van_khi(payload: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    explicit_keys = _copy_explicit_bools("dong_y_van_khi", payload, out)

    iso_dt = _parse_iso_dt(payload.get("date"))
    if iso_dt is not None and not (1900 <= iso_dt.year <= 2100):
        iso_dt = None

    # Chỉ tự suy 4 cờ mùa khi caller không tự truyền bool tường minh cho bất kỳ cờ mùa nào.
    if not (explicit_keys & set(_SEASON_FLAGS)):
        season_flag = _TIET_NAME_TO_SEASON_FLAG.get(_norm_ascii(payload.get("tiet_khi")))
        if season_flag is None:
            season_flag = _SEASON_ALIAS_TO_FLAG.get(_norm_ascii(payload.get("season") or payload.get("mua")))
        if season_flag is None and iso_dt is not None:
            season_flag = _season_flag_from_iso_dt(iso_dt)
        if season_flag is None:
            month_val = _valid_month(payload.get("solar_month"))
            if month_val is None:
                month_val = _valid_month(payload.get("month"))
            if month_val is not None:
                season_flag = _MONTH_TO_SEASON_FLAG.get(month_val)
        if season_flag is not None:
            out[season_flag] = True

    # Chỉ tự suy 2 cờ năm khi có năm nguyên hợp lệ 1900..2100.
    year_val = _valid_year(payload.get("year"))
    if year_val is None:
        year_val = _valid_year(payload.get("nam"))
    if year_val is None and iso_dt is not None:
        year_val = _valid_year(iso_dt.year)
    if year_val is not None:
        for yk in _YEAR_FLAGS:
            if yk not in explicit_keys:
                out[yk] = True

    return out


def extract_tnow_facts(school: str, chart_data: Mapping[str, Any] | None) -> dict[str, Any]:
    """Rút biến sự thật cho 3 môn trục `t_now`; fail-closed với mọi đầu vào rỗng hoặc sai kiểu."""
    if school not in TNOW_SCHOOLS or not isinstance(chart_data, Mapping):
        return {}
    raw = chart_data.get(school)
    payload: Mapping[str, Any] = raw if isinstance(raw, Mapping) else {}

    if school == "dong_y_van_khi":
        return _extract_dong_y_van_khi(payload)

    out: dict[str, Any] = {}
    _copy_explicit_bools(school, payload, out)
    if school == "nhan_tuong_hoc" and "than_khi_on_dinh" not in out:
        top_val = chart_data.get("than_khi_on_dinh")
        if isinstance(top_val, bool):
            out["than_khi_on_dinh"] = top_val
    return out
