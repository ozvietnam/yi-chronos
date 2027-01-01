"""Cổng vệ sinh liên bảng cho chỉ mục Tầng 1 Cặp Hình Tượng Kép (Đợt 310, 323 & 332 — 435 mục Python / 445 toàn stack)."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from engine.bat_tu.chi_gio_plain import CHI_GIO_PLAIN_BY_BRANCH
from engine.bat_tu.dung_than_plain import DUNG_THAN_METHOD_PLAIN, DUNG_THAN_ROLE_PLAIN
from engine.bat_tu.luc_than_plain import LUC_THAN_PLAIN
from engine.bat_tu.layer1_plain_index import (
    JS_CACH_CUC_CANONICAL_COUNT,
    PLAIN_LAYER1_COUNTS,
    lookup_bat_tu_plain,
    plain_layer1_summary,
)
from engine.bat_tu.nap_am_plain import NAP_AM_PLAIN_BY_NAME
from engine.bat_tu.ngu_hanh_plain import NGU_HANH_PLAIN, NGU_HANH_RELATIONS
from engine.bat_tu.seasonal_bridges import list_all_seasonal_bridges
from engine.bat_tu.seasonal_imagery import list_all_seasonal_imagery
from engine.bat_tu.special_pattern_plain import SPECIAL_PATTERN_PLAIN
from engine.bat_tu.than_sat_plain import THAN_SAT_PLAIN_BY_MA
from engine.bat_tu.thap_than_plain import THAP_THAN_PLAIN, THIEN_CAN_PLAIN
from engine.bat_tu.tiet_khi_plain import TIET_KHI_PLAIN_BY_NAME
from engine.bat_tu.truong_sinh_plain import TRUONG_SINH_PLAIN_BY_PHASE
from engine.bat_tu.tue_van_plain import TUE_VAN_PLAIN

_FEUDAL_RE = re.compile(
    r"\b(hoàng đế|vua chúa|quan lại|triều đình|thái giám|nô tì|quân thần|ấn triện|công khanh|hầu tước)\b",
    re.IGNORECASE,
)
_FORTUNE_OR_SCARY_RE = re.compile(
    r"\b(yểu mệnh|chết yểu|đại phú|đại quý|phát tài lớn|phá sản chắc chắn|khắc chết|sát phu|sát thê|mệnh tốt|mệnh xấu)\b",
    re.IGNORECASE,
)
_MEDICAL_CURE_RE = re.compile(
    r"\b(chữa khỏi|đặc trị|trị dứt điểm|kê đơn|bốc thuốc trị|chữa dứt)\b",
    re.IGNORECASE,
)
_MODERN_COPYRIGHT_RE = re.compile(
    r"\b(thiệu v[ĩỹ] hoa|đoàn kiến nghiệp|lý cư minh|vương đình chi|lâm thế đức|xuân cang|nguyễn văn mậu|dự đoán theo tứ trụ)\b",
    re.IGNORECASE,
)


def _flatten_prose(obj: Any) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        out: list[str] = []
        for k, v in obj.items():
            if k in ("classical_ref_tier3", "sources_tier3"):
                continue
            out.extend(_flatten_prose(v))
        return out
    if isinstance(obj, (list, tuple)):
        out = []
        for item in obj:
            out.extend(_flatten_prose(item))
        return out
    if hasattr(obj, "__dict__"):
        return _flatten_prose(obj.__dict__)
    return []


def _all_python_buckets() -> dict[str, list[Any]]:
    return {
        "seasonal_imagery": list(list_all_seasonal_imagery()),
        "seasonal_bridges": list(list_all_seasonal_bridges()),
        "truong_sinh": list(TRUONG_SINH_PLAIN_BY_PHASE.values()),
        "than_sat": list(THAN_SAT_PLAIN_BY_MA.values()),
        "special_pattern": list(SPECIAL_PATTERN_PLAIN.values()),
        "nap_am": list(NAP_AM_PLAIN_BY_NAME.values()),
        "tiet_khi": list(TIET_KHI_PLAIN_BY_NAME.values()),
        "chi_gio": list(CHI_GIO_PLAIN_BY_BRANCH.values()),
        "thap_than": list(THAP_THAN_PLAIN.values()),
        "thien_can": list(THIEN_CAN_PLAIN.values()),
        "ngu_hanh": list(NGU_HANH_PLAIN.values()),
        "ngu_hanh_relation": list(NGU_HANH_RELATIONS.values()),
        "dung_than_role": list(DUNG_THAN_ROLE_PLAIN.values()),
        "dung_than_method": list(DUNG_THAN_METHOD_PLAIN.values()),
        "tue_van": list(TUE_VAN_PLAIN.values()),
        "luc_than": list(LUC_THAN_PLAIN.values()),
    }


def test_counts_total_435_python_and_445_stack() -> None:
    buckets = _all_python_buckets()
    assert set(PLAIN_LAYER1_COUNTS.keys()) == set(buckets.keys())
    for name, items in buckets.items():
        assert PLAIN_LAYER1_COUNTS[name] == len(items), name

    summary = plain_layer1_summary()
    assert summary["python_total"] == 435
    assert summary["js_cach_cuc_count"] == JS_CACH_CUC_CANONICAL_COUNT == 10
    assert summary["stack_total"] == 445
    assert summary["paid_llm_calls"] == 0
    assert len(summary["categories"]) == 16


def test_all_435_entries_pass_cross_table_hygiene_and_nfc() -> None:
    total = 0
    for bucket_name, items in _all_python_buckets().items():
        for idx, entry in enumerate(items):
            total += 1
            prose = " | ".join(_flatten_prose(entry))
            assert prose, f"{bucket_name}[{idx}] rỗng"
            assert prose == unicodedata.normalize("NFC", prose), f"{bucket_name}[{idx}] chưa NFC"
            assert not _FEUDAL_RE.search(prose), f"{bucket_name}[{idx}] dính ẩn dụ phong kiến: {prose}"
            assert not _FORTUNE_OR_SCARY_RE.search(prose), f"{bucket_name}[{idx}] dính đoán mệnh/hù dọa: {prose}"
            assert not _MEDICAL_CURE_RE.search(prose), f"{bucket_name}[{idx}] dính khẳng định chữa bệnh: {prose}"
            assert not _MODERN_COPYRIGHT_RE.search(prose), f"{bucket_name}[{idx}] dính tác giả hiện đại: {prose}"
    assert total == 435


def test_lookup_bat_tu_plain_valid_and_safe_failures() -> None:
    assert lookup_bat_tu_plain("seasonal_imagery", "Giáp", "Dần") is not None
    assert lookup_bat_tu_plain("seasonal_bridges", "Giáp", "Dần") is not None
    assert lookup_bat_tu_plain("truong_sinh", "Trường Sinh") is not None
    assert lookup_bat_tu_plain("than_sat", "Thiên Ất Quý Nhân") is not None
    assert lookup_bat_tu_plain("special_pattern", "Cách tòng nhi") is not None
    assert lookup_bat_tu_plain("nap_am", "Lộ Bàng Thổ") is not None
    assert lookup_bat_tu_plain("tiet_khi", "Kinh trập") is not None
    assert lookup_bat_tu_plain("chi_gio", "Tý") is not None
    assert lookup_bat_tu_plain("  CHI_GIO  ", "Tý") is not None
    assert lookup_bat_tu_plain("thap_than", "Tỉ Kiên") is not None
    assert lookup_bat_tu_plain("thien_can", "Quý") is not None
    assert lookup_bat_tu_plain("ngu_hanh", "hoả") is not None
    assert lookup_bat_tu_plain("ngu_hanh_relation", "mộc", "hỏa") is not None
    assert lookup_bat_tu_plain("dung_than_role", "hỷ thần") is not None
    assert lookup_bat_tu_plain("dung_than_method", "bệnh dược") is not None
    assert lookup_bat_tu_plain("tue_van", "tuế vận tịnh lâm") is not None
    assert lookup_bat_tu_plain("luc_than", "vợ")["code"] == "ban_doi"

    for args in (
        (None, "Tý"),
        ("chi_gio", None),
        ("", "Tý"),
        ("chi_gio", "   "),
        ("unknown_cat", "Tý"),
        ("seasonal_imagery", "Giáp", None),
        ("seasonal_imagery", "Giáp", 123),
        ("seasonal_imagery", "Sai", "Dần"),
        ("seasonal_bridges", "Giáp", "Sai"),
        ("seasonal_bridges", "Giáp", 456),
        ("ngu_hanh_relation", "mộc", None),
        ("ngu_hanh_relation", "thủy", "kim"),
    ):
        assert lookup_bat_tu_plain(*args) is None  # type: ignore[arg-type]

    try:
        PLAIN_LAYER1_COUNTS["extra"] = 1  # type: ignore[index]
        raise AssertionError("PLAIN_LAYER1_COUNTS phải bất biến")
    except TypeError:
        pass
