"""Chỉ mục hợp nhất Tầng 1 Cặp Hình Tượng Kép đời thường cho Bát Tự (Đợt 310, 323 & 332).

Gom 16 bảng dữ liệu Python (435 mục chuẩn hóa) theo một giao diện tra cứu chỉ-đọc:
- `seasonal_imagery` (120 tổ hợp 10 Thiên Can × 12 tháng mùa sinh)
- `seasonal_bridges` (120 cầu nối Chu Dịch × Đông Y nhịp sống)
- `truong_sinh` (12 giai đoạn vòng Trường Sinh)
- `than_sat` (39 Thần Sát khớp 1:1 `SO_LUAT`)
- `special_pattern` (13 cách đặc biệt: chuyên vượng, hóa khí, tòng)
- `nap_am` (30 Nạp Âm Lục Thập Hoa Giáp)
- `tiet_khi` (24 Tiết Khí quanh vòng Hoàng Đạo)
- `chi_gio` (12 Địa Chi giờ sinh theo nhịp 24h)
- `thap_than` (10 Thập Thần)
- `thien_can` (10 Thiên Can)
- `ngu_hanh` (5 Ngũ Hành)
- `ngu_hanh_relation` (10 quan hệ Sinh / Khắc)
- `dung_than_role` (4 vai trò Dụng / Hỉ / Kỵ / Nhàn thần)
- `dung_than_method` (5 phép cân bằng Dụng Thần)
- `tue_van` (11 khái niệm chu kỳ & quan hệ Tuế–Vận)
- `luc_than` (10 khái niệm Lục Thân trung lập giới & Bốn cung)

Lưu ý: 10 mục Cách cục (`CACH_CUC_DUAL_METAPHOR_VI`) đặt ở phía giao diện
`client/webapp/src/lib/batTuPlainVi.js`, nâng tổng độ phủ toàn hệ thống lên 445 mục.
"""

from __future__ import annotations

from collections.abc import Callable
from types import MappingProxyType
from typing import Any

from engine.bat_tu.chi_gio_plain import CHI_GIO_PLAIN_BY_BRANCH, chi_gio_plain_pair
from engine.bat_tu.dung_than_plain import (
    DUNG_THAN_METHOD_PLAIN,
    DUNG_THAN_ROLE_PLAIN,
    dung_than_method_plain_pair,
    dung_than_role_plain_pair,
)
from engine.bat_tu.luc_than_plain import LUC_THAN_PLAIN, luc_than_plain_pair
from engine.bat_tu.nap_am_plain import NAP_AM_PLAIN_BY_NAME, nap_am_plain_pair
from engine.bat_tu.ngu_hanh_plain import (
    NGU_HANH_PLAIN,
    NGU_HANH_RELATIONS,
    ngu_hanh_plain_pair,
    ngu_hanh_relation,
)
from engine.bat_tu.seasonal_bridges import get_seasonal_bridge, list_all_seasonal_bridges
from engine.bat_tu.seasonal_imagery import get_seasonal_imagery, list_all_seasonal_imagery
from engine.bat_tu.special_pattern_plain import SPECIAL_PATTERN_PLAIN, special_pattern_plain_pair
from engine.bat_tu.than_sat_plain import THAN_SAT_PLAIN_BY_MA, than_sat_plain_pair
from engine.bat_tu.thap_than_plain import (
    THAP_THAN_PLAIN,
    THIEN_CAN_PLAIN,
    thap_than_plain_pair,
    thien_can_plain_pair,
)
from engine.bat_tu.tiet_khi_plain import TIET_KHI_PLAIN_BY_NAME, tiet_khi_plain_pair
from engine.bat_tu.truong_sinh_plain import TRUONG_SINH_PLAIN_BY_PHASE, truong_sinh_plain_pair
from engine.bat_tu.tue_van_plain import TUE_VAN_PLAIN, tue_van_plain_pair

JS_CACH_CUC_CANONICAL_COUNT = 10

_SEASONAL_IMAGERY_COUNT = len(list_all_seasonal_imagery())
_SEASONAL_BRIDGES_COUNT = len(list_all_seasonal_bridges())

PLAIN_LAYER1_COUNTS: MappingProxyType[str, int] = MappingProxyType(
    {
        "seasonal_imagery": _SEASONAL_IMAGERY_COUNT,
        "seasonal_bridges": _SEASONAL_BRIDGES_COUNT,
        "truong_sinh": len(TRUONG_SINH_PLAIN_BY_PHASE),
        "than_sat": len(THAN_SAT_PLAIN_BY_MA),
        "special_pattern": len(SPECIAL_PATTERN_PLAIN),
        "nap_am": len(NAP_AM_PLAIN_BY_NAME),
        "tiet_khi": len(TIET_KHI_PLAIN_BY_NAME),
        "chi_gio": len(CHI_GIO_PLAIN_BY_BRANCH),
        "thap_than": len(THAP_THAN_PLAIN),
        "thien_can": len(THIEN_CAN_PLAIN),
        "ngu_hanh": len(NGU_HANH_PLAIN),
        "ngu_hanh_relation": len(NGU_HANH_RELATIONS),
        "dung_than_role": len(DUNG_THAN_ROLE_PLAIN),
        "dung_than_method": len(DUNG_THAN_METHOD_PLAIN),
        "tue_van": len(TUE_VAN_PLAIN),
        "luc_than": len(LUC_THAN_PLAIN),
    }
)


def _safe_seasonal_imagery(key: str, secondary: str | None) -> dict[str, Any] | None:
    if not isinstance(secondary, str):
        return None
    try:
        return get_seasonal_imagery(key.strip(), secondary.strip())
    except (KeyError, ValueError, TypeError):
        return None


def _safe_seasonal_bridge(key: str, secondary: str | None) -> dict[str, Any] | None:
    if not isinstance(secondary, str):
        return None
    try:
        return get_seasonal_bridge(key.strip(), secondary.strip())
    except (KeyError, ValueError, TypeError):
        return None


_LOOKUPS: MappingProxyType[str, Callable[[str, str | None], dict[str, Any] | None]] = MappingProxyType(
    {
        "seasonal_imagery": _safe_seasonal_imagery,
        "seasonal_bridges": _safe_seasonal_bridge,
        "truong_sinh": lambda k, _: truong_sinh_plain_pair(k),
        "than_sat": lambda k, _: than_sat_plain_pair(k),
        "special_pattern": lambda k, _: special_pattern_plain_pair(k),
        "nap_am": lambda k, _: nap_am_plain_pair(k),
        "tiet_khi": lambda k, _: tiet_khi_plain_pair(k),
        "chi_gio": lambda k, _: chi_gio_plain_pair(k),
        "thap_than": lambda k, _: thap_than_plain_pair(k),
        "thien_can": lambda k, _: thien_can_plain_pair(k),
        "ngu_hanh": lambda k, _: ngu_hanh_plain_pair(k),
        "ngu_hanh_relation": lambda k, sec: ngu_hanh_relation(k, sec),
        "dung_than_role": lambda k, _: dung_than_role_plain_pair(k),
        "dung_than_method": lambda k, _: dung_than_method_plain_pair(k),
        "tue_van": lambda k, _: tue_van_plain_pair(k),
        "luc_than": lambda k, _: luc_than_plain_pair(k),
    }
)


def lookup_bat_tu_plain(
    category: str | None,
    key: str | None,
    secondary: str | None = None,
) -> dict[str, Any] | None:
    """Tra cứu an toàn một mục Cặp Hình Tượng Kép Tầng 1 theo nhóm.

    Trả về `None` cho mọi khóa rỗng, sai kiểu dữ liệu hoặc không tồn tại; không ném ngoại lệ.
    """
    if not isinstance(category, str) or not isinstance(key, str):
        return None
    fn = _LOOKUPS.get(category.strip().lower())
    if fn is None or not key.strip():
        return None
    return fn(key, secondary)


def plain_layer1_summary() -> dict[str, Any]:
    """Bản tóm tắt định lượng toàn bộ lớp Cặp Hình Tượng Kép Tầng 1 (0 gọi LLM)."""
    python_total = sum(PLAIN_LAYER1_COUNTS.values())
    return {
        "counts_python": dict(PLAIN_LAYER1_COUNTS),
        "python_total": python_total,
        "js_cach_cuc_count": JS_CACH_CUC_CANONICAL_COUNT,
        "stack_total": python_total + JS_CACH_CUC_CANONICAL_COUNT,
        "categories": list(PLAIN_LAYER1_COUNTS.keys()),
        "epistemic_tier": "tang_1_tuong_doi_thuong",
        "paid_llm_calls": 0,
    }
