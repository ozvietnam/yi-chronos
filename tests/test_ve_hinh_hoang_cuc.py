"""Bộ vẽ lại hình của «Hoàng Cực Kinh Thế»: dữ liệu trong hình phải khớp máy và khớp phép tính.

Hình vẽ lại sửa chỗ bản in sai, nên chính nó không được sai: tên 64 quẻ đối với bảng quẻ của máy,
mười sáu ngôi đối với phép nhân. Không cần Chrome, không cần mạng, không cần dữ liệu ngoài kho.
"""
import importlib.util
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("ve_hinh_hoang_cuc", GOC / "scripts" / "ve_hinh_hoang_cuc.py")
V = importlib.util.module_from_spec(_spec)
sys.modules["ve_hinh_hoang_cuc"] = V
_spec.loader.exec_module(V)


def test_tu_kiem_khop_bang_64_que_cua_may():
    assert V.tu_kiem() == []


def test_tu_kiem_bat_duoc_o_ghi_sai_ten_que(monkeypatch):
    sai = [list(h) for h in V.PD_VIET]
    sai[0][7], sai[7][0] = sai[7][0], sai[0][7]  # đổi chỗ Bĩ và Thái
    monkeypatch.setattr(V, "PD_VIET", sai)
    assert V.tu_kiem(), "đổi chỗ hai quẻ mà tự kiểm vẫn im thì tự kiểm vô dụng"


def test_muoi_sau_ngoi_la_tich_cua_bon_don_vi():
    don_vi = {"Càn": 1, "Đoài": 12, "Ly": 360, "Chấn": 4320}
    assert [(d[0], d[5]) for d in V.DON_VI] == list(don_vi.items())
    N = V.ngoi_lon()
    assert len(N) == 16
    # các số sách in sai ở tr.104, 105, 281, 282 — số đúng theo phép nhân
    dung = {"Càn": 1, "Quải": 12, "Lý": 12, "Đoài": 144, "Đại Hữu": 360, "Đồng Nhân": 360, "Đại Tráng": 4320, "Khuê": 4320,
            "Cách": 4320, "Vô Vọng": 4320, "Quy Muội": 51_840, "Tùy": 51_840, "Ly": 129_600, "Phong": 1_555_200,
            "Phệ Hạp": 1_555_200, "Chấn": 18_662_400}
    assert {v[0]: v[2] for v in N.values()} == dung


def test_bay_bac_xep_theo_duong_cheo_va_khop_bang_tr283():
    N = V.ngoi_lon()
    bac = {v[0]: V.BAC[6 - v[3]][0] for v in N.values()}  # mỗi cái «đáng» bao nhiêu
    assert bac["Càn"] == "triệu" and bac["Chấn"] == "một"
    assert bac["Lý"] == bac["Quải"] == "ức"
    assert bac["Đồng Nhân"] == bac["Đoài"] == bac["Đại Hữu"] == "vạn"
    assert bac["Vô Vọng"] == bac["Cách"] == bac["Khuê"] == bac["Đại Tráng"] == "nghìn"
    assert bac["Tùy"] == bac["Ly"] == bac["Quy Muội"] == "trăm"
    assert bac["Phệ Hạp"] == bac["Phong"] == "mười"
    assert len(V.BAC_NGUOI) == 7


def test_muoi_sau_loai_vat_du_o_va_tach_thuan_lai():
    ten = [f"{a[0]}-{b[0]}" for a in V.LOAI for b in V.LOAI]
    assert set(V.LOAI_NGHIA) == set(ten)
    assert set(V.LOAI_THUAN) == {f"{a[0]}-{a[0]}" for a in V.LOAI}
    assert set(V.LOAI_THUAN) | set(V.LOAI_HA) == set(ten) and not set(V.LOAI_THUAN) & set(V.LOAI_HA)


def test_ha_do_lac_thu_khop_phep_cong_va_loi_sach():
    assert V.kiem_ha_lac() == []
    assert sum(n for cap in V.HA_DO.values() for n in cap if n % 2) == 25      # số trời, tr.304
    assert sum(n for cap in V.HA_DO.values() for n in cap if not n % 2) == 30  # số đất, tr.304
    assert [d * 4 for d, *_ in V.SACH_SO] == [36, 28, 32, 24]                  # số thẻ dùng, tr.305
    svg = V.hinh_ha_do_lac_thu()
    assert svg.count("<circle") == 55 + 45 + 10  # Hà Đồ 55 chấm, Lạc Thư 45 chấm, mười chấm số ở hai hàng trời đất


@pytest.mark.parametrize("sua", [
    lambda: V.HA_DO.__setitem__("trên", (2, 9)),          # đặt nhầm 9 lên trên
    lambda: V.LAC_THU.__setitem__(0, [2, 9, 4]),          # lật trái phải hàng trên
    lambda: V.SACH_SO.__setitem__(1, (7, 4, "", "dương")),  # dùng bảy mà chỉ bỏ bốn
])
def test_tu_kiem_bat_duoc_ha_do_lac_thu_ve_sai(monkeypatch, sua):
    monkeypatch.setattr(V, "HA_DO", dict(V.HA_DO))
    monkeypatch.setattr(V, "LAC_THU", [list(r) for r in V.LAC_THU])
    monkeypatch.setattr(V, "SACH_SO", list(V.SACH_SO))
    sua()
    assert V.kiem_ha_lac() and V.tu_kiem()


@pytest.mark.parametrize("muc", V.HINH, ids=[h[0] for h in V.HINH])
def test_moi_hinh_la_svg_doc_duoc_va_co_ghi_trang_sach(muc):
    ten, gan, nhac, nhan, thay, ham = muc
    svg = ham()
    goc = ET.fromstring(svg)
    assert goc.tag.endswith("svg") and int(goc.get("width")) > 600 and int(goc.get("height")) > 600
    chu = " ".join(t for t in goc.itertext())
    assert f"tr.{gan[0]}" in chu, "hình vẽ lại phải ghi nó vẽ theo trang nào của sách"
    assert gan and nhan and thay.endswith(".")


def test_ten_tep_hinh_theo_thu_tu_trang_sach():
    assert [h[0][:3] for h in V.HINH] == [f"h{k:02d}" for k in range(1, len(V.HINH) + 1)]
    assert [h[1][0] for h in V.HINH] == sorted(h[1][0] for h in V.HINH)


def test_cot_cua_nguoi_soan_sach_khong_nam_trong_ma(tmp_path):
    """Lời giải của người soạn sách ngày nay để ngoài kho mã: không đưa vào thì hình không có, đưa vào thì có."""
    khong = V.hinh_muoi_sau_loai()
    co = V.hinh_muoi_sau_loai({"bay-bay": "loại chim thử nghiệm"})
    assert "Người soạn sách" not in " ".join(ET.fromstring(khong).itertext())
    assert "loại chim thử nghiệm" in " ".join(ET.fromstring(co).itertext())
    json.dumps(V.HINH[0][:5], ensure_ascii=False)  # mục lục ghi ra tệp phải tuần tự hoá được
