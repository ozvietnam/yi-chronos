"""Mai Hoa environmental Thể-Dụng analysis from a chronos state."""

from __future__ import annotations

from typing import Any

from .constants import ELEMENT_CONTROLS, ELEMENT_GENERATES, TRIGRAM_BY_NUMBER


def _mai_hoa_environment(chronos_state) -> dict[str, Any]:
    local_dt = chronos_state.local_datetime
    if isinstance(local_dt, str):
        iso_str = local_dt
        year = int(local_dt[0:4])
        month = int(local_dt[5:7])
        day = int(local_dt[8:10])
        hour = int(local_dt[11:13])
    else:
        iso_str = local_dt.isoformat()
        year = local_dt.year
        month = local_dt.month
        day = local_dt.day
        hour = local_dt.hour

    # Ưu tiên năm Lập Xuân (core.tiet_khi) + tháng/ngày âm lịch (core.chronos._lunar_via_sxtwl,
    # thống nhất ngày âm giờ Tý sớm 23:00–23:59 theo nguồn lịch duy nhất) chuẩn Mai Hoa cổ điển.
    # Lưu ý biên Tết–Lập Xuân (vd 2025-02-01): năm giữ theo Lập Xuân, tháng/ngày giữ theo âm lịch.
    nguon_lich = "duong_lich_fallback"
    try:
        from core.chronos import _lunar_via_sxtwl, gio_lap_la
        from core.doi_gio import gio_chuan
        from core.tiet_khi import nam_lap_xuan

        tz = getattr(chronos_state, "timezone", None) or "Asia/Ho_Chi_Minh"
        chuan = gio_chuan(iso_str, tz)
        dt_lap_la = gio_lap_la(chuan, tz)
        year = nam_lap_xuan(dt_lap_la)
        day, month, _lunar_year, _is_leap = _lunar_via_sxtwl(dt_lap_la)
        hour = dt_lap_la.hour
        nguon_lich = "am_lich_lap_xuan"
    except (ImportError, ValueError, TypeError) as exc:
        import logging

        logging.getLogger(__name__).warning("mai_hoa_env fallback sang duong lich: %s", type(exc).__name__)

    year_num = ((year - 1984) % 12) + 1
    hour_num = ((hour + 1) // 2) % 12 + 1

    upper_num = (year_num + month + day) % 8 or 8
    lower_num = (year_num + month + day + hour_num) % 8 or 8
    moving_num = (year_num + month + day + hour_num) % 6 or 6

    upper_name, upper_element = TRIGRAM_BY_NUMBER[upper_num]
    lower_name, lower_element = TRIGRAM_BY_NUMBER[lower_num]
    if ELEMENT_GENERATES[upper_element] == lower_element:
        relation = "Thể sinh Dụng (hao lực cho sự việc)"
        relation_tag = "draining"
    elif ELEMENT_GENERATES[lower_element] == upper_element:
        relation = "Dụng sinh Thể (được trợ lực)"
        relation_tag = "supportive"
    elif ELEMENT_CONTROLS[upper_element] == lower_element:
        relation = "Thể khắc Dụng (chủ động kiểm soát)"
        relation_tag = "controlling"
    elif ELEMENT_CONTROLS[lower_element] == upper_element:
        relation = "Dụng khắc Thể (áp lực ngoại cảnh)"
        relation_tag = "pressure"
    else:
        relation = "Đồng hành (thế cân bằng)"
        relation_tag = "neutral"

    return {
        "year_num": year_num,
        "month_num": month,
        "day_num": day,
        "hour_num": hour_num,
        "upper_trigram_num": upper_num,
        "lower_trigram_num": lower_num,
        "moving_line_num": moving_num,
        "upper_trigram": upper_name,
        "lower_trigram": lower_name,
        "upper_element": upper_element,
        "lower_element": lower_element,
        "relation": relation,
        "relation_tag": relation_tag,
        "nguon_lich": nguon_lich,
    }
