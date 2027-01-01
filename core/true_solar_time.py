"""True-solar-time correction by birth longitude (Y4 / issue #35).

The civil clock for Vietnam (Asia/Ho_Chi_Minh, UTC+7) is anchored to the 105°E
meridian. A birth east/west of 105°E happens at a different *true solar time* than
the clock shows — and the hour (giờ) is the most boundary-sensitive pillar, so a
~10-20 min shift can flip the Hour branch at a canh boundary.

True solar time = civil time + longitude correction + equation of time:
  Δ(minutes) = (longitude − 105.0) × 4  +  EoT(date)

Everything here is OPT-IN: callers that don't supply a longitude get the unchanged
civil-time behavior (backward-compatible). `birth_longitude` is exact; the province
map is a convenience for app forms that only collected a province name.
"""
from __future__ import annotations

import math
import re
import unicodedata
from datetime import datetime, timedelta

VN_CIVIL_MERIDIAN = 105.0  # Asia/Ho_Chi_Minh = UTC+7

# Approx longitude (°E) of province/city centres. birth_longitude overrides this;
# extend freely. Keys are lowercased + accent-insensitive via _norm().
_PROVINCE_LON: dict[str, float] = {
    "ha noi": 105.85, "hai phong": 106.69, "hai duong": 106.33, "hung yen": 106.05,
    "bac ninh": 106.08, "bac giang": 106.20, "thai nguyen": 105.85, "lang son": 106.76,
    "cao bang": 106.26, "ha giang": 104.98, "tuyen quang": 105.22, "lao cai": 103.97,
    "yen bai": 104.87, "phu tho": 105.22, "vinh phuc": 105.60, "bac kan": 105.83,
    "thai binh": 106.34, "nam dinh": 106.18, "ha nam": 105.92, "ninh binh": 105.97,
    "quang ninh": 107.08, "dien bien": 103.02, "lai chau": 103.46, "son la": 103.92,
    "hoa binh": 105.34, "thanh hoa": 105.78, "nghe an": 105.68, "ha tinh": 105.90,
    "quang binh": 106.62, "quang tri": 107.19, "thua thien hue": 107.58, "hue": 107.58,
    "da nang": 108.22, "quang nam": 108.02, "quang ngai": 108.80, "binh dinh": 109.22,
    "phu yen": 109.30, "khanh hoa": 109.18, "ninh thuan": 108.99, "binh thuan": 108.10,
    "kon tum": 108.00, "gia lai": 108.00, "dak lak": 108.05, "dak nong": 107.69,
    "lam dong": 108.45, "binh phuoc": 106.91, "tay ninh": 106.13, "binh duong": 106.66,
    "dong nai": 106.82, "ba ria vung tau": 107.08, "vung tau": 107.08,
    "ho chi minh": 106.70, "tphcm": 106.70, "hcm": 106.70, "sai gon": 106.70, "saigon": 106.70,
    "long an": 106.41, "tien giang": 106.34, "ben tre": 106.48, "tra vinh": 106.34,
    "vinh long": 105.97, "dong thap": 105.63, "an giang": 105.12, "kien giang": 105.08,
    "can tho": 105.78, "hau giang": 105.64, "soc trang": 105.97, "bac lieu": 105.72,
    "ca mau": 105.15,
}


def _norm(s: str) -> str:
    """Lowercase + strip Vietnamese accents, Unicode punctuation/spaces & admin prefix for forgiving province lookup."""
    # Phải đổi đ/Đ trước khi bỏ ký tự ngoài ASCII — nếu không Đà Nẵng, Điện Biên,
    # Đắk Lắk, Đắk Nông, Đồng Nai, Đồng Tháp bị rụng chữ cái đầu và trả về None.
    s = (s or "").replace("đ", "d").replace("Đ", "D")
    s = re.sub(r"[\u200b-\u200d\ufeff]", "", s)
    s = re.sub(r"[\s\u00a0\u2000-\u200a\u202f\u205f\u3000\u2010-\u2015\u2212\-.,/\uff0c\uff0e\uff0f]+", " ", s)
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode("ascii")
    s = " ".join(s.lower().split())
    return re.sub(r"^(?:thanh pho|tp|tinh)\s+", "", s)


def province_longitude(province: str | None) -> float | None:
    if not province:
        return None
    return _PROVINCE_LON.get(_norm(province))


# Tỉnh từ vĩ tuyến 17 trở vào: từ 1954 tới 1975 đồng hồ ở đây chạy khác miền Bắc (xem core/doi_gio.py).
# Quảng Trị bị vĩ tuyến 17 cắt đôi (Vĩnh Linh thuộc miền Bắc) nên để trống, không đoán.
_TINH_MIEN_NAM = {
    "thua thien hue", "hue", "da nang", "quang nam", "quang ngai", "binh dinh", "phu yen", "khanh hoa",
    "ninh thuan", "binh thuan", "kon tum", "gia lai", "dak lak", "dak nong", "lam dong", "binh phuoc",
    "tay ninh", "binh duong", "dong nai", "ba ria vung tau", "vung tau", "ho chi minh", "tphcm", "hcm", "sai gon",
    "saigon", "long an", "tien giang", "ben tre", "tra vinh", "vinh long", "dong thap", "an giang",
    "kien giang", "can tho", "hau giang", "soc trang", "bac lieu", "ca mau",
}


def province_mien(province: str | None) -> str | None:
    """'bac' | 'nam' theo vĩ tuyến 17, hoặc None khi không biết tỉnh (hay tỉnh bị cắt đôi)."""
    ten = _norm(province or "")
    if ten not in _PROVINCE_LON or ten == "quang tri":
        return None
    return "nam" if ten in _TINH_MIEN_NAM else "bac"


def resolve_longitude(
    *, birth_longitude: float | None = None, birth_province: str | None = None
) -> float | None:
    """birth_longitude (exact) wins; else map the province name; else None."""
    if birth_longitude is not None:
        if isinstance(birth_longitude, bool):
            return None
        try:
            lon = float(birth_longitude)
        except (TypeError, ValueError, OverflowError):
            return None
        return lon if math.isfinite(lon) and -180.0 <= lon <= 180.0 else None
    return province_longitude(birth_province)


def equation_of_time_minutes(dt: datetime) -> float:
    """Equation of time (minutes), standard day-of-year approximation (±~16 min)."""
    n = dt.timetuple().tm_yday
    b = 2.0 * math.pi * (n - 81) / 364.0
    return 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)


_ISO_Z_RE = re.compile(r"\A\d{4}-\d{2}-\d{2}[Tt ]\d{2}:\d{2}(?::\d{2}(?:[.,]\d+)?)?[Zz]\Z")


def _norm_iso_z(raw: object) -> str:
    """Chỉ đổi hậu tố `Z`/`z` sang `+00:00` khi khớp đúng ISO datetime hợp lệ (chặn quirk Python 3.14)."""
    if not isinstance(raw, str):
        return ""
    s = raw.strip()
    return f"{s[:-1]}+00:00" if _ISO_Z_RE.fullmatch(s) else s


def _std_meridian_for_gio(chuan_iso: str, timezone_name: str | None) -> float:
    """Kinh tuyến chuẩn (°E) ứng với `chuan_iso` và `timezone_name` (giữ 105°E cho VN & ADR-0040)."""
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

    iso = _norm_iso_z(chuan_iso)
    try:
        dt = datetime.fromisoformat(iso)
    except ValueError:
        return VN_CIVIL_MERIDIAN
    if dt.tzinfo is not None:
        offset = dt.utcoffset()
    else:
        tz = str(timezone_name or "").strip()
        if not tz:
            return VN_CIVIL_MERIDIAN
        tz_low = tz.lower()
        if tz_low in ("asia/ho_chi_minh", "asia/saigon", "etc/gmt-7"):
            return VN_CIVIL_MERIDIAN
        if tz_low == "etc/gmt-8":
            return 120.0
        try:
            from core import doi_gio
            offset = dt.replace(tzinfo=ZoneInfo(doi_gio.mui_dung(dt, tz))).utcoffset()
        except (ZoneInfoNotFoundError, ValueError, KeyError, OverflowError):
            return VN_CIVIL_MERIDIAN
    if offset is None:
        return VN_CIVIL_MERIDIAN
    raw = (offset.total_seconds() / 3600.0) * 15.0
    if not math.isfinite(raw):
        return VN_CIVIL_MERIDIAN
    return ((raw + 180.0) % 360.0) - 180.0


def solar_offset_minutes(longitude: float, dt: datetime, *, std_meridian: float = VN_CIVIL_MERIDIAN) -> float:
    """Minutes to ADD to civil time anchored at `std_meridian` to get true solar time at `longitude`."""
    delta_deg = ((longitude - std_meridian + 180.0) % 360.0) - 180.0
    return delta_deg * 4.0 + equation_of_time_minutes(dt)


def adjust_datetime(
    birth_datetime_local: str,
    longitude: float | None,
    *,
    std_meridian: float = VN_CIVIL_MERIDIAN,
) -> str:
    """Shift an ISO local datetime to true solar time. None longitude → unchanged.

    Mặc định neo ở kinh tuyến 105° (VN). Người sinh 1943–1975 ở VN phải qua `gio_mat_troi`,
    nơi giờ đồng hồ được lùi trước (ADR-0040); hàm này không tự lùi, để không lùi hai lần.
    """
    if longitude is None:
        return birth_datetime_local
    raw_dt = _norm_iso_z(birth_datetime_local)
    try:
        dt = datetime.fromisoformat(raw_dt)
    except ValueError:
        return birth_datetime_local
    shifted = dt + timedelta(minutes=round(solar_offset_minutes(longitude, dt, std_meridian=std_meridian)))
    return shifted.replace(microsecond=0).isoformat()


def gio_mat_troi(birth_datetime_local: str, timezone: str | None = None, *, birth_longitude: float | None = None,
                 birth_province: str | None = None) -> str:
    """Giờ trên giấy → giờ lập lá: lùi đồng hồ 1943–1975, rồi chỉnh theo kinh độ nơi sinh nếu biết. Cổng lập lá số nào cũng qua đây."""
    from core.doi_gio import gio_chuan
    chuan = gio_chuan(birth_datetime_local, timezone, province_mien(birth_province))
    meridian = _std_meridian_for_gio(chuan, timezone)
    return adjust_datetime(
        chuan,
        resolve_longitude(birth_longitude=birth_longitude, birth_province=birth_province),
        std_meridian=meridian,
    )
