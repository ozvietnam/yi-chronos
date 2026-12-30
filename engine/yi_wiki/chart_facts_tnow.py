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
        "tham_chieu_van_khi_nam",
        "tin_hieu_moi_som",
        "xet_nam_van_khi",
        "yeu_to_thai_qua",
    }),
    "nhan_tuong_hoc": frozenset({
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
        "nhan_xet_do_ngay_thang",
        "quan_sat_nang_luong_tnow",
        "than_sac_tinh_tai_nhat_quan",
        "thieu_ky_luat_ban_than",
        "tu_bien_thieu_goc_that",
        "ve_ngoai_thanh_nha_nhung_lech",
    }),
    "phong_thuy": frozenset({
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
        "quy_dat_do_thi_hep",
        "thieu_cach_am_rieng_tu",
        "thieu_xet_ly_khi",
    }),
}

# Cờ bổ sung từ `diamond_tnow_nhan_tuong_hoc.json` và `pack_w4_rule_cards_full_12_schools.json`.
TNOW_DIAMOND_EXTRA_FLAGS: dict[str, frozenset[str]] = {
    "dong_y_van_khi": frozenset({
        "lam_dung_tac_nhan_manh_qua_nguong",
        "xuat_hien_gia_tuong_dao_nguoc",
        "thien_dia_tu_tac_mat_nhip_bu",
        "bien_dong_dot_ngot_ngoai_chu_ky",
        "thoi_tiet_thuc_te_trai_mua_lich",
        "tich_tu_mot_chieu_keo_dai",
        "ap_cung_phan_hoi_khi_co_dinh",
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
