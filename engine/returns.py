"""Returns Engine.

Computes Solar Returns (and optionally Lunar Returns) — the moments when
the Sun (or Moon) returns to its exact natal ecliptic longitude.

Each Solar Return marks the start of a "personal year" in Western astrology
and produces a chart that is read alongside the natal chart.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import numpy as np
from skyfield.framelib import ecliptic_frame

from engine.sky import (
    BODY_EPHEMERIS_KEYS,
    DEFAULT_BODIES,
    EPHEMERIS_SOURCE,
    SkyBody,
    SkyChart,
    _ascendant_midheaven,
    _detect_aspects,
    _dignity,
    _dominant_element,
    _ecliptic_longitude,
    _load_ephemeris,
    _longitude_to_sign,
)


def _signed_diff(a: float, b: float) -> float:
    return (a - b + 540.0) % 360.0 - 180.0


def _signed_diff_vec(a: np.ndarray, b: float) -> np.ndarray:
    return (a - b + 540.0) % 360.0 - 180.0


def _bisect_solar_returns_vec(
    earth,
    ts,
    sun_body,
    target: float,
    lo_dts: list[datetime],
    hi_dts: list[datetime],
    max_iter: int = 50,
) -> list[datetime]:
    """Vectorized bisection for all Solar Return timestamps at once (< 60s precision)."""
    lo_ts = np.array([d.timestamp() for d in lo_dts], dtype=float)
    hi_ts = np.array([d.timestamp() for d in hi_dts], dtype=float)

    def _sun_lon(epochs: np.ndarray) -> np.ndarray:
        dts = [datetime.fromtimestamp(float(s), tz=timezone.utc) for s in epochs]
        _, lon, _ = earth.at(ts.from_datetimes(dts)).observe(sun_body).apparent().frame_latlon(ecliptic_frame)
        return np.atleast_1d(lon.degrees % 360.0)

    d_lo = _signed_diff_vec(_sun_lon(lo_ts), target)
    result_ts = lo_ts.copy()
    exact_zero = d_lo == 0
    active = ~exact_zero

    for _ in range(max_iter):
        active = active & ((hi_ts - lo_ts) >= 60.0)
        idx = np.flatnonzero(active)
        if idx.size == 0:
            break
        mid_ts = lo_ts[idx] + (hi_ts[idx] - lo_ts[idx]) / 2.0
        d_mid = _signed_diff_vec(_sun_lon(mid_ts), target)
        go_left = (d_lo[idx] * d_mid) <= 0
        hi_ts[idx[go_left]] = mid_ts[go_left]
        right_idx = idx[~go_left]
        lo_ts[right_idx] = mid_ts[~go_left]
        d_lo[right_idx] = d_mid[~go_left]

    non_zero = ~exact_zero
    result_ts[non_zero] = lo_ts[non_zero] + (hi_ts[non_zero] - lo_ts[non_zero]) / 2.0
    return [datetime.fromtimestamp(float(s), tz=timezone.utc) for s in result_ts]


def _calculate_sky_charts_bulk(
    eph,
    ts,
    dts_utc: list[datetime],
    lat: float | None = None,
    lon: float | None = None,
    bodies: tuple[str, ...] = DEFAULT_BODIES,
) -> list[SkyChart]:
    """Build SkyCharts for many timestamps using 3 bulk earth.at() evaluations."""
    earth = eph["earth"]
    t_exact = earth.at(ts.from_datetimes(dts_utc))
    t_minus = earth.at(ts.from_datetimes([d - timedelta(hours=12) for d in dts_utc]))
    t_plus = earth.at(ts.from_datetimes([d + timedelta(hours=12) for d in dts_utc]))

    body_data: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
    for name in bodies:
        body = eph[BODY_EPHEMERIS_KEYS[name]]
        lat_e, lon_e, _ = t_exact.observe(body).apparent().frame_latlon(ecliptic_frame)
        _, lon_m, _ = t_minus.observe(body).apparent().frame_latlon(ecliptic_frame)
        _, lon_p, _ = t_plus.observe(body).apparent().frame_latlon(ecliptic_frame)
        lon_arr = np.atleast_1d(lon_e.degrees % 360.0)
        lat_arr = np.atleast_1d(lat_e.degrees)
        speed_arr = (np.atleast_1d(lon_p.degrees % 360.0) - np.atleast_1d(lon_m.degrees % 360.0) + 540.0) % 360.0 - 180.0
        body_data[name] = (lon_arr, lat_arr, speed_arr)

    charts: list[SkyChart] = []
    for i, dt_utc in enumerate(dts_utc):
        body_objs: list[SkyBody] = []
        for name in bodies:
            lon_arr, lat_arr, speed_arr = body_data[name]
            b_lon = float(lon_arr[i])
            b_lat = float(lat_arr[i])
            b_speed = float(speed_arr[i])
            sign, sign_deg = _longitude_to_sign(b_lon)
            is_retro = b_speed < 0 and name not in ("sun", "moon")
            body_objs.append(
                SkyBody(
                    name=name,
                    ecliptic_longitude=round(b_lon, 4),
                    ecliptic_latitude=round(b_lat, 4),
                    sign=sign,
                    sign_degree=round(sign_deg, 4),
                    is_retrograde=bool(is_retro),
                    speed_deg_per_day=round(b_speed, 4),
                    dignity=_dignity(name, sign),
                )
            )
        aspects = _detect_aspects(body_objs)
        sun = next((b for b in body_objs if b.name == "sun"), None)
        moon = next((b for b in body_objs if b.name == "moon"), None)
        asc = mc = None
        if lat is not None and lon is not None:
            asc, mc = _ascendant_midheaven(eph, ts, dt_utc, lat, lon)
        charts.append(
            SkyChart(
                timestamp_utc=dt_utc.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
                bodies=body_objs,
                aspects=aspects,
                sun_sign=sun.sign if sun else "",
                moon_sign=moon.sign if moon else "",
                dominant_element=_dominant_element(body_objs),
                ascendant=asc,
                midheaven=mc,
                ephemeris_source=EPHEMERIS_SOURCE,
            )
        )
    return charts


@dataclass
class SolarReturn:
    age: int
    date_utc: str
    chart: SkyChart

    def to_dict(self) -> dict:
        return {
            "age": self.age,
            "date_utc": self.date_utc,
            "chart": self.chart.to_dict(),
        }


def compute_solar_returns(
    birth_dt: datetime,
    lat: float | None = None,
    lon: float | None = None,
    span_years: int = 90,
) -> list[SolarReturn]:
    """Compute exact Solar Return moments and charts for each year of life."""
    if birth_dt.tzinfo is None:
        birth_dt = birth_dt.replace(tzinfo=timezone.utc)
    else:
        birth_dt = birth_dt.astimezone(timezone.utc)

    if span_years < 0:
        return []

    eph, ts = _load_ephemeris()
    earth = eph["earth"]
    sun_key = BODY_EPHEMERIS_KEYS["sun"]
    sun_body = eph[sun_key]
    natal_sun_lon, _ = _ecliptic_longitude(eph, sun_key, ts.from_datetime(birth_dt))

    lo_dts: list[datetime] = []
    hi_dts: list[datetime] = []
    for age in range(0, span_years + 1):
        approx = birth_dt + timedelta(days=365.2422 * age)
        lo_dts.append(approx - timedelta(days=3))
        hi_dts.append(approx + timedelta(days=3))

    exact_dts = _bisect_solar_returns_vec(earth, ts, sun_body, natal_sun_lon, lo_dts, hi_dts)
    charts = _calculate_sky_charts_bulk(eph, ts, exact_dts, lat=lat, lon=lon)

    return [
        SolarReturn(
            age=age,
            date_utc=exact.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            chart=chart,
        )
        for age, (exact, chart) in enumerate(zip(exact_dts, charts))
    ]
