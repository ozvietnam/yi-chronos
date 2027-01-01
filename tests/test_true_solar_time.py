"""Tests for true-solar-time correction (Y4 / issue #35)."""
from __future__ import annotations

from datetime import datetime, timedelta

from core.true_solar_time import (
    adjust_datetime,
    gio_mat_troi,
    province_longitude,
    province_mien,
    resolve_longitude,
    solar_offset_minutes,
)
from engine.bat_tu import cast_bat_tu


def test_province_lookup_accent_insensitive():
    assert province_longitude("Lạng Sơn") == province_longitude("lang son")
    assert province_longitude("Hà Nội") is not None
    assert province_longitude("không-tồn-tại") is None


def test_resolve_longitude_exact_wins_over_province():
    assert resolve_longitude(birth_longitude=106.76, birth_province="Hà Nội") == 106.76
    assert resolve_longitude(birth_province="Hà Nội") == province_longitude("Hà Nội")
    assert resolve_longitude() is None
    assert resolve_longitude(birth_longitude=999) is None  # out of range → None


def test_offset_sign_east_positive_west_negative():
    dt = datetime(1988, 6, 5, 12, 0)
    assert solar_offset_minutes(110.0, dt) > 0   # east of 105°E → solar ahead
    assert solar_offset_minutes(103.0, dt) < 0   # west of 105°E → solar behind


def test_adjust_none_is_unchanged():
    assert adjust_datetime("1988-06-05T22:55:00", None) == "1988-06-05T22:55:00"


def test_adjust_crosses_hour_boundary():
    # Far-east province in June (~+10 min) pushes 22:55 past 23:00.
    out = adjust_datetime("1988-06-05T22:55:00", 107.08)
    assert out > "1988-06-05T23:00:00"


def test_cast_bat_tu_backward_compatible():
    """No birth_longitude → identical to the civil-time chart."""
    a = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh", gender="nam")
    b = cast_bat_tu(birth_datetime_local="1988-06-05T23:30", timezone="Asia/Ho_Chi_Minh",
                    gender="nam", birth_longitude=None)
    assert a["tu_tru"]["pillars"] == b["tu_tru"]["pillars"]
    # Founder day master stays Nhâm (the corrected baseline).
    assert a["tu_tru"]["day_master"]["stem"] == "Nhâm"


def test_cast_bat_tu_true_solar_shifts_boundary_hour():
    """A near-boundary birth in a far-east province shifts the Hour pillar."""
    civil = cast_bat_tu(birth_datetime_local="1988-06-05T22:55",
                        timezone="Asia/Ho_Chi_Minh", gender="nam")
    solar = cast_bat_tu(birth_datetime_local="1988-06-05T22:55",
                        timezone="Asia/Ho_Chi_Minh", gender="nam", birth_longitude=107.08)
    assert civil["tu_tru"]["pillars"]["hour"] != solar["tu_tru"]["pillars"]["hour"]


# ── 1943–1975: đồng hồ chạy sớm, kinh tuyến gốc không còn là 105° Đông (ADR-0033) ──

def test_mien_theo_tinh():
    assert province_mien("Sài Gòn") == "nam" and province_mien("Huế") == "nam" and province_mien("Cà Mau") == "nam"
    assert province_mien("Hà Nội") == "bac" and province_mien("Quảng Bình") == "bac"
    assert province_mien("Quảng Trị") is None      # vĩ tuyến 17 cắt đôi tỉnh này: không đoán
    assert province_mien("Tỉnh Quảng Trị") is None and province_longitude("Tỉnh Quảng Trị") == 107.19
    assert province_mien(None) is None and province_mien("không-tồn-tại") is None


def test_province_admin_prefix_and_hyphen_normalization():
    for name in ("TP. Hồ Chí Minh", "TP Hồ Chí Minh", "TP.HCM", "TP HCM", "HCM", "Ho\u0302\u0300 Chi\u0301 Minh"):
        assert province_longitude(name) == 106.70, name
        assert province_mien(name) == "nam", name
    for name in ("Bà Rịa - Vũng Tàu", "Bà Rịa–Vũng Tàu"):
        assert province_longitude(name) == 107.08, name
        assert province_mien(name) == "nam", name
    assert province_longitude("Thừa Thiên - Huế") == 107.58 and province_mien("Thừa Thiên - Huế") == "nam"
    assert province_longitude("Thành phố Đà Nẵng") == 108.22 and province_mien("Thành phố Đà Nẵng") == "nam"
    assert province_longitude("TP. Đà Nẵng") == 108.22 and province_mien("TP. Đà Nẵng") == "nam"
    assert province_longitude("Tỉnh Phú Yên") == 109.30 and province_mien("Tỉnh Phú Yên") == "nam"
    assert province_longitude("TP. Cần Thơ") == 105.78 and province_mien("TP. Cần Thơ") == "nam"
    assert province_longitude("TP. Hải Phòng") == 106.69 and province_mien("TP. Hải Phòng") == "bac"
    assert province_longitude("TP. Hà Nội") == 105.85 and province_mien("TP. Hà Nội") == "bac"
    for bad in ("TP. Tokyo", "Tỉnh ", "TP.", "---"):
        assert province_longitude(bad) is None, bad
        assert province_mien(bad) is None, bad
    # Ký tự khoảng trắng/gạch nối Unicode khi sao chép từ Word/PDF/Zalo
    for name, expected_lon, expected_mien in (
        ("Thành phố\u00a0Đà Nẵng", 108.22, "nam"),
        ("TP\u200b.\u00a0Hồ Chí Minh", 106.70, "nam"),
        ("Bà Rịa\u2011Vũng Tàu", 107.08, "nam"),
        ("Bà Rịa\u2012Vũng Tàu", 107.08, "nam"),
        ("Bà Rịa—Vũng Tàu", 107.08, "nam"),
        ("Bà Rịa\u2212Vũng Tàu", 107.08, "nam"),
        ("TP/Đà Nẵng", 108.22, "nam"),
        ("TP, Hà Nội", 105.85, "bac"),
        ("Tỉnh-Quảng-Trị", 107.19, None),
        ("Hồ\uff0eChí Minh", 106.70, "nam"),
    ):
        assert province_longitude(name) == expected_lon, repr(name)
        assert province_mien(name) == expected_mien, repr(name)
    # Đảm bảo ADR-0040 chạy đúng với tên hành chính đầy đủ & viết tắt
    assert gio_mat_troi("1965-05-15T10:30", birth_province="TP. Hồ Chí Minh").startswith("1965-05-15T09:")
    assert gio_mat_troi("1965-05-15T10:30", birth_province="TP.HCM").startswith("1965-05-15T09:")


def test_sai_gon_1970_dong_ho_som_mot_gio():
    """Sài Gòn 15/6/1970, đồng hồ chỉ 7:30 (giờ +8). Giờ mặt trời thật = 7:30 − 60 phút + 6,8 phút (kinh độ) + chênh
    thời sai; phép cũ quên 60 phút nên ra giờ Thìn, đúng phải là giờ Mão."""
    ra = datetime.fromisoformat(gio_mat_troi("1970-06-15T07:30:00", birth_province="Sài Gòn")).replace(tzinfo=None)
    assert datetime(1970, 6, 15, 6, 25) <= ra <= datetime(1970, 6, 15, 6, 50)
    cu = datetime.fromisoformat(gio_mat_troi("1990-06-15T07:30:00", birth_province="Sài Gòn"))
    assert (ra - datetime(1970, 6, 15)) - (cu - datetime(1990, 6, 15)) == timedelta(hours=-1)   # cùng ngày trong năm, chỉ khác đúng một giờ


def test_ha_noi_1970_khong_doi():
    ra = gio_mat_troi("1970-06-15T07:30:00", birth_province="Hà Nội")
    assert ra[:19] == gio_mat_troi("1990-06-15T07:30:00", birth_province="Hà Nội").replace("1990", "1970")
    assert datetime.fromisoformat(ra).hour == 7


def test_chua_biet_mien_thi_giu_nguyen_nhu_truoc():
    """1960–1975 hai miền khác nhau: chỉ có kinh độ thì không biết miền, không được tự lùi một giờ."""
    assert datetime.fromisoformat(gio_mat_troi("1970-06-15T07:30:00", birth_longitude=106.7)).hour == 7


def test_khach_da_noi_mien_thi_theo_loi_khach():
    assert datetime.fromisoformat(gio_mat_troi("1970-06-15T07:30:00", "Etc/GMT-8", birth_longitude=106.7)).hour == 6
    assert datetime.fromisoformat(gio_mat_troi("1970-06-15T07:30:00", "Etc/GMT-8", birth_province="Hà Nội")).hour == 6


def test_1944_ca_nuoc_som_mot_gio_thi_lui_du_khong_biet_mien():
    assert datetime.fromisoformat(gio_mat_troi("1944-06-15T07:30:00", birth_longitude=105.0)).hour == 6
    assert datetime.fromisoformat(gio_mat_troi("1945-06-15T07:30:00", birth_longitude=105.0)).hour == 5     # giờ Nhật, sớm hai giờ


def test_sau_1975_va_truoc_1943_y_nhu_cu():
    for nam in (1930, 1942, 1976, 1988, 2020):
        dt = datetime(nam, 6, 5, 22, 55)
        cho = dt + timedelta(minutes=round(solar_offset_minutes(107.08, dt)))
        assert gio_mat_troi(dt.isoformat(), birth_longitude=107.08) == cho.isoformat()


def test_tu_vi_va_bat_tu_cung_mot_gio_cho_nguoi_sai_gon_1970():
    """Hai lá của cùng một người phải lùi đồng hồ như nhau: Tử Vi và Bát Tự đều ra giờ Mão, không lá nào ở lại giờ Thìn."""
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    lon, mien = province_longitude("Sài Gòn"), province_mien("Sài Gòn")
    tu_vi = cast_la_so_from_birth(birth_datetime_local="1970-06-15T07:30", gender="nam", birth_province="Sài Gòn")
    bat_tu = cast_bat_tu(birth_datetime_local="1970-06-15T07:30:00", gender="nam", birth_longitude=lon, birth_mien=mien)
    assert tu_vi["hour_branch"] == "Mão"
    assert bat_tu["tu_tru"]["pillars"]["hour"]["branch"] == "Mão"
    # không gửi tỉnh sinh, chưa nói miền thì y như trước: vẫn theo giờ đồng hồ
    assert cast_la_so_from_birth(birth_datetime_local="1970-06-15T07:30", gender="nam")["hour_branch"] == "Thìn"


def test_gio_mat_troi_honors_foreign_timezone_std_meridian():
    """Đợt 364: múi giờ ngoài VN kèm kinh độ phải neo theo kinh tuyến chuẩn của múi đó, không neo nhầm 105°E."""
    # Tokyo (135°E) + kinh độ Tokyo 139.69°E → +18.76m kinh độ - 4.7m EoT ≈ +14m → 11:04 (Ngọ), không phải 13:04 (Mùi)
    tokyo = gio_mat_troi("1990-08-14T10:50", "Asia/Tokyo", birth_longitude=139.69)
    assert tokyo.startswith("1990-08-14T11:0"), tokyo
    # Etc/GMT-8 ngoài giai đoạn lịch sử VN (120°E) + 109.3°E → 10:02 (Tỵ), không phải 11:03 (Ngọ)
    gmt8 = gio_mat_troi("1990-08-14T10:50", "Etc/GMT-8", birth_longitude=109.3)
    assert gmt8.startswith("1990-08-14T10:0"), gmt8
    # International Date Line: Pacific/Auckland mùa hè (UTC+13 = 195°E / -165°E) + 174.76°E → delta = -20.24° (~ -81m)
    auck = datetime.fromisoformat(gio_mat_troi("2020-01-15T10:00", "Pacific/Auckland", birth_longitude=174.76))
    assert datetime(2020, 1, 15, 8, 25) <= auck <= datetime(2020, 1, 15, 8, 40), auck
    # VN và ADR-0040 giữ nguyên tuyệt đối
    assert gio_mat_troi("1990-08-14T10:50", "Asia/Ho_Chi_Minh", birth_longitude=109.3).startswith("1990-08-14T11:03")
    assert gio_mat_troi("1970-06-15T07:30", "Etc/GMT-8", birth_longitude=106.7).startswith("1970-06-15T06:37")
    # Khớp đầu cuối với holistic_verifier trên Tokyo + 139.69°E
    from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth
    hv = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:50", gender="nam", timezone="Asia/Tokyo", birth_longitude=139.69
    )
    assert hv["gio_mat_troi_that"]["solar_hour_branch"] == "Ngọ"
    assert hv["gio_mat_troi_that"]["std_meridian_deg"] == 135.0
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    ls = cast_la_so_from_birth(
        birth_datetime_local="1990-08-14T10:50", gender="nam", timezone="Asia/Tokyo", birth_longitude=139.69
    )
    assert ls["hour_branch"] == "Ngọ"
    # Chuỗi có offset tường minh (Z / +09:00 / +07:00) phải ưu tiên offset của chính chuỗi thay vì tz_low
    assert gio_mat_troi("1990-08-14T02:50Z", "Etc/GMT-8", birth_longitude=109.3) == "1990-08-14T10:03:00+00:00"
    assert gio_mat_troi("1990-08-14T03:50Z", "Asia/Ho_Chi_Minh", birth_longitude=106.7) == "1990-08-14T10:53:00+00:00"
    assert gio_mat_troi("1990-08-14T11:50+09:00", "Etc/GMT-8", birth_longitude=109.3) == "1990-08-14T10:03:00+09:00"
    assert gio_mat_troi("1990-08-14T10:50+07:00", "Asia/Tokyo", birth_longitude=139.69) == "1990-08-14T13:04:00+07:00"
