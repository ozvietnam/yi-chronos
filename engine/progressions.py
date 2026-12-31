"""Secondary Progressions Engine.

Symbolic technique: 1 day after birth = 1 year of life.

For age N years, the "progressed chart" is the actual sky on day N
after birth. Progressed Sun moves ~1°/year; progressed Moon ~13°/year.
The Moon's progressed sign changes every ~2.5 years and is the primary
emotional/inner-state arc Western astrology reads from this technique.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone

from engine.sky import (
    BODY_EPHEMERIS_KEYS,
    SkyChart,
    _ecliptic_longitude,
    _load_ephemeris,
    _longitude_to_sign,
    calculate_sky_chart,
)


def _progressed_dt(birth_dt: datetime, age_years: float) -> datetime:
    return birth_dt + timedelta(days=age_years)


def compute_progressed_chart(
    birth_dt: datetime,
    at_age_years: float,
    lat: float | None = None,
    lon: float | None = None,
) -> SkyChart:
    """Return the progressed chart at given age (1 day = 1 year)."""
    if birth_dt.tzinfo is None:
        birth_dt = birth_dt.replace(tzinfo=timezone.utc)
    else:
        birth_dt = birth_dt.astimezone(timezone.utc)
    return calculate_sky_chart(_progressed_dt(birth_dt, at_age_years), lat=lat, lon=lon)


@dataclass
class ProgressedMoonPhase:
    age_start: float
    age_end: float | None
    sign: str
    date_start_utc: str
    date_end_utc: str | None

    def to_dict(self) -> dict:
        return asdict(self)


def compute_progressed_moon_timeline(birth_dt: datetime, span_years: int = 90) -> list[ProgressedMoonPhase]:
    """Track the progressed Moon's sign across the lifespan."""
    if birth_dt.tzinfo is None:
        birth_dt = birth_dt.replace(tzinfo=timezone.utc)
    else:
        birth_dt = birth_dt.astimezone(timezone.utc)

    eph, ts = _load_ephemeris()
    moon_key = BODY_EPHEMERIS_KEYS["moon"]

    # Lấy mẫu toàn bộ lưới tuổi bằng MỘT lần tính vectơ Skyfield (nhanh hơn ~50–100x so với vòng lặp đơn).
    age_step = 0.083  # ~1 month of life sampling
    ages: list[float] = [0.0]
    age = 0.0
    while age < span_years:
        age = age + age_step
        ages.append(age)

    sample_dts = [_progressed_dt(birth_dt, a) for a in ages]
    sample_lons, _ = _ecliptic_longitude(eph, moon_key, ts.from_datetimes(sample_dts))
    sample_signs = [_longitude_to_sign(float(lon))[0] for lon in sample_lons]

    # Xác định toàn bộ các khoảng (lo, hi) có đổi cung rồi chia đôi song song theo vectơ (30 vòng).
    crossing_indices: list[int] = []
    cur_sign = sample_signs[0]
    for i in range(1, len(ages)):
        if sample_signs[i] != cur_sign:
            crossing_indices.append(i)
            cur_sign = sample_signs[i]

    cross_ages: list[float] = []
    if crossing_indices:
        los = [ages[i - 1] for i in crossing_indices]
        his = [ages[i] for i in crossing_indices]
        prev_signs = [sample_signs[i - 1] for i in crossing_indices]
        for _ in range(30):
            mids = [(lo + hi) / 2 for lo, hi in zip(los, his)]
            mid_dts = [_progressed_dt(birth_dt, m) for m in mids]
            mid_lons, _ = _ecliptic_longitude(eph, moon_key, ts.from_datetimes(mid_dts))
            for k, lon in enumerate(mid_lons):
                if _longitude_to_sign(float(lon))[0] == prev_signs[k]:
                    los[k] = mids[k]
                else:
                    his[k] = mids[k]
        cross_ages = [(lo + hi) / 2 for lo, hi in zip(los, his)]

    phases: list[ProgressedMoonPhase] = []
    cur_sign = sample_signs[0]
    phase_start_age = 0.0
    for idx, cross_age in zip(crossing_indices, cross_ages):
        life_date = birth_dt + timedelta(days=365.2422 * cross_age)
        phase_end_iso = life_date.replace(microsecond=0).isoformat().replace("+00:00", "Z")
        phase_start_iso = (birth_dt + timedelta(days=365.2422 * phase_start_age)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        phases.append(
            ProgressedMoonPhase(
                age_start=round(phase_start_age, 3),
                age_end=round(cross_age, 3),
                sign=cur_sign,
                date_start_utc=phase_start_iso,
                date_end_utc=phase_end_iso,
            )
        )
        phase_start_age = cross_age
        cur_sign = sample_signs[idx]

    # Final open-ended phase.
    phase_start_iso = (birth_dt + timedelta(days=365.2422 * phase_start_age)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    phases.append(
        ProgressedMoonPhase(
            age_start=round(phase_start_age, 3),
            age_end=None,
            sign=cur_sign,
            date_start_utc=phase_start_iso,
            date_end_utc=None,
        )
    )
    return phases
