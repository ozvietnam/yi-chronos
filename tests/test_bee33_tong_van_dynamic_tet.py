# -*- coding: utf-8 -*-
"""Kiểm thử Bee 33: ngày Mùng 1 Tết động (1901..2050, qua `core.chronos._lunar_via_sxtwl`)
và thu hẹp `except` ở `_hexagram_que_nay` trong `engine/cross_paradigm/tong_van_2027.py`.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

import pytest

from engine.cross_paradigm.tong_van_2027 import (
    TET_DINH_MUI_2027_ISO,
    _default_tet_moment_iso,
    _hexagram_que_nay,
    build_tong_van_dinh_mui_2027,
)

_ROOT = Path(__file__).resolve().parents[1]
_MODULE_PATH = _ROOT / "engine" / "cross_paradigm" / "tong_van_2027.py"
_TET_JSON_PATH = _ROOT / "docs" / "nghien-cuu-tet-2027" / "so-lieu-tet-150y.json"

_EXPECTED_KEY_YEARS = {
    2026: "2026-02-17T12:00:00",
    2027: TET_DINH_MUI_2027_ISO,
    2028: "2028-01-26T12:00:00",
    2029: "2029-02-13T12:00:00",
    2030: "2030-02-03T12:00:00",
    2035: "2035-02-08T12:00:00",
}


def test_bee33_key_tet_dates_match_sxtwl_and_reference_json() -> None:
    data = json.loads(_TET_JSON_PATH.read_text(encoding="utf-8"))
    for row in data["window_2024_2035"] + data["flagged_years"]:
        yr = int(row["year"])
        assert _default_tet_moment_iso(yr) == f"{row['solar_date']}T12:00:00", yr

    for yr, expected_iso in _EXPECTED_KEY_YEARS.items():
        assert _default_tet_moment_iso(yr) == expected_iso, yr
        out = build_tong_van_dinh_mui_2027(
            birth_datetime_local="1984-03-15T08:30",
            gender="nam",
            target_year=yr,
        )
        assert out["mai_hoa_tet"]["moment_iso"] == expected_iso, yr
        assert out["mai_hoa_tet"]["lunar_date"] == f"01/01/{yr}", yr
        assert f"Nền Tết {yr} " in out["synthesis"]["plain_summary_vi"], yr
        assert f"trước giao thừa {yr}" not in out["synthesis"]["plain_summary_vi"], yr


def test_bee33_all_150_years_1901_2050_resolve_to_01_01() -> None:
    from datetime import datetime
    from core.chronos import _lunar_via_sxtwl

    for yr in range(1901, 2051):
        iso = _default_tet_moment_iso(yr)
        assert iso.endswith("T12:00:00"), (yr, iso)
        dt = datetime.fromisoformat(iso)
        l_day, l_month, l_year, is_leap = _lunar_via_sxtwl(dt, early_zi=False)
        assert (l_day, l_month, l_year, is_leap) == (1, 1, yr, False), (yr, iso, l_day, l_month, l_year, is_leap)


def test_bee33_out_of_range_year_raises_value_error_no_hardcoded_0210() -> None:
    src = _MODULE_PATH.read_text(encoding="utf-8")
    assert "02-10T12:00:00" not in src
    assert "_TET_MOMENT_BY_YEAR" not in src
    for bad_year in (0, -1, 10000):
        with pytest.raises(ValueError):
            _default_tet_moment_iso(bad_year)


def test_bee33_pre_and_post_tet_boundaries_2029_and_2030() -> None:
    cases = (
        (2029, "2029-02-12T12:00:00", "29/12/2028", "2029-02-13T12:00:00", "01/01/2029"),
        (2030, "2030-02-02T12:00:00", "30/12/2029", "2030-02-03T12:00:00", "01/01/2030"),
    )
    for yr, pre_iso, pre_lunar, post_iso, post_lunar in cases:
        o_pre = build_tong_van_dinh_mui_2027(
            birth_datetime_local="1984-03-15T08:30",
            gender="nam",
            target_year=yr,
            tet_moment_iso=pre_iso,
        )
        o_post = build_tong_van_dinh_mui_2027(
            birth_datetime_local="1984-03-15T08:30",
            gender="nam",
            target_year=yr,
            tet_moment_iso=post_iso,
        )
        o_default = build_tong_van_dinh_mui_2027(
            birth_datetime_local="1984-03-15T08:30",
            gender="nam",
            target_year=yr,
        )
        assert o_pre["mai_hoa_tet"]["lunar_date"] == pre_lunar, (yr, o_pre["mai_hoa_tet"])
        assert f"trước giao thừa {yr}" in o_pre["synthesis"]["plain_summary_vi"], yr
        assert f"Nền Tết {yr} " not in o_pre["synthesis"]["plain_summary_vi"], yr

        assert o_post["mai_hoa_tet"]["lunar_date"] == post_lunar, (yr, o_post["mai_hoa_tet"])
        assert f"Nền Tết {yr} " in o_post["synthesis"]["plain_summary_vi"], yr
        assert f"trước giao thừa {yr}" not in o_post["synthesis"]["plain_summary_vi"], yr
        assert o_default == o_post, yr


def test_bee33_hexagram_que_nay_narrows_except_handler() -> None:
    tree = ast.parse(_MODULE_PATH.read_text(encoding="utf-8"), str(_MODULE_PATH))
    fn = next(
        node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "_hexagram_que_nay"
    )
    handlers = [n for n in ast.walk(fn) if isinstance(n, ast.ExceptHandler)]
    assert len(handlers) == 1
    exc_type = handlers[0].type
    assert isinstance(exc_type, ast.Tuple)
    names = [elt.id for elt in exc_type.elts if isinstance(elt, ast.Name)]
    assert names == ["ImportError", "OSError", "ValueError", "KeyError", "TypeError"]
    assert "Exception" not in names

    # Đảm bảo vẫn hoạt động bình thường trên dữ liệu thật & biên không hợp lệ
    assert _hexagram_que_nay(1)
    assert _hexagram_que_nay(0) == ""
    assert _hexagram_que_nay(65) == ""
    assert _hexagram_que_nay("1") == ""
