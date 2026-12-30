"""TDD: engine.tu_vi.luu_nguyet — NHỊP THÁNG (lưu nguyệt) đa-năm.

La bàn chú-ý: qua nhiều năm, MỖI THÁNG âm lịch, Tứ Hóa của tháng rơi vào cung
chức nào của đương số. KHÔNG phải bói — chỉ là cung nào được cấu trúc rọi sáng.

Neo vào lá số founder (1988-06-05 23:30 +07, Hà Nội):
- Mệnh tại Tỵ; Thiên Đồng natal ở Tuất = Nô Bộc.
- 2026 (Bính), tháng 7 (can Bính) → Lộc = Thiên Đồng → Tuất → Nô Bộc (mốc vàng).
"""
from datetime import datetime, timedelta, timezone

import pytest

from engine.tu_vi.luu_nguyet import luu_nguyet_rhythm

VN = timezone(timedelta(hours=7))
FOUNDER = datetime(1988, 6, 5, 23, 30, tzinfo=VN)
LAT, LON = 21.03, 105.85


def _founder(year_start: int, year_end: int) -> dict:
    return luu_nguyet_rhythm(FOUNDER, LAT, LON, year_start, year_end)


def test_founder_menh_ty():
    """Lá số gốc của founder: Mệnh tại Tỵ."""
    out = _founder(2026, 2026)
    assert out["natal"]["menh_chi"] == "Tỵ"


def test_2026_thang7_loc_no_boc():
    """Mốc vàng: 2026 (Bính), tháng 7 (can Bính) → Lộc = Thiên Đồng @ Tuất = Nô Bộc."""
    out = _founder(2026, 2026)
    year = next(y for y in out["years"] if y["year"] == 2026)
    assert year["year_stem"] == "Bính"
    m7 = next(m for m in year["months"] if m["month"] == 7)
    loc = m7["hoa"]["Lộc"]
    assert loc["star"] == "Thiên Đồng"
    assert loc["branch"] == "Tuất"
    assert loc["palace"] == "Nô Bộc"


def test_cyclic_month11_equals_month1():
    """Can tháng lặp sau 10 → hoa tháng 11 == hoa tháng 1 (cùng năm)."""
    out = _founder(2026, 2026)
    year = out["years"][0]
    m1 = next(m for m in year["months"] if m["month"] == 1)
    m11 = next(m for m in year["months"] if m["month"] == 11)
    assert m1["hoa"] == m11["hoa"]


def test_multiyear_length():
    """year_start=2026, year_end=2030 → 5 năm, mỗi năm 12 tháng."""
    out = luu_nguyet_rhythm(FOUNDER, LAT, LON, 2026, 2030)
    assert len(out["years"]) == 5
    for y in out["years"]:
        assert len(y["months"]) == 12


def test_requires_tzinfo():
    """birth_local không có tzinfo → raise."""
    naive = datetime(1988, 6, 5, 23, 30)
    with pytest.raises(ValueError):
        luu_nguyet_rhythm(naive, LAT, LON, 2026, 2026)


def test_span_too_large_raises():
    """year_end - year_start > 30 → raise ValueError."""
    with pytest.raises(ValueError):
        luu_nguyet_rhythm(FOUNDER, LAT, LON, 2000, 2031)


def test_tu_vi_routes_validate_tz_and_year_return_422():
    """Đảm bảo các tham số biên ở /luu-nguyet, /dau-quan, /q4/cdk/eval-cach-cuc trả 422 thay vì 500."""
    from pathlib import Path
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    for params in (
        {"at": "1990-05-15T10:00:00", "tz_hours": 24},
        {"at": "1990-05-15T10:00:00", "tz_hours": -13},
        {"at": "1990-05-15T10:00:00", "tz_hours": "nan"},
        {"at": "1990-05-15T10:00:00", "tz_hours": "inf"},
        {"at": "1990-05-15T10:00:00", "year_start": 2030, "year_end": 2026},
        {"at": "1990-05-15T10:00:00", "year_start": 2000, "year_end": 2031},
        {"at": "1990-05-15T10:00:00", "year_start": 1800, "year_end": 1801},
        {"at": "1990-05-15T10:00:00", "year_start": 2149, "year_end": 2150},
    ):
        r = client.get("/api/tu-vi/luu-nguyet", params=params)
        assert r.status_code == 422, (params, r.status_code, r.text)

    for path in ("/api/tu-vi/dau-quan", "/api/tu-vi/q4/cdk/eval-cach-cuc"):
        for bad_tz in ("Invalid/Zone", "", "   ", "a" * 500):
            r = client.post(
                path,
                json={
                    "birth_datetime_local": "1990-05-15T10:00:00",
                    "gender": "nam",
                    "timezone": bad_tz,
                },
            )
            assert r.status_code == 422, (path, bad_tz[:20], r.status_code, r.text)

    for bad_year in (0, 1800, 9999):
        r = client.post(
            "/api/tu-vi/dau-quan",
            json={
                "birth_datetime_local": "1990-05-15T10:00:00",
                "gender": "nam",
                "timezone": "Asia/Ho_Chi_Minh",
                "luu_nguyet_year": bad_year,
            },
        )
        assert r.status_code == 422, (bad_year, r.status_code, r.text)

    panel = Path(__file__).resolve().parents[1] / "client/webapp/src/components/GiaDaoPanel.vue"
    assert "kẻ dưới" not in panel.read_text(encoding="utf-8").lower()
