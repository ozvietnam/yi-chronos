# -*- coding: utf-8 -*-
"""La bàn Khí Sắc theo đúng giờ giao tiết thiên văn (`core.tiet_khi` + ma trận Đợt 7).

Tái sử dụng duy nhất `core.tiet_khi` (`sxtwl`, không tự viết lại công thức mặt trời chạy đều)
để trả gợi ý điều dưỡng theo mùa ứng với thời điểm hiện tại. Tư liệu văn hóa tham khảo,
không thay thế chẩn đoán y khoa và không phán vận hạn tĩnh.
"""
from __future__ import annotations

import json
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from core.tiet_khi import kinh_do_dau_tiet, tiet_khi_hien_tai

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_DEFAULT_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def _resolve_matrix_path() -> Path:
    """Ưu tiên `embedded_data/nhan_tuong/` (trong image Docker không bị volume data/ che mất)."""
    embedded = _PROJECT_ROOT / "embedded_data" / "nhan_tuong" / "dot7_24_tiet_khi_khi_sac.json"
    if embedded.is_file():
        return embedded
    return _PROJECT_ROOT / "data" / "nhan_tuong" / "dot7_24_tiet_khi_khi_sac.json"


@lru_cache(maxsize=1)
def _load_terms_by_longitude() -> dict[int, dict[str, Any]]:
    data = json.loads(_resolve_matrix_path().read_text(encoding="utf-8"))
    by_lon: dict[int, dict[str, Any]] = {}
    for item in data.get("terms") or ():
        lon = int(item["solar_longitude_deg"]) % 360
        by_lon[lon] = dict(item)
    if len(by_lon) != 24:
        raise ValueError(f"Ma trận 24 tiết khí không đủ 24 kinh độ duy nhất: {len(by_lon)}")
    return by_lon


def list_all_tiet_khi_khi_sac() -> list[dict[str, Any]]:
    """Trả về đủ 24 tiết khí sắp theo thứ tự Lập Xuân (1) → Đại Hàn (24)."""
    items = [dict(v) for v in _load_terms_by_longitude().values()]
    items.sort(key=lambda x: int(x.get("index") or 0))
    return items


def get_active_tiet_khi_khi_sac(dt: datetime | None = None) -> dict[str, Any]:
    """Trả về tiết khí hiện hành cùng gợi ý Khí Sắc & thói quen thuận mùa tương ứng."""
    moment = dt if dt is not None else datetime.now(_DEFAULT_TZ)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=_DEFAULT_TZ)
    so_tiet, bat_dau_dt = tiet_khi_hien_tai(moment)
    lon = kinh_do_dau_tiet(so_tiet)
    entry = dict(_load_terms_by_longitude()[lon])
    return {
        **entry,
        "started_at_iso": bat_dau_dt.astimezone(_DEFAULT_TZ).isoformat(),
        "evaluated_at_iso": moment.astimezone(_DEFAULT_TZ).isoformat(),
        "summary_vi": (
            f"Tiết {entry['term_vi']} ({entry['season']}, hành {entry['dominant_element']}): "
            f"sắc diện thuận mùa theo cổ thư là {entry['classical_tint_vi'].lower()}. "
            f"{entry['seasonal_habit_vi']}"
        ),
    }
