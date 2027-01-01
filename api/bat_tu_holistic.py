"""Router kiểm chứng toàn cục Bát Tự (`/api/bat-tu/holistic`, `decisions/0052`).

Chỉ đọc, tất định 0-LLM, không chạm chuỗi prompt L1, tuân thủ `ADR-0040` (đổi giờ lịch sử VN 1943–1975).
"""
from __future__ import annotations

import logging
import math
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException
from pydantic import field_validator

from api.schemas import BatTuCastRequest
from api.service_auth import require_caller
from core import doi_gio

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/bat-tu", tags=["bat-tu-holistic"])


class BatTuHolisticRequest(BatTuCastRequest):
    """Mở rộng `BatTuCastRequest` để chặn `bool` và giá trị không hữu hạn ở biên HTTP JSON."""

    @field_validator("birth_longitude", mode="before")
    @classmethod
    def _reject_bool_or_non_finite_lon(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, bool):
            raise ValueError("Kinh độ sinh không nhận giá trị boolean.")
        try:
            num = float(value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("Kinh độ sinh phải là số hữu hạn trong [-180, 180].") from exc
        if not math.isfinite(num) or num < -180.0 or num > 180.0:
            raise ValueError("Kinh độ sinh phải là số hữu hạn trong [-180, 180].")
        return num


def _is_vn_historical(dt_naive: datetime, tz_name: str) -> bool:
    """True khi mốc thời gian rơi vào giai đoạn đổi giờ lịch sử VN (gồm tháng 12/1942 và 1943–1975)."""
    return doi_gio.o_viet_nam(tz_name) and (
        doi_gio.nam_co_doi_gio(dt_naive.year)
        or (dt_naive.year == 1942 and dt_naive.month == 12)
    )


def _parse_birth_datetime(raw_input: str, tz_name: str) -> datetime:
    raw = str(raw_input or "").strip().replace(" ", "T")
    if "T" not in raw:
        raise HTTPException(
            status_code=422,
            detail="Cần truyền đủ ngày và giờ sinh (YYYY-MM-DDTHH:MM).",
        )
    try:
        parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except (ValueError, TypeError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh không hợp lệ.") from exc
    if parsed.tzinfo is not None:
        tz_low = tz_name.lower()
        naive_probe = parsed.replace(tzinfo=None)
        if tz_low == "etc/gmt-8" and not _is_vn_historical(naive_probe, tz_name):
            return parsed.astimezone(timezone(timedelta(hours=8))).replace(tzinfo=None)
        try:
            return parsed.astimezone(ZoneInfo(doi_gio.mui_dung(naive_probe, tz_name))).replace(tzinfo=None)
        except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
            raise HTTPException(status_code=422, detail="Múi giờ không hợp lệ.") from exc
    return parsed


@router.post("/holistic")
def bat_tu_holistic(
    request: BatTuHolisticRequest,
    caller: dict = Depends(require_caller),
) -> dict[str, object]:
    """Chạy `verify_holistic_bat_tu` (Giờ Mặt Trời thật + Thanh–Trọc + phổ 5 trục 100%)."""
    from core.true_solar_time import province_longitude, province_mien
    from engine.bat_tu import cast_bat_tu
    from engine.bat_tu.chi_gio_plain import chi_gio_plain_pair
    from engine.bat_tu.compatibility import NAP_AM_NAMES
    from engine.bat_tu.dung_than_plain import (
        dung_than_method_plain_pair,
        dung_than_role_plain_pair,
    )
    from engine.bat_tu.holistic_verifier import std_meridian_for_tz, verify_holistic_bat_tu
    from engine.bat_tu.nap_am_plain import nap_am_plain_pair
    from engine.bat_tu.ngu_hanh_plain import ngu_hanh_plain_pair
    from engine.bat_tu.special_pattern_plain import special_pattern_plain_pair
    from engine.bat_tu.than_sat_plain import than_sat_plain_pair
    from engine.bat_tu.thap_than_plain import thap_than_plain_pair, thien_can_plain_pair
    from engine.bat_tu.tiet_khi_plain import tiet_khi_plain_pair
    from engine.bat_tu.truong_sinh_plain import truong_sinh_plain_pair

    tz_in = str(request.timezone or "Asia/Ho_Chi_Minh").strip()
    dt_local = _parse_birth_datetime(request.birth_datetime_local, tz_in)
    mien = province_mien(request.birth_province)

    # Chỉ ép kinh tuyến chuẩn 105°E khi `gio_chuan` thực sự quy về UTC+7 lịch sử VN (1943–1975)
    # hoặc múi giờ vốn đã là UTC+7 Việt Nam; tránh lệch +60 phút cho `Etc/GMT-8` ngoài 1943–1975.
    tz_low = tz_in.lower()
    is_vn_hist = _is_vn_historical(dt_local, tz_in)
    is_vn_tz = tz_low in ("asia/ho_chi_minh", "asia/saigon", "etc/gmt-7")
    if is_vn_tz or is_vn_hist:
        clock_for_solar = doi_gio.gio_chuan(dt_local.isoformat(timespec="seconds"), tz_in, mien)
        effective_tz = doi_gio.MUI_BAY if is_vn_hist else tz_in
        std_meridian = 105.0
    else:
        clock_for_solar = dt_local.isoformat(timespec="seconds")
        effective_tz = tz_in
        std_meridian = std_meridian_for_tz(tz_in, at_dt=dt_local)

    explicit_lon = request.birth_longitude
    prov_lon = province_longitude(request.birth_province)
    if explicit_lon is not None:
        lon_deg = float(explicit_lon)
        lon_source = "explicit"
    elif prov_lon is not None:
        lon_deg = prov_lon
        lon_source = "province"
    elif is_vn_tz:
        lon_deg = 105.85
        lon_source = "default_hanoi"
    else:
        lon_deg = std_meridian
        lon_source = "default_tz_meridian"

    try:
        chart = cast_bat_tu(
            birth_datetime_local=dt_local.isoformat(timespec="seconds"),
            timezone=tz_in,
            gender=request.gender,
            birth_longitude=explicit_lon if explicit_lon is not None else prov_lon,
            birth_mien=mien,
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc

    dma = (chart.get("ngu_hanh") or {}).get("day_master_assessment") or {}
    pillars = (chart.get("tu_tru") or {}).get("pillars") or {}
    holistic = verify_holistic_bat_tu(
        pillars,
        birth_datetime_local=clock_for_solar,
        timezone=effective_tz,
        lon_deg=lon_deg,
        std_meridian_deg=std_meridian,
        do_vuong_info=dma,
    )
    ts_pillars = ((chart.get("truong_sinh") or {}).get("pillars")) or {}
    holistic["truong_sinh_plain"] = {
        pos: plain
        for pos, info in ts_pillars.items()
        if isinstance(info, dict) and (plain := truong_sinh_plain_pair(info.get("phase"))) is not None
    }
    ts_stars = chart.get("than_sat_theo_sao") or chart.get("than_sat") or []
    than_sat_plain: dict[str, dict[str, str]] = {}
    for star in ts_stars:
        if not isinstance(star, dict):
            continue
        ma = str(star.get("ma") or "").strip()
        plain = than_sat_plain_pair(ma) or than_sat_plain_pair(star.get("name"))
        if plain is not None:
            than_sat_plain[ma or plain["ma"]] = plain
    holistic["than_sat_plain"] = than_sat_plain
    ext = chart.get("extreme_pattern")
    holistic["special_pattern_plain"] = (
        special_pattern_plain_pair(ext.get("name")) if isinstance(ext, dict) else None
    )
    yr_p = pillars.get("year") if isinstance(pillars, dict) else None
    yr_nap_am = (
        NAP_AM_NAMES.get((yr_p.get("stem"), yr_p.get("branch")))
        if isinstance(yr_p, dict)
        else None
    )
    holistic["nap_am_plain"] = nap_am_plain_pair(yr_nap_am)
    st_info = (chart.get("tu_tru") or {}).get("solar_term") or {}
    holistic["tiet_khi_plain"] = (
        tiet_khi_plain_pair(st_info.get("name_vi")) if isinstance(st_info, dict) else None
    )
    hr_p = pillars.get("hour") if isinstance(pillars, dict) else None
    holistic["chi_gio_plain"] = (
        chi_gio_plain_pair(hr_p.get("branch")) if isinstance(hr_p, dict) else None
    )
    dm_info = (chart.get("tu_tru") or {}).get("day_master") or {}
    holistic["day_master_plain"] = (
        thien_can_plain_pair(dm_info.get("stem")) if isinstance(dm_info, dict) else None
    )
    holistic["day_element_plain"] = (
        ngu_hanh_plain_pair(dm_info.get("element")) if isinstance(dm_info, dict) else None
    )
    holistic["pillars_thap_than_plain"] = {
        pos: plain
        for pos in ("year", "month", "hour")
        if isinstance(pillars, dict)
        and isinstance((p := pillars.get(pos)), dict)
        and (plain := thap_than_plain_pair(p.get("stem_thap_than"))) is not None
    }
    dt_info = chart.get("dung_than") or {}
    dung_than_plain: dict[str, dict[str, object]] = {}
    if isinstance(dt_info, dict):
        for code, field in (
            ("dung", "dung_than_element"),
            ("hy", "hy_than_element"),
            ("ky", "ky_than_element"),
        ):
            role_pair = dung_than_role_plain_pair(code)
            el_pair = ngu_hanh_plain_pair(dt_info.get(field))
            if role_pair is not None and el_pair is not None:
                dung_than_plain[code] = {
                    "element": el_pair["element"],
                    "label_vi": el_pair["label_vi"],
                    "role": role_pair,
                    "element_plain": el_pair,
                }
    holistic["dung_than_plain"] = dung_than_plain
    raw_pp = dt_info.get("phuong_phap") if isinstance(dt_info, dict) else None
    method_code = (
        {
            "cách đặc biệt": "chuyen_vuong_tong",
            "cách phổ thông": "phu_uc",
        }.get(raw_pp)
        if isinstance(raw_pp, str)
        else None
    )
    combo = holistic.get("combo_checks")
    has_clash = isinstance(combo, dict) and bool(
        combo.get("adjacent_clashes")
        or combo.get("non_adjacent_clashes")
        or combo.get("thien_can_xung")
    )
    holistic["dung_than_method_plain"] = {
        "primary": dung_than_method_plain_pair(method_code) if method_code else None,
        "climate": (
            dung_than_method_plain_pair("dieu_hau")
            if isinstance(dt_info, dict) and dt_info.get("dieu_hau")
            else None
        ),
        "bridge": dung_than_method_plain_pair("thong_quan") if has_clash else None,
    }
    try:
        from engine.tinh_hoa.dinh_ly_matcher import chon_dinh_ly_van_hanh

        dma_dict = dma if isinstance(dma, dict) else {}
        raw_pct = dma_dict.get("ty_le_phe_minh")
        if raw_pct is None and isinstance(dma_dict.get("do_vuong"), dict):
            raw_pct = dma_dict["do_vuong"].get("ty_le_phe_minh")
        is_pct = (
            isinstance(raw_pct, (int, float))
            and not isinstance(raw_pct, bool)
            and math.isfinite(float(raw_pct))
        )
        pct = float(raw_pct) if is_pct else None
        bt_direction = (
            None
            if pct is None
            else (
                "can_bang"
                if 40.0 <= pct <= 55.0
                else ("can_tiet_giam" if pct > 55.0 else "can_boi_duong")
            )
        )
        holistic["dinh_ly_van_hanh"] = chon_dinh_ly_van_hanh(
            school_details={
                "bat_tu": {
                    "direction": bt_direction,
                    "adr0042_extreme": pct is not None and pct >= 80.0,
                    "adr0042_weak_zone": pct is not None and pct < 40.0,
                }
            },
            limit=3,
            max_per_mon=3,
        )
    except Exception as exc:
        logger.warning("bat_tu_holistic: lỗi chọn dinh_ly_van_hanh (%s)", type(exc).__name__)
        holistic["dinh_ly_van_hanh"] = []
    return {
        "longitude_source": lon_source,
        "effective_timezone": effective_tz,
        "std_meridian_deg": std_meridian,
        "holistic": holistic,
    }
