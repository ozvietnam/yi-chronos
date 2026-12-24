"""Tài vận trên lá mẫu 1988-06-05 23:30 (ngày Nhâm: tài là hỏa). Số mong đợi tính tay từ bốn trụ.
Quy tắc chung của sổ câu sách: `tests/test_bat_tu_so_doi_song.py`."""
from __future__ import annotations

import pytest

from engine.bat_tu import analyze_tai_van, cast_bat_tu


@pytest.fixture(scope="module")
def st():
    return cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh", gender="nam")


@pytest.fixture(scope="module")
def tv(st):
    return analyze_tai_van(st)


def test_cac_muc(tv):
    for k in ("method_id", "source_ref", "paradigm_guard", "tai_map", "dm_tai_balance", "loi_sach", "loi_sach_rong",
              "tom_dem", "dai_van_tai_timing", "loi_van", "closing"):
        assert k in tv, k
    assert tv["method_id"] == "bat_tu_tai_van_v2" and "chương 18" in tv["source_ref"]


def test_bo_loi_tu_dat(tv):
    """Sáu «pattern kinh điển», «chiến lược», điểm từng vận trước đây không có trang sách nào."""
    for k in ("patterns", "strategy", "sources"):
        assert k not in tv, k
    assert all("score" not in c and "verdict" not in c for c in tv["dai_van_tai_timing"])
    assert "không đoán giàu hay nghèo" in tv["paradigm_guard"]


def test_tai_cua_la_mau_chi_co_dinh_tang_trong_ngo(tv):
    m = tv["tai_map"]
    assert m["hanh_tai"] == "hỏa"
    assert (m["total_chinh_tai"], m["total_thien_tai"], m["total_count"]) == (1, 0, 1)
    o = m["chinh_tai_positions"][0]
    assert (o["stem"], o["branch"], o["position"], o["type"]) == ("Đinh", "Ngọ", "month", "tang")


def test_nhat_chu_nhuoc_theo_phep_cham_diem(tv, st):
    b = tv["dm_tai_balance"]
    assert b["nhat_chu"] == "nhược" and b["ty_le_phe_minh"] == st["ngu_hanh"]["day_master_assessment"]["ty_le_phe_minh"] < 40
    assert round(b["do_tai"]) == 25 and b["nhom_nhieu_nhat"] == "quan_sat"
    assert "tr. 331–355" in b["narrative"] and "mốc là 40%" in b["narrative"]


def test_cau_sach_tai_nen_tang_an(tv):
    """Tài không lộ trên can nào, chỉ tàng trong chi tháng: khớp câu tr. 520."""
    ma = {c["ma"]: c for c in tv["loi_sach"]}
    assert "tv_tai_tang" in ma and "tv_tai_lo" not in ma
    assert ma["tv_tai_tang"]["trang"] == 520 and "tàng" in ma["tv_tai_tang"]["cau"]
    assert tv["tom_dem"]["so_cau_trong_so"] == 25


def test_dai_van_ghi_hanh_khong_cham_diem(tv):
    assert len(tv["dai_van_tai_timing"]) == 8
    theo = {(c["stem"], c["branch"]): c for c in tv["dai_van_tai_timing"]}
    assert theo[("Canh", "Thân")]["trung_hi"] and not theo[("Canh", "Thân")]["trung_dung"]      # kim là hỉ thần
    assert theo[("Nhâm", "Tuất")]["trung_dung"]                                                  # thủy là dụng thần
    assert theo[("Bính", "Dần")]["la_van_xet"] and theo[("Bính", "Dần")]["trung_ky"]            # hỏa: tài, cũng là kỵ thần
    assert tv["loi_van"]["trang"] == 382 and "tr. 284" in tv["loi_van"]["narrative"]


def test_thieu_tu_tru_thi_bao_loi():
    with pytest.raises(ValueError, match="tu_tru"):
        analyze_tai_van({})
