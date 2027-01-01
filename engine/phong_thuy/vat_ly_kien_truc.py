"""Vật lý kiến trúc thực chứng (`TIER_A_DERIVABLE`) — Bức xạ Mặt Trời, góc cao nắng & gió mùa VN.

Kiểm chứng định lượng vì sao kinh nghiệm "tọa Bắc hướng Nam" đúng ở miền Bắc Việt Nam (~21°N):
- Đông Chí (21/12): nắng trưa phương Nam hạ thấp ~45,5° → vào sâu trong nhà giúp ấm & khô ráo.
- Hạ Chí (21/06): nắng trưa gần thiên đỉnh (~87,6°, hơi lệch Bắc tại 21°N!) → mái hiên nhỏ che kín nắng trực tiếp.
- Hướng Tây (255°–285°): nắng chiều xiên thấp trùng đỉnh nhiệt không khí → tải nhiệt cao nhất.
"""
from __future__ import annotations

import math
from typing import Any

# Bốn mốc tiết khí chính để tính biên độ góc nắng cực trị
SOLSTICE_EQUINOX_DOY: tuple[tuple[str, int], ...] = (
    ("Xuân phân (20/03)", 79),
    ("Hạ chí (21/06)", 172),
    ("Thu phân (22/09)", 265),
    ("Đông chí (21/12)", 355),
)

# Gió mùa điển hình Việt Nam (hướng gió THỔI TỚI TỪ đâu, độ phương vị Bắc=0°)
MONSOON_WINDS: tuple[dict[str, Any], ...] = (
    {"name": "Gió Đông Nam (hè, ẩm mát)", "from_deg": 135.0, "season": "he", "effect": "mat"},
    {"name": "Gió Đông Bắc (đông, lạnh khô)", "from_deg": 45.0, "season": "dong", "effect": "lanh"},
    {"name": "Gió Tây Nam (hè, nóng ẩm / gió Lào ở Bắc Trung Bộ)", "from_deg": 225.0, "season": "he", "effect": "nong"},
)


def _require_finite(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}")
    try:
        num = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}") from exc
    if not math.isfinite(num):
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}")
    return num


def _ang_diff(a: float, b: float) -> float:
    d = abs((a % 360.0) - (b % 360.0))
    return min(d, 360.0 - d)


def solar_declination_deg(day_of_year: int) -> float:
    """Xích vĩ Mặt Trời δ(doy) xấp xỉ Cooper (±0,5°)."""
    if isinstance(day_of_year, bool) or not isinstance(day_of_year, int):
        raise ValueError(f"day_of_year phải là số nguyên: {day_of_year!r}")
    return 23.44 * math.sin(math.radians((360.0 / 365.0) * (day_of_year - 81)))


def solar_noon_altitude(lat_deg: float, day_of_year: int) -> dict[str, Any]:
    """Độ cao & phương vị Mặt Trời đúng ngọ thiên văn tại vĩ độ `lat_deg` (Bắc dương)."""
    lat = _require_finite(lat_deg, "lat_deg")
    delta = solar_declination_deg(day_of_year)
    diff = lat - delta
    alt = 90.0 - abs(diff)
    azimuth_note = "Nam" if diff > 0.2 else ("Bắc" if diff < -0.2 else "Thiên đỉnh")
    return {
        "day_of_year": day_of_year,
        "declination_deg": round(delta, 2),
        "altitude_deg": round(alt, 2),
        "sun_side": azimuth_note,
    }


def analyze_building_physics(
    facing_deg: float,
    *,
    lat_deg: float = 21.03,
    lon_deg: float = 105.85,
    overhang_ratio: float = 0.45,
) -> dict[str, Any]:
    """Đánh giá vật lý kiến trúc thực chứng cho hướng mặt tiền `facing_deg` (Bắc=0°).

    - `lat_deg`: vĩ độ (Hà Nội `21.03`, Đà Nẵng `16.05`, TP.HCM `10.82`).
    - `overhang_ratio`: tỷ lệ vươn mái hiên / chiều cao cửa sổ (mặc định `0.45`).
    """
    deg = _require_finite(facing_deg, "facing_deg") % 360.0
    lat_deg = _require_finite(lat_deg, "lat_deg")
    lon_deg = _require_finite(lon_deg, "lon_deg")
    overhang_ratio = _require_finite(overhang_ratio, "overhang_ratio")

    # 1. Điểm bức xạ / quá nhiệt nắng chiều (đỉnh xấu quanh 255°–285°, thấp ở 135°–185°)
    dist_west_peak = _ang_diff(deg, 265.0)
    afternoon_heat_risk = round(max(0.0, 100.0 * math.cos(math.radians(min(dist_west_peak, 90.0))) ** 1.4), 1)

    # 2. Lợi thế thông gió mùa mát Đông Nam (135°) vs đón gió lạnh mùa Đông (45°)
    dist_se = _ang_diff(deg, 135.0)
    dist_ne = _ang_diff(deg, 45.0)
    dist_sw = _ang_diff(deg, 225.0)
    cool_breeze_score = round(max(0.0, 100.0 * math.cos(math.radians(min(dist_se, 90.0)))), 1)
    cold_wind_exposure = round(max(0.0, 100.0 * math.cos(math.radians(min(dist_ne, 90.0)))), 1)
    hot_sw_exposure = round(max(0.0, 100.0 * math.cos(math.radians(min(dist_sw, 90.0)))), 1)

    # 3. Ánh sáng tự nhiên cân bằng (ưu tiên Nam / Đông Nam ở Bắc bán cầu > 15°N)
    solar_cards = [
        {"label": name, **solar_noon_altitude(lat_deg, doy)}
        for name, doy in SOLSTICE_EQUINOX_DOY
    ]
    winter_alt = solar_cards[3]["altitude_deg"]
    summer_alt = solar_cards[1]["altitude_deg"]
    # Độ sâu nắng Đông Chí đi qua cửa cao 1m nếu vươn mái overhang_ratio (giả sử hướng Nam)
    tan_w = math.tan(math.radians(max(winter_alt, 1.0)))
    south_winter_penetration = round(max(0.0, (1.0 / tan_w) - overhang_ratio), 2)

    # 4. Tổng hợp điểm khí hậu (0..100, thuần vật lý)
    lat_cold_weight = max(0.2, min(1.0, (lat_deg - 8.0) / 14.0))
    climate_score = round(
        max(
            0.0,
            min(
                100.0,
                55.0
                + 0.35 * cool_breeze_score
                - 0.40 * afternoon_heat_risk
                - (0.20 * lat_cold_weight) * cold_wind_exposure
                - 0.12 * hot_sw_exposure,
            ),
        ),
        1,
    )
    if climate_score >= 70:
        climate_grade = "Thuận khí hậu"
    elif climate_score >= 48:
        climate_grade = "Trung bình — cần che chắn/thông gió chủ động"
    else:
        climate_grade = "Chịu tải nhiệt/gió cao — bắt buộc giải pháp cách nhiệt"

    solutions: list[str] = []
    if afternoon_heat_risk >= 55:
        solutions.append("Tăng lam chắn nắng dọc / cây xanh tán cao / kính cản nhiệt (Low-E) cho mặt tiền hướng Tây.")
    if cold_wind_exposure >= 55 and lat_deg >= 17.0:
        solutions.append("Dùng cửa kín gió, sảnh đệm đón gió Đông Bắc mùa đông (đặc biệt miền Bắc).")
    if hot_sw_exposure >= 55 and 15.0 <= lat_deg <= 20.5:
        solutions.append("Bố trí mặt nước/cây xanh phía Tây Nam giảm hiệu ứng gió Lào khô nóng.")
    if cool_breeze_score >= 55:
        solutions.append("Mở cửa đối lưu xuyên phòng (chênh áp hút gió Đông Nam mát hè).")
    if not solutions:
        solutions.append("Giữ hành lang thông gió chéo tối thiểu 2 phía đối diện và ưu tiên ánh sáng tán xạ.")

    # Khuyến nghị góc vươn mái hiên lý tưởng che nắng đứng mùa hè
    # (Lưu ý: với vĩ độ < 23,44°N như toàn Việt Nam, mặt trời đúng ngọ Hạ chí nằm ở phía Bắc!)
    ideal_overhang = round(1.0 / math.tan(math.radians(min(max(summer_alt, 35.0), 88.0))), 2)
    summer_overhang_note = (
        f"Áp dụng cho mặt đón nắng Hạ chí (phía {solar_cards[1]['sun_side']} tại {lat_deg:.2f}°N)."
    )
    return {
        "facing_deg": round(deg, 2),
        "lat_deg": round(lat_deg, 2),
        "lon_deg": round(lon_deg, 2),
        "overhang_ratio": round(overhang_ratio, 2),
        "solar_cardinal_points": solar_cards,
        "south_winter_sun_depth_per_m": south_winter_penetration,
        "ideal_summer_overhang_ratio": ideal_overhang,
        "summer_overhang_note": summer_overhang_note,
        "metrics": {
            "climate_score": climate_score,
            "climate_grade": climate_grade,
            "afternoon_heat_risk": afternoon_heat_risk,
            "cool_breeze_score": cool_breeze_score,
            "cold_wind_exposure": cold_wind_exposure,
            "hot_sw_exposure": hot_sw_exposure,
        },
        "mitigation_notes": solutions,
        "epistemic_tier": "TIER_A_DERIVABLE",
        "epistemic_note": (
            "Chỉ số vật lý kiến trúc tính thuần từ quỹ đạo Mặt Trời và gió mùa Việt Nam, "
            "độc lập hoàn toàn với Bát Trạch/Phi Tinh."
        ),
    }
