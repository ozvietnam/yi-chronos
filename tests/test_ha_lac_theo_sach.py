"""Hà Lạc: chép phép lập quẻ và các cấu trúc làm sẵn của SÁCH thành phép tính, rồi so với máy.

Sách: Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người». Trang ghi ở từng test là trang in của sách.
Bảng 13 (nguyên đường của quẻ Thuần Càn, Thuần Khôn) chép từ ảnh trang 35–36, vì bản máy đọc lộn cột.
"""

from __future__ import annotations

import datetime as dt
import random

import pytest

from engine.ha_lac import cast_ha_lac, compose_ha_lac_luan_giai, tuoi_ha_lac
from engine.ha_lac.hau_thien import derive_hau_thien
from engine.ha_lac.ho_quai import derive_ho_quai
from engine.ha_lac.hoa_cong import analyze_hoa_cong_nguyen_khi, mua_theo_tiet_khi
from engine.ha_lac.nguyen_duong import nguyen_duong_line
from engine.ha_lac.number_pools import _reduce, compute_number_pools
from engine.ha_lac.quai_assembly import assemble_tien_thien, nguyen_cua_nam, que_cua_so_5

# (tên, trang, giới, nguyên 0/1/2, tám chữ, [Tiên thiên, hỗ Tiên thiên, Hậu thiên, hỗ Hậu thiên],
#  mùa của bảng Hóa công hoặc None nếu sách không in ngày sinh, có Hóa công, có Thiên nguyên khí, có Địa nguyên khí)
CAU_TRUC_TRONG_SACH = [
    ("Hoàng Hoa Cúc", 40, "nữ", 1, "Ất Mùi|Nhâm Ngọ|Canh Tuất|Canh Thìn", ["Giải", "Ký Tế", "Tùy", "Tiệm"], "xuan", True, False, False),
    ("Tản Đà", 451, "nam", 0, "Kỷ Sửu|Kỷ Tỵ|Ất Mùi|Bính Tý", ["Mông", "Phục", "Khiêm", "Giải"], "xuan", True, False, True),
    ("Tô Hoài", 465, "nam", 0, "Canh Thân|Ất Dậu|Mậu Tý|Tân Dậu", ["Đại Quá", "Càn", "Tiểu Súc", "Khuê"], "thu", True, False, False),
    ("Nguyên Ngọc", 483, "nam", 1, "Nhâm Thân|Mậu Thân|Kỷ Tỵ|Đinh Mão", ["Thăng", "Quy Muội", "Tỷ", "Bác"], "ha", False, False, True),
    ("Trần Đăng Khoa", 495, "nam", 1, "Mậu Tuất|Bính Thìn|Quý Dậu|Tân Dậu", ["Quán", "Bác", "Thái", "Quy Muội"], "xuan", True, False, True),
    ("Trần Nhuận Minh", 513, "nam", 1, "Giáp Thân|Quý Dậu|Quý Mão|Đinh Tỵ", ["Kiển", "Vị Tế", "Hoán", "Di"], None, False, False, False),
    ("Nguyễn Thị Thu Huệ", 520, "nữ", 1, "Bính Ngọ|Bính Thân|Quý Mão|Giáp Dần", ["Bĩ", "Tiệm", "Lâm", "Phục"], "ha", False, True, False),
    ("Nguyễn Hiến Lê", 532, "nam", 0, "Tân Hợi|Tân Sửu|Quý Mùi|Tân Dậu", ["Quán", "Bác", "Thái", "Quy Muội"], "dong", False, True, True),
    ("Đoàn Thị Lam Luyến", 542, "nữ", 1, "Tân Mão|Ất Mùi|Kỷ Mùi|Giáp Tý", ["Đại Tráng", "Quải", "Ích", "Bác"], "ha", False, True, True),
    ("Văn Tâm", 554, "nam", 1, "Quý Dậu|Canh Thân|Giáp Tuất|Kỷ Tỵ", ["Tổn", "Phục", "Tụy", "Tiệm"], "ha", False, True, True),
    ("Xuân Cang", 583, "nam", 1, "Nhâm Thân|Nhâm Tý|Canh Thân|Canh Thìn", ["Đại Súc", "Quy Muội", "Đồng Nhân", "Cấu"], None, False, True, False),
]
TEN_KHAC = {"Kiền": "Càn"}          # hai cách gọi quẻ Thuần Càn


def _tru(tam_chu: str) -> dict:
    return {k: dict(zip(("stem", "branch"), c.split())) for k, c in zip(("year", "month", "day", "hour"), tam_chu.split("|"))}


def _lap(gioi: str, nguyen: int, tam_chu: str):
    tru = _tru(tam_chu)
    so = compute_number_pools(tru)
    tien = assemble_tien_thien(so.tien_reduced, so.dia_reduced, tru["year"]["stem"], gioi, nguyen)
    nd, _ = nguyen_duong_line(tien.binary_top_down, tru["hour"]["branch"], gender=gioi, sau_dong_chi=True)
    hau, nd_hau, _ = derive_hau_thien(tien, nd, tru["hour"]["branch"])
    ho_tien = derive_ho_quai(tien.binary_top_down).to_dict()
    ho_hau = derive_ho_quai(hau.binary_top_down).to_dict()
    return tru, so, tien, nd, hau, nd_hau, ho_tien, ho_hau


@pytest.mark.parametrize("vd", CAU_TRUC_TRONG_SACH, ids=[v[0] for v in CAU_TRUC_TRONG_SACH])
def test_muoi_mot_cau_truc_lam_san_trong_sach(vd):
    """Bốn quẻ của mỗi cấu trúc (Tiên thiên, hỗ, Hậu thiên, hỗ) phải đúng như sách in."""
    ten, trang, gioi, nguyen, tam_chu, bon_que, *_ = vd
    _, _, tien, nd, hau, nd_hau, ho_tien, ho_hau = _lap(gioi, nguyen, tam_chu)
    ra = [tien.name_vi, ho_tien["ho_name_vi"], hau.name_vi, ho_hau["ho_name_vi"]]
    assert [TEN_KHAC.get(x, x) for x in ra] == bon_que, f"{ten}, tr. {trang}"
    assert nd_hau == (nd + 3 if nd <= 3 else nd - 3), "hào nguyên đường đi theo quẻ đơn của nó sang quẻ Hậu thiên (tr. 36)"


@pytest.mark.parametrize("vd", CAU_TRUC_TRONG_SACH, ids=[v[0] for v in CAU_TRUC_TRONG_SACH])
def test_hoa_cong_nguyen_khi_cua_cac_cau_truc_trong_sach(vd):
    """Sách ghi dưới mỗi cấu trúc: có Hóa công không, có Thiên nguyên khí, Địa nguyên khí không (bảng 14, 14 b, tr. 37–38)."""
    ten, trang, gioi, nguyen, tam_chu, _, mua, co_hc, co_tnk, co_dnk = vd
    tru, _, tien, _, hau, _, ho_tien, ho_hau = _lap(gioi, nguyen, tam_chu)
    que_don = [tien.upper_trigram, tien.lower_trigram, hau.upper_trigram, hau.lower_trigram,
               ho_tien["ngoai_ho_trigram"], ho_tien["noi_ho_trigram"], ho_hau["ngoai_ho_trigram"], ho_hau["noi_ho_trigram"]]
    kq = analyze_hoa_cong_nguyen_khi(season=mua or "dong", year_stem=tru["year"]["stem"], year_branch=tru["year"]["branch"],
                                     structural_trigrams=que_don)
    assert kq["thien_nguyen_khi"]["present"] is co_tnk, f"{ten}, tr. {trang}: Thiên nguyên khí"
    assert kq["dia_nguyen_khi"]["present"] is co_dnk, f"{ten}, tr. {trang}: Địa nguyên khí"
    if mua:
        assert kq["hoa_cong"]["present"] is co_hc, f"{ten}, tr. {trang}: Hóa công"


def test_rut_tri_so_thanh_ma_so_que_theo_trang_31_32():
    """«10 lấy 1, 20 lấy 2, 40 lấy 4»; «17 bỏ 10 lấy 7; 22 bỏ 20 lấy 2; 36 bỏ 30 lấy 6»; trừ 25 hay 30 «một lần»."""
    # Các số 10, 20, 40, 17, 22, 36 trong câu sách là số CÒN LẠI sau khi đã trừ ngưỡng.
    assert [_reduce(n, 30) for n in (10, 20, 70)] == [1, 2, 4], "70 trừ 30 còn 40, lấy 4"
    assert [_reduce(n, 30) for n in (17, 22, 66)] == [7, 2, 6], "66 trừ 30 còn 36, lấy 6"
    assert _reduce(28, 25) == 3 and _reduce(40, 30) == 1, "ví dụ Hoàng Hoa Cúc, tr. 32"
    assert _reduce(45, 25) == 2, "Nguyên Ngọc, tr. 483: 45 trừ 25 còn 20, lấy 2"
    assert _reduce(30, 25) == 5, "Xuân Cang, tr. 583: 30 trừ 25 còn 5"
    assert _reduce(25, 25) == 5 and _reduce(30, 30) == 3, "không lớn hơn ngưỡng thì không trừ"
    assert _reduce(51, 25) == 6, "trừ một lần: 51 còn 26, lấy 6"
    for tong in range(4, 80):
        assert 1 <= _reduce(tong, 25) <= 9 and 1 <= _reduce(tong, 30) <= 9, "mã số quẻ luôn là 1..9, không có số 0"


def test_luat_tam_nguyen_cho_so_5_trang_29_va_32():
    assert [nguyen_cua_nam(n) for n in (1864, 1923, 1924, 1983, 1984, 2043, 2044)] == [0, 0, 1, 1, 2, 2, 0]
    # Thượng nguyên: nam Cấn, nữ Khôn, không kể tuổi âm dương.
    assert {que_cua_so_5(0, "nam", d) for d in (True, False)} == {"Cấn"} and {que_cua_so_5(0, "nữ", d) for d in (True, False)} == {"Khôn"}
    # Hạ nguyên: nam Ly, nữ Đoài.
    assert {que_cua_so_5(2, "nam", d) for d in (True, False)} == {"Ly"} and {que_cua_so_5(2, "nữ", d) for d in (True, False)} == {"Đoài"}
    # Trung nguyên: dương nam, âm nữ là Cấn; dương nữ, âm nam là Khôn.
    assert que_cua_so_5(1, "nam", True) == "Cấn" and que_cua_so_5(1, "nữ", False) == "Cấn"
    assert que_cua_so_5(1, "nữ", True) == "Khôn" and que_cua_so_5(1, "nam", False) == "Khôn"


def _dem_theo_sach(hao_duoi_len: str, gio: str) -> int:
    """Phép đếm của tr. 33–34, viết lại độc lập với máy: `hao_duoi_len` là sáu ký tự 1 (dương), 0 (âm), hào 1 trước."""
    duong = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ")
    am = ("Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
    nhom, tinh = (duong, "1") if gio in duong else (am, "0")
    cung = [i + 1 for i, c in enumerate(hao_duoi_len) if c == tinh]
    khac = [i + 1 for i, c in enumerate(hao_duoi_len) if c != tinh]
    luot = []
    for _ in range(2 if len(cung) <= 3 else 1):
        luot += cung
    luot += khac
    return luot[nhom.index(gio)]


def test_nguyen_duong_dem_theo_trang_33_34_o_moi_que_moi_gio():
    for so in range(1, 63):                       # 62 quẻ không thuần Càn, thuần Khôn
        duoi_len = format(so, "06b")
        for gio in ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"):
            may, _ = nguyen_duong_line(duoi_len[::-1], gio)
            assert may == _dem_theo_sach(duoi_len, gio), (duoi_len, gio)


def test_nguyen_duong_ba_vi_du_sach_tu_lam():
    """Ba cấu trúc mà phép đếm phải «đếm tiếp sang» hào khác tính (tr. 40, 513, 583)."""
    assert nguyen_duong_line("001010", "Thìn")[0] == 1, "Giải, giờ Thìn: Hoàng Hoa Cúc, đại vận đầu 01–06 ở hào 1"
    assert nguyen_duong_line("010100", "Tỵ")[0] == 2, "Kiển, giờ Tỵ: Trần Nhuận Minh"
    assert nguyen_duong_line("100111", "Thìn")[0] == 4, "Đại Súc, giờ Thìn: Xuân Cang"


# Bảng 13 chép từ ảnh trang 35–36: mỗi dòng là một hào, từ hào 6 xuống hào 1; mỗi ô là hai giờ.
_THUAN = {1: ("Tý", "Mão"), 2: ("Sửu", "Thìn"), 3: ("Dần", "Tỵ"), 4: ("Ngọ", "Dậu"), 5: ("Mùi", "Tuất"), 6: ("Thân", "Hợi")}
_NGHICH = {6: ("Tý", "Mão"), 5: ("Sửu", "Thìn"), 4: ("Dần", "Tỵ"), 3: ("Ngọ", "Dậu"), 2: ("Mùi", "Tuất"), 1: ("Thân", "Hợi")}
BANG_13 = [
    ("111111", "nam", True, _THUAN, "13 a, Kiền nam"), ("111111", "nam", False, _THUAN, "13 a, Kiền nam"),
    ("000000", "nữ", True, _THUAN, "13 a, Khôn nữ"), ("000000", "nữ", False, _THUAN, "13 a, Khôn nữ"),
    ("111111", "nữ", True, _NGHICH, "13 b, Kiền nữ, sau Đông chí và trước Hạ chí"),
    ("111111", "nữ", False, _THUAN, "13 b, Kiền nữ, sau Hạ chí và trước Đông chí"),
    ("000000", "nam", False, _NGHICH, "13 c, Khôn nam, sau Hạ chí và trước Đông chí"),
    ("000000", "nam", True, _THUAN, "13 c, Khôn nam, sau Đông chí và trước Hạ chí"),
]


@pytest.mark.parametrize("que, gioi, sau_dong_chi, bang, ten", BANG_13, ids=[b[4] for b in BANG_13])
def test_nguyen_duong_que_thuan_can_thuan_khon_theo_bang_13(que, gioi, sau_dong_chi, bang, ten):
    for hao, hai_gio in bang.items():
        for gio in hai_gio:
            assert nguyen_duong_line(que, gio, gender=gioi, sau_dong_chi=sau_dong_chi)[0] == hao, (ten, gio)


def test_que_thuan_thieu_gioi_thi_bao_loi_chu_khong_lay_tam():
    with pytest.raises(ValueError):
        nguyen_duong_line("111111", "Tý")
    with pytest.raises(ValueError):
        nguyen_duong_line("000000", "Tý", gender="nam")


def test_mua_cua_bang_hoa_cong_theo_tiet_khi_trang_37():
    """Bảng 14: sau Đông chí, trước Xuân phân: Khảm; sau Xuân phân, trước Hạ chí: Chấn; sau Hạ chí: Ly; sau Thu phân: Đoài."""
    assert [mua_theo_tiet_khi(n) for n in (0, 5, 6, 11, 12, 17, 18, 23)] == ["dong", "dong", "xuan", "xuan", "ha", "ha", "thu", "thu"]


def test_lap_tron_la_hoang_hoa_cuc_tu_ngay_gio_sinh_trang_39_40():
    """Sinh 18-6-1955 lúc 08 giờ 05, nữ. Sách in trọn: bốn quẻ, nguyên, Hóa công, mười hai đại vận kèm tuổi."""
    la = cast_ha_lac(birth_datetime_local="1955-06-18T08:05", gender="nữ")
    assert la["number_pools"]["tien_raw"] == 28 and la["number_pools"]["dia_raw"] == 40
    assert (la["number_pools"]["tien_reduced"], la["number_pools"]["dia_reduced"]) == (3, 1)
    assert la["nguyen"] == "Trung nguyên"
    assert (la["tien_thien_quai"]["name_vi"], la["tien_thien_quai"]["nguyen_duong_line"]) == ("Giải", 1)
    assert (la["hau_thien_quai"]["name_vi"], la["hau_thien_quai"]["nguyen_duong_line"]) == ("Tùy", 4)
    assert (la["ho_quai_tien"]["ho_name_vi"], la["ho_quai_hau"]["ho_name_vi"]) == ("Ký Tế", "Tiệm")
    hc = la["hoa_cong_nguyen_khi"]
    assert (hc["hoa_cong"]["trigram"], hc["hoa_cong"]["present"]) == ("Chấn", True), "sinh 18-6, trước Hạ chí: còn mùa của Chấn"
    assert hc["thien_nguyen_khi"]["present"] is False and hc["dia_nguyen_khi"]["present"] is False
    sach = [("tien", 1, 1, 6), ("tien", 2, 7, 15), ("tien", 3, 16, 21), ("tien", 4, 22, 30), ("tien", 5, 31, 36), ("tien", 6, 37, 42),
            ("hau", 4, 43, 51), ("hau", 5, 52, 60), ("hau", 6, 61, 66), ("hau", 1, 67, 75), ("hau", 2, 76, 81), ("hau", 3, 82, 87)]
    assert [(c["hexagram"], c["line_position"], c["age_start"], c["age_end"]) for c in la["decade_trajectory"]] == sach


def test_lap_tron_la_to_hoai_tu_ngay_gio_sinh_trang_465():
    """Sinh 27-9-1920, giờ Dậu, nam, Thượng nguyên. Sách in bốn quẻ, Hóa công Đoài và tuổi từng đại vận."""
    la = cast_ha_lac(birth_datetime_local="1920-09-27T17:30", gender="nam")
    assert la["nguyen"] == "Thượng nguyên"
    assert (la["tien_thien_quai"]["name_vi"], la["tien_thien_quai"]["nguyen_duong_line"]) == ("Đại Quá", 6)
    assert (la["hau_thien_quai"]["name_vi"], la["hau_thien_quai"]["nguyen_duong_line"]) == ("Tiểu Súc", 3)
    assert la["ho_quai_hau"]["ho_name_vi"] == "Khuê"
    hc = la["hoa_cong_nguyen_khi"]
    assert (hc["hoa_cong"]["trigram"], hc["hoa_cong"]["present"]) == ("Đoài", True)
    assert hc["thien_nguyen_khi"]["present"] is False and hc["dia_nguyen_khi"]["present"] is False, "chi Thân ứng quẻ Khôn, không phải Đoài"
    sach = [("tien", 6, 1, 6), ("tien", 1, 7, 12), ("tien", 2, 13, 21), ("tien", 3, 22, 30), ("tien", 4, 31, 39), ("tien", 5, 40, 48),
            ("hau", 3, 49, 57), ("hau", 4, 58, 63), ("hau", 5, 64, 72), ("hau", 6, 73, 81), ("hau", 1, 82, 90)]
    may = [(c["hexagram"], c["line_position"], c["age_start"], c["age_end"]) for c in la["decade_trajectory"]]
    assert may[:11] == sach


def test_cau_sach_ve_hoa_cong_nguyen_khi_chi_hien_khi_la_co_tin_hieu():
    """Câu sách tr. 37–38 đi kèm trang và tỉ lệ; lá không có tín hiệu thì không kèm câu nào (ADR-0037)."""
    hhc = cast_ha_lac(birth_datetime_local="1955-06-18T08:05", gender="nữ")["hoa_cong_nguyen_khi"]
    assert hhc["hoa_cong"]["loi_sach"].startswith("Người nào có Hóa công là có tín hiệu") and hhc["hoa_cong"]["trang"] == 37
    assert "loi_sach" not in hhc["thien_nguyen_khi"] and "loi_sach" not in hhc["dia_nguyen_khi"] and hhc["ca_hai"] == {}
    assert hhc["verdict"] == "Có Hóa công"
    van_tam = analyze_hoa_cong_nguyen_khi(season="ha", year_stem="Quý", year_branch="Dậu",
                                          structural_trigrams=["Cấn", "Đoài", "Đoài", "Khôn", "Khôn", "Chấn", "Tốn", "Cấn"])
    assert van_tam["thien_nguyen_khi"]["loi_sach"] == "Thiên Nguyên khí là nguyên khí của Trời, chủ về sang trọng."
    assert van_tam["dia_nguyen_khi"]["loi_sach"] == "Địa Nguyên khí là nguyên khí của Đất, chủ về giàu có."
    assert van_tam["ca_hai"]["loi_sach"].startswith("Có cả Thiên Nguyên khí, Địa Nguyên khí") and van_tam["ca_hai"]["trang"] == 38
    assert "Iron Rule" not in str(van_tam) and "SANG TRỌNG" not in str(van_tam)


def test_ti_le_ghi_canh_cau_sach_khop_voi_so_do():
    """Tỉ lệ in cạnh câu sách phải là số đo thật: đo lại trên 800 lá, lệch quá 7 điểm là đỏ."""
    from engine.ha_lac.hoa_cong import TY_LE_PHAN_TRAM
    dem = {"hoa_cong": 0, "thien_nguyen_khi": 0, "dia_nguyen_khi": 0, "ca_hai": 0, "khong_co_gi": 0}
    so_la = 800
    for la in _la_ngau_nhien(so_la, 7):
        h = la["hoa_cong_nguyen_khi"]
        co = {k: h[k]["present"] for k in ("hoa_cong", "thien_nguyen_khi", "dia_nguyen_khi")}
        for k, v in co.items():
            dem[k] += v
        dem["ca_hai"] += co["thien_nguyen_khi"] and co["dia_nguyen_khi"]
        dem["khong_co_gi"] += not any(co.values())
    for k, v in dem.items():
        assert abs(100 * v / so_la - TY_LE_PHAN_TRAM[k]) <= 7, (k, round(100 * v / so_la, 1), TY_LE_PHAN_TRAM[k])


def test_que_ho_dan_cau_sach_trang_36():
    la = cast_ha_lac(birth_datetime_local="1955-06-18T08:05", gender="nữ")
    assert "Quẻ Hỗ là quẻ nằm sẵn trong lòng quẻ Tiên Thiên và Hậu Thiên" in la["ho_quai_tien"]["narrative"]
    assert "(tr. 36)" in la["ho_quai_tien"]["narrative"] and "Ký Tế" in la["ho_quai_tien"]["narrative"]


def test_tuoi_dem_nhu_sach_nam_sinh_la_tuoi_1():
    """Hoàng Hoa Cúc sinh năm Ất Mùi 1955: đại vận «01–06 tuổi» là các năm 1955–1960 (tr. 40, 42); năm tính theo âm lịch (tr. 43)."""
    la = cast_ha_lac(birth_datetime_local="1955-06-18T08:05", gender="nữ")
    assert la["nam_sinh"] == 1955
    assert tuoi_ha_lac(la, "1955-08-01T12:00") == 1 and tuoi_ha_lac(la, "1960-12-01T12:00") == 6
    assert tuoi_ha_lac(la, "1961-01-10T12:00") == 6, "trước Tết Tân Sửu (15-2-1961) còn là năm Canh Tý"
    assert tuoi_ha_lac(la, "1961-03-01T12:00") == 7
    luan = compose_ha_lac_luan_giai(la, current_age=tuoi_ha_lac(la, "1961-03-01T12:00"))
    dang = luan["trajectory_luan"]["current"]
    assert (dang["hexagram"], dang["line_position"], dang["age_start"], dang["age_end"]) == ("tien", 2, 7, 15)
    # Người sinh tháng Một dương lịch, trước Lập Xuân: năm sinh là năm can chi cũ (tr. 14).
    som = cast_ha_lac(birth_datetime_local="1990-01-20T10:00", gender="nam")
    assert som["nam_sinh"] == 1989 and tuoi_ha_lac(som, "1990-06-01T12:00") == 2


def _gia_tri(x):
    """Mọi chuỗi là GIÁ TRỊ trong một khối dữ liệu (không lấy tên khoá)."""
    if isinstance(x, dict):
        for v in x.values():
            yield from _gia_tri(v)
    elif isinstance(x, (list, tuple)):
        for v in x:
            yield from _gia_tri(v)
    elif isinstance(x, str):
        yield x


def test_loi_luan_khong_con_chu_noi_bo():
    """Lời hiện cho khách không được lẫn ghi chú nội bộ, chữ tiếng Anh, hay nhãn chặng đời tự đặt (ADR-0037)."""
    cam = ("Iron Rule", "paradigm", "TODO", "yang", "yin", "predict", "em học", "Lexicon", "Tuổi viên mãn", "Tuổi lập thân",
           "đỉnh cao sự nghiệp", "áp lực + đột phá", "Học Năng 1974", "dự phòng")
    for la in _la_ngau_nhien(40, 3):
        luan = compose_ha_lac_luan_giai(la, current_age=30)
        chu = " ".join([luan["paradigm_guard"], luan["overview"], luan["bo_huong_stage"], luan["closing"],
                        luan["comparison"]["narrative"], luan["trajectory_luan"]["current_narrative"],
                        luan["trajectory_luan"]["summary_narrative"], la["interpretation_hint"],
                        la["ho_quai_tien"]["narrative"], " ".join(_gia_tri(la["hoa_cong_nguyen_khi"])),
                        " ".join(c["label"] for c in la["decade_trajectory"]),
                        " ".join(c["phase_label"] for c in luan["trajectory_luan"]["stages"])])
        for tu in cam:
            assert tu not in chu, (tu, chu[:200])


def _la_ngau_nhien(so_la: int, hat: int):
    r = random.Random(hat)
    for _ in range(so_la):
        d = dt.datetime(1900, 1, 1) + dt.timedelta(minutes=r.randrange(0, 60 * 24 * 365 * 140))
        yield cast_ha_lac(birth_datetime_local=d.strftime("%Y-%m-%dT%H:%M"), gender=r.choice(["nam", "nữ"]))


def test_khong_la_nao_con_lay_que_tam():
    """Trước 24/12/2026 hơn một phần ba số lá bị «dùng dự phòng» một quẻ. Sách có phép cho mọi trường hợp."""
    so_5 = 0
    for la in _la_ngau_nhien(500, 20261224):
        so = la["number_pools"]
        assert 1 <= so["tien_reduced"] <= 9 and 1 <= so["dia_reduced"] <= 9
        assert not any("dự phòng" in g or "đánh giá thấp tin cậy" in g for g in la["notes"]), la["notes"]
        assert "_error" not in (la["hoa_cong_nguyen_khi"] or {}) and "_error" not in (la["menh_hop_cach"] or {})
        nd, nd_hau = la["tien_thien_quai"]["nguyen_duong_line"], la["hau_thien_quai"]["nguyen_duong_line"]
        assert nd_hau == (nd + 3 if nd <= 3 else nd - 3)
        chang = la["decade_trajectory"]
        assert len({(c["hexagram"], c["line_position"]) for c in chang}) == 12 and chang[0]["age_start"] == 1
        assert (chang[0]["hexagram"], chang[0]["line_position"]) == ("tien", nd) and (chang[6]["hexagram"], chang[6]["line_position"]) == ("hau", nd_hau)
        if 5 in (so["tien_reduced"], so["dia_reduced"]):
            so_5 += 1
            assert any("Luật Tam nguyên" in g and "tr. 32" in g for g in la["notes"])
    assert 30 <= so_5 <= 110, f"chừng 13% số lá có mã số 5, đo được {so_5}/500"


# ─── Vận năm, vận tháng (tr. 41–46) ──────────────────────────

GIAI = "001010"   # Lôi Thủy Giải, đọc từ hào trên xuống


def _ten(ds):
    from core.hexagram import get_hexagram_by_binary
    return [get_hexagram_by_binary(q).name_vi for q, _ in ds]


def test_van_nam_ba_hinh_cua_sach():
    """tr. 42: đại vận hào 1 âm quẻ Giải, 1955–1960. tr. 43: đại vận hào 2 dương, người tuổi âm, 1961–1969.
    tr. 44: cùng đại vận ấy với người tuổi dương. Tên quẻ và hào chủ chép từ ba hình của sách."""
    from engine.ha_lac.van_nam import que_nam_cua_dai_van

    hao_am = que_nam_cua_dai_van(GIAI, 1, False)
    assert _ten(hao_am) == ["Quy Muội", "Chấn", "Phong", "Minh Di", "Ký Tế", "Gia Nhân"]
    assert [h for _, h in hao_am] == [1, 2, 3, 4, 5, 6]
    assert que_nam_cua_dai_van(GIAI, 1, True) == hao_am, "đại vận hào âm không phân biệt tuổi âm, tuổi dương"

    tuoi_am = que_nam_cua_dai_van(GIAI, 2, False)
    assert _ten(tuoi_am) == ["Dự", "Tụy", "Khốn", "Đại Quá", "Tỉnh", "Thăng", "Cổ", "Đại Súc", "Bí"]
    assert [h for _, h in tuoi_am] == [2, 5, 2, 3, 4, 5, 6, 1, 2]

    tuoi_duong = que_nam_cua_dai_van(GIAI, 2, True)
    assert _ten(tuoi_duong) == ["Giải", "Khốn", "Tụy", "Hàm", "Kiển", "Khiêm", "Cấn", "Bí", "Đại Súc"]
    assert [h for _, h in tuoi_duong] == [2, 5, 2, 3, 4, 5, 6, 1, 2]


def test_van_nam_moi_nam_doi_dung_mot_hao_va_het_o_hao_dai_van():
    """Quy tắc tr. 41–42 trên cả 64 quẻ × 6 hào × hai loại tuổi: hào âm 6 năm, hào dương 9 năm; quẻ năm sau khác quẻ
    năm trước đúng một hào; năm cuối của đại vận chín năm đổi đúng hào đại vận."""
    from engine.ha_lac.van_nam import que_nam_cua_dai_van

    for so in range(64):
        goc = format(so, "06b")
        for hao in range(1, 7):
            for tuoi_duong in (True, False):
                ds = que_nam_cua_dai_van(goc, hao, tuoi_duong)
                am = goc[6 - hao] == "0"
                assert len(ds) == (6 if am else 9)
                truoc = goc
                for k, (q, h) in enumerate(ds):
                    khac = sum(a != b for a, b in zip(truoc, q))
                    assert khac == (0 if (k == 0 and not am and tuoi_duong) else 1), (goc, hao, tuoi_duong, k)
                    truoc = q
                assert ds[0][1] == hao and (am or ds[-1][1] == hao)


def test_van_thang_vi_du_cua_sach():
    """tr. 45–46: quẻ năm Sơn Thiên Đại Súc, hào chủ 2, năm Kỷ Dậu là năm âm nên đi xuống: tháng 1 và 7 hào 2 ra Bí,
    tháng 2 và 8 hào 1 ra Cổ, rồi hào 6 Thái, hào 5 Tiểu Súc, hào 4 Đại Hữu, hào 3 Tổn."""
    from engine.ha_lac.van_nam import nam_duong, que_thang_cua_nam

    assert not nam_duong(1969) and nam_duong(1998) and not nam_duong(1999)      # Kỷ Dậu âm; Mậu Dần dương, Kỷ Mão âm
    kq = que_thang_cua_nam("100111", 2, False)
    assert [(x["thang"], x["hao"], x["que"]) for x in kq] == [
        ([1, 7], 2, "Bí"), ([2, 8], 1, "Cổ"), ([3, 9], 6, "Thái"), ([4, 10], 5, "Tiểu Súc"),
        ([5, 11], 4, "Đại Hữu"), ([6, 12], 3, "Tổn")]
    assert [x["hao"] for x in que_thang_cua_nam("100111", 2, True)] == [2, 3, 4, 5, 6, 1]


def test_la_hoang_hoa_cuc_co_du_van_nam_dung_nam_sach_ghi():
    """Lá lập trọn từ ngày giờ sinh: mười hai đại vận đều có đủ các năm; hai đại vận đầu đúng hình tr. 42–43, kể cả
    năm dương lịch sách ghi dưới từng quẻ. Bài luận lúc 15 tuổi chỉ đúng năm 1969, quẻ Bí (hình tr. 43)."""
    st = cast_ha_lac(birth_datetime_local="1955-06-18T08:05", gender="nữ")
    dv = st["decade_trajectory"]
    assert all(len(x["van_nam"]) == x["years_span"] for x in dv)
    assert [x["tuoi"] for d in dv for x in d["van_nam"]] == list(range(1, dv[-1]["age_end"] + 1))
    assert [(x["nam"], x["que"]) for x in dv[0]["van_nam"]] == [
        (1955, "Quy Muội"), (1956, "Chấn"), (1957, "Phong"), (1958, "Minh Di"), (1959, "Ký Tế"), (1960, "Gia Nhân")]
    assert [(x["nam"], x["que"]) for x in dv[1]["van_nam"]] == [
        (1961, "Dự"), (1962, "Tụy"), (1963, "Khốn"), (1964, "Đại Quá"), (1965, "Tỉnh"), (1966, "Thăng"),
        (1967, "Cổ"), (1968, "Đại Súc"), (1969, "Bí")]
    vn = compose_ha_lac_luan_giai(st, current_age=15)["trajectory_luan"]["van_nam"]
    assert (vn["nam_nay"]["nam"], vn["nam_nay"]["que"], vn["nam_nay"]["hao_chu"]) == (1969, "Bí", 2)
    assert len(vn["van_thang"]) == 6 and vn["loi_van_nam"]["trang"] == 41 and vn["loi_van_thang"]["trang"] == 45
    assert compose_ha_lac_luan_giai(st, current_age=None)["trajectory_luan"]["van_nam"] is None
