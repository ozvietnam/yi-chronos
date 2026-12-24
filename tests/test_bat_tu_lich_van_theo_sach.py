"""Lịch và vận của lá Tứ Trụ — chép phép của SÁCH thành phép tính rồi so với máy.

Sách: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ» (bản trong thư viện:
`du-doan-theo-tu-tru-thieu-vi-hoa`), tr. 45–47, 268–269, 274–279.

Test ở đây không so máy với chính nó:
- giờ giao tiết lấy thẳng từ lịch thiên văn (`sxtwl`), rồi tự áp phép của sách
  (trước giờ giao tiết thuộc tháng trước, sau thuộc tháng sau; ba ngày một tuổi…);
- các ví dụ làm sẵn trong sách được chép nguyên.
"""
from __future__ import annotations

import random
from functools import lru_cache
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

sxtwl = pytest.importorskip("sxtwl")

from engine.bat_tu.cast import cast_bat_tu  # noqa: E402
from engine.bat_tu.dai_van import compute_tieu_van  # noqa: E402
from engine.bat_tu.starting_age import compute_starting_age, quy_doi_chinh_xac  # noqa: E402

VN = ZoneInfo("Asia/Ho_Chi_Minh")
BAC_KINH = timezone(timedelta(hours=8))
# Giờ chuẩn Bắc Kinh không đổi giờ mùa hè: sách viết ở Trung Quốc. "Etc/GMT-8" nay nói về đồng hồ Việt Nam 1947–1975 (ADR-0040),
# "Asia/Shanghai" có giờ mùa hè 1986–1991, nên lấy Đài Bắc: cùng giờ chuẩn, từ 1980 không đổi giờ.
GIO_SACH = "Asia/Taipei"

CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]

# Mười hai tiết lệnh và chi tháng nó mở ra (tr. 268): tháng giêng lập xuân … tháng chạp tiểu hàn.
# Số thứ tự của sxtwl: 3 lập xuân, 5 kinh trập, 7 thanh minh, 9 lập hạ, 11 mang chủng,
# 13 tiểu thử, 15 lập thu, 17 bạch lộ, 19 hàn lộ, 21 lập đông, 23 đại tuyết, 1 tiểu hàn.
TIET_MO_THANG = {3: "Dần", 5: "Mão", 7: "Thìn", 9: "Tỵ", 11: "Ngọ", 13: "Mùi",
                 15: "Thân", 17: "Dậu", 19: "Tuất", 21: "Hợi", 23: "Tý", 1: "Sửu"}
# Can tháng giêng theo can năm (bảng "năm lên tháng"): Giáp Kỷ → Bính Dần, Ất Canh → Mậu Dần,
# Bính Tân → Canh Dần, Đinh Nhâm → Nhâm Dần, Mậu Quý → Giáp Dần.
CAN_THANG_GIENG = {"Giáp": "Bính", "Kỷ": "Bính", "Ất": "Mậu", "Canh": "Mậu", "Bính": "Canh",
                   "Tân": "Canh", "Đinh": "Nhâm", "Nhâm": "Nhâm", "Mậu": "Giáp", "Quý": "Giáp"}


@lru_cache(maxsize=None)
def _tiet_lenh(nam: int) -> tuple[tuple[int, datetime], ...]:
    """Mười hai tiết lệnh của một năm dương lịch, đọc thẳng từ lịch thiên văn."""
    out = []
    d = sxtwl.fromSolar(nam, 1, 1)
    while d.getSolarYear() == nam:
        if d.hasJieQi() and d.getJieQi() % 2 == 1:
            t = sxtwl.JD2DD(d.getJieQiJD())
            out.append((d.getJieQi(),
                        datetime(t.Y, t.M, t.D, int(t.h), int(t.m), tzinfo=BAC_KINH)
                        + timedelta(seconds=float(t.s))))
        d = d.after(1)
    return tuple(out)


def _tru_nam_thang_theo_sach(sinh: datetime) -> tuple[str, str]:
    """Trụ năm, trụ tháng theo phép của sách: so giờ sinh với giờ giao tiết."""
    tiet = [x for n in (sinh.year - 1, sinh.year, sinh.year + 1) for x in _tiet_lenh(n)]
    da_qua = [x for x in tiet if x[1] <= sinh]
    so_tiet, _ = da_qua[-1]
    lap_xuan = [x for x in da_qua if x[0] == 3][-1][1]
    nam = lap_xuan.year                                   # năm đổi ở giờ lập xuân
    can_nam, chi_nam = CAN[(nam - 4) % 10], CHI[(nam - 4) % 12]
    chi_thang = TIET_MO_THANG[so_tiet]
    buoc = (CHI.index(chi_thang) - CHI.index("Dần")) % 12
    can_thang = CAN[(CAN.index(CAN_THANG_GIENG[can_nam]) + buoc) % 10]
    return f"{can_nam} {chi_nam}", f"{can_thang} {chi_thang}"


def _la(sinh: str, gioi: str = "nam", mui_gio: str = GIO_SACH) -> dict:
    return cast_bat_tu(birth_datetime_local=sinh, timezone=mui_gio, gender=gioi)


# ─── Trụ năm, trụ tháng đổi ở đúng giờ giao tiết (tr. 268–269) ───────────────

def test_truoc_va_sau_gio_lap_xuan_1988():
    """Ví dụ 1 tr. 268: ngày 17 tháng chạp năm Đinh Mão (4-2-1988), ngày Kỷ Sửu.

    Sinh trước giờ lập xuân: Đinh Mão, Quý Sửu. Sinh sau: Mậu Thìn, Giáp Dần.
    Trụ ngày không đổi. (Sách đặt giả thiết lập xuân lúc 3h30; lịch thật là 22h43 giờ Bắc Kinh.)
    """
    truoc = _la("1988-02-04T03:00")["tu_tru"]["ganzhi_raw"]
    assert (truoc["year"], truoc["month"], truoc["day"], truoc["hour"]) == (
        "Đinh Mão", "Quý Sửu", "Kỷ Sửu", "Bính Dần")
    sau = _la("1988-02-04T22:50")["tu_tru"]["ganzhi_raw"]
    assert (sau["year"], sau["month"], sau["day"]) == ("Mậu Thìn", "Giáp Dần", "Kỷ Sửu")


def test_truoc_va_sau_gio_lap_xuan_1987():
    """Ví dụ 2 tr. 268: mồng 7 tháng giêng (4-2-1987), ngày Giáp Thân, giờ Tỵ.

    Trước lập xuân: năm Bính Dần (sách in tháng "tân hợi", đúng phép năm lên tháng phải là
    Tân Sửu — tháng chạp của năm Bính). Sau lập xuân: Đinh Mão, Nhâm Dần.
    """
    truoc = _la("1987-02-04T10:00")["tu_tru"]["ganzhi_raw"]
    assert (truoc["year"], truoc["month"], truoc["day"], truoc["hour"]) == (
        "Bính Dần", "Tân Sửu", "Giáp Thân", "Kỷ Tỵ")
    sau = _la("1987-02-04T17:30")["tu_tru"]["ganzhi_raw"]
    assert (sau["year"], sau["month"], sau["day"]) == ("Đinh Mão", "Nhâm Dần", "Giáp Thân")


def test_truoc_va_sau_gio_lap_thu_1987():
    """Tr. 269: 14 tháng 6 nhuận năm Đinh Mão (8-8-1987), ngày Kỷ Sửu.

    Trước lập thu là tháng Đinh Mùi, sau lập thu là tháng Mậu Thân.
    """
    truoc = _la("1987-08-08T08:00")["tu_tru"]["ganzhi_raw"]
    assert (truoc["year"], truoc["month"], truoc["day"]) == ("Đinh Mão", "Đinh Mùi", "Kỷ Sửu")
    sau = _la("1987-08-08T10:00")["tu_tru"]["ganzhi_raw"]
    assert (sau["year"], sau["month"], sau["day"], sau["hour"]) == (
        "Đinh Mão", "Mậu Thân", "Kỷ Sửu", "Kỷ Tỵ")


def test_thang_doi_dung_phut_giao_tiet_moi_tiet_lenh():
    """Một phút trước giờ giao tiết còn là tháng cũ, một phút sau đã là tháng mới — cả 12 tiết,
    nhiều năm, và không phụ thuộc người sinh ở múi giờ nào. Gửi kèm độ lệch múi giờ: 1943–1975 giờ đồng hồ
    trần chưa đủ để biết là lúc nào (ADR-0040)."""
    for nam in (1931, 1957, 1975, 1988, 2000, 2024):
        for so_tiet, luc in _tiet_lenh(nam):
            for mui in (VN, BAC_KINH):
                truoc = (luc - timedelta(minutes=1)).astimezone(mui)
                sau = (luc + timedelta(minutes=1)).astimezone(mui)
                la_truoc = cast_bat_tu(birth_datetime_local=truoc.isoformat(),
                                       timezone="Asia/Ho_Chi_Minh" if mui is VN else GIO_SACH,
                                       gender="nam")["tu_tru"]["ganzhi_raw"]
                la_sau = cast_bat_tu(birth_datetime_local=sau.isoformat(),
                                     timezone="Asia/Ho_Chi_Minh" if mui is VN else GIO_SACH,
                                     gender="nam")["tu_tru"]["ganzhi_raw"]
                assert la_sau["month"].split()[1] == TIET_MO_THANG[so_tiet], (nam, so_tiet)
                assert la_truoc["month"] != la_sau["month"], (nam, so_tiet)
                if so_tiet == 3:
                    assert la_truoc["year"] != la_sau["year"], nam
                else:
                    assert la_truoc["year"] == la_sau["year"], (nam, so_tiet)


def test_tru_nam_thang_khop_phep_sach_tren_nhieu_ngay_sinh():
    """3.000 giờ sinh ngẫu nhiên 1930–2030: trụ năm, trụ tháng của máy = phép của sách.

    Bản cũ lấy theo cả NGÀY giao tiết nên sai chừng 1,6% trụ tháng (đo trên 20.000 ngày sinh).
    """
    rnd = random.Random(20261223)
    dau = datetime(1930, 1, 1, tzinfo=VN)
    sai = []
    for _ in range(3000):
        sinh = dau + timedelta(minutes=rnd.randrange(0, 100 * 365 * 24 * 60))
        la = _la(sinh.replace(tzinfo=None).isoformat(), mui_gio="Asia/Ho_Chi_Minh")
        gz = la["tu_tru"]["ganzhi_raw"]
        if (gz["year"], gz["month"]) != _tru_nam_thang_theo_sach(sinh):
            sai.append((sinh.isoformat(), gz["year"], gz["month"]))
    assert not sai, sai[:5]


def test_sat_gio_giao_tiet_moi_gio_trong_ngay():
    """Trong chính ngày giao tiết, mọi giờ sinh đều phải theo phép trước/sau giờ giao tiết —
    kể cả sau 23 giờ đêm hôm trước (giờ Tý tính sang ngày sau nhưng tháng thì chưa đổi)."""
    for nam in (1983, 1988, 1996, 2010):
        for _so, luc in _tiet_lenh(nam):
            ngay = luc.astimezone(VN).replace(hour=0, minute=0, second=0, microsecond=0)
            for phut in range(-90, 24 * 60, 37):
                sinh = ngay + timedelta(minutes=phut)
                gz = _la(sinh.replace(tzinfo=None).isoformat(),
                         mui_gio="Asia/Ho_Chi_Minh")["tu_tru"]["ganzhi_raw"]
                assert (gz["year"], gz["month"]) == _tru_nam_thang_theo_sach(sinh), sinh


def test_gio_ty_tu_23_gio_tinh_sang_ngay_sau():
    """Tr. 45–46: giờ Tý bắt đầu từ 23 giờ, trụ ngày tính sang ngày hôm sau."""
    truoc = _la("1988-06-05T22:30", mui_gio="Asia/Ho_Chi_Minh")["tu_tru"]["ganzhi_raw"]
    sau = _la("1988-06-05T23:30", mui_gio="Asia/Ho_Chi_Minh")["tu_tru"]["ganzhi_raw"]
    assert truoc["day"] == "Tân Mão" and truoc["hour"].endswith("Hợi")
    assert (sau["year"], sau["month"], sau["day"], sau["hour"]) == (
        "Mậu Thìn", "Mậu Ngọ", "Nhâm Thìn", "Canh Tý")


def test_gio_mat_troi_that_khong_doi_moc_giao_tiet():
    """Chỉnh giờ theo kinh độ nơi sinh chỉ dời trụ giờ; giờ giao tiết là thời điểm chung.

    Mang chủng 1988 giao lúc 18h15 giờ Việt Nam ngày 5-6. Sinh 18h00 ở kinh độ 109,2° (giờ mặt
    trời thật đã quá 18h15) vẫn là TRƯỚC mang chủng → tháng Đinh Tỵ.
    """
    la = cast_bat_tu(birth_datetime_local="1988-06-05T18:00", gender="nam",
                     birth_longitude=109.2)
    assert la["tu_tru"]["ganzhi_raw"]["month"] == "Đinh Tỵ"
    assert la["dai_van"]["reference_tiet_khi_name"] == "Mang chủng"
    assert la["dai_van"]["distance_days_to_reference_tiet_khi"] < 0.02


# ─── Tuổi khởi đại vận (tr. 274–278) ────────────────────────────────────────

def test_vi_du_1_nam_sinh_nam_duong_9_tuoi():
    """Tr. 275: nam sinh 16 tháng 4 năm 1990 (10-5-1990) giờ Thìn.

    Canh Ngọ, Tân Tỵ, Ất Hợi, Canh Thìn. Đếm thuận tới mang chủng được 27 ngày, chia 3 = 9 tuổi.
    Vận: Nhâm Ngọ 9, Quý Mùi 19, Giáp Thân 29, Ất Dậu 39, Bính Tuất 49, Đinh Hợi 59, Mậu Tý 69,
    Kỷ Sửu 79.
    """
    la = _la("1990-05-10T08:00", "nam")
    assert list(la["tu_tru"]["ganzhi_raw"].values()) == ["Canh Ngọ", "Tân Tỵ", "Ất Hợi", "Canh Thìn"]
    dv = la["dai_van"]
    assert dv["direction_label"] == "thuận"
    assert dv["starting_age"] == 9
    assert dv["reference_tiet_khi_name"] == "Mang chủng"
    assert round(dv["distance_days_to_reference_tiet_khi"]) == 27
    assert [(c["stem"] + " " + c["branch"], c["start_age"]) for c in dv["cycles"]] == [
        ("Nhâm Ngọ", 9), ("Quý Mùi", 19), ("Giáp Thân", 29), ("Ất Dậu", 39),
        ("Bính Tuất", 49), ("Đinh Hợi", 59), ("Mậu Tý", 69), ("Kỷ Sửu", 79)]


def test_vi_du_2_nu_sinh_nam_duong_1_tuoi():
    """Tr. 276 + 278: nữ cùng ngày giờ ấy đếm ngược tới lập hạ được 4 ngày (thực 4 ngày 3 giờ),
    chia 3 được 1, thừa 1 bỏ → 1 tuổi; tính kỹ là 1 tuổi 5 tháng. Vận: Canh Thìn 1, Kỷ Mão 11…"""
    la = _la("1990-05-10T08:00", "nữ")
    dv = la["dai_van"]
    assert dv["direction_label"] == "nghịch"
    assert dv["starting_age"] == 1
    assert dv["reference_tiet_khi_name"] == "Lập hạ"
    assert int(dv["distance_days_to_reference_tiet_khi"]) == 4
    assert [(c["stem"] + " " + c["branch"], c["start_age"]) for c in dv["cycles"][:4]] == [
        ("Canh Thìn", 1), ("Kỷ Mão", 11), ("Mậu Dần", 21), ("Đinh Sửu", 31)]
    ky = dv["khoi_van_chinh_xac"]
    so_thang = ky["tuoi"] * 12 + ky["thang"] + ky["ngay"] / 30
    assert abs(so_thang - 17) < 0.5        # 1 tuổi 5 tháng


def test_vi_du_3_sinh_sat_gio_giao_tiet_van_tinh_1_tuoi():
    """Tr. 277: nữ sinh giờ Thìn mồng 2 tháng chạp năm Tân Mùi (6-1-1992), tiểu hàn giao giờ Tỵ
    cùng ngày. Phép cổ vẫn tính 1 tuổi; tính kỹ thì "1 giờ tính thành 10 ngày"."""
    la = _la("1992-01-06T08:00", "nữ")
    dv = la["dai_van"]
    assert la["tu_tru"]["ganzhi_raw"]["year"] == "Tân Mùi"
    assert dv["direction_label"] == "thuận" and dv["reference_tiet_khi_name"] == "Tiểu hàn"
    assert dv["starting_age"] == 1
    ky = dv["khoi_van_chinh_xac"]
    assert (ky["tuoi"], ky["thang"]) == (0, 0) and 5 <= ky["ngay"] <= 15


def test_vi_du_4_nam_ngay_la_1_tuoi_8_thang():
    """Tr. 278: nữ sinh giờ Tỵ 27 tháng 11 năm Tân Mùi (1-1-1992), đếm thuận tới tiểu hàn đủ 5 ngày
    → 1 tuổi thừa 2 ngày = 1 tuổi 8 tháng."""
    la = _la("1992-01-01T10:00", "nữ")
    ky = la["dai_van"]["khoi_van_chinh_xac"]
    assert (ky["tuoi"], ky["thang"]) == (1, 8)


def test_quy_doi_ba_ngay_mot_tuoi():
    """Tr. 278: 3 ngày = 1 tuổi, 1 ngày = 4 tháng, 1 canh giờ = 10 ngày."""
    assert quy_doi_chinh_xac(27) == {"tuoi": 9, "thang": 0, "ngay": 0}
    assert quy_doi_chinh_xac(5) == {"tuoi": 1, "thang": 8, "ngay": 0}
    assert quy_doi_chinh_xac(4 + 3 / 12) == {"tuoi": 1, "thang": 5, "ngay": 0}   # 4 ngày 3 canh giờ
    assert quy_doi_chinh_xac(1 / 12) == {"tuoi": 0, "thang": 0, "ngay": 10}


def test_lam_tron_thua_mot_bo_thieu_mot_them():
    """Tr. 277: «thừa 1 ngày thì bỏ đi, thiếu một ngày trợ thêm vào» — 23 ngày tính 8 tuổi."""
    _so, luc = [x for x in _tiet_lenh(2001) if x[0] == 11][0]          # mang chủng 2001
    for so_ngay, tuoi in ((23, 8), (22, 7), (24, 8), (25, 8), (26, 9), (4, 1), (2, 1), (0.2, 1)):
        sinh = (luc - timedelta(days=so_ngay)).astimezone(VN)
        assert compute_starting_age(sinh, +1)["starting_age"] == tuoi, so_ngay


def test_tuoi_khoi_van_khop_phep_sach_tren_nhieu_ngay_sinh():
    """4.000 trường hợp: đếm ngày tới ĐÚNG giờ tiết lệnh kế sau (thuận) hay liền trước (nghịch),
    chia 3, làm tròn tới tuổi gần nhất, tối thiểu 1 tuổi.

    Bản cũ dùng công thức mặt trời chạy đều: 63% trường hợp lệch, hơn 7% lệch tám, chín tuổi.
    """
    rnd = random.Random(7)
    dau = datetime(1940, 1, 1, tzinfo=VN)
    for _ in range(2000):
        sinh = dau + timedelta(minutes=rnd.randrange(0, 86 * 365 * 24 * 60))
        tiet = [x[1] for n in (sinh.year - 1, sinh.year, sinh.year + 1) for x in _tiet_lenh(n)]
        sau = min(t for t in tiet if t > sinh)
        truoc = max(t for t in tiet if t <= sinh)
        for chieu, quang in ((+1, sau - sinh), (-1, sinh - truoc)):
            ngay = quang.total_seconds() / 86400
            mong = max(1, min(10, int(ngay / 3 + 0.5)))
            ra = compute_starting_age(sinh, chieu)
            assert ra["starting_age"] == mong, (sinh, chieu, ngay)
            assert abs(ra["distance_days"] - ngay) < 0.01


def test_tuoi_khoi_van_khong_don_ve_mot_so():
    """Nhiều lá phải ra nhiều tuổi khởi vận khác nhau, đủ từ 1 tới 10."""
    rnd = random.Random(3)
    dau = datetime(1950, 1, 1, tzinfo=VN)
    thay = set()
    for _ in range(600):
        sinh = dau + timedelta(minutes=rnd.randrange(0, 70 * 365 * 24 * 60))
        thay.add(compute_starting_age(sinh, rnd.choice((1, -1)))["starting_age"])
    assert thay == set(range(1, 11))


# ─── Tiểu vận (tr. 278–279) ─────────────────────────────────────────────────

def test_tieu_van_vi_du_gio_ky_ty():
    """Nam sinh năm 1990 (Canh Ngọ, dương) giờ Kỷ Tỵ: 1 tuổi Canh Ngọ, 2 tuổi Tân Mùi.
    Nữ cùng giờ: 1 tuổi Mậu Thìn, 2 tuổi Đinh Mão."""
    assert [t["can_chi"] for t in compute_tieu_van("Kỷ", "Tỵ", +1)[:2]] == ["Canh Ngọ", "Tân Mùi"]
    assert [t["can_chi"] for t in compute_tieu_van("Kỷ", "Tỵ", -1)[:2]] == ["Mậu Thìn", "Đinh Mão"]


def test_tieu_van_vi_du_gio_tan_dau():
    """Nam sinh năm 1991 (Tân Mùi, âm) giờ Tân Dậu: 1 tuổi Canh Thân, 2 tuổi Kỷ Mùi (nghịch).
    Nữ cùng giờ: Nhâm Tuất, Quý Hợi (thuận)."""
    assert [t["can_chi"] for t in compute_tieu_van("Tân", "Dậu", -1)[:2]] == ["Canh Thân", "Kỷ Mùi"]
    assert [t["can_chi"] for t in compute_tieu_van("Tân", "Dậu", +1)[:2]] == ["Nhâm Tuất", "Quý Hợi"]


def test_tieu_van_tren_la_cung_chieu_dai_van_va_khoi_tu_tru_gio():
    rnd = random.Random(11)
    dau = datetime(1950, 1, 1, tzinfo=VN)
    khoi = set()
    for _ in range(200):
        sinh = dau + timedelta(minutes=rnd.randrange(0, 70 * 365 * 24 * 60))
        gioi = rnd.choice(("nam", "nữ"))
        la = _la(sinh.replace(tzinfo=None).isoformat(), gioi, "Asia/Ho_Chi_Minh")
        gio = la["tu_tru"]["ganzhi_raw"]["hour"].split()
        chieu = la["dai_van"]["direction"]
        tv = la["dai_van"]["tieu_van"]
        i_can, i_chi = CAN.index(gio[0]), CHI.index(gio[1])
        assert tv[0]["can_chi"] == f"{CAN[(i_can + chieu) % 10]} {CHI[(i_chi + chieu) % 12]}"
        assert tv[59]["can_chi"] == " ".join(gio)          # đủ 60 năm thì quay về trụ giờ
        khoi.add(tv[0]["can_chi"])
    assert len(khoi) > 40        # mỗi người một tiểu vận, không còn "nam nào cũng như nhau"


def test_la_founder_khong_doi():
    """Lá đã đối chiếu nhiều lần: 5-6-1988 23h30 → Mậu Thìn, Mậu Ngọ, Nhâm Thìn, Canh Tý;
    nam sinh năm dương đi thuận, tới tiểu thử hơn 31 ngày → 10 tuổi khởi vận."""
    la = _la("1988-06-05T23:30", "nam", "Asia/Ho_Chi_Minh")
    assert list(la["tu_tru"]["ganzhi_raw"].values()) == ["Mậu Thìn", "Mậu Ngọ", "Nhâm Thìn", "Canh Tý"]
    assert la["dai_van"]["starting_age"] == 10
    assert la["dai_van"]["reference_tiet_khi_name"] == "Tiểu thử"
    assert la["dai_van"]["cycles"][0]["stem"] + " " + la["dai_van"]["cycles"][0]["branch"] == "Kỷ Mùi"


# ─── Hai lối đếm ngày khởi vận (tr. 277 và tr. 120) ─────────────────────────

def test_dem_ca_hai_dau_nhu_vi_du_trang_120():
    """Tr. 120: từ ngày 8 đến ngày 25 «tất cả có 18 ngày», 6 tuổi; đếm ngược tới lập xuân 14 ngày, 4 tuổi 8 tháng."""
    from datetime import date

    from engine.bat_tu.starting_age import dem_ca_hai_dau
    # Mồng 8 tháng giêng Giáp Tuất là 17/2/1994; kinh trập 6/3/1994, lập xuân 4/2/1994.
    assert dem_ca_hai_dau(date(1994, 2, 17), date(1994, 3, 6)) == (18, 6)
    assert dem_ca_hai_dau(date(1994, 2, 17), date(1994, 2, 4)) == (14, 5)      # 4 tuổi 8 tháng, tính tròn là 5


def test_hai_loi_dem_tren_cac_la_sach_in_tuoi_khoi_van():
    from engine.bat_tu import vi_du_khoi_van as KV

    def tinh(ngay_gio, gioi):
        v = _la(ngay_gio, gioi, "Asia/Ho_Chi_Minh")["dai_van"]
        return v["starting_age"], v["khoi_van_dem_hai_dau"]["tuoi"]

    kq = KV.doi_chieu_khoi_van(tinh)
    assert kq == KV.KET_QUA_KHOI_VAN
    for so in ("so_la", "tron_gio_trung", "hai_dau_trung"):
        assert f"{kq[so]} lá" in KV.LOI_KHOI_VAN


def test_chi_noi_loi_dem_thu_hai_khi_ra_tuoi_khac():
    co = khong = 0
    for i in range(120):
        ngay = (datetime(1960, 1, 5) + timedelta(days=211 * i)).strftime("%Y-%m-%d")
        v = _la(f"{ngay}T09:20", "nam" if i % 2 else "nữ", "Asia/Ho_Chi_Minh")["dai_van"]
        d = v["khoi_van_dem_hai_dau"]
        assert d["khac"] == (d["tuoi"] != v["starting_age"]) == bool(d["narrative"])
        assert 0 <= d["tuoi"] - v["starting_age"] <= 1, "hai lối chênh nhau nhiều nhất một tuổi"
        co += d["khac"]
        khong += not d["khac"]
    assert co >= 15 and khong >= 15, (co, khong)


def test_lap_nhieu_la_cung_nam_khong_quet_lai_lich(monkeypatch):
    """Tiết khí của một năm chỉ quét một lần rồi nhớ. Quét lại ở mỗi lá từng làm cổng kiểm tra quá 25 phút."""
    import sxtwl

    from core import chronos, tiet_khi
    from engine.bat_tu import cast_bat_tu
    for ham in (tiet_khi.ngay_co_tiet_khi, tiet_khi.tiet_khi_trong_nam, chronos._tiet_khi_cua_thang):
        ham.cache_clear()
    dem = {"quet": 0}
    goc = sxtwl.Day.hasJieQi

    def dem_quet(ngay):
        dem["quet"] += 1
        return goc(ngay)

    monkeypatch.setattr(sxtwl.Day, "hasJieQi", dem_quet)
    for thang in range(1, 13):
        for ngay in (1, 6, 15, 27):
            cast_bat_tu(birth_datetime_local=f"1990-{thang:02d}-{ngay:02d}T10:15", gender="nam")
    so_nam = tiet_khi.ngay_co_tiet_khi.cache_info().currsize          # quanh năm sinh và quanh năm đang xem
    assert 3 <= so_nam <= 8 and 365 * so_nam <= dem["quet"] <= 366 * so_nam, (dem, so_nam)
