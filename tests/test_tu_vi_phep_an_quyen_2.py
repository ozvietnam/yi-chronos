"""Phép an sao đối chiếu «Tử Vi Đẩu Số Toàn Thư» quyển 2, bản chữ Hán (ADR-0016).

Ba chỗ máy từng làm khác sách, tìm ra khi đọc quyển 2 từ chữ Hán ngày 2026-12-23:
  1. Đẩu Quân của năm sinh trùng cung Mệnh ở mọi lá số (đếm nhầm bằng phép an Mệnh).
  2. Hai màn hình xếp cung tháng theo hai cách.
  3. Sinh tháng nhuận sau rằm vẫn an theo tháng trước.
"""
import ast
import datetime
import pathlib

import pytest

from engine.tu_vi import van_han as vh
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI, cast_la_so, cung_menh_index, dau_quan, nguyet_van_per_cung
from engine.tu_vi.from_birth import cast_la_so_from_birth, thang_an_sao

GOC = pathlib.Path(__file__).resolve().parent.parent


# ── 1. Đẩu Quân ──────────────────────────────────────────────────────────────
@pytest.mark.parametrize("chi_nam,thang,gio,dung", [
    ("Dần", 4, "Mão", "Dần"),     # ví dụ in trong «Tử Vi Áo Bí» tr. 90
    ("Tý", 1, "Tý", "Tý"),        # tháng Giêng giờ Tý: ở ngay cung Thái Tuế
    ("Ngọ", 4, "Tý", "Mão"),
    ("Thìn", 4, "Tý", "Sửu"),
])
def test_dau_quan_theo_sach(chi_nam, thang, gio, dung):
    assert CHI[dau_quan(chi_nam, thang, gio)] == dung


def test_dau_quan_khong_con_la_cung_menh():
    """Công thức cũ trùng cung Mệnh 144/144. Theo sách thì chỉ trùng ngẫu nhiên, chừng một phần mười hai."""
    trung = sum(dau_quan(nam, t, CHI[g]) == cung_menh_index(t, g + 1)
                for nam in CHI for t in range(1, 13) for g in range(12))
    assert trung == 12 * 12 * 12 // 12


# ── 2. Một cách tính cung tháng cho mọi màn hình ─────────────────────────────
@pytest.mark.parametrize("sinh,gioi", [
    ("1975-11-08T20:00:00", "nữ"), ("1961-08-23T04:00:00", "nam"), ("1990-03-15T09:30:00", "nam"),
])
def test_van_han_va_la_so_chi_cung_mot_cung_thang(sinh, gioi):
    ls = cast_la_so_from_birth(birth_datetime_local=sinh, gender=gioi, birth_longitude=105.0)
    for thang_duong in range(2, 13):
        kh = vh.luu_nguyet_block(ls, 2026, thang_duong)
        chi_nam = kh["am_lich"]["nam_can_chi"].split()[1]
        tren_la_so = nguyet_van_per_cung(chi_nam, ls["lunar_month"], ls["hour_branch"])
        assert tren_la_so[CHI.index(kh["vi_tri"])] == kh["am_lich"]["thang"]
    tong = vh.luu_nguyet_overview(ls, 2026)["months"]
    assert [m["branch"] for m in tong] == [vh.luu_nguyet_block(ls, 2026, m)["vi_tri"] for m in range(1, 13)]


def test_luu_nhat_mong_mot_o_ngay_cung_thang():
    """Mồng một khởi ở chính cung tháng: 2026-10-10 là mồng 1 tháng 9 âm."""
    ls = cast_la_so_from_birth(birth_datetime_local="1975-11-08T20:00:00", gender="nữ", birth_longitude=105.0)
    ngay = vh.luu_nhat_block(ls, 2026, 10, 10)
    assert (ngay["lunar_day"], ngay["lunar_month"]) == (1, 9)
    assert ngay["vi_tri"] == CHI[vh.cung_thang(ls, "Ngọ", 9)]


# ── 3. Sinh tháng nhuận ──────────────────────────────────────────────────────
def test_quy_uoc_thang_nhuan():
    assert [thang_an_sao(8, n, True) for n in (1, 15, 16, 30)] == [8, 8, 9, 9]
    assert [thang_an_sao(8, n, False) for n in (1, 15, 16, 30)] == [8, 8, 8, 8]


def test_vi_du_cua_sach_10_10_1976():
    """«Tử Vi Đẩu Số quyển thượng — Mệnh lý» tr. 156: 10/10/1976 là 17 tháng 8 nhuận, tính là tháng 9."""
    ls = cast_la_so_from_birth(birth_datetime_local="1976-10-10T10:00:00", gender="nam", birth_longitude=105.0)
    assert (ls["lunar_month"], ls["lunar_day"]) == (9, 17)
    assert ls["thang_nhuan"] == {"thang": 8, "an_theo": 9}


def test_sinh_thang_thuong_khong_them_khoa():
    ls = cast_la_so_from_birth(birth_datetime_local="1976-09-10T10:00:00", gender="nam", birth_longitude=105.0)
    assert ls["lunar_month"] == 8 and "thang_nhuan" not in ls


def _cong_api(sinh):
    from api.schemas import TuViCastRequest
    from api.tu_vi_routes import tu_vi_cast
    return tu_vi_cast(TuViCastRequest(birth_datetime_local=sinh, gender="nam", birth_longitude=105.0))["la_so"]


def _cong_phan_tich(sinh):
    from engine.tu_vi.analyzer import _cast_chart
    return _cast_chart(sinh, "nam")


def _cong_ham_chung(sinh):
    return cast_la_so_from_birth(birth_datetime_local=sinh, gender="nam", birth_longitude=105.0)


def _cong_tien_lap(sinh):
    from engine.ai.precast import _precast_tu_vi
    return _precast_tu_vi({"birth_datetime_local": sinh, "gender": "nam"})


@pytest.mark.parametrize("cong", [_cong_api, _cong_phan_tich, _cong_ham_chung, _cong_tien_lap])
@pytest.mark.parametrize("sinh,thang,ngay", [
    ("1976-10-05T10:00:00", 8, 12),    # 12 tháng 8 nhuận: tính tháng 8
    ("1976-10-10T10:00:00", 9, 17),    # 17 tháng 8 nhuận: tính tháng 9
    ("2025-08-15T10:00:00", 7, 22),    # 22 tháng 6 nhuận: tính tháng 7
])
def test_moi_cong_cung_mot_thang(cong, sinh, thang, ngay):
    ls = cong(sinh)
    assert (ls["lunar_month"], ls["lunar_day"]) == (thang, ngay)
    assert ls["menh_index"] == cung_menh_index(thang, ls["hour_index"])


def test_tim_gio_sinh_dung_thang_va_nam_am():
    """Máy tìm giờ sinh (ADR-0033) lập lá cho từng giờ còn ngờ: tháng nhuận và năm âm phải theo cùng quy ước."""
    from engine.gio_sinh.tim_gio import CHI, tim
    mot_gio = {"kieu": "khoang", "tu": "10:00", "den": "10:00"}
    nhuan = tim(ngay="1976-10-10", gioi="nam", biet=mot_gio)["ung_vien"][0]         # 17 tháng 8 nhuận: tính tháng 9
    assert (nhuan["gio"], nhuan["menh"]) == ("Tỵ", CHI[cung_menh_index(9, 6)])
    # 08/02/1961: sau Lập Xuân, trước Tết → Tử Vi vẫn là năm Canh Tý (can dương), chưa sang Tân Sửu (can âm)
    truoc_tet = tim(ngay="1961-02-08", gioi="nam", mien="bac", biet=mot_gio)["ung_vien"][0]
    assert truoc_tet["tuoi_duong"] is True


def test_quet_ma_khong_cho_nao_dua_thang_tho_vao_phep_an():
    """Vá một hàm chưa phải vá một lỗi (ADR-0009): quét mọi lời gọi lập lá số trong engine/ và api/."""
    phep = {"cast_la_so", "cast_chieu_dom_kinh", "cung_menh_index", "compute_dau_quan", "compute_dau_quan_for_months"}
    tho = ("int(m_str)", "int(ld[1])", "lunar.lunar_month", "lun.lunar_month", "getLunarMonth()")
    loi = []
    for p in [*(GOC / "engine").rglob("*.py"), *(GOC / "api").rglob("*.py")]:
        ma = p.read_text(encoding="utf-8")
        if not any(t in ma for t in tho):
            continue
        cay = ast.parse(ma)
        bo = {id(n) for k in cay.body if isinstance(k, ast.If) and "__main__" in ast.unparse(k.test) for n in ast.walk(k)}
        for n in ast.walk(cay):
            if not isinstance(n, ast.Call) or id(n) in bo:
                continue
            ten = n.func.attr if isinstance(n.func, ast.Attribute) else getattr(n.func, "id", "")
            goi = ast.unparse(n)
            if ten in phep and any(t in goi for t in tho) and "thang_an_sao(" not in goi:
                loi.append(f"{p.relative_to(GOC)}:{n.lineno}")
    assert not loi, f"đưa thẳng tháng lịch vào phép an sao, bỏ qua tháng nhuận: {loi}"


# ── 4. Các phép khác của quyển 2: so máy với quyết, mọi can chi ──────────────
def _la(can="Giáp", chi="Tý", thang=1, ngay=1, gio="Tý", gioi="nam"):
    return cast_la_so(lunar_month=thang, lunar_day=ngay, hour_branch=gio, year_stem=can, year_branch=chi, gender=gioi)


CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]


# Phép an theo quyết của quyển 2 (tr. in 65–77). n = số thứ tự năm trong 60 hoa giáp, t = tháng, g = giờ (Tý = 0).
PHEP = {
    # theo chi năm
    "Hồng Loan": lambda n, t, g: 3 - n, "Thiên Hỉ": lambda n, t, g: 9 - n,
    "Tang Môn": lambda n, t, g: n + 2, "Điếu Khách": lambda n, t, g: n - 2,
    "Bạch Hổ": lambda n, t, g: n + 8, "Quan Phù": lambda n, t, g: n + 4,
    "Thiên Đức": lambda n, t, g: 9 + n, "Giải Thần": lambda n, t, g: 10 - n,
    "Thiên Khốc": lambda n, t, g: 6 - n, "Thiên Hư": lambda n, t, g: 6 + n,
    "Long Trì": lambda n, t, g: 4 + n, "Phượng Các": lambda n, t, g: 10 - n,
    # theo tháng
    "Tả Phù": lambda n, t, g: 4 + t - 1, "Hữu Bật": lambda n, t, g: 10 - (t - 1),
    "Thiên Hình": lambda n, t, g: 9 + t - 1, "Thiên Diêu": lambda n, t, g: 1 + t - 1,
    # theo giờ
    "Văn Xương": lambda n, t, g: 10 - g, "Văn Khúc": lambda n, t, g: 4 + g,
    "Địa Không": lambda n, t, g: 11 - g, "Địa Kiếp": lambda n, t, g: 11 + g,
    "Thai Phụ": lambda n, t, g: 6 + g, "Phong Cáo": lambda n, t, g: 2 + g,
    # cả ba
    "Đẩu Quân": lambda n, t, g: n - (t - 1) + g,
}


def _vi_tri(ls, sao):
    for nhom in ("phu_tinh", "sat_tinh", "sao_q2", "sao_le", "thai_tue_belt"):
        if sao in ls[nhom]:
            return ls[nhom][sao]
    raise KeyError(sao)


@pytest.mark.parametrize("sao", sorted(PHEP))
def test_an_sao_dung_quyet(sao):
    for n, t, g in [(n, n % 12 + 1, (n * 7) % 12) for n in range(60)]:
        ls = _la(can=CAN[n % 10], chi=CHI[n % 12], thang=t, gio=CHI[g])
        assert _vi_tri(ls, sao) == PHEP[sao](n, t, g) % 12, (sao, CHI[n % 12], t, CHI[g])


def test_mot_ten_dau_quan():
    """Lá số từng mang thêm «Đầu Quân» (đọc nhầm chữ của Đẩu Quân) ở cung khác với huy hiệu 斗."""
    ls = _la(can="Mậu", chi="Thìn", thang=9, gio="Dần")
    assert "Đầu Quân" not in ls["sao_le"]
    assert ls["sao_le"]["Đẩu Quân"] == ls["dau_quan_index"]


def test_triet_theo_can_nam():
    """安截路空亡訣: 甲己申酉、乙庚午未、丙辛辰巳、丁壬寅卯、戊癸子丑 (tr. in 73)."""
    dung = {"Giáp": "Thân Dậu", "Ất": "Ngọ Mùi", "Bính": "Thìn Tỵ", "Đinh": "Dần Mão", "Mậu": "Tý Sửu"}
    for i, can in enumerate(CAN):
        ls = _la(can=can, chi=CHI[i % 12])
        assert [CHI[x] for x in ls["triet"]] == dung[CAN[i % 5]].split()


def test_menh_an_theo_thang_va_gio():
    """從寅上起正月順數至本生月，又自人生月上起子時逆至本生時安命，順至本生時安身 (tr. in 65)."""
    for t in range(1, 13):
        for g in range(12):
            ls = _la(thang=t, gio=CHI[g])
            assert ls["menh_index"] == (2 + t - 1 - g) % 12
            assert ls["than_index"] == (2 + t - 1 + g) % 12


def test_moc_ngay_nhuan_that_trong_lich():
    """Ghim lịch: ví dụ của sách đúng là tháng nhuận theo sxtwl, để test không dựa vào giả định."""
    import sxtwl
    d = sxtwl.fromSolar(1976, 10, 10)
    assert d.isLunarLeap() and (d.getLunarMonth(), d.getLunarDay()) == (8, 17)
    assert datetime.date(1976, 10, 10).weekday() == 6
