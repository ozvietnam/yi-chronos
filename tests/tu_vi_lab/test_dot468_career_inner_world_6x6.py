"""Kiểm chứng bộ dịch thế giới nội tâm nghề nghiệp 6 vị thế × 6 nhóm ngành Ngũ hành (`decisions/0061`)."""
from __future__ import annotations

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


def test_khong_doan_nghe_khi_thieu_boi_canh():
    assert dich_noi_tam_nghe(None) is None
    assert dich_noi_tam_nghe({}) is None
    assert dich_noi_tam_nghe({"role": "khong_ton_tai", "industry": ""}) is None


def test_ma_tran_6x6_du_36_o_khac_nhau_va_sach_paradigm():
    dm = danh_muc_nghe_6x6()
    assert len(dm["roles"]) == 6
    assert len(dm["industries"]) == 6
    assert len(dm["wealth_roles"]) == 3

    seen_loi_dich = set()
    for role in ROLES_6:
        for industry in INDUSTRIES_6:
            kq = dich_noi_tam_nghe({"role": role, "industry": industry})
            assert kq is not None
            assert kq["role"] == role and kq["industry"] == industry
            assert kq["wealth_role"] in WEALTH_ROLES
            assert kq["element_pair"]
            for field in (
                "ap_luc_noi_tam",
                "cach_sinh_loc",
                "tin_hieu_qua_tai",
                "nuoc_di_nghe_tuan_nay",
                "loi_dich_lop_1",
            ):
                txt = kq[field]
                assert txt and "Nô Bộc" not in txt and "ADR-" not in txt
                assert not paradigm_violations(txt), f"Vi phạm ở ({role}, {industry}).{field}: {txt}"
            seen_loi_dich.add(kq["loi_dich_lop_1"])
    assert len(seen_loi_dich) == 36


def test_alias_tieng_viet_va_vai_tro_sinh_loc_tu_la_so():
    assert chuan_hoa_vi_the("Chủ doanh nghiệp") == "chu_dn"
    assert chuan_hoa_nganh("Xuất nhập khẩu") == "thuong_mai_xnk"
    assert chuan_hoa_vi_the("Nhân viên văn phòng") == "nhan_vien_vp"
    assert chuan_hoa_nganh("Tài chính - BĐS") == "tai_chinh_bds"

    la_so_giu_kho = {
        "fn_to_chi": {"menh": "ty", "quan_loc": "thin", "tai_bach": "than"},
        "chinh_tinh_per_palace": {"ty": ["thien_phu"], "thin": ["vu_khuc"], "than": ["thien_tuong"]},
    }
    kq = dich_noi_tam_nghe({"vi_the": "CEO", "nganh": "XNK"}, la_so_giu_kho)
    assert kq is not None
    assert kq["role"] == "chu_dn" and kq["industry"] == "thuong_mai_xnk"
    assert kq["wealth_role"] == "nguoi_giu_kho"
    assert kq["wealth_role_label"] == "Người giữ kho"

    la_so_co_van = {
        "fn_to_chi": {"menh": "ty", "quan_loc": "thin", "tai_bach": "than"},
        "chinh_tinh_per_palace": {"ty": ["thien_co"], "thin": ["thien_luong"], "than": ["cu_mon"]},
    }
    assert dich_noi_tam_nghe({"role": "chu_dn", "industry": "cong_nghe_san_xuat"}, la_so_co_van)["wealth_role"] == "co_van_chuyen_mon"

    # Chỉ có 1 chiều vẫn dịch sạch mà không bịa chiều còn lại
    chi_nganh = dich_noi_tam_nghe({"industry": "xnk"})
    assert chi_nganh["role"] is None and chi_nganh["role_label"] == "Chưa chọn vị thế"
    assert chi_nganh["industry"] == "thuong_mai_xnk"
