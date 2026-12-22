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


def test_tam_que_tien_thien_khop_phep_che_doi_va_vong_phuong_vi():
    assert V.kiem_tien_thien() == []
    assert [V.QUAI[t][0] for t in V.SINH] == list(range(1, 9))                       # Càn 1 … Khôn 8, Hình 2-5 tr.399
    assert V.hao_duoi_len("Ly") == (1, 0, 1) and V.hao_duoi_len("Chấn") == (1, 0, 0)  # cột ví dụ của hình
    assert sorted(V.VI_TRI.values()) == list(range(0, 360, 45))                      # tám quẻ đứng đủ tám phương
    assert (V.VI_TRI["Càn"], V.VI_TRI["Khôn"], V.VI_TRI["Ly"], V.VI_TRI["Khảm"]) == (0, 180, 270, 90)  # nam, bắc, đông, tây (tr.389)


@pytest.mark.parametrize("sua", [
    lambda: V.SINH.__setitem__(slice(1, 3), ["Ly", "Đoài"]),             # đổi chỗ Đoài với Ly trong thứ tự sinh
    lambda: V.VI_TRI.update({"Chấn": 45, "Tốn": 225}),                   # đặt Chấn với Tốn nhầm bên
    lambda: V.TRUC.__setitem__(0, ("Càn", "Đoài", "", "", "#000000")),   # ghép trục không phải hai quẻ đối nhau
])
def test_tu_kiem_bat_duoc_tam_que_tien_thien_ve_sai(monkeypatch, sua):
    monkeypatch.setattr(V, "SINH", list(V.SINH))
    monkeypatch.setattr(V, "VI_TRI", dict(V.VI_TRI))
    monkeypatch.setattr(V, "TRUC", list(V.TRUC))
    sua()
    assert V.kiem_tien_thien() and V.tu_kiem()


def test_sau_muoi_tu_que_tien_thien_khop_ban_in_va_loi_sach():
    assert V.kiem_64_tien_thien() == []
    ten = [V.ten_64(k) for k in range(64)]
    assert ten == V.BAN_IN_64 and len(set(ten)) == 64
    assert (ten[0], ten[31], ten[32], ten[63]) == ("Càn", "Phục", "Cấu", "Khôn")
    assert sum(sum(V.hao_64(k)) for k in range(32)) == 112      # Phục đến Càn: 112 hào dương (tr.439)
    assert sum(sum(V.hao_64(k)) for k in range(32, 64)) == 80   # Cấu đến Khôn: 80 hào dương (tr.439)
    assert [len(V._doan_lien(h)) for h in range(6)] == [2, 4, 8, 16, 32, 64]  # một biến hai … sáu biến sáu mươi tư (tr.437)
    svg = V.hinh_64_que_tien_thien()
    assert svg.count("<path") == 2 + 4 + 8 + 16 + 32 + 64 + 2   # sáu vành của vòng tròn + hai nửa của hình con
    chu = " ".join(ET.fromstring(svg).itertext())
    assert all(chu.count(t) >= 2 for t in ten), "mỗi tên quẻ phải có ở cả hoành đồ lẫn vòng tròn"


@pytest.mark.parametrize("sua", [
    lambda: V.BAN_IN_64.__setitem__(slice(8, 10), ["Đoài", "Lý"]),      # chép nhầm thứ tự hai quẻ của bản in
    lambda: V.SINH.__setitem__(slice(4, 6), ["Khảm", "Tốn"]),           # đổi chỗ Tốn với Khảm trong thứ tự sinh
    lambda: V.TIET_8.__setitem__(2, (("Lâm", "Cách"), "xuân phân")),    # đặt xuân phân lệch một quẻ
    lambda: V.DUONG_LON.__setitem__(2, "Đại Súc"),                      # nhận nhầm quẻ ba dương
])
def test_tu_kiem_bat_duoc_sau_muoi_tu_que_ve_sai(monkeypatch, sua):
    monkeypatch.setattr(V, "BAN_IN_64", list(V.BAN_IN_64))
    monkeypatch.setattr(V, "SINH", list(V.SINH))
    monkeypatch.setattr(V, "TIET_8", list(V.TIET_8))
    monkeypatch.setattr(V, "DUONG_LON", list(V.DUONG_LON))
    sua()
    assert V.kiem_64_tien_thien() and V.tu_kiem()


def test_nap_giap_khop_banh_xe_loi_sach_va_bau_troi():
    assert V.kiem_nap_giap() == []
    assert [V.phuong_trang(n, luc) for n, luc, *_ in V.TRANG] == ["tây", "nam", "đông", "tây", "nam", "đông"]  # trăng non chiều tối ở tây … trăng tàn sáng sớm ở đông
    assert [sum(V.QUAI[q][2]) for _, _, q, *_ in V.TRANG] == [1, 2, 3, 2, 1, 0]                          # số hào dương đi theo phần sáng
    assert V.phan_sang(15) > 0.99 > V.phan_sang(8) > 0.4 > V.phan_sang(3) > V.phan_sang(30)
    assert {q for q in V.NAP_GIAP if len(V.NAP_GIAP[q]) == 2} == {"Càn", "Khôn"}                       # chỉ Càn, Khôn giữ hai can (tr.414)
    assert V.hinh_nap_giap().count("<path") == 10 + 4  # mười ô của bánh xe + bốn hình trăng có phần sáng không trọn


@pytest.mark.parametrize("sua", [
    lambda: V.NAP_GIAP.update({"Cấn": ["Đinh"], "Đoài": ["Bính"]}),                  # đổi nhầm can của Cấn với Đoài
    lambda: V.BANH_XE.__setitem__(slice(1, 3), ["Mậu", "Tân"]),                      # đặt nhầm hai ô liền nhau của bánh xe
    lambda: V.TRANG.__setitem__(0, (3, "sáng sớm", "Chấn", "Canh", "ra ở Canh", True)),  # trăng mồng ba mà xem lúc sáng sớm
    lambda: V.TRANG.__setitem__(1, (8, "chiều tối", "Cấn", "Bính", "", False)),      # thượng huyền mà gán quẻ của hạ huyền
])
def test_tu_kiem_bat_duoc_nap_giap_ve_sai(monkeypatch, sua):
    monkeypatch.setattr(V, "NAP_GIAP", {k: list(v) for k, v in V.NAP_GIAP.items()})
    monkeypatch.setattr(V, "BANH_XE", list(V.BANH_XE))
    monkeypatch.setattr(V, "TRANG", list(V.TRANG))
    sua()
    assert V.kiem_nap_giap() and V.tu_kiem()


def test_que_chinh_que_bien_khop_loi_sach():
    assert V.kiem_chinh_bien() == []
    chinh, cap = V.chinh_bien_64()
    assert (len(chinh), len(cap), (len(chinh) + len(cap)) * 6) == (8, 28, 216)             # tám chính, hai mươi tám biến, 216 hào (tr.422, 425)
    assert sorted(k for c in cap for k in c) + chinh == sorted(set(range(64)) - set(chinh)) + chinh  # 56 quẻ biến, không quẻ nào lặp
    ten = {(V.ten_64(a), V.ten_64(b)) for a, b in cap}
    assert {("Thái", "Bĩ"), ("Truân", "Mông"), ("Quải", "Cấu"), ("Phục", "Bác")} <= ten    # mấy cặp ai học Dịch cũng biết
    assert {(V.ten_64(a), V.ten_64(b)) for a, b in V.cap_lat_la_doi()} == {("Thái", "Bĩ"), ("Quy Muội", "Tiệm"), ("Ký Tế", "Vị Tế"), ("Tùy", "Cổ")}
    svg = V.hinh_chinh_bien()
    chu = " ".join(ET.fromstring(svg).itertext())
    assert all(t in chu for t in V.BAN_IN_64), "64 tên quẻ đều phải có mặt: tám chính và hai mươi tám cặp"


@pytest.mark.parametrize("sua", [
    lambda: V.CHINH_6["trời"].__setitem__(3, "Đại Quá"),      # xếp nhầm một quẻ chính của đất sang trời
    lambda: V.BIEN_3.__setitem__(0, ("Đoài", "Cấn")),         # ghép nhầm cặp biến của tám quẻ
    lambda: V.MUOI_SAU_SACH_KE.append("Phục"),                # kể thêm một quẻ không thuộc mười sáu quẻ
])
def test_tu_kiem_bat_duoc_que_chinh_que_bien_sai(monkeypatch, sua):
    monkeypatch.setattr(V, "CHINH_6", {k: list(v) for k, v in V.CHINH_6.items()})
    monkeypatch.setattr(V, "BIEN_3", list(V.BIEN_3))
    monkeypatch.setattr(V, "MUOI_SAU_SACH_KE", list(V.MUOI_SAU_SACH_KE))
    sua()
    assert V.kiem_chinh_bien() and V.tu_kiem()


@pytest.mark.parametrize("muc", V.HINH, ids=[h[0] for h in V.HINH])
def test_moi_hinh_la_svg_doc_duoc_va_co_ghi_trang_sach(muc):
    ten, gan, nhac, nhan, thay, ham = muc
    svg = ham()
    goc = ET.fromstring(svg)
    assert goc.tag.endswith("svg") and int(goc.get("width")) > 600 and int(goc.get("height")) > 600
    chu = " ".join(t for t in goc.itertext())
    assert f"tr.{gan[0]}" in chu, "hình vẽ lại phải ghi nó vẽ theo trang nào của sách"
    assert gan and nhan and thay.endswith(".")


def test_so_hinh_lien_tuc_va_khong_doi_ve_sau():
    """Số hình là số theo thứ tự vẽ: hình vẽ sau không được chen vào giữa làm đổi tên những hình đã có."""
    assert [h[0][:3] for h in V.HINH] == [f"h{k:02d}" for k in range(1, len(V.HINH) + 1)]
    assert [h[0] for h in V.HINH[:12]] == [
        "h01-tr077-muoi-hai-than", "h02-tr080-vong-tu-tuong", "h03-tr081-bang-tu-tuong", "h04-tr089-thai-cuc-do", "h05-tr092-phuong-do-64-que",
        "h06-tr104-281-muoi-sau-ngoi-bay-bac", "h07-tr273-muoi-sau-loai-vat", "h08-tr306-ha-do-lac-thu", "h09-tr389-399-tam-que-tien-thien",
        "h10-tr390-397-sau-muoi-tu-que-tien-thien", "h11-tr413-trang-tron-khuyet-nap-giap", "h12-tr423-que-chinh-que-bien"]
    assert all(f"tr{h[1][0]:03d}" in h[0] for h in V.HINH), "tên tệp phải mang số trang đầu mà hình vẽ theo"


def test_mot_nha_tam_que_khop_loi_sach():
    assert V.kiem_nha_tam_que() == []
    assert V.canh_nhau(V.VI_TRI, ["Càn"] + V.CON_GAI) and not V.canh_nhau(V.VI_TRI, ["Càn"] + V.CON_TRAI)          # Tiên Thiên: con gái cạnh cha
    assert V.canh_nhau(V.HAU_THIEN, ["Càn"] + V.CON_TRAI) and not V.canh_nhau(V.HAU_THIEN, ["Càn"] + V.CON_GAI)    # Hậu Thiên: con trai theo cha
    assert (V.HAU_THIEN["Ly"], V.HAU_THIEN["Khảm"], V.HAU_THIEN["Chấn"], V.HAU_THIEN["Đoài"]) == (0, 180, 270, 90)  # nam, bắc, đông, tây
    assert [V.NHA[t][0] for t in V.CON_TRAI + V.CON_GAI] == ["trưởng nam", "trung nam", "thiếu nam", "trưởng nữ", "trung nữ", "thiếu nữ"]


@pytest.mark.parametrize("sua", [
    lambda: V.HAU_THIEN.update({"Khảm": 0, "Ly": 180}),          # lật nhầm Khảm với Ly ở Hậu Thiên
    lambda: V.CON_TRAI.__setitem__(slice(0, 2), ["Khảm", "Chấn"]),  # nhận nhầm con trưởng với con giữa
    lambda: V.VONG_HAU_THIEN.reverse(),                           # chép ngược thứ tự một vòng của sách
])
def test_tu_kiem_bat_duoc_mot_nha_tam_que_sai(monkeypatch, sua):
    monkeypatch.setattr(V, "HAU_THIEN", dict(V.HAU_THIEN))
    monkeypatch.setattr(V, "CON_TRAI", list(V.CON_TRAI))
    monkeypatch.setattr(V, "VONG_HAU_THIEN", list(V.VONG_HAU_THIEN))
    sua()
    assert V.kiem_nha_tam_que() and V.tu_kiem()


def test_cot_cua_nguoi_soan_sach_khong_nam_trong_ma(tmp_path):
    """Lời giải của người soạn sách ngày nay để ngoài kho mã: không đưa vào thì hình không có, đưa vào thì có."""
    khong = V.hinh_muoi_sau_loai()
    co = V.hinh_muoi_sau_loai({"bay-bay": "loại chim thử nghiệm"})
    assert "Người soạn sách" not in " ".join(ET.fromstring(khong).itertext())
    assert "loại chim thử nghiệm" in " ".join(ET.fromstring(co).itertext())
    json.dumps(V.HINH[0][:5], ensure_ascii=False)  # mục lục ghi ra tệp phải tuần tự hoá được


def test_vong_56_va_48_que_khop_loi_sach_va_hinh_vuong_in():
    assert V.kiem_56_48() == []
    assert [V.ten_64(k) for k in sorted(V.trong_56())] == ["Phệ Hạp", "Chấn", "Ích", "Truân", "Đỉnh", "Hằng", "Tốn", "Tỉnh"]
    assert len(V.trong_48()) == 16 and sum(r.count("0") for r in V.BAN_IN_56) == 8 and sum(r.count("0") for r in V.BAN_IN_48) == 16
    assert [len(V.chang(a, b)) for a, b, _, _ in V.CHANG_56] == [14] * 4                 # «nhị thất» hai lần mỗi nửa vòng, tr.430–431
    assert [len(V.chang(a, b, phai=True)) for a, b, _ in V.CHANG_48] == [12] * 4         # «mười hai quẻ», tr.433
    assert V.chang("Hằng", "Cấu", phai=True) == [35, 34, 33, 32] and V.chang("Di", "Tùy") == [30, 29, 28, 27, 26, 25]
    assert {V.ten_64(k) for k in V.trong_56() - V.trong_48()} == {"Chấn", "Phệ Hạp", "Tốn", "Tỉnh"}   # hai vòng không lồng nhau
    assert V.o_vuong(63) == (0, 0) and V.o_vuong(0) == (7, 7)                             # Khôn góc trên trái, Càn góc dưới phải
    svg = V.hinh_56_48()
    assert svg.count("<path") == 2 * 64 + 2 * 64 + 2                 # hai vành lớn, hai vành nhỏ, hai mũi tên chỉ chiều đi
    assert svg.count('stroke-dasharray="3 2.4"') == 2 * (8 + 16)     # ô để trống hiện cả trên vành lẫn trên hình vuông
    for chuoi in ("đi trái", "đi phải", "4 chặng × 14 quẻ", "4 chặng × 12 quẻ", "xuân phân", "tr.427"):
        assert chuoi in svg


@pytest.mark.parametrize("ten, gia_tri", [
    ("TRONG_56", {"trời": ["Truân", "Ích", "Chấn", "Phệ Hạp"], "đất": ["Đỉnh", "Hằng", "Tốn", "Cổ"]}),             # chép nhầm Tỉnh thành Cổ
    ("BAN_IN_48", ["00011111", "11111111", "11111111", "11110000", "00001111", "11111111", "11111111", "11110000"]),  # đọc sót một ô trống của Hình 2-15
    ("TRONG_48", [("Hằng", "Cấu", "sau lập hạ", 0, "tiêu", 7), ("Càn", "Đại Tráng", "sau hạ chí", 0, "sinh", 4),
                  ("Ích", "Phục", "sau lập đông", 1, "tiêu", 8), ("Khôn", "Quan", "sau đông chí", 1, "sinh", 4)]),     # đếm sai số hào âm
    ("CHANG_56", [("Tùy", "Tiết", "", True), ("Quy Muội", "Đại Quá", "", False), ("Cổ", "Tiểu Quá", "", True), ("Tiệm", "Di", "", False)]),  # chặng đầu hụt một quẻ
    ("BAC_THANG", [(36, None, 9, "lão dương", ""), (32, 64, 8, "thiếu âm", ""), (28, 54, 7, "thiếu dương", ""), (24, 48, 6, "lão âm", "")]),   # gấp đôi 28 ra 54
    ("BO_CHU", {28: ["Phục", "Di", "Truân", "Ích", "Khôn", "Bác", "Tỷ", "Dự"], 24: []}),                              # chép sai cách bớt của Bổ Chú
])
def test_tu_kiem_bat_duoc_vong_56_va_48_sai(monkeypatch, ten, gia_tri):
    monkeypatch.setattr(V, ten, gia_tri)
    assert V.kiem_56_48() and V.tu_kiem()


def test_ten_que_la_trong_hinh_56_48_khong_lam_sap_phep_kiem(monkeypatch):
    monkeypatch.setattr(V, "CHANG_48", [("Tiểu Súc", "Lâm", True), ("Đồng Nhân", "Chấn", True), ("Sư", "Tốn", True), ("Dự", "Đôn", False)])
    assert V.kiem_56_48() == ["hình 56 và 48 quẻ: tên quẻ lạ ['Đôn']"]
