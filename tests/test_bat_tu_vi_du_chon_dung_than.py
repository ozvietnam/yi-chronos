"""Bốn mươi lá sách tự luận (Thiệu Vĩ Hoa, tr. 397–431) làm mốc ngoài mã cho vượng nhược và dụng thần.

Máy của trang theo phép tính điểm và bảng chọn dụng thần; ở 40 lá này sách luận bằng lời. Hai lối của cùng một
cuốn sách không gặp nhau ở mọi lá, nên bài kiểm KHÔNG đòi trùng hết. Nó giữ ba điều:
  1. con số trang in ra cho khách (`KET_QUA`, `LOI_DOI_CHIEU`) đúng bằng số đo chạy lại;
  2. lá nào máy lệch với sách ở chỗ sách nói rõ thì trang phải bày cách đọc thứ hai hoặc lời dè dặt, trừ các lá
     kê đích danh bên dưới;
  3. sửa máy mà làm số trùng đổi (tốt lên hay xấu đi) thì bài kiểm đỏ, để người sửa phải nhìn lại bảng.

Các câu sách dẫn trong lời trang được so với chữ của trang sách bằng `scripts/doi_chieu_vi_du_dung_than.py`
(máy CI không có bản chữ của sách).
"""
from __future__ import annotations

import pytest

from engine.bat_tu import do_vuong, vi_du_dung_than as VD
from scripts.doi_chieu_vi_du_dung_than import lap_la

HANH = {"mộc", "hỏa", "thổ", "kim", "thủy"}


@pytest.fixture(scope="module")
def kq():
    return VD.doi_chieu(lap_la)


def test_bang_40_vi_du_du_va_dung_khuon():
    assert [x[0] for x in VD.VI_DU] == list(range(1, 41))
    for so, trang, gioi, bon_tru, sach_goi, dung, ky, _ghi in VD.VI_DU:
        assert 397 <= trang <= 430 and gioi in ("nam", "nữ"), so
        assert len(bon_tru.split("|")) == 4 and all(len(t.split()) == 2 for t in bon_tru.split("|")), so
        assert sach_goi in ("vuong", "nhuoc", "tong", None), so
        assert dung and set(dung) <= HANH and set(ky) <= HANH and not set(dung) & set(ky), so
    assert len({x[3] for x in VD.VI_DU}) == 40, "bốn mươi lá khác nhau"


def test_so_trang_in_ra_dung_bang_so_do(kq):
    """Trang in các con số này cho khách: chạy lại 40 lá phải ra đúng từng số."""
    assert kq["tong"] == VD.KET_QUA


def test_loi_doi_chieu_chi_dung_so_trong_bang():
    k, loi = VD.KET_QUA, VD.LOI_DOI_CHIEU
    g, t = k["vuong_nhuoc_theo_vung"]["giua"], k["vuong_nhuoc_theo_vung"]["tren"]
    for doan in (f"40 lá", f"trong {k['so_la_sach_noi_ro_vuong_nhuoc']} lá", f"máy trùng {k['trung_vuong_nhuoc']} lá",
                 f"({g['so_la']} lá, trùng {g['trung']})", f"trùng cả {t['so_la']} lá",
                 f"ở {k['trung_dung']} trên {k['so_la']} lá", f"có mặt ở {k['trung_ca_hai_cach_doc']} lá",
                 f"Còn {k['nguoc_ca_hai_cach_doc']} lá"):
        assert doan in loi, doan
    assert t["trung"] == t["so_la"], "lời nói «trùng cả» thì số phải trùng cả"
    trang_nguoc = [x[1] for x in VD.VI_DU if x[0] in k["la_nguoc_ca_hai_cach_doc"]]
    assert all(f"{tr}" in loi for tr in trang_nguoc), trang_nguoc
    # Lời báo «khoảng giữa» của từng lá cũng dẫn đúng số của bảng.
    assert f"mười lá" in do_vuong.LOI_KHOANG_GIUA and g["so_la"] == 10
    assert "bốn lá sách gọi là vượng, sáu lá sách gọi là nhược" in do_vuong.LOI_KHOANG_GIUA
    assert (g["sach_goi_vuong"], g["sach_goi_nhuoc"]) == (4, 6)


def test_la_may_lech_voi_sach_thi_trang_phai_noi(kq):
    """Chỗ sách nói rõ vượng hay nhược mà máy nói khác: trang phải bày cách đọc thứ hai hoặc lời dè dặt."""
    # Ví dụ 9 (tr. 404): phe mình 28,9% mà sách gọi là «cường vượng». Không thuộc loại nào trang báo trước;
    # ghi đích danh ở đây và trong báo cáo.
    KHONG_BAO_TRUOC = {9}
    for x in kq["tung_la"]:
        if x["trung_vuong_nhuoc"] is False and x["so"] not in KHONG_BAO_TRUOC:
            st = lap_la(x["bon_tru"], next(v[2] for v in VD.VI_DU if v[0] == x["so"]))
            dg = st["ngu_hanh"]["day_master_assessment"]
            assert st["dung_than"]["cach_doc_thu_hai"] or dg["loi_doi_hanh"], (x["so"], x["bon_tru"])


def test_tu_55_phan_tram_tro_len_may_va_sach_cung_goi_vuong(kq):
    """Mốc 55% của «khoảng giữa» là mốc máy đặt; chỗ dựa của nó là điều này."""
    tren = [x for x in kq["tung_la"] if x["vung"] == "tren" and x["sach_goi"]]
    assert len(tren) >= 9 and all(x["sach_goi"] == "vuong" == x["may_goi"] for x in tren)
    assert do_vuong.MOC_KHOANG_GIUA == 55.0


def test_cach_doc_thu_hai_dung_cho_va_khac_cach_thu_nhat(kq):
    co = [x for x in kq["tung_la"] if x["co_cach_doc_thu_hai"]]
    assert {x["vung"] for x in co} <= {"giua", "duoi", "dac_biet", "doi_hanh"}
    assert all(x["co_cach_doc_thu_hai"] for x in kq["tung_la"] if x["vung"] in ("giua", "dac_biet"))
    # Lá vượng rõ (từ 55%) và lá nhược rõ không bị gắn cách đọc thứ hai.
    st = lap_la("Mậu Tuất|Tân Dậu|Tân Mão|Kỷ Sửu", "nam")           # ví dụ 12, phe mình 92,9%
    assert st["dung_than"]["cach_doc_thu_hai"] is None
    assert st["ngu_hanh"]["day_master_assessment"]["loi_doc_hai"] is None
    # Ví dụ 33 (tr. 424): sách «nhật chủ rất yếu … lấy chính ấn … làm dụng thần, mộc là hỉ thần, kim là kị thần».
    st = lap_la("Kỷ Mùi|Quý Dậu|Mậu Dần|Canh Thân", "nam")
    hai = st["dung_than"]["cach_doc_thu_hai"]
    assert hai["coi_nhat_chu_la"] == "nhược" and "tr. 397–431" in hai["vi_sao"]
    assert "hỏa" in (hai["dung_than_element"], hai["hy_than_element"]), "hành sách chọn phải có trong cách đọc thứ hai"
    assert hai["ky_than_element"] != "hỏa"
    # Ví dụ 22 (tr. 415): sách không coi là cách nhuận hạ; địa chi chỉ có một chi thủy.
    st = lap_la("Nhâm Dần|Nhâm Tý|Đinh Dậu|Tân Sửu", "nữ")
    assert st.get("extreme_pattern") is None
    assert "tr. 415" in st["ngu_hanh"]["day_master_assessment"]["loi_doi_hanh"]


# ─── Chương 23 «Ví dụ có giải»: sáu lá mới ──────────────────────────────────

def test_sau_la_moi_cua_chuong_23():
    t = VD.doi_chieu(lap_la, VD.VI_DU_CHUONG_23)["tong"]
    assert {k: t[k] for k in VD.KET_QUA_CHUONG_23} == VD.KET_QUA_CHUONG_23
    k = VD.KET_QUA_CHUONG_23
    assert f"cả {k['trung_vuong_nhuoc']} lá, về hành dụng thần ở {k['trung_dung']} lá" in VD.LOI_DOI_CHIEU
    assert k["trung_vuong_nhuoc"] == k["so_la"], "lời nói «cả 6 lá» thì số phải trùng cả"
    assert not {x[3] for x in VD.VI_DU_CHUONG_23} & {x[3] for x in VD.VI_DU}, "sáu lá này phải là lá mới"


def test_muoi_lam_la_chuong_13_phan_nhap_mon():
    t = VD.doi_chieu(lap_la, VD.VI_DU_CHUONG_13)["tong"]
    k = VD.KET_QUA_CHUONG_13
    assert {x: t[x] for x in k} == k
    assert (f"nhược ở {k['trung_vuong_nhuoc']} lá, về hành dụng thần ở {k['trung_dung']} lá; tính cả cách đọc thứ hai thì "
            f"hành sách chọn có mặt ở {k['trung_ca_hai_cach_doc']} lá") in VD.LOI_DOI_CHIEU
    assert not {x[3] for x in VD.VI_DU_CHUONG_13} & {x[3] for x in VD.VI_DU + VD.VI_DU_CHUONG_23}


# ─── Các mục đời sống xét lại theo cách đọc thứ hai ─────────────────────────

def _la_ngau_nhien(so_la: int, hat: int = 20261224):
    import random
    from datetime import datetime, timedelta

    from engine.bat_tu import cast_bat_tu
    rd = random.Random(hat)
    for _ in range(so_la):
        dt = datetime(1940, 1, 1) + timedelta(minutes=rd.randrange(0, int(70 * 365.25 * 24 * 60)))
        yield cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=rd.choice(["nam", "nữ"]))


def test_muc_doi_song_xet_lai_theo_cach_doc_thu_hai():
    from engine.bat_tu.doc_hai import la_theo_cach_doc_thu_hai
    from engine.bat_tu.luu_nien import analyze_luu_nien
    from engine.bat_tu.so_doi_song import CAC_MUC, goi_muc, xet_muc
    from engine.bat_tu.su_nghiep import analyze_su_nghiep

    co_hai = mot = so_bo = so_them = nghe_khac = nam_khac = 0
    for st in _la_ngau_nhien(160):
        hai = st["dung_than"]["cach_doc_thu_hai"]
        st2 = la_theo_cach_doc_thu_hai(st)
        sn = analyze_su_nghiep(st)
        ln = analyze_luu_nien(st, target_year=2027, current_age=30, include_luu_nguyet=False)
        if not hai:
            mot += 1
            assert st2 is None and sn["nghe_cach_doc_thu_hai"] is None and ln["nam_cach_doc_thu_hai"] is None
            for muc in CAC_MUC:
                g = goi_muc(st, muc)
                assert g["cach_doc_thu_hai"] is None
                assert not any("chi_cach_doc_mot" in x for x in g["loi_sach"] + g["loi_sach_rong"])
            continue
        co_hai += 1
        # Lá dựng lại phải mang đúng kết luận của bản tóm tắt in ở phần dụng thần, và không tự đẻ thêm cách đọc thứ ba.
        d2 = st2["dung_than"]
        assert (d2["dung_than_element"], d2["hy_than_element"], d2["ky_than_element"]) == (
            hai["dung_than_element"], hai["hy_than_element"], hai["ky_than_element"])
        assert d2["cach_doc_thu_hai"] is None and la_theo_cach_doc_thu_hai(st2) is None
        assert st2["extreme_pattern"] is None
        assert st2["tu_tru"] is st["tu_tru"], "cách đọc thứ hai không đổi bốn trụ"
        for muc in CAC_MUC:
            g = goi_muc(st, muc)
            h = g["cach_doc_thu_hai"]
            ma1 = {x["ma"] for x in g["loi_sach"] + g["loi_sach_rong"]}
            ma2 = {x["ma"] for x in xet_muc(st2, muc)}
            assert set(h["bo"]) == ma1 - ma2 and {x["ma"] for x in h["them"]} == ma2 - ma1
            assert {x["ma"] for x in g["loi_sach"] + g["loi_sach_rong"] if x["chi_cach_doc_mot"]} == set(h["bo"])
            assert h["ten"] in h["narrative"]
            for x in h["them"]:
                # Dòng khớp thêm không được nói «vượng», «nhược» như thể đó là kết quả phép chấm điểm của lá.
                assert x["vi_sao"].startswith("Theo cách đọc thứ hai: ") and x["vi_sao"] in x["narrative"]
                assert "theo phép chấm điểm (tr. 331–355)" not in x["vi_sao"], x["ma"]
                assert "Nhật chủ vượng" not in x["vi_sao"] and "Nhật chủ nhược" not in x["vi_sao"], x["ma"]
            so_bo += len(h["bo"])
            so_them += len(h["them"])
        n2 = sn["nghe_cach_doc_thu_hai"]
        assert n2["by_dung_than"]["element"] == hai["dung_than_element"] and n2["by_dung_than"]["trang"] == 26
        assert n2["trung_dung_than"] == hai["trung_dung_than"]
        nghe_khac += not n2["trung_dung_than"]
        y2 = ln["nam_cach_doc_thu_hai"]
        assert f"dụng thần {hai['dung_than_element']}" in y2["narrative"]
        assert y2["khac_cach_mot"] == (y2["narrative"] != ln["overall_verdict"]["narrative"])
        nam_khac += y2["khac_cach_mot"]
    # Phép này phải thật sự làm đổi kết quả ở nhiều lá, không phải một khối trang trí.
    assert co_hai >= 35 and mot >= 70, (co_hai, mot)
    assert so_bo >= co_hai and so_them >= co_hai // 2, (so_bo, so_them)
    assert nghe_khac >= co_hai * 0.8 and nam_khac >= co_hai * 0.5, (nghe_khac, nam_khac)


# ─── Bảng điều hầu so với 61 lá sách tự luận ────────────────────────────────

def test_bang_dieu_hau_so_voi_61_la_sach_tu_luan():
    kq = VD.doi_chieu_dieu_hau(lap_la)
    assert kq == VD.KET_QUA_DIEU_HAU
    k = VD.KET_QUA_DIEU_HAU
    assert k["so_la"] == len(VD.VI_DU) + len(VD.VI_DU_CHUONG_23) + len(VD.VI_DU_CHUONG_13)
    for so in (k["so_la"], k["hanh_dau_trung"], k["may_cach_mot"], k["may_hai_cach"], k["hai_cach_hoac_hanh_dau"]):
        assert f"{so} lá" in VD.LOI_DIEU_HAU, so
    # Lời «không cách nào hơn hẳn» phải kèm con số ngược chiều của phần nhập môn; đổi số thì viết lại lời.
    a, b = k["hanh_dau_trung_nhap_mon"], k["may_cach_mot_nhap_mon"]
    assert f"bảng trùng {a} lá, phép tính điểm {b} lá" in VD.LOI_DIEU_HAU
    assert k["hanh_dau_trung"] > k["may_cach_mot"] and a < b


def test_bang_dieu_hau_dat_canh_hai_cach_doc():
    co = trung = khac_ca_hai = 0
    for st in _la_ngau_nhien(160):
        d = st["dung_than"]
        dh = d["dieu_hau"]
        assert dh, "lá nào cũng tra được bảng điều hầu (120 ô)"
        co += 1
        assert dh["hanh_dau"] == dh["cac_hanh"][0] and dh["can_dau"] == dh["cac_can"][0]
        assert dh["trung_cach_mot"] == (dh["hanh_dau"] == d["dung_than_element"])
        hai = d["cach_doc_thu_hai"]
        assert dh["trung_cach_hai"] == ((dh["hanh_dau"] == hai["dung_than_element"]) if hai else None)
        assert dh["can_dau"] in dh["loi_o_la"] and dh["hanh_dau"] in dh["loi_o_la"]
        assert ("trùng với dụng thần phép tính điểm" in dh["loi_o_la"]) == dh["trung_cach_mot"]
        assert dh["loi_doi_chieu"] == VD.LOI_DIEU_HAU and "tham khảo" not in dh["ghi_chu"]
        trung += dh["trung_cach_mot"]
        khac_ca_hai += not dh["trung_cach_mot"] and not dh["trung_cach_hai"]
    # Ba cách nhìn phải thật sự khác nhau ở nhiều lá, và cũng phải gặp nhau ở nhiều lá.
    assert 20 <= trung <= co - 20 and khac_ca_hai >= 20, (trung, khac_ca_hai, co)


# ─── «Trích Thiên Tủy»: mốc đo của nhà khác ─────────────────────────────────

def _kich_ban_ttt():
    import importlib.util
    import pathlib
    p = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "doi_chieu_trich_thien_tuy.py"
    spec = importlib.util.spec_from_file_location("doi_chieu_ttt", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_so_do_tren_trich_thien_tuy_dung_nhu_trang_in():
    from engine.bat_tu import vi_du_trich_thien_tuy as TTT
    k = TTT.KET_QUA
    assert TTT.doi_chieu(_kich_ban_ttt().lap_la) == k
    for doan in (f"{k['so_la_vuong_nhuoc']} lá lời bình nói thẳng, máy trùng {k['trung_vuong_nhuoc']} lá",
                 f"{k['so_la']} lá lời bình nói thẳng, hành máy chọn trùng {k['trung_dung']} lá",
                 f"chừng {k['trung_neu_xep_ngau_nhien']} lá", f"cách đọc thứ hai là {k['tinh_ca_cach_hai']} lá",
                 f"là {k['ca_ba_cach']} lá", f"ở {k['may_goi_ky']} lá máy gọi là kỵ"):
        assert doan in TTT.LOI_DOI_CHIEU, doan
    assert k["trung_dung"] > k["trung_neu_xep_ngau_nhien"] * 1.5, "máy phải hơn hẳn mức xếp ngẫu nhiên"


def test_la_trich_thien_tuy_hop_phep_va_khong_trung():
    """Can tháng theo ngũ hổ độn, can giờ theo ngũ thử độn: lá in sai trụ không được lọt vào mốc đo."""
    from engine.bat_tu import vi_du_trich_thien_tuy as TTT
    from engine.bat_tu.constants import EARTHLY_BRANCHES as CHI
    from engine.bat_tu.constants import HEAVENLY_STEMS as CAN
    for bang, gia_tri in ((TTT.DUNG_THAN, HANH), (TTT.VUONG_NHUOC, {"vuong", "nhuoc"})):
        assert len({x[1] for x in bang}) == len(bang)
        for trang, tru, gt in bang:
            y, m, d, h = [t.split() for t in tru.split("|")]
            assert (CAN.index(y[0]) * 2 + 2 + (CHI.index(m[1]) - 2) % 12) % 10 == CAN.index(m[0]), tru
            assert (CAN.index(d[0]) * 2 + CHI.index(h[1])) % 10 == CAN.index(h[0]), tru
            assert 1 <= trang <= 202 and gt in gia_tri


def test_khong_co_trong_la_thi_lay_bac_thay_the_trang_99():
    """Tr. 99 và bảng tr. 108: vượng, tỉ kiếp nhiều, không có quan sát thì thực thương, không có cả hai thì tài."""
    la = _kich_ban_ttt().lap_la
    for tru, hanh in (("Quý Sửu | Giáp Tý | Quý Hợi | Quý Hợi", "mộc"),):         # tr. 399: sách lấy mộc
        d = la(tru)["dung_than"]
        assert d["thay_the_theo_nhap_mon"] and d["dung_than_element"] == hanh
        assert "tr. 99" in d["dung_than_reason"] and not d["dung_khong_co_trong_la"]
    vang = tong = 0
    for st in _la_ngau_nhien(300):
        d = st["dung_than"]
        if d["phuong_phap"] != "cách phổ thông":
            continue
        tong += 1
        nhom = next(x for x in d["thu_tu"] if x["duoc_chon"])
        assert (nhom["do"] > 0) != d["dung_khong_co_trong_la"]
        vang += d["dung_khong_co_trong_la"]
    assert tong > 200 and vang / tong < 0.03, "hành không có mặt mà vẫn được chọn chỉ còn là ngoại lệ"


def test_an_nhieu_ma_lay_quan_sat_thi_kem_loi_dan_trang_106():
    """Tr. 106: ấn quá vượng thì quan sát sinh ấn nhiều hơn khắc thân. Lời dặn chỉ hiện ở đúng trường hợp ấy."""
    co = 0
    for st in _la_ngau_nhien(500):
        d = st["dung_than"]
        if d["phuong_phap"] != "cách phổ thông":
            continue
        dung = d["strength_tag"] == "strong" and d["truong_hop"]["nhieu"] == "an" and d["dung_than_role"] == "pressure"
        assert ("(tr. 106)" in d["dung_than_reason"]) == dung
        co += dung
    assert 0 < co < 100, co


def test_bang_trang_99_khong_ke_truong_hop_cua_la_thi_noi_ra():
    co_ke = {("vuong", "an"), ("vuong", "ti_kiep"), ("nhuoc", "quan_sat"), ("nhuoc", "tai"), ("nhuoc", "thuc_thuong")}
    dem = {True: 0, False: 0}
    for st in _la_ngau_nhien(900):
        d = st["dung_than"]
        if not d.get("thay_the_theo_nhap_mon"):
            continue
        co = (d["truong_hop"]["than"], d["truong_hop"]["nhieu"]) in co_ke
        assert ("bảng không kê" in d["dung_than_reason"]) != co
        assert d["van_tot"] == d["van_xau"] == [] and d["van_loi_sach"] is None     # dòng vận viết cho dụng thần gốc
        phe = ("self", "seal") if d["strength_tag"] == "weak" else ("wealth", "output", "pressure")
        assert d["dung_than_role"] in phe and d["hy_than_role"] in phe and d["ky_than_role"] != d["dung_than_role"]
        dem[co] += 1
    assert min(dem.values()) >= 3, dem
