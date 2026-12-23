"""Sức khỏe trên lá mẫu 1988-06-05 23:30. Số mong đợi lấy từ phép chấm điểm của sách (tr. 331–355) và bảng
ngũ hành ứng với tạng phủ (tr. 27). Quy tắc chung của sổ câu sách: `tests/test_bat_tu_so_doi_song.py`."""
from __future__ import annotations

import pytest

from engine.bat_tu import analyze_suc_khoe, cast_bat_tu
from engine.bat_tu.so_doi_song import TANG_PHU


@pytest.fixture(scope="module")
def sk():
    return analyze_suc_khoe(cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh",
                                        gender="nam"))


def test_cac_muc(sk):
    for k in ("method_id", "source_ref", "paradigm_guard", "ngu_hanh_table", "imbalance", "tang_phu_warnings",
              "constitution", "loi_sach", "loi_sach_rong", "tom_dem", "closing"):
        assert k in sk, k
    assert sk["method_id"] == "bat_tu_suc_khoe_v2"
    assert "tr. 27" in sk["source_ref"] and "chương 21" in sk["source_ref"]


def test_bo_loi_khuyen_an_uong_khong_co_nguon(sk):
    """Sách Tứ Trụ không có thực đơn hay nếp sinh hoạt theo hành; các mục ấy trước do máy tự đặt."""
    for k in ("dietary", "lifestyle_narrative", "dai_van_health_warnings"):
        assert k not in sk, k


def test_khong_chan_benh(sk):
    assert "không chẩn bệnh" in sk["paradigm_guard"] and "không thay cho thầy thuốc" in sk["paradigm_guard"]
    assert "không phải chẩn đoán y khoa" in sk["closing"]


def test_la_mau_tho_nhieu_nhat_moc_it_nhat(sk):
    """Hai can Mậu, hai chi Thìn, sinh tháng Ngọ: thổ 105 độ; mộc chỉ có Ất tàng trong hai chi Thìn: 9 độ."""
    bang = {h["element"]: h for h in sk["ngu_hanh_table"]}
    assert list(bang) == ["mộc", "hỏa", "thổ", "kim", "thủy"]
    assert round(bang["thổ"]["do"]) == 105 and round(bang["mộc"]["do"]) == 9
    assert bang["thổ"]["vai"] == "nhiều nhất" and bang["mộc"]["vai"] == "ít nhất"
    assert sk["imbalance"]["excess"] == ["thổ"] and sk["imbalance"]["deficient"] == ["mộc"]


def test_tang_phu_chep_tu_trang_27(sk):
    tho, moc = sk["tang_phu_warnings"]
    assert (tho["element"], moc["element"]) == ("thổ", "mộc")
    assert tho["tang"] == "lá lách và dạ dày" and moc["tang"] == "gan và mật"
    assert TANG_PHU["thổ"]["benh"] in tho["narrative"] and "(tr. 27)" in tho["narrative"]
    assert sk["constitution"]["element"] == "thủy" and sk["constitution"]["tag"] == "nhược"
    assert sk["constitution"]["primary_tang"] == "thận và bàng quang"


def test_bang_tang_phu_du_nam_hanh():
    assert set(TANG_PHU) == {"mộc", "hỏa", "thổ", "kim", "thủy"}
    for h, v in TANG_PHU.items():
        assert v["ung"].lower().startswith(h + ": tương ứng với") and "quá vượng hay quá suy" in v["benh"], h


def test_thieu_tu_tru_thi_bao_loi():
    with pytest.raises(ValueError, match="tu_tru"):
        analyze_suc_khoe({})
