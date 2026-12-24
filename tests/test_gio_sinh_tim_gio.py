"""Tìm lại giờ sinh theo phép phối kiểm của sách (ADR-0033).

Test chép phép của SÁCH (ví dụ làm trọn trong «Tử Vi Giảng Minh» tr. 62–64) thành phép tính rồi so với máy,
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
    for d in DAU_HIEU:
        assert d["nguon"], d["ma"]
        for n in d["nguon"]:
            assert n["sach"] and n["trang"] and n["cau"], (d["ma"], n)
        assert d["vi_sao"] and len(d["lua_chon"]) >= 2
    for y in SACH_CON_GHI:
        assert y["nguon"]["sach"] and y["nguon"]["cau"] and y["vi_sao_khong_cham"]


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


def _tra_loi_cua(uv, gioi, cau_hoi):
    """Người "đúng như sách tả" của một giờ: mỗi câu chọn đáp án mà sách gán cho lá ấy (không có thì khó nói)."""
    ra = {}
    for c in cau_hoi:
        d = next(x for x in DAU_HIEU if x["ma"] == c["ma"])
        diem = {g: d["cham"](uv, gioi, g) for g, _ in d["lua_chon"]}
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
        hoi = _hai_gio(ngay, gioi, f"{le - 1:02d}:40", f"{le:02d}:20")
        that = r.choice(hoi["ung_vien"])
        ket = _hai_gio(ngay, gioi, f"{le - 1:02d}:40", f"{le:02d}:20",
                       tra_loi=_tra_loi_cua(that, gioi, hoi["cau_hoi"]))["ket_qua"]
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
    """Dù mọi câu đều hợp, phần nghiêng vẫn dưới 97%: đây là phép phối kiểm, không phải phép đo."""
    hoi = _hai_gio(KY_MUI, "nam", "08:30", "09:30")
    for uv in hoi["ung_vien"]:
        tl = _tra_loi_cua(uv, "nam", hoi["cau_hoi"]) | {"xoay": "hai"}
        ket = _hai_gio(KY_MUI, "nam", "08:30", "09:30", tra_loi=tl)
        assert ket["ket_qua"]["xep_hang"][0]["phan"] < 0.97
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
