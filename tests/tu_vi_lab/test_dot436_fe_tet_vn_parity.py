"""Kiểm thử Đợt 436: đối chứng 146/146 mốc Tết VN (1900..2045) trong `namAmLich.js` với `solar_to_lunar`."""
from __future__ import annotations

import re
from datetime import date, timedelta
from pathlib import Path

from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

ROOT = Path(__file__).resolve().parents[2]
JS_PATH = ROOT / "client/webapp/src/lib/namAmLich.js"


def test_fe_tet_vn_dates_match_backend_solar_to_lunar() -> None:
    src = JS_PATH.read_text(encoding="utf-8")
    pairs = {int(y): d for y, d in re.findall(r"(\d{4}):\s*\"(\d{4}-\d{2}-\d{2})\"", src)}
    assert len(pairs) == 146
    assert set(pairs) == set(range(1900, 2046))
    for yr, iso in sorted(pairs.items()):
        y, m, d = (int(x) for x in iso.split("-"))
        lun_tet = solar_to_lunar(SolarDateTime(year=y, month=m, day=d, hour=12, minute=0))
        assert (lun_tet.lunar_year, lun_tet.lunar_month, lun_tet.lunar_day, lun_tet.is_leap_month) == (
            yr, 1, 1, False
        ), f"Mismatch at {yr}: {iso} -> {lun_tet}"
        prev = date(y, m, d) - timedelta(days=1)
        lun_prev = solar_to_lunar(SolarDateTime(year=prev.year, month=prev.month, day=prev.day, hour=12, minute=0))
        assert lun_prev.lunar_year == yr - 1, f"Day before Tết {yr} wrong: {prev} -> {lun_prev}"
        # 23:00 đêm áp Tết (早子時) phải sang năm âm `yr`, khớp `nam_am_lich_hien_tai()`
        lun_zi = solar_to_lunar(SolarDateTime(year=prev.year, month=prev.month, day=prev.day, hour=23, minute=0))
        assert lun_zi.lunar_year == yr, f"Early Zi 23:00 before Tết {yr} wrong: {prev} -> {lun_zi}"
