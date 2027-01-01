"""Kiểm thử Đợt 267: chuẩn hóa Unicode NFD/hoa-thường/khoảng trắng cho giới tính trong engine/tu_vi/."""
from __future__ import annotations

import unicodedata

from engine.tu_vi._gender import norm_gender
from engine.tu_vi.cach_cuc_sach import _La, ghep
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.tu_vi.hoa_linh_phai import cac_loi
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.phu_the.cung_lien_quan import build_cross_reference
from engine.tu_vi.phu_the.dieu_kien import (
    GENDER_FEMALE_KEYS,
    GENDER_MALE_KEYS,
    check_condition,
)
from engine.tu_vi.phu_the.lien_cung import _Q135_nam_tu_vi_phu_the_vo_nen_co_su_nghiep
from engine.tu_vi.phu_the.toan_canh import _Q18_thien_ma_da_la_sat_phu
from engine.tu_vi.phu_the.trong_cung import _detect_thai_duong_thai_am_for_phu_the
from engine.tu_vi.phu_the_partner_traits import _gender_norm, build_partner_traits
from engine.tu_vi.sao_q3 import bac_si_belt

NFC_NU = unicodedata.normalize("NFC", "nữ")
NFD_NU = unicodedata.normalize("NFD", "nữ")
REV_NFD_NU = "nu\u0303\u031b"
assert NFD_NU != NFC_NU


def _sample_chart(gender: str = "nữ") -> dict:
    return cast_la_so_from_birth(birth_datetime_local="1992-08-15T09:00:00", gender=gender)


def test_norm_gender_helper() -> None:
    for val in (NFC_NU, NFD_NU, REV_NFD_NU, f"  {NFD_NU.upper()}  ", "nu", "FEMALE", "f", "nữ mệnh"):
        assert norm_gender(val) == "nữ"
    for val in ("nam", "NAM", "  nam  ", "male", "M", "nam mệnh"):
        assert norm_gender(val) == "nam"
    assert norm_gender("", default="") == ""
    assert norm_gender(None, default="") == ""
    assert norm_gender("null", default="") == ""
    assert norm_gender("unknown", default="nam") == "nam"


def test_cach_cuc_sach_nfd_gender() -> None:
    ls_nfc = _sample_chart(NFC_NU)
    ls_nfd = dict(ls_nfc, gender=f"  {NFD_NU}  ")
    ls_rev = dict(ls_nfc, gender=REV_NFD_NU)
    ls_nam = dict(ls_nfc, gender="nam")

    vao = build_la_so_input(ls_nfc, NFC_NU)
    assert _La(ls_nfd, vao["menh_palace"], vao).gioi == "nu"
    assert _La(ls_rev, vao["menh_palace"], vao).gioi == "nu"
    assert _La(ls_nam, vao["menh_palace"], vao).gioi == "nam"
    assert ghep(ls_nfd) == ghep(ls_nfc)
    assert ghep(ls_rev) == ghep(ls_nfc)


def test_hoa_linh_phai_and_sao_q3_case_trim() -> None:
    # Giáp = can dương -> nam thuận, nữ nghịch; dùng giờ Mão (gio=3, tránh đối xứng Ngọ ±6 mod 12)
    hl_nam = cac_loi("Giáp", "Dần", "Mão", "nam")
    hl_nam_ws = cac_loi("Giáp", "Dần", "Mão", "  NAM  ")
    hl_nu = cac_loi("Giáp", "Dần", "Mão", NFD_NU)
    assert hl_nam_ws == hl_nam
    assert hl_nu != hl_nam

    bs_nam = bac_si_belt(2, "Giáp", "nam")
    bs_nam_ws = bac_si_belt(2, "Giáp", "  Nam ")
    bs_nu = bac_si_belt(2, "Giáp", NFD_NU)
    assert bs_nam_ws == bs_nam
    assert bs_nu != bs_nam


def test_la_so_input_builder_gender_normalization() -> None:
    ls = _sample_chart(NFC_NU)
    assert build_la_so_input(ls, "  Nam  ")["gender"] == "M"
    assert build_la_so_input(ls, "M")["gender"] == "M"
    assert build_la_so_input(ls, NFD_NU)["gender"] == "F"
    assert build_la_so_input(ls, REV_NFD_NU)["gender"] == "F"
    assert build_la_so_input(ls, "")["gender"] == "F"


def test_phu_the_partner_traits_nfd_gender() -> None:
    ls = _sample_chart(NFC_NU)
    assert _gender_norm(NFD_NU) == "nữ"
    assert _gender_norm(REV_NFD_NU) == "nữ"
    assert _gender_norm("  Nam  ") == "nam"

    res_nfc = build_partner_traits(ls, NFC_NU)
    res_nfd = build_partner_traits(ls, f" {NFD_NU.upper()} ")
    assert res_nfd["role"] == "chồng"
    assert res_nfd["gender_input"] == "nữ"
    assert res_nfd == res_nfc


def test_phu_the_cung_lien_quan_consistent_roles_for_nfd() -> None:
    ls = _sample_chart(NFC_NU)
    ref_nfc = build_cross_reference(ls, NFC_NU, birth_year=1992)
    ref_nfd = build_cross_reference(ls, f"  {NFD_NU}  ", birth_year=1992)
    assert ref_nfd == ref_nfc
    assert ref_nfd["thai_duong_thai_am"]["gender"] == "nữ"
    assert "Nữ mệnh" in ref_nfd["thai_duong_thai_am"]["note"]

    ref_nam = build_cross_reference(ls, "  Nam  ", birth_year=1992)
    assert ref_nam["thai_duong_thai_am"]["gender"] == "nam"
    assert "Nam mệnh" in ref_nam["thai_duong_thai_am"]["note"]


def test_phu_the_dieu_kien_nfd_and_empty_gender() -> None:
    ls = _sample_chart(NFC_NU)
    f_key = next(iter(GENDER_FEMALE_KEYS))
    m_key = next(iter(GENDER_MALE_KEYS))

    assert check_condition(f_key, ls, NFD_NU)[0] is True
    assert check_condition(f_key, ls, REV_NFD_NU)[0] is True
    assert check_condition(f_key, ls, "nam")[0] is False
    assert check_condition(f_key, ls, "")[0] is False

    assert check_condition(m_key, ls, "  Nam  ")[0] is True
    assert check_condition(m_key, ls, "M")[0] is True
    assert check_condition(m_key, ls, NFD_NU)[0] is False
    assert check_condition(m_key, ls, "")[0] is False


def test_phu_the_toan_canh_trong_cung_lien_cung_nfd() -> None:
    ls = _sample_chart(NFC_NU)

    q18_nfd = _Q18_thien_ma_da_la_sat_phu(ls, NFD_NU)
    assert q18_nfd.get("note") != "Chỉ áp dụng cho nữ mệnh"
    q18_nam = _Q18_thien_ma_da_la_sat_phu(ls, "nam")
    assert q18_nam == {"detected": False, "note": "Chỉ áp dụng cho nữ mệnh"}
    q18_empty = _Q18_thien_ma_da_la_sat_phu(ls, "")
    assert q18_empty == {"detected": False, "note": "Chỉ áp dụng cho nữ mệnh"}

    tc_nam = _detect_thai_duong_thai_am_for_phu_the(ls, "  Nam  ")
    assert tc_nam["key_star"] == "Thái Âm"
    tc_nu = _detect_thai_duong_thai_am_for_phu_the(ls, NFD_NU)
    assert tc_nu["key_star"] == "Thái Dương"
    tc_empty = _detect_thai_duong_thai_am_for_phu_the(ls, "")
    assert tc_empty["key_star"] == "Thái Dương"

    pt = next(p for p in ls["palaces"] if p["name"] == "Phu Thê")
    ls_tuvi = {
        **ls,
        "gender": "  Nam  ",
        "chinh_tinh": {**ls["chinh_tinh"], "Tử Vi": pt["branch_index"]},
    }
    assert _Q135_nam_tu_vi_phu_the_vo_nen_co_su_nghiep(ls_tuvi)["detected"] is True
    assert _Q135_nam_tu_vi_phu_the_vo_nen_co_su_nghiep({**ls_tuvi, "gender": ""})["detected"] is False
    assert _Q135_nam_tu_vi_phu_the_vo_nen_co_su_nghiep({**ls_tuvi, "gender": NFD_NU})["detected"] is False
