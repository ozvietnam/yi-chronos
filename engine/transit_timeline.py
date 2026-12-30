"""Transit Timeline Engine.

Computes when slow transiting planets (Jupiter, Saturn, Uranus, Neptune, Pluto)
form major aspects (conjunction, sextile, square, trine, opposition) with
natal personal points (Sun, Moon, Mercury, Venus, Mars, plus Ascendant/MC if
location is supplied).

Uses skyfield bulk ephemeris evaluation for performance.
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
)


NATAL_PERSONAL_POINTS = ("sun", "moon", "mercury", "venus", "mars")
TRANSIT_SLOW_BODIES = ("jupiter", "saturn", "uranus", "neptune", "pluto")
TRANSIT_ASPECTS = (
    ("conjunction", 0.0),
    ("sextile", 60.0),
    ("square", 90.0),
    ("trine", 120.0),
    ("opposition", 180.0),
)
HARD_ASPECTS = {"conjunction", "square", "opposition"}


@dataclass
class TransitHit:
    date_utc: str
    age_years: float
    transit_body: str
    natal_point: str
    aspect_type: str
    aspect_angle: float
    transit_sign: str
    transit_degree: float
    importance: str  # "major" | "medium" | "minor"

    def to_dict(self) -> dict:
        return asdict(self)


def _signed_diff(a: float, b: float) -> float:
    return (a - b + 540.0) % 360.0 - 180.0


def _signed_diff_vec(a: np.ndarray, b: float | np.ndarray) -> np.ndarray:
    return (a - b + 540.0) % 360.0 - 180.0


def _bulk_longitudes(earth_at, body) -> np.ndarray:
    """Vectorized geocentric apparent ecliptic longitudes (degrees)."""
    _lat, lon, _dist = earth_at.observe(body).apparent().frame_latlon(ecliptic_frame)
    return np.atleast_1d(lon.degrees % 360.0)


def _bisect_aspects_vec(
    earth,
    ts,
    body,
    targets: np.ndarray,
    lo_dts: list[datetime],
    hi_dts: list[datetime],
    max_iter: int = 40,
) -> tuple[list[datetime], np.ndarray]:
    """Vectorized bisection matching scalar _bisect_aspect to the microsecond."""
    n = len(targets)
    if n == 0:
        return [], np.empty(0, dtype=float)

    lo_ts = np.array([d.timestamp() for d in lo_dts], dtype=float)
    hi_ts = np.array([d.timestamp() for d in hi_dts], dtype=float)

    def _lon_at_epochs(epochs: np.ndarray) -> np.ndarray:
        dts = [datetime.fromtimestamp(float(s), tz=timezone.utc) for s in epochs]
        return _bulk_longitudes(earth.at(ts.from_datetimes(dts)), body)

    d_lo = _signed_diff_vec(_lon_at_epochs(lo_ts), targets)
    result_ts = lo_ts.copy()
    exact_zero = d_lo == 0
    active = ~exact_zero

    for _ in range(max_iter):
        active = active & ((hi_ts - lo_ts) >= 3600.0)
        idx = np.flatnonzero(active)
        if idx.size == 0:
            break
        mid_ts = lo_ts[idx] + (hi_ts[idx] - lo_ts[idx]) / 2.0
        d_mid = _signed_diff_vec(_lon_at_epochs(mid_ts), targets[idx])
        go_left = (d_lo[idx] * d_mid) <= 0
        hi_ts[idx[go_left]] = mid_ts[go_left]
        right_idx = idx[~go_left]
        lo_ts[right_idx] = mid_ts[~go_left]
        d_lo[right_idx] = d_mid[~go_left]

    non_zero = ~exact_zero
    result_ts[non_zero] = lo_ts[non_zero] + (hi_ts[non_zero] - lo_ts[non_zero]) / 2.0
    exact_dts = [datetime.fromtimestamp(float(s), tz=timezone.utc) for s in result_ts]
    exact_lons = _lon_at_epochs(result_ts)
    return exact_dts, exact_lons


def _bisect_aspect(eph, ts, body_key: str, target_point: float, t_low: datetime, t_high: datetime, max_iter: int = 40) -> datetime:
    def diff_at(dt: datetime) -> float:
        lon, _ = _ecliptic_longitude(eph, body_key, ts.from_datetime(dt))
        return _signed_diff(lon, target_point)

    lo, hi = t_low, t_high
    d_lo = diff_at(lo)
    for _ in range(max_iter):
        if (hi - lo).total_seconds() < 3600:
            break
        mid = lo + (hi - lo) / 2
        d_mid = diff_at(mid)
        if d_lo == 0:
            return lo
        if d_lo * d_mid <= 0:
            hi = mid
        else:
            lo = mid
            d_lo = d_mid
    return lo + (hi - lo) / 2


def _classify_importance(transit: str, natal: str, aspect: str) -> str:
    luminaries = {"sun", "moon", "ascendant", "midheaven"}
    heavyweights = {"saturn", "uranus", "pluto"}
    if natal in luminaries and transit in heavyweights and aspect in HARD_ASPECTS:
        return "major"
    if natal in luminaries or transit in heavyweights:
        return "medium"
    return "minor"


def compute_transit_hits(
    birth_dt: datetime,
    lat: float | None = None,
    lon: float | None = None,
    span_years: int = 90,
    step_days: int = 15,
) -> list[TransitHit]:
    if birth_dt.tzinfo is None:
        birth_dt = birth_dt.replace(tzinfo=timezone.utc)
    else:
        birth_dt = birth_dt.astimezone(timezone.utc)

    if span_years < 0 or step_days <= 0:
        return []

    eph, ts = _load_ephemeris()
    earth = eph["earth"]
    natal_t = ts.from_datetime(birth_dt)

    natal_lons: dict[str, float] = {}
    for name in NATAL_PERSONAL_POINTS:
        natal_lons[name], _ = _ecliptic_longitude(eph, BODY_EPHEMERIS_KEYS[name], natal_t)

    if lat is not None and lon is not None:
        asc, mc = _ascendant_midheaven(eph, ts, birth_dt, lat, lon)
        natal_lons["ascendant"] = asc.ecliptic_longitude
        natal_lons["midheaven"] = mc.ecliptic_longitude

    end_dt = birth_dt + timedelta(days=365.25 * span_years)
    sample_dts: list[datetime] = []
    cur = birth_dt
    step = timedelta(days=step_days)
    while cur <= end_dt:
        sample_dts.append(cur)
        cur = cur + step

    if len(sample_dts) < 2:
        return []

    earth_at_coarse = earth.at(ts.from_datetimes(sample_dts))
    hits: list[TransitHit] = []
    for transit_name in TRANSIT_SLOW_BODIES:
        body = eph[BODY_EPHEMERIS_KEYS[transit_name]]
        transit_lons = _bulk_longitudes(earth_at_coarse, body)

        targets: list[float] = []
        lo_dts: list[datetime] = []
        hi_dts: list[datetime] = []
        meta: list[tuple[str, str, float]] = []

        for natal_name, natal_lon in natal_lons.items():
            for aspect_name, aspect_angle in TRANSIT_ASPECTS:
                target = (natal_lon + aspect_angle) % 360.0
                diffs = _signed_diff_vec(transit_lons, target)
                prev_d = diffs[:-1]
                cur_d = diffs[1:]
                mask = (prev_d * cur_d < 0) & (np.abs(prev_d) < 25.0) & (np.abs(cur_d) < 25.0)
                for idx in np.flatnonzero(mask):
                    i = int(idx) + 1
                    targets.append(target)
                    lo_dts.append(sample_dts[i - 1])
                    hi_dts.append(sample_dts[i])
                    meta.append((natal_name, aspect_name, float(aspect_angle)))

        if not targets:
            continue

        exact_dts, exact_lons = _bisect_aspects_vec(
            earth, ts, body, np.array(targets, dtype=float), lo_dts, hi_dts
        )
        for exact, lon_at, (natal_name, aspect_name, aspect_angle) in zip(exact_dts, exact_lons, meta):
            age = (exact - birth_dt).total_seconds() / (365.25 * 86400.0)
            if age < 0 or age > span_years:
                continue
            sign, sign_deg = _longitude_to_sign(float(lon_at))
            date_iso = exact.replace(microsecond=0).isoformat().replace("+00:00", "Z")
            hits.append(
                TransitHit(
                    date_utc=date_iso,
                    age_years=round(age, 3),
                    transit_body=transit_name,
                    natal_point=natal_name,
                    aspect_type=aspect_name,
                    aspect_angle=aspect_angle,
                    transit_sign=sign,
                    transit_degree=round(sign_deg, 3),
                    importance=_classify_importance(transit_name, natal_name, aspect_name),
                )
            )

    hits.sort(key=lambda h: h.age_years)
    return hits
