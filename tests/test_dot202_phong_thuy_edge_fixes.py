"""Kiểm thử Đợt 202: chuẩn hóa NFD/khoảng trắng/'Tị' ở Hạc Thần & gói 360.0->0.0 ở La bàn 24 sơn."""

from __future__ import annotations

import unicodedata

import pytest

from engine.phong_thuy.hac_than import JIAZI_60_VI, JIAZI_60_ZH, lookup_hac_than
from engine.phong_thuy.la_ban_24_son import la_ban_lookup, quai_from_azimuth


def test_lookup_hac_than_all_60_plus_nfd_spaces_ti_variant() -> None:
    """Nhận trọn 60/60 Hoa Giáp cả chữ Việt/Hán, NFD, khoảng trắng thừa, chữ thường và 'Tị'."""
    for vi, zh in zip(JIAZI_60_VI, JIAZI_60_ZH):
        e_vi = lookup_hac_than(vi)
        e_zh = lookup_hac_than(zh)
        assert e_vi == e_zh
        assert lookup_hac_than(unicodedata.normalize("NFD", vi)) == e_vi
        assert lookup_hac_than(f"  {vi.replace(' ', '   ').lower()}  ") == e_vi

    assert lookup_hac_than("Ất Tị") == lookup_hac_than("Ất Tỵ")
    assert lookup_hac_than("Kỷ   tị") == lookup_hac_than("Kỷ Tỵ")
    assert lookup_hac_than(unicodedata.normalize("NFD", "Đinh Tị")) == lookup_hac_than("Đinh Tỵ")

    with pytest.raises(ValueError):
        lookup_hac_than("Giáp Tị")
    with pytest.raises(ValueError):
        lookup_hac_than("Giáp Sửu")
    with pytest.raises(ValueError):
        lookup_hac_than("")


def test_la_ban_lookup_wraps_360_to_zero_and_matches_quai() -> None:
    """Giữ mọi trường góc trong [0.0, 360.0) ở biên 359.999/-0.001 và khớp quai_from_azimuth."""
    for deg in (359.999, 359.996, -0.001, -0.004, 360.0, 0.0):
        r = la_ban_lookup(deg)
        assert 0.0 <= r["input_deg"] < 360.0
        assert 0.0 <= r["true_north_deg"] < 360.0
        assert 0.0 <= r["toa"]["deg"] < 360.0
        assert r["son"] == "Tý"
        assert r["input_deg"] == 0.0
        assert r["true_north_deg"] == 0.0
        assert r["toa"]["deg"] == 180.0

    # Toàn bộ 360 độ nguyên khớp quai_from_azimuth & giữ toa cách đúng 180°
    for deg in range(360):
        r = la_ban_lookup(float(deg))
        assert r["quai"] == quai_from_azimuth(float(deg))
        assert r["toa"]["deg"] == float((deg + 180) % 360)

    # Kiểm độ lệch từ quanh 0°: 0.5° với lệch -1.5° -> 359.0° (không phải -1.0° hay 360.0°)
    r_decl = la_ban_lookup(0.5, magnetic_declination_deg=-1.5)
    assert r_decl["true_north_deg"] == 359.0
    assert r_decl["son"] == "Tý"
    assert r_decl["toa"]["deg"] == 179.0
