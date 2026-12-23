"""Hôn nhân và sự nghiệp trên lá mẫu 1988-06-05 23:30 (Mậu Thìn, Mậu Ngọ, Nhâm Thìn, Canh Tý).

Các con số mong đợi tính tay từ bốn trụ và từ bảng của sách, không lấy từ kết quả của máy.
Quy tắc chung của sổ câu sách nằm ở `tests/test_bat_tu_so_doi_song.py`.
"""
from __future__ import annotations

import pytest

from engine.bat_tu import analyze_hon_nhan, analyze_su_nghiep, cast_bat_tu
from engine.bat_tu import so_luan


@pytest.fixture(scope="module")
def founder_state():
    return cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh", gender="nam")


@pytest.fixture(scope="module")
def hn(founder_state):
    return analyze_hon_nhan(founder_state)


@pytest.fixture(scope="module")
def sn(founder_state):
    return analyze_su_nghiep(founder_state)


# ─── Hôn nhân ───────────────────────────────────────────────────────────────

def test_hn_cac_muc(hn):
    for k in ("method_id", "source_ref", "paradigm_guard", "gender", "cung_phoi", "partner_star", "loi_sach",
              "loi_sach_rong", "warnings", "special_stars", "timing_suggestions", "overall", "cho_sach_lech", "closing"):
        assert k in hn, k
    assert hn["method_id"] == "bat_tu_hon_nhan_v2"
    assert "không đoán" in hn["paradigm_guard"] and "chương 15" in hn["source_ref"]


def test_hn_cung_phoi_la_chi_ngay_thin(hn):
    cp = hn["cung_phoi"]
    assert cp["branch"] == "Thìn" and cp["branch_element"] == "thổ"
    assert [t["stem"] for t in cp["tang_can"]] == ["Mậu", "Ất", "Quý"]          # nhân nguyên của Thìn
    assert [t["thap_than"] for t in cp["tang_can"]] == ["Thất Sát", "Thương Quan", "Kiếp Tài"]
    assert cp["dao_hoa_chi"] == "Dậu" and cp["has_dao_hoa_in_chart"] is False     # thân tý thìn: đào hoa ở dậu


def test_hn_sao_vo_la_tai_chi_co_dinh_trong_ngo(hn):
    ps = hn["partner_star"]
    assert (ps["main_star"], ps["secondary_star"]) == ("Chính Tài", "Thiên Tài")
    assert ps["visible_positions"] == [] and ps["total_count"] == 1
    assert "Đinh" in ps["hidden_positions"][0] and "Ngọ" in ps["hidden_positions"][0]


def test_hn_cau_sach_khop_la_mau(hn):
    """Thìn là hoa cái của năm, ngày Thìn; Mậu (thất sát) là bản khí chi ngày; Tý là kình dương của Nhâm;
    Nhâm Thìn thuộc mười hai ngày âm dương lệch (tr. 326)."""
    dan = {c["ma"] for c in hn["loi_sach"] if c["loai"] == "dan"}
    assert dan == {"hn_nam_hoa_cai_ngay", "hn_sat_ngay", "hn_kinh_duong", "hn_am_duong_lech"}
    assert {c["trang"] for c in hn["loi_sach"] if c["loai"] == "dan"} == {469, 470, 471}
    assert {w["ma"] for w in hn["warnings"]} == dan
    assert "hn_nam_ngay_khong_tai" in {c["ma"] for c in hn["loi_sach_rong"]}       # Thìn không tàng hỏa
    assert hn["overall"]["so_dan"] == 4 and hn["overall"]["so_khen"] == 0


def test_hn_van_tam_hop_tai(hn):
    """Tài của Nhâm là hỏa: tam hợp Dần, Ngọ, Tuất. Lá chỉ có Ngọ, nên không vận nào làm đủ bộ."""
    t = hn["timing_suggestions"]
    assert t["partner_element"] == "hỏa" and t["favorable_cycles"] == [] and t["trang"] == 463


def test_hn_nu_xet_quan_sat():
    st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh", gender="nữ")
    ps = analyze_hon_nhan(st)["partner_star"]
    assert (ps["gender"], ps["main_star"], ps["secondary_star"]) == ("nữ", "Chính Quan", "Thất Sát")
    assert ps["trang"] == 464


def test_hn_thieu_tu_tru_thi_bao_loi():
    with pytest.raises(ValueError, match="tu_tru"):
        analyze_hon_nhan({})


# ─── Sự nghiệp ──────────────────────────────────────────────────────────────

def test_sn_cac_muc(sn):
    for k in ("method_id", "source_ref", "paradigm_guard", "cach_cuc_summary", "recommendations", "nghe_theo_hanh",
              "avoid", "dominant_thap_than_styles", "loi_sach", "loi_sach_rong", "tom_dem", "timing_by_dai_van",
              "loi_van", "closing"):
        assert k in sn, k
    assert sn["method_id"] == "bat_tu_su_nghiep_v2"
    assert "career_patterns" not in sn, "lời tự đặt về kiểu nghề đã bỏ"


def test_sn_nghe_tra_theo_hanh_dung_than_tr_26(sn, founder_state):
    assert founder_state["dung_than"]["dung_than_element"] == "thủy"
    d = sn["recommendations"]["by_dung_than"]
    assert d["element"] == "thủy" and d["phuong_vi"] == so_luan.NGU_HANH["thủy"]["phuong"] and d["trang"] == 26
    assert "phương Bắc" in d["loi_sach"] and "hàng hải" in d["loi_sach"]
    assert sn["recommendations"]["by_hy_than"]["element"] == "kim"
    assert sn["avoid"]["from_ky_than"]["element"] == "hỏa" and "Sách không cấm" in sn["avoid"]["narrative"]


def test_sn_muoi_than_lo_tren_can(sn):
    """Can năm, can tháng Mậu là thất sát của Nhâm; can giờ Canh là thiên ấn."""
    lo = {d["name"]: d for d in sn["dominant_thap_than_styles"]}
    assert set(lo) == {"Thất Sát", "Thiên Ấn"}
    assert lo["Thất Sát"]["positions"] == ["can năm Mậu", "can tháng Mậu"] and lo["Thất Sát"]["trang"] == 87
    assert lo["Thiên Ấn"]["positions"] == ["can giờ Canh"]


def test_sn_cach_va_dai_van(sn, founder_state):
    assert "Chính Tài" in sn["cach_cuc_summary"]["name"]                          # Đinh là bản khí của Ngọ
    assert len(sn["timing_by_dai_van"]) == len(founder_state["dai_van"]["cycles"]) == 8
    nham_tuat = next(c for c in sn["timing_by_dai_van"] if (c["stem"], c["branch"]) == ("Nhâm", "Tuất"))
    assert nham_tuat["trung_dung"] and nham_tuat["la_van_xet"]                     # Nhâm thủy; Tuất thổ là quan sát
    assert sn["loi_van"]["trang"] == 382


def test_sn_thieu_tu_tru_thi_bao_loi():
    with pytest.raises(ValueError, match="tu_tru"):
        analyze_su_nghiep({})


def test_hai_la_khac_nhau_cho_ket_qua_khac():
    a = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", gender="nam")
    b = cast_bat_tu(birth_datetime_local="1975-11-20T08:10", gender="nam")
    assert analyze_hon_nhan(a)["cung_phoi"]["branch"] != analyze_hon_nhan(b)["cung_phoi"]["branch"]
    assert ([x["narrative"] for x in analyze_su_nghiep(a)["dominant_thap_than_styles"]]
            != [x["narrative"] for x in analyze_su_nghiep(b)["dominant_thap_than_styles"]])
