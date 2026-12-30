"""Life Timeline Engine.

Given a birth datetime, compute the major astrological milestones across
a lifespan: Saturn/Jupiter/Uranus/Neptune/Pluto returns, squares, and
oppositions to their own natal positions, plus nodal returns.

Output is a deterministic list of dated events the user can correlate
against real-life memories. This is state mapping, not prediction.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone

import numpy as np
from skyfield.framelib import ecliptic_frame

from engine.sky import (
    BODY_EPHEMERIS_KEYS,
    _ecliptic_longitude,
    _load_ephemeris,
    _longitude_to_sign,
)


# Each row: (transit_body, target_angle_deg, natal_body, label_vi, importance)
# Importance: "major" = life-defining; "medium" = significant; "minor" = soft.
MILESTONE_DEFS = [
    ("saturn",  0,   "saturn",  "Thổ Tinh hồi quy",                      "major"),
    ("saturn",  90,  "saturn",  "Thổ Tinh vuông Thổ Tinh sinh (thượng huyền)", "medium"),
    ("saturn",  180, "saturn",  "Thổ Tinh đối Thổ Tinh sinh",            "medium"),
    ("saturn",  270, "saturn",  "Thổ Tinh vuông Thổ Tinh sinh (hạ huyền)", "medium"),
    ("jupiter", 0,   "jupiter", "Mộc Tinh hồi quy",                       "medium"),
    ("uranus",  90,  "uranus",  "Thiên Vương vuông Thiên Vương sinh (thượng huyền)", "medium"),
    ("uranus",  180, "uranus",  "Thiên Vương đối Thiên Vương sinh",      "major"),
    ("uranus",  270, "uranus",  "Thiên Vương vuông Thiên Vương sinh (hạ huyền)", "medium"),
    ("neptune", 90,  "neptune", "Hải Vương vuông Hải Vương sinh (thượng huyền)", "medium"),
    ("neptune", 270, "neptune", "Hải Vương vuông Hải Vương sinh (hạ huyền)", "medium"),
    ("pluto",   90,  "pluto",   "Diêm Vương vuông Diêm Vương sinh (thượng huyền)", "major"),
    ("pluto",   270, "pluto",   "Diêm Vương vuông Diêm Vương sinh (hạ huyền)", "major"),
]

ASPECT_TYPE_VI = {
    0: "return",
    90: "square",
    180: "opposition",
    270: "square",
}


@dataclass
class Milestone:
    date_utc: str
    age_years: float
    transit_body: str
    natal_body: str
    aspect_type: str
    aspect_angle: float
    label_vi: str
    importance: str
    transit_sign: str
    transit_degree: float

    def to_dict(self) -> dict:
        return asdict(self)


def _signed_diff(a: float, b: float) -> float:
    """Return signed shortest angular difference a - b in (-180, 180]."""
    return (a - b + 540.0) % 360.0 - 180.0


def _natal_longitudes(eph, ts, birth_dt: datetime) -> dict[str, float]:
    t = ts.from_datetime(birth_dt)
    out: dict[str, float] = {}
    for name, key in BODY_EPHEMERIS_KEYS.items():
        lon, _ = _ecliptic_longitude(eph, key, t)
        out[name] = lon
    return out


def _bisect_aspect_date(
    eph,
    ts,
    transit_key: str,
    natal_lon: float,
    target_angle_deg: float,
    t_low: datetime,
    t_high: datetime,
    max_iter: int = 50,
) -> datetime:
    target_point = (natal_lon + target_angle_deg) % 360.0

    def diff_at(dt: datetime) -> float:
        lon, _ = _ecliptic_longitude(eph, transit_key, ts.from_datetime(dt))
        return _signed_diff(lon, target_point)

    lo = t_low
    hi = t_high
    d_lo = diff_at(lo)
    for _ in range(max_iter):
        if (hi - lo).total_seconds() < 3600:  # 1 hour precision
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


def _ecliptic_longitudes_vec(earth_at, body) -> np.ndarray:
    """Vectorized geocentric apparent ecliptic longitudes in [0, 360)."""
    _, lon, _ = earth_at.observe(body).apparent().frame_latlon(ecliptic_frame)
    return np.atleast_1d(lon.degrees % 360.0)


def compute_life_timeline(
    birth_dt: datetime,
    span_years: int = 90,
    step_days: int = 30,
) -> list[Milestone]:
    """Compute major life milestones from birth_dt to birth_dt + span_years.

    birth_dt: timezone-aware datetime. Naive is treated as UTC.
    Uses vectorized Skyfield evaluations per unique planet so a 90-year scan
    preserves exact apparent DE440s positions while avoiding thousands of
    scalar ephemeris calls.
    """
    if step_days <= 0:
        raise ValueError("step_days must be positive")

    if birth_dt.tzinfo is None:
        birth_dt = birth_dt.replace(tzinfo=timezone.utc)
    else:
        birth_dt = birth_dt.astimezone(timezone.utc)

    end_dt = birth_dt + timedelta(days=365.25 * span_years)
    step = timedelta(days=step_days)

    dates: list[datetime] = []
    cur_dt = birth_dt
    while cur_dt <= end_dt:
        dates.append(cur_dt)
        cur_dt = cur_dt + step
    if len(dates) < 2:
        return []

    eph, ts = _load_ephemeris()
    earth = eph["earth"]

    unique_transits = tuple(dict.fromkeys(m[0] for m in MILESTONE_DEFS))
    unique_natals = tuple(dict.fromkeys(m[2] for m in MILESTONE_DEFS))
    extra_natals = tuple(n for n in unique_natals if n not in unique_transits)

    # Evaluate coarse grid (index 0 == birth_dt) once per unique planet so
    # natal_lon == coarse_lons[name][0] bit-for-bit, avoiding spurious
    # floating-point zero-crossings (age 0.0 "returns") at birth_dt.
    earth_grid = earth.at(ts.from_datetimes(dates))
    coarse_lons: dict[str, np.ndarray] = {
        name: _ecliptic_longitudes_vec(earth_grid, eph[BODY_EPHEMERIS_KEYS[name]])
        for name in unique_transits
    }
    natal_lons: dict[str, float] = {
        name: float(coarse_lons[name][0]) for name in unique_transits
    }
    if extra_natals:
        earth_birth = earth.at(ts.from_datetime(birth_dt))
        for name in extra_natals:
            natal_lons[name] = float(
                _ecliptic_longitudes_vec(earth_birth, eph[BODY_EPHEMERIS_KEYS[name]])[0]
            )

    # Group candidate coarse crossings by transit body for batched bisection.
    pending: dict[str, list[tuple[int, str, float, str, str, datetime, datetime, float]]] = {}
    for transit_name, target_angle, natal_name, label, importance in MILESTONE_DEFS:
        natal_lon = natal_lons[natal_name]
        target_point = (natal_lon + target_angle) % 360.0
        diffs = (coarse_lons[transit_name] - target_point + 540.0) % 360.0 - 180.0
        prev_diffs = diffs[:-1]
        cur_diffs = diffs[1:]
        crossed_mask = (
            (prev_diffs * cur_diffs < 0)
            & (np.abs(prev_diffs) < 30.0)
            & (np.abs(cur_diffs) < 30.0)
        )
        for idx in np.nonzero(crossed_mask)[0]:
            i = int(idx)
            pending.setdefault(transit_name, []).append(
                (
                    target_angle,
                    natal_name,
                    float(target_point),
                    label,
                    importance,
                    dates[i],
                    dates[i + 1],
                    float(prev_diffs[i]),
                )
            )

    milestones: list[Milestone] = []
    for transit_name, items in pending.items():
        body = eph[BODY_EPHEMERIS_KEYS[transit_name]]
        lo = [it[5] for it in items]
        hi = [it[6] for it in items]
        d_lo = np.array([it[7] for it in items], dtype=float)
        targets = np.array([it[2] for it in items], dtype=float)

        for _ in range(50):
            active = [
                i
                for i in range(len(items))
                if (hi[i] - lo[i]).total_seconds() >= 3600 and d_lo[i] != 0.0
            ]
            if not active:
                break
            mids = [lo[i] + (hi[i] - lo[i]) / 2 for i in active]
            mid_lons = _ecliptic_longitudes_vec(earth.at(ts.from_datetimes(mids)), body)
            d_mid = (mid_lons - targets[active] + 540.0) % 360.0 - 180.0
            for k, i in enumerate(active):
                dm = float(d_mid[k])
                if d_lo[i] * dm <= 0:
                    hi[i] = mids[k]
                else:
                    lo[i] = mids[k]
                    d_lo[i] = dm

        exact_dts = [
            lo[i] if d_lo[i] == 0.0 else lo[i] + (hi[i] - lo[i]) / 2
            for i in range(len(items))
        ]
        exact_lons = _ecliptic_longitudes_vec(earth.at(ts.from_datetimes(exact_dts)), body)

        # Keep all crossings — retrograde triple-hits are real.
        for i, (target_angle, natal_name, _tp, label, importance, _lo, _hi, _dl) in enumerate(items):
            exact = exact_dts[i]
            age = (exact - birth_dt).total_seconds() / (365.25 * 86400.0)
            sign, sign_deg = _longitude_to_sign(float(exact_lons[i]))
            date_iso = exact.replace(microsecond=0).isoformat().replace("+00:00", "Z")
            milestones.append(
                Milestone(
                    date_utc=date_iso,
                    age_years=round(age, 3),
                    transit_body=transit_name,
                    natal_body=natal_name,
                    aspect_type=ASPECT_TYPE_VI[target_angle],
                    aspect_angle=float(target_angle),
                    label_vi=label,
                    importance=importance,
                    transit_sign=sign,
                    transit_degree=round(sign_deg, 3),
                )
            )

    milestones.sort(key=lambda m: m.age_years)
    return milestones
