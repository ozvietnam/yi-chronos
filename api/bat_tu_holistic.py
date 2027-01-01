"""Router kiểm chứng toàn cục Bát Tự (`/api/bat-tu/holistic`, `decisions/0052`).

Chỉ đọc, tất định 0-LLM, không chạm chuỗi prompt L1, tuân thủ `ADR-0040` (đổi giờ lịch sử VN 1943–1975).
"""
from __future__ import annotations

import math
from datetime import datetime
from zoneinfo import ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException

from api.schemas import BatTuCastRequest
from api.service_auth import require_caller

router = APIRouter(prefix="/api/bat-tu", tags=["bat-tu-holistic"])


def _safe_explicit_lon(val: float | None) -> float | None:
    if val is None or isinstance(val, bool):
        return None
    try:
        num = float(val)
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(num) or num < -180.0 or num > 180.0:
        raise HTTPException(status_code=422, detail="Kinh độ sinh phải nằm trong [-180, 180].")
    return num


@router.post("/holistic")
def bat_tu_holistic(
    request: BatTuCastRequest,
    caller: dict = Depends(require_caller),
) -> dict[str, object]:
    """Chạy `verify_holistic_bat_tu` (Giờ Mặt Trời thật + Thanh–Trọc + phổ 5 trục 100%)."""
    from core import doi_gio
    from core.true_solar_time import province_longitude, province_mien
    from engine.bat_tu import cast_bat_tu
    from engine.bat_tu.holistic_verifier import std_meridian_for_tz, verify_holistic_bat_tu

    explicit_lon = _safe_explicit_lon(request.birth_longitude)
    prov_lon = province_longitude(request.birth_province)
    if explicit_lon is not None:
        lon_deg = explicit_lon
        lon_source = "explicit"
    elif prov_lon is not None:
        lon_deg = prov_lon
        lon_source = "province"
    else:
        lon_deg = 105.85
        lon_source = "default_hanoi"

    mien = province_mien(request.birth_province)
    try:
        dt_local = datetime.fromisoformat(str(request.birth_datetime_local).strip().replace(" ", "T")).replace(
            tzinfo=None
        )
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh không hợp lệ.") from exc

    # Việt Nam 1943–1975: `gio_chuan` quy về giờ UTC+7 (kinh tuyến 105°) nên truyền meridian=105°
    # để không lùi hai lần; ngoài VN giữ giờ gốc và lấy kinh tuyến chuẩn theo múi giờ IANA.
    if doi_gio.o_viet_nam(request.timezone):
        clock_for_solar = doi_gio.gio_chuan(request.birth_datetime_local, request.timezone, mien)
        effective_tz = "Asia/Ho_Chi_Minh"
        std_meridian = 105.0
    else:
        clock_for_solar = dt_local.isoformat(timespec="seconds")
        effective_tz = str(request.timezone or "Asia/Ho_Chi_Minh").strip()
        std_meridian = std_meridian_for_tz(effective_tz, at_dt=dt_local)

    try:
        chart = cast_bat_tu(
            birth_datetime_local=request.birth_datetime_local,
            timezone=request.timezone,
            gender=request.gender,
            birth_longitude=explicit_lon if explicit_lon is not None else prov_lon,
            birth_mien=mien,
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc

    dma = (chart.get("ngu_hanh") or {}).get("day_master_assessment") or {}
    holistic = verify_holistic_bat_tu(
        (chart.get("tu_tru") or {}).get("pillars") or {},
        birth_datetime_local=clock_for_solar,
        timezone=effective_tz,
        lon_deg=lon_deg,
        std_meridian_deg=std_meridian,
        do_vuong_info=dma,
    )
    return {
        "longitude_source": lon_source,
        "effective_timezone": effective_tz,
        "std_meridian_deg": std_meridian,
        "holistic": holistic,
    }
