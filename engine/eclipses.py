"""Eclipses Engine.

Finds solar and lunar eclipses across a lifespan and identifies which
ones "activate" the natal chart by falling within orb of a natal point.

A solar eclipse occurs when the Moon's ecliptic latitude is small at
New Moon. A lunar eclipse occurs when the Moon's latitude is small at
Full Moon. We use latitude thresholds rather than computing nodes, which
captures every eclipse including partials.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone

import numpy as np
from skyfield.framelib import ecliptic_frame

from engine.sky import (
    BODY_EPHEMERIS_KEYS,
    _ascendant_midheaven,
    _ecliptic_longitude,
    _load_ephemeris,
    _longitude_to_sign,
)  # noqa: F401  (ecliptic_frame imported via skyfield)


SOLAR_ECLIPSE_LAT_THRESHOLD = 1.5
LUNAR_ECLIPSE_LAT_THRESHOLD = 1.0
ACTIVATION_ORB_MAJOR = 3.0
ACTIVATION_ORB_MEDIUM = 6.0

NATAL_PERSONAL_POINTS = ("sun", "moon", "mercury", "venus", "mars")


@dataclass
class EclipseActivation:
    natal_point: str
    orb_deg: float
    importance: str  # "major" | "medium"


@dataclass
class Eclipse:
    date_utc: str
    age_years: float
    eclipse_type: str  # "solar" | "lunar"
    eclipse_subtype: str  # "total"|"annular"|"partial" (solar) ; "total"|"partial"|"penumbral" (lunar)
    eclipse_longitude: float
    eclipse_sign: str
    eclipse_sign_degree: float
    moon_latitude: float
    activations: list[EclipseActivation]
    importance: str  # "major" if any major activation else "medium" if any medium else "minor"

    def to_dict(self) -> dict:
        d = asdict(self)
        d["activations"] = [asdict(a) for a in self.activations]
        return d


def _signed_diff(a: float, b: float) -> float:
    return (a - b + 540.0) % 360.0 - 180.0


def _bulk_sun_moon_lon_lat(
    eph,
    ts,
    birth_dt: datetime,
    sample_count: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute daily apparent ecliptic longitudes/latitudes for Sun and Moon in one vectorized pass."""
    day_offsets = np.arange(sample_count, dtype=float)
    times = ts.utc(
        birth_dt.year,
        birth_dt.month,
        birth_dt.day + day_offsets,
        birth_dt.hour,
        birth_dt.minute,
        birth_dt.second + birth_dt.microsecond / 1_000_000.0,
    )
    earth_at = eph["earth"].at(times)
    _, sun_lon, _ = earth_at.observe(eph[BODY_EPHEMERIS_KEYS["sun"]]).apparent().frame_latlon(ecliptic_frame)
    moon_lat, moon_lon, _ = earth_at.observe(eph[BODY_EPHEMERIS_KEYS["moon"]]).apparent().frame_latlon(ecliptic_frame)
    return (
        np.mod(sun_lon.degrees, 360.0),
        np.mod(moon_lon.degrees, 360.0),
        moon_lat.degrees,
    )


def _classify_solar_subtype(abs_lat: float) -> str:
    if abs_lat < 0.45:
        return "total_or_annular"
    return "partial"


def _classify_lunar_subtype(abs_lat: float) -> str:
    if abs_lat < 0.4:
        return "total"
    if abs_lat < 0.7:
        return "partial"
    return "penumbral"


def _activations_for_eclipse(eclipse_lon: float, natal_lons: dict[str, float]) -> tuple[list[EclipseActivation], str]:
    luminaries = {"sun", "moon", "ascendant", "midheaven"}
    activations: list[EclipseActivation] = []
    overall = "minor"
    for name, n_lon in natal_lons.items():
        orb = abs(_signed_diff(eclipse_lon, n_lon))
        if orb <= ACTIVATION_ORB_MAJOR and name in luminaries:
            activations.append(EclipseActivation(name, round(orb, 3), "major"))
            overall = "major"
        elif orb <= ACTIVATION_ORB_MEDIUM:
            importance = "medium" if name in luminaries else "minor"
            activations.append(EclipseActivation(name, round(orb, 3), importance))
            if overall == "minor" and importance == "medium":
                overall = "medium"
    activations.sort(key=lambda a: a.orb_deg)
    return activations, overall


def compute_eclipses(
    birth_dt: datetime,
    lat: float | None = None,
    lon: float | None = None,
    span_years: int = 90,
    only_activated: bool = True,
) -> list[Eclipse]:
    if birth_dt.tzinfo is None:
        birth_dt = birth_dt.replace(tzinfo=timezone.utc)
    else:
        birth_dt = birth_dt.astimezone(timezone.utc)

    if span_years < 0:
        return []

    eph, ts = _load_ephemeris()

    natal_t = ts.from_datetime(birth_dt)
    natal_lons: dict[str, float] = {}
    for name in NATAL_PERSONAL_POINTS:
        natal_lons[name], _ = _ecliptic_longitude(eph, BODY_EPHEMERIS_KEYS[name], natal_t)
    if lat is not None and lon is not None:
        asc, mc = _ascendant_midheaven(eph, ts, birth_dt, lat, lon)
        natal_lons["ascendant"] = asc.ecliptic_longitude
        natal_lons["midheaven"] = mc.ecliptic_longitude

    sample_count = int(timedelta(days=365.25 * span_years) // timedelta(days=1)) + 1
    if sample_count < 2:
        return []

    sun_lons, moon_lons, moon_lats = _bulk_sun_moon_lon_lat(eph, ts, birth_dt, sample_count)
    phases = np.mod(moon_lons - sun_lons, 360.0)
    prev_phases = phases[:-1]
    cur_phases = phases[1:]
    # New Moon detection: phase wraps from > 270 down through 360 to < 90.
    new_moon_mask = (prev_phases > 270.0) & (cur_phases < 90.0)
    # Full Moon detection: phase crosses 180 going up.
    full_moon_mask = (prev_phases < 180.0) & (cur_phases >= 180.0)
    candidate_indices = np.flatnonzero(new_moon_mask | full_moon_mask)

    eclipses: list[Eclipse] = []

    for idx in candidate_indices:
        k = int(idx)
        i = k + 1
        prev_p = float(phases[k])
        cur_p = float(phases[i])
        new_moon = bool(new_moon_mask[k])

        # Linear interpolate the exact crossing within the 1-day window.
        if new_moon:
            unwrapped_prev = prev_p - 360.0  # so it's negative, near 0
            target = 0.0
            frac = (target - unwrapped_prev) / (cur_p - unwrapped_prev) if cur_p != unwrapped_prev else 0.0
        else:
            target = 180.0
            frac = (target - prev_p) / (cur_p - prev_p) if cur_p != prev_p else 0.0
        frac = max(0.0, min(1.0, frac))
        exact = birth_dt + timedelta(days=k + frac)

        # Interpolate moon longitude/latitude at that fraction (handle wrap for lon).
        prev_moon_lon = float(moon_lons[k])
        cur_moon_lon = float(moon_lons[i])
        if cur_moon_lon < prev_moon_lon - 180.0:
            cur_moon_lon += 360.0
        moon_lon_at = (prev_moon_lon + (cur_moon_lon - prev_moon_lon) * frac) % 360.0
        prev_moon_lat = float(moon_lats[k])
        moon_lat_at = prev_moon_lat + (float(moon_lats[i]) - prev_moon_lat) * frac

        abs_lat = abs(moon_lat_at)
        if new_moon and abs_lat > SOLAR_ECLIPSE_LAT_THRESHOLD:
            continue
        if not new_moon and abs_lat > LUNAR_ECLIPSE_LAT_THRESHOLD:
            continue

        eclipse_lon = moon_lon_at  # at conjunction/opposition, moon's longitude is the eclipse longitude
        sign, sign_deg = _longitude_to_sign(eclipse_lon)
        activations, overall_importance = _activations_for_eclipse(eclipse_lon, natal_lons)

        if only_activated and not activations:
            continue

        age = (exact - birth_dt).total_seconds() / (365.25 * 86400.0)
        eclipses.append(
            Eclipse(
                date_utc=exact.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
                age_years=round(age, 3),
                eclipse_type="solar" if new_moon else "lunar",
                eclipse_subtype=_classify_solar_subtype(abs_lat) if new_moon else _classify_lunar_subtype(abs_lat),
                eclipse_longitude=round(eclipse_lon, 4),
                eclipse_sign=sign,
                eclipse_sign_degree=round(sign_deg, 3),
                moon_latitude=round(moon_lat_at, 4),
                activations=activations,
                importance=overall_importance,
            )
        )

    eclipses.sort(key=lambda e: e.age_years)
    return eclipses
