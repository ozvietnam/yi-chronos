"""Kiểm chứng bộ dịch thế giới nội tâm nghề nghiệp 6 vị thế × 6 nhóm ngành Ngũ hành (`decisions/0061`)."""
from __future__ import annotations

import unicodedata

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa.career_inner_world import (
    INDUSTRIES_6,
    ROLES_6,
    WEALTH_ROLES,
    chuan_hoa_nganh,
    chuan_hoa_vi_the,
    danh_muc_nghe_6x6,
    dich_noi_tam_nghe,
)
from engine.tu_vi.public_sanitize import sanitize_tu_vi_3layer_public


def test_khong_doan_nghe_va_chan_kieu_la():
    class FakeStr:
        def __str__(self) -> str:
            return "ceo"

    assert dich_noi_tam_nghe(None) is None
    assert dich_noi_tam_nghe({}) is None
    assert dich_noi_tam_nghe({"role": "khong_ton_tai", "industry": ""}) is None
    assert chuan_hoa_vi_the(True) is None
    assert chuan_hoa_vi_the(123) is None
    assert chuan_hoa_vi_the(FakeStr()) is None


def test_khu_hoi_12_nhan_danh_muc_va_alias_nfd_dau_cau():
    dm = danh_muc_nghe_6x6()
    assert len(dm["roles"]) == 6
    assert len(dm["industries"]) == 6
    assert len(dm["wealth_roles"]) == 3

    for r in dm["roles"]:
        assert chuan_hoa_vi_the(r["label"]) == r["id"], r
        assert chuan_hoa_vi_the(unicodedata.normalize("NFD", r["label"])) == r["id"], r
    for ind in dm["industries"]:
        assert chuan_hoa_nganh(ind["label"]) == ind["id"], ind
        assert chuan_hoa_nganh(unicodedata.normalize("NFD", ind["label"])) == ind["id"], ind

    assert chuan_hoa_vi_the("CEO!") == "chu_dn"
    assert chuan_hoa_nganh("xuất_nhập_khẩu") == "thuong_mai_xnk"
    assert chuan_hoa_nganh("Tài chính, BĐS") == "tai_chinh_bds"
    assert chuan_hoa_vi_the("Chủ doanh nghiệp") == "chu_dn"
    assert chuan_hoa_vi_the("Nhân viên văn phòng") == "nhan_vien_vp"

    # Giá trị truthy sai không được che khóa dự phòng hợp lệ
    kq = dich_noi_tam_nghe({"role": "invalid", "vi_the": "ceo", "industry": True, "nganh": "xnk."})
    assert kq is not None and kq["role"] == "chu_dn" and kq["industry"] == "thuong_mai_xnk"


def test_ma_tran_6x6_du_36_o_khac_nhau_sach_sanitize_va_khong_long_hai_cham():
    fields = ("ap_luc_noi_tam", "cach_sinh_loc", "tin_hieu_qua_tai", "nuoc_di_nghe_tuan_nay", "loi_dich_lop_1")
    seen = {f: set() for f in fields}
    for role in ROLES_6:
        for industry in INDUSTRIES_6:
            kq = dich_noi_tam_nghe({"role": role, "industry": industry})
            assert kq is not None
            assert kq["role"] == role and kq["industry"] == industry
            assert kq["wealth_role"] in WEALTH_ROLES
            assert kq["element_pair"]
            assert sanitize_tu_vi_3layer_public(kq) == kq
            for field in fields:
                txt = kq[field]
                assert txt and "Nô Bộc" not in txt and "ADR-" not in txt
                assert not paradigm_violations(txt), f"Vi phạm ở ({role}, {industry}).{field}: {txt}"
                seen[field].add(txt)
            # Không lồng hai dấu hai chấm trong cùng mệnh đề hướng sinh lộc
            assert kq["loi_dich_lop_1"].count(":") == 1
    for field in fields:
        assert len(seen[field]) == 36, field


def test_vai_tro_sinh_loc_tie_break_fn_fallback_va_1_chieu():
    # Hòa điểm giữa nguoi_mo_duong (2) và nguoi_giu_kho (2) -> tôn trọng mặc định role="chu_dn" (nguoi_mo_duong)
    la_so_hoa = {
        "fn_to_chi": {"menh": "ty", "quan_loc": "thin", "tai_bach": "than"},
        "chinh_tinh_per_palace": {"thin": ["that_sat"], "than": ["thien_phu"]},
    }
    assert dich_noi_tam_nghe({"role": "chu_dn", "industry": "thuong_mai_xnk"}, la_so_hoa)["wealth_role"] == "nguoi_mo_duong"
    assert dich_noi_tam_nghe({"role": "quan_ly", "industry": "thuong_mai_xnk"}, la_so_hoa)["wealth_role"] == "nguoi_giu_kho"

    # Không có fn_to_chi -> vẫn đọc khóa fn trực tiếp từ build_la_so_input
    la_so_fn = {"chinh_tinh_per_palace": {"quan_loc": ["that_sat"], "tai_bach": ["pha_quan"]}}
    assert dich_noi_tam_nghe({"role": "quan_ly", "industry": "cong_nghe_san_xuat"}, la_so_fn)["wealth_role"] == "nguoi_mo_duong"

    # Dữ liệu la_so sai kiểu không gây crash
    for bad in ({"fn_to_chi": [], "chinh_tinh_per_palace": []}, {"fn_to_chi": {"quan_loc": ["dan"]}, "chinh_tinh_per_palace": {"quan_loc": 123}}, {"chinh_tinh_per_palace": {"quan_loc": "tu_vi"}}):
        assert dich_noi_tam_nghe({"role": "chu_dn", "industry": "thuong_mai_xnk"}, bad)["wealth_role"] == "nguoi_mo_duong"

    # Nhập 1 chiều: không bịa chiều còn lại, không gán cứng "Cố vấn chuyên môn" khi chỉ có ngành
    chi_nganh = dich_noi_tam_nghe({"industry": "xnk"})
    assert chi_nganh["role"] is None and chi_nganh["role_label"] == ""
    assert chi_nganh["wealth_role"] is None and chi_nganh["wealth_role_label"] == "Chưa rõ vai trò"
    assert "Chưa chọn vị thế" not in chi_nganh["loi_dich_lop_1"]

    chi_role = dich_noi_tam_nghe({"role": "quan_ly"})
    assert chi_role["industry"] is None and chi_role["industry_label"] == ""
    assert chi_role["wealth_role"] == "nguoi_giu_kho"
    assert "Chưa chọn nhóm ngành" not in chi_role["loi_dich_lop_1"]


def test_all_12_use_soulmate_profile_layer_ids_accepted():
    from engine.tinh_hoa.career_inner_world import chuan_hoa_nganh, chuan_hoa_vi_the

    role_map = {
        "chu_dn": "chu_dn",
        "quan_ly": "quan_ly",
        "chuyen_gia": "chuyen_gia",
        "nhan_vien": "nhan_vien_vp",
        "sinh_vien": "sinh_vien_chuyen_nghe",
        "tu_do": "tu_do_noi_tro",
    }
    ind_map = {
        "thuong_mai_xnk": "thuong_mai_xnk",
        "tai_chinh_bds": "tai_chinh_bds",
        "cong_nghe_sx": "cong_nghe_san_xuat",
        "y_duoc_giao_duc": "y_duoc_giao_duc_tu_van",
        "nghe_thuat_tt": "nghe_thuat_truyen_thong",
        "dich_vu_doi_song": "dich_vu_doi_song",
    }
    for raw, exp in role_map.items():
        assert chuan_hoa_vi_the(raw) == exp, f"{raw} -> {exp}"
    for raw, exp in ind_map.items():
        assert chuan_hoa_nganh(raw) == exp, f"{raw} -> {exp}"
    assert chuan_hoa_vi_the("Quản lý / Điều hành") == "quan_ly"
    assert chuan_hoa_nganh("Thương mại – XNK") == "thuong_mai_xnk"
