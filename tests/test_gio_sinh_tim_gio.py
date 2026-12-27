"""Tìm lại giờ sinh theo phép phối kiểm của sách (ADR-0033, ADR-0045).

Test chép phép của SÁCH (ví dụ làm trọn trong «Tử Vi Giảng Minh» tr. 59–64) thành phép tính rồi so với máy,
và đòi kết quả KHÁC nhau giữa các ngày sinh: bản cũ hỏi cùng mấy câu không nguồn cho mọi người.
"""
from __future__ import annotations

import random
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from engine.gio_sinh import tim_gio
from engine.gio_sinh.tim_gio import DAU_HIEU, KHONG_RO, SACH_CON_GHI, tim

# «Tử Vi Giảng Minh» tr. 62–64: "tuổi Kỷ Mùi, sinh ngày mồng 8 tháng 4" = 3/5/1979 dương lịch, nam.
KY_MUI = "1979-05-03"
NAM_NAY = 2026      # "bây giờ" của mọi test trong tệp: tuổi và các đại vận đã qua không được trôi theo đồng hồ thật


@pytest.fixture(autouse=True)
def _ghim_nam(monkeypatch):
    monkeypatch.setattr(tim_gio, "_nam_am_nay", lambda: NAM_NAY)


def _uv(ket, gio):
    return next(u for u in ket["ung_vien"] if u["gio"] == gio)


def _hai_gio(ngay, gioi, tu, den, **kw):
    return tim(ngay=ngay, gioi=gioi, biet={"kieu": "khoang", "tu": tu, "den": den}, **kw)


def test_vi_du_ky_mui_cua_sach_gio_thin_va_gio_ty():
    ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30")
    assert [u["gio"] for u in ket["ung_vien"]] == ["Thìn", "Tỵ"]
    thin, ty = _uv(ket, "Thìn"), _uv(ket, "Tỵ")
    # Sách: giờ Thìn → Mạng ở Sửu, cung Âm, thuộc Tứ Mộ, Mạng sinh xuất cho cung Bào, không sợ vợ.
    assert (thin["menh"], thin["cung_duong"], thin["vi_menh"], thin["nhi_hop"]) == ("Sửu", False, "mo", "Huynh Đệ")
    assert thin["than_cu"] != "Phu Thê" and not thin["phoi_khac_menh"]
    # Sách: giờ Tỵ → Mạng ở Tý, cung Dương, thuộc Tứ Chính, được Phụ Mẫu sinh nhập, Thân cư Thê nên nể vợ.
    assert (ty["menh"], ty["cung_duong"], ty["vi_menh"], ty["nhi_hop"]) == ("Tý", True, "chinh", "Phụ Mẫu")
    assert ty["than_cu"] == "Phu Thê"
    assert {c["ma"] for c in ket["cau_hoi"]} >= {"tinh_net", "ngoi_thu", "suc_voc", "nhi_hop", "ne_vo"}
    assert ket["ket_qua"] is None, "chưa trả lời thì chưa được kết luận"


def test_vi_du_ky_mui_gio_mao_tam_hop_the_khac_tam_hop_mang():
    ket = _hai_gio(KY_MUI, "nam", "06:00", "06:00")
    mao = _uv(ket, "Mão")
    assert mao["menh"] == "Dần" and mao["phoi_khac_menh"]


@pytest.mark.parametrize("tra_loi,gio", [
    # người mà sách tả ở giờ Tỵ: cẩn thận, con thứ, cương nghị, được cha mẹ lo, nể vợ
    ({"tinh_net": "can_than", "ngoi_thu": "thu", "suc_voc": "chinh", "nhi_hop": "duoc_cha_me", "ne_vo": "co"}, "Tỵ"),
    # người mà sách tả ở giờ Thìn: rộng rãi, con cả, lo cho anh em, không nể vợ
    ({"tinh_net": "phong_khoang", "ngoi_thu": "truong", "suc_voc": "mo", "nhi_hop": "lo_anh_em", "ne_vo": "khong"}, "Thìn"),
])
def test_tra_loi_nhu_sach_ta_thi_ra_dung_gio_sach_noi(tra_loi, gio):
    tat_ca = _hai_gio(KY_MUI, "nam", "08:30", "09:30", tra_loi=tra_loi)
    ket = tat_ca["ket_qua"]
    assert ket["muc"] == "nghieng_ro"
    dau = ket["xep_hang"][0]
    assert dau["ma"] == ket["dau"] and ket["con_lai"] == [ket["dau"]]
    assert next(u["gio"] for u in tat_ca["ung_vien"] if u["ma"] == dau["ma"]) == gio
    assert all(l["hop"] for l in dau["ly_do"]) and len(dau["ly_do"]) == 5


def test_moi_dau_hieu_deu_ghi_sach_va_trang():
    # kể cả câu sinh theo từng người (các quãng đại vận đã qua)
    _, _, dau_hieu, _ = tim_gio._chuan_bi(KY_MUI, "nam", None, {"kieu": "khoang", "tu": "08:30", "den": "09:30"})
    assert {d["ma"] for d in DAU_HIEU} <= {d["ma"] for d in dau_hieu} and any(d["ma"].startswith("van_") for d in dau_hieu)
    for d in dau_hieu:
        assert d["nguon"], d["ma"]
        for n in d["nguon"]:
            assert n["sach"] and n["tac_gia"] and n["trang"] and n["cau"], (d["ma"], n)
        assert d["vi_sao"] and len(d["lua_chon"]) >= 2 and d["trong_so"] > 0
    for y in SACH_CON_GHI:
        assert y["nguon"]["sach"] and y["nguon"]["tac_gia"] and y["nguon"]["trang"] and y["nguon"]["cau"] and y["vi_sao_khong_cham"]


def test_cau_kiem_them_nhe_hon_cau_chinh():
    """Sách (tr. 64): năm bước là đủ, vòng Thái Tuế và đại vận chỉ xét thêm. Vậy không câu thêm nào được nặng bằng câu chính nhẹ nhất."""
    _, _, dau_hieu, _ = tim_gio._chuan_bi(KY_MUI, "nam", None, {"kieu": "khoang", "tu": "08:30", "den": "09:30"})
    chinh = [d["trong_so"] for d in dau_hieu if d.get("nhom") != "them" and not d.get("tuy_chon")]
    them = [d for d in dau_hieu if d.get("nhom") == "them"]
    assert them and max(d["trong_so"] for d in them) < min(chinh)
    assert sum(d["trong_so"] for d in them if d["ma"].startswith("van_")) <= 1.21, "cả nhóm quãng năm không nặng quá 1,2 điểm"
    assert all(n.get("thuat") for d in them for n in d["nguon"]), "sách còn bản quyền: dấu hiệu mới chỉ ghi ý rút gọn, không chép nguyên câu"


@pytest.mark.parametrize("dong,gioi,tuoi_duong,gio_duong,cung_duong,khong_kiep,cho", [
    # «Tử Vi Nghiệm Lý», mục "Căn cứ vài yếu điểm nào để quyết định giờ sinh": chép từng dòng của sách
    ("a: dương nam sanh giờ dương là con trưởng", "nam", True, True, False, False, ("truong",)),
    ("b: âm nam giờ dương ở cung dương là trưởng nam chính xác", "nam", False, True, True, False, ("truong",)),
    ("c: âm nam giờ dương ở cung âm + Không Kiếp, thứ thay trưởng", "nam", False, True, False, True, ("thu_ganh",)),
    ("d: âm nam giờ âm ở cung dương + Không Kiếp, trưởng nhờ thứ", "nam", False, False, True, True, ("truong_nho",)),
    ("e: âm nam giờ âm ở cung âm, thứ nam bao bọc cả gia đình", "nam", False, False, False, False, ("thu_ganh",)),
    ("g: dương nữ sanh giờ dương là trưởng nữ", "nữ", True, True, True, False, ("truong",)),
    ("i: dương nữ sanh giờ âm ở cung âm là thứ nữ", "nữ", True, False, False, False, ("thu",)),
    ("h: âm nữ, hai bản sách nói ngược nhau nên không hỏi", "nữ", False, False, False, False, None),
    # đoạn văn trước bảng gọi âm nam giờ dương cung âm là "thứ thay trưởng"; «Tử Vi Giảng Minh» tr. 62 gọi là "con cả"
    ("âm nam giờ dương cung âm, không Không Kiếp: nhận cả hai", "nam", False, True, False, False, ("truong", "thu_ganh")),
])
def test_ngoi_thu_chep_tung_dong_cua_sach(dong, gioi, tuoi_duong, gio_duong, cung_duong, khong_kiep, cho):
    uv = {"tuoi_duong": tuoi_duong, "gio_duong": gio_duong, "cung_duong": cung_duong, "khong_kiep": khong_kiep}
    assert tim_gio._ngoi_thu_theo_sach(uv, gioi) == cho, dong


def test_ngoi_thu_hop_mot_nua_khi_chi_khac_chuyen_ai_ganh_viec():
    truong = {"tuoi_duong": True, "gio_duong": True, "cung_duong": True, "khong_kiep": False}
    assert [tim_gio._ngoi_thu(truong, "nam", x) for x in ("truong", "truong_nho", "thu", "thu_ganh")] == [1.0, 0.5, -1.0, -1.0]
    hai = {"tuoi_duong": False, "gio_duong": True, "cung_duong": False, "khong_kiep": False}
    assert [tim_gio._ngoi_thu(hai, "nam", x) for x in ("truong", "thu_ganh", "truong_nho", "thu")] == [1.0, 1.0, 0.5, 0.5]


def _ngay_ngau_nhien(n, hat=20261223, tu=1976, den=2024):
    """Mặc định lấy sau 1975, khi đồng hồ không còn bị vặn, để test về câu hỏi không lẫn với chuyện đổi giờ."""
    r = random.Random(hat)
    goc = date(tu, 1, 1)
    return [(goc + timedelta(days=r.randrange(0, 365 * (den - tu)))).isoformat() for _ in range(n)]


def test_hai_gio_lien_nhau_luc_nao_cung_co_cau_tach_duoc():
    """Sách dạy phép này để tách HAI GIỜ LIỀN NHAU: ngày nào, cặp giờ nào cũng phải có ít nhất một câu hỏi."""
    r = random.Random(7)
    for ngay in _ngay_ngau_nhien(60):
        gioi = r.choice(["nam", "nữ"])
        le = r.choice([3, 5, 7, 9, 11, 13, 15, 17, 19, 21])           # ranh giữa hai giờ
        ket = _hai_gio(ngay, gioi, f"{le - 1:02d}:40", f"{le:02d}:20")
        assert len(ket["ung_vien"]) == 2, (ngay, le)
        assert "tinh_net" in {c["ma"] for c in ket["cau_hoi"]}, (ngay, le)
        a, b = ket["ung_vien"]
        assert a["cung_duong"] != b["cung_duong"] and a["gio_duong"] != b["gio_duong"]


def test_ket_qua_khac_nhau_giua_cac_ngay_sinh():
    """Cùng một bộ câu trả lời, ngày sinh khác thì giờ đứng đầu phải khác: máy có đọc lá chứ không trả một đáp án chung."""
    tra_loi = {"tinh_net": "can_than", "suc_voc": "sinh"}
    dau, menh = set(), set()
    for ngay in _ngay_ngau_nhien(40, hat=11, tu=1935):
        ket = tim(ngay=ngay, gioi="nữ", biet={"kieu": "khong"}, tra_loi=tra_loi)
        dau.add(next(u["gio"] for u in ket["ung_vien"] if u["ma"] == ket["ket_qua"]["dau"]))
        menh.add(tuple(u["menh"] for u in ket["ung_vien"]))
    assert len(dau) >= 4 and len(menh) >= 8


def _tra_loi_cua(ngay, gioi, biet, ma, chi=None):
    """Người "đúng như sách tả" của giờ ứng viên `ma`: mỗi câu chọn đáp án mà sách gán cho lá ấy (không có thì khó nói).
    `chi`: chỉ trả lời những câu có mã trong tập này."""
    _, ung_vien, dau_hieu, cau_hoi = tim_gio._chuan_bi(ngay, gioi, None, biet)
    uv = next(u for u in ung_vien if u["ma"] == ma)
    theo_ma = {d["ma"]: d for d in dau_hieu}
    ra = {}
    for c in cau_hoi:
        if chi is not None and c["ma"] not in chi:
            continue
        diem = {l["gia_tri"]: theo_ma[c["ma"]]["cham"](uv, gioi, l["gia_tri"]) for l in c["lua_chon"] if l["gia_tri"] != KHONG_RO}
        tot = max(diem.items(), key=lambda kv: (kv[1] or 0))
        ra[c["ma"]] = tot[0] if (tot[1] or 0) > 0 else KHONG_RO
    return ra


def test_nguoi_dung_nhu_sach_ta_thi_khong_bao_gio_bi_day_sang_gio_ben_canh():
    r = random.Random(3)
    dung = 0
    ca = 0
    for ngay in _ngay_ngau_nhien(80, hat=5):
        gioi = r.choice(["nam", "nữ"])
        le = r.choice([3, 5, 7, 9, 11, 13, 15, 17, 19, 21])
        biet = {"kieu": "khoang", "tu": f"{le - 1:02d}:40", "den": f"{le:02d}:20"}
        hoi = tim(ngay=ngay, gioi=gioi, biet=biet)
        that = r.choice(hoi["ung_vien"])
        ket = tim(ngay=ngay, gioi=gioi, biet=biet, tra_loi=_tra_loi_cua(ngay, gioi, biet, that["ma"]))["ket_qua"]
        ca += 1
        assert ket["dau"] == that["ma"], (ngay, gioi, le)
        dung += ket["muc"] in ("nghieng", "nghieng_ro")
    assert dung / ca >= 0.9


def test_toan_kho_noi_thi_khong_ket_luan():
    hoi = _hai_gio(KY_MUI, "nam", "08:30", "09:30")
    ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30", tra_loi={c["ma"]: KHONG_RO for c in hoi["cau_hoi"]})["ket_qua"]
    assert ket["muc"] == "chua_tra_loi" and len(ket["con_lai"]) == 2
    assert {x["phan"] for x in ket["xep_hang"]} == {0.5}
    ca = tim(ngay=KY_MUI, gioi="nam", biet={"kieu": "khong"}, tra_loi={})["ket_qua"]
    assert ca["muc"] == "chua_tra_loi" and len(ca["con_lai"]) == 13


def test_chua_tach_chi_dua_nhung_gio_that_su_ngang_nhau():
    """Không biết gì, trả lời hai câu: giờ hợp cả hai câu mới được gọi là "ngang nhau", giờ hợp một câu thì xếp dưới."""
    ket = tim(ngay="1988-06-05", gioi="nữ", biet={"kieu": "khong"}, tra_loi={"tinh_net": "phong_khoang", "suc_voc": "sinh"})
    kq = ket["ket_qua"]
    hop = {x["ma"]: sum(l["hop"] for l in x["ly_do"]) for x in kq["xep_hang"]}
    assert kq["muc"] == "chua_tach" and len(kq["con_lai"]) >= 2
    assert {hop[m] for m in kq["con_lai"]} == {2}
    assert sum(v == 2 for v in hop.values()) == len(kq["con_lai"])


def test_tra_loi_trai_nhau_thi_noi_la_chua_tach():
    ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30", tra_loi={"tinh_net": "can_than", "ngoi_thu": "truong",
                                                             "suc_voc": "mo", "ne_vo": "co"})["ket_qua"]
    assert ket["muc"] == "chua_tach" and len(ket["con_lai"]) == 2


def test_khong_bao_gio_noi_chac_chan():
    """Dù mọi câu đều hợp, kể cả các câu kiểm thêm, phần nghiêng dừng ở cái trần 92%: đây là phép phối kiểm, không phải phép đo."""
    hoi = _hai_gio(KY_MUI, "nam", "08:30", "09:30")
    for uv in hoi["ung_vien"]:
        tl = _tra_loi_cua(KY_MUI, "nam", {"kieu": "khoang", "tu": "08:30", "den": "09:30"}, uv["ma"]) | {"xoay": "hai"}
        assert len(tl) >= 10, "phải gồm cả các câu kiểm thêm"
        ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30", tra_loi=tl)
        phan = [x["phan"] for x in ket["ket_qua"]["xep_hang"]]
        assert phan[0] == tim_gio._TRAN == 0.92 and abs(sum(phan) - 1) < 0.002
        assert "không phải phép đo" in ket["luu_y"]
    assert {"mot_gio", "chua_tra_loi", "nghieng_ro", "nghieng", "chua_tach"} >= {ket["ket_qua"]["muc"]}


def test_mot_xoay_khong_nghieng_ve_gio_nao():
    """Hai bài quyết trong sách nói trái nhau về một xoáy, và hầu hết mọi người có một xoáy: không được tính điểm."""
    ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30", tra_loi={"xoay": "mot"})["ket_qua"]
    assert ket["muc"] == "chua_tra_loi" and ket["so_cau_co_tin"] == 0


def test_cau_ne_vo_chi_hoi_nam():
    for ngay in _ngay_ngau_nhien(15, hat=2):
        assert "ne_vo" not in {c["ma"] for c in tim(ngay=ngay, gioi="nữ", biet={"kieu": "khong"})["cau_hoi"]}


def test_khong_biet_gi_thi_xet_du_muoi_ba_khe():
    ket = tim(ngay="1988-06-05", gioi="nam", biet={"kieu": "khong"})
    assert len(ket["ung_vien"]) == 13 and len({u["ma"] for u in ket["ung_vien"]}) == 13
    gio = [u["gio"] for u in ket["ung_vien"]]
    assert gio.count("Tý") == 2 and set(gio) == set(tim_gio.CHI)   # Tý đầu ngày và Tý cuối ngày là hai lá khác nhau
    ten = [u["ten"] for u in ket["ung_vien"]]
    assert len(set(ten)) == 13 and {"Tý đầu ngày", "Tý cuối ngày"} <= set(ten), "hai nửa giờ Tý phải có tên khác nhau"
    assert ket["doi_gio"] is None and not ket["nam_co_doi_gio"]


def test_nghe_ke_ga_gay_thi_xet_ca_gio_tren_gio_duoi():
    ket = tim(ngay="1988-06-05", gioi="nữ", biet={"kieu": "luc", "luc": "ga_gay"})
    assert [(u["ma"][11:], u["gio"]) for u in ket["ung_vien"]] == [("00:30", "Tý"), ("02:00", "Sửu"), ("04:00", "Dần")]
    dem = tim(ngay="1988-06-05", gioi="nữ", biet={"kieu": "luc", "luc": "nua_dem"})
    assert [(u["ma"][11:], u["gio"]) for u in dem["ung_vien"]] == [("00:30", "Tý"), ("02:00", "Sửu"), ("22:00", "Hợi"), ("23:30", "Tý")]


@pytest.mark.parametrize("gio,cho", [
    ("07:30", ["Mão", "Thìn"]),          # giờ Thìn, gần ranh với giờ Mão
    ("08:40", ["Thìn", "Tỵ"]),           # giờ Thìn, gần ranh với giờ Tỵ
    ("08:00", ["Mão", "Thìn", "Tỵ"]),    # đúng giữa giờ Thìn: xét cả hai bên
    ("00:20", ["Tý", "Sửu"]),            # sau nửa đêm: 23 giờ đêm trước và 0 giờ sáng là một giờ Tý, một lá
    ("23:10", ["Hợi", "Tý"]),            # 23 giờ: lá số của ngày hôm sau; Tý sau nửa đêm gộp vào đó
])
def test_nho_mot_gio_nhung_ngo_thi_xet_gio_ke_ben(gio, cho):
    """«Tử Vi Nghiệm Lý»: giờ sinh chỉ lầm giữa hai giờ liền nhau, nên nhớ một giờ thì đem so với giờ kề gần nhất."""
    ket = tim(ngay="1988-06-05", gioi="nam", biet={"kieu": "gan", "gio": gio})
    assert [u["gio"] for u in ket["ung_vien"]] == cho
    assert ket["cau_hoi"] and ket["ket_qua"] is None


def test_hai_nua_gio_ty_la_mot_la_so():
    """Căn cứ để gộp: máy lập lá coi 23 giờ là giờ Tý của ngày hôm sau, nên hai nửa phải ra cùng một lá."""
    for ngay in _ngay_ngau_nhien(25, hat=9, tu=1935):
        d = date.fromisoformat(ngay)
        truoc = tim_gio._ung_vien(tim_gio.datetime(d.year, d.month, d.day, 23, 30), "nữ")
        s = d + timedelta(days=1)
        sau = tim_gio._ung_vien(tim_gio.datetime(s.year, s.month, s.day, 0, 30), "nữ")
        bo = ("ma", "giay", "khoang", "ten")
        assert {k: v for k, v in truoc.items() if k not in bo} == {k: v for k, v in sau.items() if k not in bo}, ngay
    ket = tim(ngay="1988-06-05", gioi="nam", biet={"kieu": "gan", "gio": "00:20"})
    assert ket["ung_vien"][0]["khoang"].startswith("23 giờ đêm hôm trước") and ket["ung_vien"][0]["ma"] == "1988-06-05T00:30"
    # nhớ 23 giờ 10 thì giờ điền lại phải nằm trong ngày đã nhập, không nhảy sang ngày 6
    ket = tim(ngay="1988-06-05", gioi="nam", biet={"kieu": "gan", "gio": "23:10"})
    assert [u["ma"] for u in ket["ung_vien"]] == ["1988-06-05T22:00", "1988-06-05T23:30"]
    assert ket["ung_vien"][1]["khoang"] == "23 giờ đến 1 giờ sáng hôm sau"


def test_nho_mot_gio_nam_1970_thi_lui_dong_ho_truoc_roi_moi_xet_gio_ke():
    ket = tim(ngay="1970-06-15", gioi="nữ", mien="nam", biet={"kieu": "gan", "gio": "07:30"})
    assert (ket["doi_gio"]["dong_ho"], ket["doi_gio"]["gio_lap_la"]) == ("7:30", "6:30")
    assert [u["gio"] for u in ket["ung_vien"]] == ["Mão", "Thìn"]      # 6:30 là giờ Mão, gần ranh 7 giờ


def test_dong_ho_mien_nam_1970_phai_lui_mot_gio():
    ket = _hai_gio("1970-06-15", "nữ", "07:30", "07:30", mien="nam")
    assert [u["gio"] for u in ket["ung_vien"]] == ["Mão"]
    assert (ket["doi_gio"]["dong_ho"], ket["doi_gio"]["gio_lap_la"], ket["doi_gio"]["tru"]) == ("7:30", "6:30", 1)
    assert ket["ket_qua"]["muc"] == "mot_gio" and ket["nam_co_doi_gio"]
    assert all(n["sach"] for n in ket["doi_gio"]["nguon"])


def test_chua_biet_mien_thi_giu_ca_hai_gio():
    ket = _hai_gio("1970-06-15", "nữ", "07:30", "07:30")
    assert [u["gio"] for u in ket["ung_vien"]] == ["Mão", "Thìn"]
    assert ket["doi_gio"]["khac"] == [0] and ket["cau_hoi"]
    assert [u["gio"] for u in _hai_gio("1970-06-15", "nữ", "07:30", "07:30", mien="bac")["ung_vien"]] == ["Thìn"]


def test_cho_sach_va_so_mui_gio_noi_khac_thi_xet_ca_hai():
    """Năm 1946: sổ múi giờ ghi đồng hồ đã về múi 7, «Tử Vi Hàm Số» vẫn trừ hai giờ. Không tự chọn một bên."""
    ket = _hai_gio("1946-05-10", "nam", "07:30", "07:30", mien="nam")
    assert [u["gio"] for u in ket["ung_vien"]] == ["Mão", "Thìn"]
    assert "Tử Vi Hàm Số" in ket["doi_gio"]["ly_do"]


def test_gio_nhat_1945_lui_qua_ngay_hom_truoc():
    ket = _hai_gio("1945-06-10", "nam", "00:30", "00:30", mien="bac")
    assert ket["doi_gio"]["lui_ngay"] and ket["doi_gio"]["gio_lap_la"] == "22:30"
    assert [(u["ma"][:10], u["gio"]) for u in ket["ung_vien"]] == [("1945-06-09", "Hợi")]


@pytest.mark.parametrize("kw", [
    {"ngay": "03/05/1979", "gioi": "nam"},
    {"ngay": KY_MUI, "gioi": "khac"},
    {"ngay": KY_MUI, "gioi": "nam", "mien": "trung", "biet": {"kieu": "khoang", "tu": "08:00"}},
    {"ngay": KY_MUI, "gioi": "nam", "biet": {"kieu": "khoang", "tu": "25:00"}},
    {"ngay": KY_MUI, "gioi": "nam", "biet": {"kieu": "luc", "luc": "khong_co"}},
    {"ngay": KY_MUI, "gioi": "nam", "biet": {"kieu": "la"}},
    {"ngay": KY_MUI, "gioi": "nam", "biet": {"kieu": "gan"}},
])
def test_dau_vao_la_thi_bao_loi(kw):
    with pytest.raises(ValueError):
        tim(**kw)


# ───────────── dấu hiệu thêm: vòng Thái Tuế, cung Thân, các đại vận đã qua (ADR-0045) ─────────────

# «Tử Vi Giảng Minh» tr. 44: bốn bộ tam hợp của vòng Thái Tuế, chép tên sao
BO_SAO = {"thai_tue": {"Thái Tuế", "Quan Phù", "Bạch Hổ"}, "thieu_duong": {"Thiếu Dương", "Tử Phù", "Phúc Đức"},
          "tue_pha": {"Tang Môn", "Tuế Phá", "Điếu Khách"}, "thieu_am": {"Thiếu Âm", "Long Đức", "Trực Phù"}}
DOI_KHANG = {"thai_tue": "tue_pha", "tue_pha": "thai_tue", "thieu_duong": "thieu_am", "thieu_am": "thieu_duong"}
BA_GIO = {"kieu": "gan", "gio": "10:00"}          # đúng giữa giờ Tỵ: xét cả Thìn, Tỵ, Ngọ
HAI_GIO = {"kieu": "khoang", "tu": "08:30", "den": "09:30"}


def _la_ngau_nhien(n, hat):
    r = random.Random(hat)
    for ngay in _ngay_ngau_nhien(n, hat=hat, tu=1950, den=2020):
        d = date.fromisoformat(ngay)
        yield tim_gio._ung_vien(tim_gio.datetime(d.year, d.month, d.day, 2 * r.randrange(1, 12)), r.choice(["nam", "nữ"])), ngay


def test_bo_thai_tue_khop_voi_vong_sao_tren_la_so():
    """Phép tính gọn của máy tìm giờ phải ra đúng bộ chứa ngôi sao mà máy lập lá số (viết riêng ở engine/tu_vi) an vào cung ấy."""
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    r = random.Random(4)
    for ngay in _ngay_ngau_nhien(40, hat=4, tu=1950, den=2020):
        la = cast_la_so_from_birth(birth_datetime_local=f"{ngay}T{2 * r.randrange(1, 12):02d}:00+07:00", gender=r.choice(["nam", "nữ"]))
        sao_o = {vi_tri: sao for sao, vi_tri in la["thai_tue_belt"].items()}
        tuoi = tim_gio.CHI.index(la["year_branch"])
        assert len(sao_o) == 12
        for vi_tri in range(12):
            assert sao_o[vi_tri] in BO_SAO[tim_gio._bo_thai_tue(vi_tri, tuoi)], (ngay, vi_tri)


def test_thien_thoi_chep_phep_cua_sach():
    """tr. 60: so hành của tam hợp tuổi với hành của tam hợp đại vận. Chép phép ấy bằng bảng ngũ hành đủ năm hành rồi so với máy,
    cho cả 144 cặp tuổi và cung; kèm hai ví dụ sách tự nêu."""
    hanh = {}
    for bo, h in (("Thân Tý Thìn", "Thủy"), ("Dần Ngọ Tuất", "Hỏa"), ("Tỵ Dậu Sửu", "Kim"), ("Hợi Mão Mùi", "Mộc")):   # tr. 42 và tr. 60
        for chi in bo.split():
            hanh[tim_gio.CHI.index(chi)] = h
    vong_sinh = ["Kim", "Thủy", "Mộc", "Hỏa", "Thổ"]         # Kim sinh Thủy, Thủy sinh Mộc…
    vong_khac = ["Kim", "Mộc", "Thổ", "Thủy", "Hỏa"]         # Kim khắc Mộc, Mộc khắc Thổ…

    def sinh(a, b):
        return vong_sinh[(vong_sinh.index(a) + 1) % 5] == b

    def khac(a, b):
        return vong_khac[(vong_khac.index(a) + 1) % 5] == b

    for tuoi in range(12):
        for van in range(12):
            t, v = hanh[tuoi], hanh[van]
            cho = ("dong_hanh" if t == v else "khac_xuat" if khac(t, v) else "khac_nhap" if khac(v, t)
                   else "sinh_xuat" if sinh(t, v) else "sinh_nhap" if sinh(v, t) else None)
            assert cho is not None and tim_gio._thien_thoi(tuoi, van) == cho, (tuoi, van)
            # "thế đồng hành… tức là khi đại vận tới các cung có Thái Tuế, Quan Phù hay Bạch Hổ"
            assert (cho == "dong_hanh") == (tim_gio._bo_thai_tue(van, tuoi) == "thai_tue")
    chi = tim_gio.CHI.index
    # "người tuổi Thân đến đại vận ở Tuất hay Dần Ngọ thì thắng được hoàn cảnh"
    assert {tim_gio._thien_thoi(chi("Thân"), chi(c)) for c in ("Tuất", "Dần", "Ngọ")} == {"khac_xuat"}
    # "tuổi Mùi… bị sinh nhập bởi tam hợp ở Thân"
    assert tim_gio._thien_thoi(chi("Mùi"), chi("Thân")) == "sinh_nhap"
    # "Đồng hành và khắc xuất là tốt, sinh xuất, sinh nhập và khắc nhập là xấu": người chấm "khó" hợp với ba thế xấu, trái với hai thế tốt
    assert {k: v[1] for k, v in tim_gio._VAN_DIEM.items()} == {"dong_hanh": -1, "khac_xuat": -1, "sinh_xuat": 1, "sinh_nhap": 1, "khac_nhap": 1}
    assert {k: v[0] for k, v in tim_gio._VAN_DIEM.items()} == {"dong_hanh": 1, "khac_xuat": 1, "sinh_xuat": -1, "sinh_nhap": 0, "khac_nhap": -1}


def test_ba_la_sach_tu_luan_ve_vong_thai_tue_va_dai_van():
    """Mốc ở ngoài mã: ba lá số «Tử Vi Giảng Minh» tự luận."""
    # tr. 62–63, tuổi Kỷ Mùi: giờ Thìn thì hình ghi Mạng ở Tuế Phá, Thân ở cung Tài;
    # giờ Tỵ thì Mạng đứng với Thiên Không (sao đi cùng Thiếu Dương), Thân cư Thê
    _, (thin, ty), _, _ = tim_gio._chuan_bi(KY_MUI, "nam", None, HAI_GIO)
    assert (thin["gio"], thin["_tue_menh"], thin["than_cu"], thin["_tue_than"]) == ("Thìn", "tue_pha", "Tài Bạch", "tue_pha")
    assert (ty["gio"], ty["_tue_menh"], ty["than_cu"], ty["_tue_than"]) == ("Tỵ", "thieu_duong", "Phu Thê", "thieu_am")
    # tr. 59, "Tuổi Giáp Dần – Mạng ở Dần, được cả 3 vòng… Nhưng đến đại vận 16 – 25 tuổi, gặp… Thiên Không… nên gặp khó"
    dan = tim_gio._ung_vien(tim_gio.datetime(1974, 2, 1, 0, 30), "nam")
    van = {dau - dan["_nam_am"] + 1: the for dau, _, the in dan["_van"]}          # tuổi âm đầu vận → thế
    assert (dan["menh"], dan["_tue_menh"], dan["_nam_am"]) == ("Dần", "thai_tue", 1974)
    assert (van[6], van[16]) == ("dong_hanh", "sinh_nhap")
    # tr. 59, "Tuổi Ất Mùi – Mạng ở Tuất: tam hợp Thiếu Âm… Sang đại vận 25… lại gặp Thiếu Dương – Thiên Không…
    # Sang đại vận 35, được Thái Tuế"
    mui = tim_gio._ung_vien(tim_gio.datetime(1955, 10, 19, 0, 30), "nam")
    van = {dau - mui["_nam_am"] + 1: the for dau, _, the in mui["_van"]}
    assert (mui["menh"], mui["_tue_menh"], mui["_nam_am"]) == ("Tuất", "thieu_am", 1955)
    assert (van[25], van[35]) == ("sinh_nhap", "dong_hanh")


def test_than_cung_bo_hay_doi_khang_voi_menh_nhu_sach_ke():
    """tr. 47: Thân ở Mệnh, Tài, Quan thì cùng tam hợp vòng Thái Tuế với Mạng; ở Phối, Thiên Di, Phúc thì ở tam hợp đối kháng."""
    thay = set()
    for uv, ngay in _la_ngau_nhien(60, hat=9):
        thay.add(uv["than_cu"])
        if uv["than_cu"] in ("Mệnh", "Tài Bạch", "Quan Lộc"):
            assert uv["_tue_than"] == uv["_tue_menh"], ngay
        else:
            assert uv["than_cu"] in ("Phu Thê", "Thiên Di", "Phúc Đức") and uv["_tue_than"] == DOI_KHANG[uv["_tue_menh"]], ngay
    assert len(thay) == 6


def test_cung_nhi_hop_du_sau_the_cua_sach():
    """tr. 41–42 kể sáu thế của Mạng với cung nhị hợp: Bào, Tử, Ách, Nô, Điền, Phụ. Riêng thế với cung Ách không hỏi ra được."""
    nhi_hop = next(d for d in DAU_HIEU if d["ma"] == "nhi_hop")
    thay = {}
    for uv, _ in _la_ngau_nhien(80, hat=10):
        thay[uv["nhi_hop"]] = [g for g, _ in nhi_hop["lua_chon"] if tim_gio._nhi_hop(uv, "nữ", g) == 1.0]
    assert thay == {"Phụ Mẫu": ["duoc_cha_me"], "Huynh Đệ": ["lo_anh_em"], "Tử Tức": ["duoc_con"],
                    "Nô Bộc": ["duoc_nguoi_duoi"], "Điền Trạch": ["tu_lap"], "Tật Ách": []}


def test_cau_hoi_them_chi_dua_dap_an_cua_cac_gio_con_ngo():
    """Phép của sách là so mấy lá với nhau: đáp án nào không lá nào trong số đang xét nói tới thì không đưa ra."""
    thay = set()
    for ngay in _ngay_ngau_nhien(30, hat=12, tu=1976, den=1990):
        for gioi in ("nam", "nữ"):
            _, ung_vien, dau_hieu, cau_hoi = tim_gio._chuan_bi(ngay, gioi, None, BA_GIO)
            theo_ma = {d["ma"]: d for d in dau_hieu}
            for c in cau_hoi:
                if not theo_ma[c["ma"]].get("loc"):
                    continue
                gia_tri = [l["gia_tri"] for l in c["lua_chon"]]
                assert gia_tri[-1] == KHONG_RO and len(gia_tri) >= 3
                thay.add((c["ma"], len(gia_tri) - 1))
                for g in gia_tri[:-1]:
                    if g != tim_gio.KHONG_DUNG:
                        assert any(theo_ma[c["ma"]]["cham"](uv, gioi, g) == 1.0 for uv in ung_vien), (ngay, c["ma"], g)
    assert {ma for ma, _ in thay} == {"nhi_hop", "tue_menh", "tue_than", "than_cu"}
    assert {n for _, n in thay} >= {2, 3}, "ngày khác nhau thì số đáp án phải khác nhau: máy có đọc lá"


def test_con_mot_dap_an_thi_thanh_cau_hoi_co_khong():
    """Ví dụ Kỷ Mùi của sách: giờ Thìn thì Thân ở cung Tài, giờ Tỵ thì Thân cư Thê (với nam, điều này đã hỏi ở câu nể vợ)."""
    hoi = _hai_gio(KY_MUI, "nam", "08:30", "09:30")
    cau = next(c for c in hoi["cau_hoi"] if c["ma"] == "than_cu")
    assert cau["cau"].endswith("«Nặng về chuyện tiền bạc»") and cau["nhom"] == "them"
    assert [(l["gia_tri"], l["nhan"]) for l in cau["lua_chon"][:2]] == [("tai", "Đúng"), (tim_gio.KHONG_DUNG, "Không đúng")]
    thin, ty = (u["ma"] for u in hoi["ung_vien"])
    for tl, hop, chu in (("tai", True, "Ngoài 30 tuổi: nặng về chuyện tiền bạc"),
                         (tim_gio.KHONG_DUNG, False, "Ngoài 30 tuổi: không đúng với câu «Nặng về chuyện tiền bạc»")):
        ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30", tra_loi={"than_cu": tl})["ket_qua"]
        ly_do = {x["ma"]: x["ly_do"] for x in ket["xep_hang"]}
        assert ly_do[thin] == [{"ma": "than_cu", "hop": hop, "tra_loi": chu}]
        assert ly_do[ty] == [], "sách không nói gì thêm về giờ này ở câu này: không cộng, không trừ"
        assert ket["dau"] == (thin if hop else ty)


def test_cau_ve_quang_nam_dung_theo_dai_van_cua_tung_gio():
    for ngay in _ngay_ngau_nhien(25, hat=13, tu=1950, den=2005):
        for biet in (HAI_GIO, BA_GIO):
            _, ung_vien, dau_hieu, cau_hoi = tim_gio._chuan_bi(ngay, "nữ", "bac", biet)
            van = [d for d in dau_hieu if d["ma"].startswith("van_")]
            assert len(van) <= 5 and {d["ma"] for d in van} <= {c["ma"] for c in cau_hoi}
            for c in cau_hoi:           # lời trên trang nói đúng hai mốc mà mấy dòng dưới kiểm (26/12/2026: trang từng ghi "ba năm")
                assert not c["ma"].startswith("van_") or "từ 16 tuổi âm (chừng 15 tuổi tròn), dài ít nhất 5 năm." in c["vi_sao"]
            truoc = 0
            for d in van:
                tu, den = (int(x) for x in d["ma"].split("_")[1:])
                assert truoc < tu and den <= NAM_NAY and den - tu + 1 >= 5, (ngay, d["ma"])
                assert tu >= min(u["_nam_am"] for u in ung_vien) + 15, "chưa tới 16 tuổi thì chưa hỏi"
                truoc = den
                for u in ung_vien:      # trong một quãng, với mỗi giờ, sách chỉ nói MỘT điều (hai vận liền nhau cùng tốt thì gộp)
                    diem = {tim_gio._VAN_DIEM[t] for a, b, t in u["_van"] if a <= den and b >= tu}
                    assert len(diem) == 1, (ngay, d["ma"])
                    assert (d["cham"](u, "nữ", "thuan"), d["cham"](u, "nữ", "kho")) == diem.pop()
                # chỉ hỏi khi có câu trả lời mà giờ này hợp, giờ kia trái
                assert any({d["cham"](u, "nữ", tl) for u in ung_vien} >= {1.0, -1.0} for tl in ("thuan", "kho")), (ngay, d["ma"])


def test_tuoi_nao_hoi_cau_nay(monkeypatch):
    """Sách (tr. 64): mấy điều kiểm thêm dùng cho người đã lớn; trẻ nhỏ thì chỉ kiểm được bằng con trưởng hay con thứ."""
    def hoi(nam_nay):
        monkeypatch.setattr(tim_gio, "_nam_am_nay", lambda: nam_nay)
        ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30")
        return {c["ma"]: c for c in ket["cau_hoi"]}, ket["luu_y"]
    lon, dan = hoi(2026)                                      # 48 tuổi
    assert {"tue_menh", "tue_than", "than_cu"} <= set(lon) and any(m.startswith("van_") for m in lon)
    assert lon["tue_menh"]["cau"].startswith("Hồi còn trẻ") and "trẻ còn nhỏ" not in dan
    tre, dan = hoi(2001)                                      # 23 tuổi: chưa có "ngoài 30 tuổi"
    assert "tue_menh" in tre and not {"tue_than", "than_cu"} & set(tre)
    assert tre["tue_menh"]["cau"].startswith("Từ trước tới nay") and "trẻ còn nhỏ" not in dan
    ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30", tra_loi={"tue_menh": "tue_pha"})["ket_qua"]
    assert ket["xep_hang"][0]["ly_do"][0]["tra_loi"].startswith("Hay chống đối"), "không có chữ «Hồi trẻ» khi người ấy còn trẻ"
    nho, dan = hoi(1990)                                      # 12 tuổi
    assert {c["nhom"] for c in nho.values()} == {"chinh"} and "trẻ còn nhỏ" in dan and "tr. 64" in dan
    assert {l["gia_tri"] for l in nho["nhi_hop"]["lua_chon"]} <= {"duoc_cha_me", "lo_anh_em", tim_gio.KHONG_DUNG, KHONG_RO}


def test_dap_an_chua_toi_tuoi_thi_khong_tinh_la_trai(monkeypatch):
    """Giờ mà sách gán điều chưa hỏi được (con cái chăm sóc mình) thì coi như sách chưa nói gì, không bị trừ điểm."""
    def cham_cua(nam_nay):
        monkeypatch.setattr(tim_gio, "_nam_am_nay", lambda: nam_nay)
        for ngay in _ngay_ngau_nhien(60, hat=14, tu=1976, den=1979):
            _, ung_vien, dau_hieu, cau_hoi = tim_gio._chuan_bi(ngay, "nữ", None, HAI_GIO)
            con = [u for u in ung_vien if u["nhi_hop"] == "Tử Tức"]
            if con and "nhi_hop" in {c["ma"] for c in cau_hoi}:
                d = next(x for x in dau_hieu if x["ma"] == "nhi_hop")
                khac = next(g for g, _ in d["lua_chon"] if g != "duoc_con")
                return [g for g, _ in d["lua_chon"]], d["cham"](con[0], "nữ", khac)
        raise AssertionError("không tìm được lá có cung nhị hợp là Tử Tức")
    dap_an, diem = cham_cua(2000)                             # chừng 22–25 tuổi
    assert "duoc_con" not in dap_an and diem is None
    dap_an, diem = cham_cua(2026)                             # chừng 48–51 tuổi
    assert "duoc_con" in dap_an and diem == -1.0


def test_them_dau_hieu_thi_ba_gio_lien_nhau_tach_duoc_hon():
    """Người trả lời đúng như sách tả một trong BA giờ liền nhau. Đây là phép thử độ nhạy của máy (máy so với chính sách),
    không phải số đo độ đúng trên người thật. Năm bước cũ: hai giờ âm (hay hai giờ dương) cách nhau một giờ gần như không tách nổi."""
    cu_ma = {"tinh_net", "ngoi_thu", "suc_voc", "nhi_hop", "ne_vo", "xoay"}
    r = random.Random(15)
    dem = {"cu": [], "moi": []}
    for ngay in _ngay_ngau_nhien(60, hat=15, tu=1976, den=1995):
        gioi = r.choice(["nam", "nữ"])
        biet = {"kieu": "gan", "gio": f"{2 * r.randrange(1, 11):02d}:00"}
        _, ung_vien, dau_hieu, cau_hoi = tim_gio._chuan_bi(ngay, gioi, None, biet)
        assert len(ung_vien) == 3, (ngay, biet)
        that = r.choice(ung_vien)["ma"]
        for ten, chi in (("cu", cu_ma), ("moi", None)):
            ket = tim_gio._cham(ung_vien, gioi, cau_hoi, _tra_loi_cua(ngay, gioi, biet, that, chi=chi), dau_hieu)
            assert ket["dau"] == that, (ngay, gioi, biet, ten)
            dem[ten].append(ket["muc"])
    n = len(dem["moi"])
    assert dem["cu"].count("chua_tach") / n > 0.25, "năm bước cũ để lại nhiều lượt chưa tách"
    assert dem["moi"].count("chua_tach") / n < 0.08 and dem["moi"].count("nghieng_ro") > 2 * dem["cu"].count("nghieng_ro")


def test_khoa_dung_rieng_khong_gui_ra_ngoai():
    import json
    ket = tim(ngay=KY_MUI, gioi="nam", biet=BA_GIO, tra_loi={"tinh_net": "can_than"})
    json.dumps(ket)                                           # không còn hàm chấm hay kiểu lạ nào lọt ra
    for muc in ket["ung_vien"] + ket["cau_hoi"]:
        assert not [k for k in muc if k.startswith("_")] and "cham" not in muc
    nhom = [c["nhom"] for c in ket["cau_hoi"]]
    assert set(nhom) == {"chinh", "them"} and nhom == sorted(nhom, key=["chinh", "them"].index), "câu chính hỏi trước"


def test_vi_du_trong_loi_giai_thich_vi_sao_khong_cham_ngoi_thu_theo_hai_sach_kia():
    """Mục «sách còn ghi» nói: nữ tuổi dương sinh giờ Tý thì lối giờ âm, giờ dương cho là con trưởng. Kiểm câu ấy bằng chính máy."""
    y = next(x for x in SACH_CON_GHI if "Thiên Khôi" in x["y"])
    assert "nữ tuổi dương sinh giờ Tý" in y["vi_sao_khong_cham"] and "nữ là con thứ 2, 5, 8" in y["y"]
    for cung_duong in (True, False):
        uv = {"tuoi_duong": True, "gio_duong": True, "cung_duong": cung_duong, "khong_kiep": False}
        assert tim_gio._ngoi_thu_theo_sach(uv, "nữ") == ("truong",)


# ───────────────────────────── cổng API ─────────────────────────────

@pytest.fixture
def khach():
    from api.main import app
    return TestClient(app)


def test_khach_chua_dang_nhap_dung_duoc(khach):
    r = khach.post("/api/gio-sinh/tim", json={"ngay": KY_MUI, "gioi": "nam",
                                              "biet": {"kieu": "khoang", "tu": "08:30", "den": "09:30"}})
    assert r.status_code == 200
    than = r.json()
    assert [u["gio"] for u in than["ung_vien"]] == ["Thìn", "Tỵ"] and than["ket_qua"] is None
    r = khach.post("/api/gio-sinh/tim", json={"ngay": KY_MUI, "gioi": "nam", "tra_loi": {"tinh_net": "can_than"},
                                              "biet": {"kieu": "khoang", "tu": "08:30", "den": "09:30"}})
    ket = r.json()["ket_qua"]
    assert ket["muc"] == "nghieng" and len(ket["con_lai"]) == 2, "hơi nghiêng thì vẫn đưa cả hai giờ để người đọc tự so"
    assert all(n["hien"] for n in _hai_gio("1970-06-15", "nữ", "07:30", "07:30", mien="nam")["doi_gio"]["nguon"])
    assert len(khach.get("/api/gio-sinh/luc").json()["luc"]) == 12


def test_khuon_du_lieu_giao_dien_doc(khach):
    """Trang (TimGioSinh.vue) và tệp mẫu trong bài kiểm giao diện đọc đúng các khoá này, kể cả hai câu mẫu `than_cu` và
    `van_2000_2009` của ví dụ Kỷ Mùi. Đổi khuôn thì sửa cả hai nơi, không thì giao diện xanh trên dữ liệu không có thật."""
    than = {"ngay": KY_MUI, "gioi": "nam", "biet": HAI_GIO}
    hoi = khach.post("/api/gio-sinh/tim", json=than).json()
    assert set(hoi) == {"doi_gio", "nam_co_doi_gio", "ung_vien", "cau_hoi", "ket_qua", "sach_con_ghi", "luu_y"}
    for u in hoi["ung_vien"]:
        assert {"ma", "gio", "ten", "khoang", "menh", "chinh_tinh", "than_cu", "giay", "timezone"} <= set(u)
    theo_ma = {c["ma"]: c for c in hoi["cau_hoi"]}
    for c in hoi["cau_hoi"]:
        assert set(c) == {"ma", "cau", "vi_sao", "nguon", "tuy_chon", "nhom", "lua_chon"} and c["nhom"] in ("chinh", "them")
        assert all(set(l) == {"gia_tri", "nhan"} for l in c["lua_chon"])
        assert all({"sach", "tac_gia", "trang", "cau"} <= set(n) <= {"sach", "tac_gia", "trang", "cau", "thuat"} for n in c["nguon"])
    assert theo_ma["tinh_net"]["nhom"] == "chinh" and theo_ma["van_2000_2009"]["nhom"] == "them"
    assert theo_ma["than_cu"]["cau"] == "Từ ngoài 30 tuổi tới nay, điều sau có đúng với đời bạn không? «Nặng về chuyện tiền bạc»"
    assert [l["gia_tri"] for l in theo_ma["than_cu"]["lua_chon"]] == ["tai", "khong_dung", "khong_ro"]
    assert [l["gia_tri"] for l in theo_ma["van_2000_2009"]["lua_chon"]] == ["thuan", "kho", "khong_ro"]
    for y in hoi["sach_con_ghi"]:
        assert set(y) == {"y", "nguon", "vi_sao_khong_cham"}
        assert {"sach", "tac_gia", "trang", "cau"} <= set(y["nguon"]) <= {"sach", "tac_gia", "trang", "cau", "thuat"}
    ket = khach.post("/api/gio-sinh/tim", json={**than, "tra_loi": {"than_cu": "khong_dung", "van_2000_2009": "kho"}}).json()["ket_qua"]
    assert set(ket) == {"muc", "dau", "con_lai", "xep_hang", "so_cau_co_tin"} and ket["so_cau_co_tin"] == 2
    assert all(set(x) == {"ma", "phan", "ly_do"} for x in ket["xep_hang"])
    assert all(set(l) == {"ma", "hop", "tra_loi"} for x in ket["xep_hang"] for l in x["ly_do"])


def test_cong_tra_422_khi_dau_vao_sai(khach):
    assert khach.post("/api/gio-sinh/tim", json={"ngay": "3/5/1979", "gioi": "nam"}).status_code == 422
    assert khach.post("/api/gio-sinh/tim", json={"ngay": KY_MUI, "gioi": "x"}).status_code == 422
    r = khach.post("/api/gio-sinh/tim", json={"ngay": KY_MUI, "gioi": "nam", "biet": {"kieu": "khoang", "tu": "99:99"}})
    assert r.status_code == 422 and isinstance(r.json()["detail"], str)


def test_cong_cu_da_go_han(khach):
    """Bản cũ có đường `save-result` ghi vào hồ sơ theo mã người gọi tự gửi. Gỡ rồi thì không được sống lại."""
    from api.main import app
    duong = {getattr(r, "path", "") for r in app.routes}
    assert not [d for d in duong if "birth-hour-quiz" in d]
    assert khach.post("/api/yi-wiki/birth-hour-quiz-v2/save-result", json={"session_id": "x", "person_id": "_founder"}).status_code in (404, 405)


def test_khong_goi_may_viet():
    """Lõi tìm giờ không được chạm tới máy viết (LLM): bản cũ chết cả tính năng khi hết khoá."""
    import inspect
    from core import doi_gio
    for m in (tim_gio, doi_gio):
        ma = inspect.getsource(m)
        assert "engine.ai" not in ma and "llm" not in ma.lower()
