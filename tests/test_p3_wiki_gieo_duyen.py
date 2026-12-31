# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy dọn P3: câu văn chuyên khảo 12 phái (`api/wiki_strata12.py`) và dấu câu `gieo_duyen.py`."""
from __future__ import annotations

import time

from api.wiki_strata12 import _build_cached_overview, _clean_public_obj, _clean_public_overview_text
from engine.bat_tu.gieo_duyen import compat_batch, compat_key, compatible_years, marriage_years
from engine.yi_wiki.strata12_packs import get_monograph_detail

_FORBIDDEN_FRAGMENTS = (
    "pytest",
    "( đến )",
    "đối chiếu )",
    "luu_nien_thu_so",
    "hien=48",
    "missing=0",
    "ban_in_khac",
    "mach_cau",
    "Sổ sổ dị bản Toàn Thư",
    "tái lập từ (",
    "đối chiếu trong (",
    "trực tiếp từ (",
    "lấy từ (hồ sơ số liệu thực chứng",
    "đã xác minh trong (",
)


def _walk_strings(obj, skip_keys=("source_quote_zh", "rendered_svg")):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_strings(item, skip_keys)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in skip_keys:
                continue
            yield from _walk_strings(v, skip_keys)


def test_wiki_strata12_286_monographs_no_p3_editorial_residues():
    ov = _build_cached_overview()
    assert len(ov["monographs"]) >= 286
    for s in _walk_strings(ov):
        for frag in _FORBIDDEN_FRAGMENTS:
            assert frag not in s, f"overview còn {frag!r}: {s[:160]}"
    for mono in ov["monographs"]:
        detail = _clean_public_obj(get_monograph_detail(mono["slug"]))
        for s in _walk_strings(detail):
            for frag in _FORBIDDEN_FRAGMENTS:
                assert frag not in s, f"{mono['slug']} còn {frag!r}: {s[:160]}"


def test_wiki_strata12_clean_helper_linear_time():
    stress = "gói đợt biên soạn ( đến ) " * 2000
    t0 = time.perf_counter()
    out = _clean_public_overview_text(stress)
    elapsed_ms = (time.perf_counter() - t0) * 1000
    assert "( đến )" not in out
    assert elapsed_ms < 250.0, f"quá chậm: {elapsed_ms:.2f}ms"


def test_gieo_duyen_no_double_dots_or_period_semicolon():
    for y in range(1980, 2005):
        items = compatible_years(y, span=10, top=6)
        for it in items:
            assert ".." not in it["reason"], it
            assert ".;" not in it["reason"], it
            assert it["reason"].endswith(".")

    for dt, g in [("1990-05-10 08:30", "nam"), ("1994-11-22 14:15", "nữ")]:
        my = marriage_years(dt, g, from_year=2025, count=5, scan=12)
        for it in my:
            assert ".." not in it["reason"], it
            assert ".;" not in it["reason"], it
            assert it["reason"].endswith(".")

    anchor = compat_key(1990, "Giáp", gender="nam")
    cands = [
        {**compat_key(y, s, gender="nữ"), "id": f"u{y}"}
        for y, s in [(1991, "Ất"), (1992, "Bính"), (1994, "Kỷ"), (1995, "Mậu")]
    ]
    for row in compat_batch(anchor, cands):
        assert ".." not in row["highlight"], row
        assert ".;" not in row["highlight"], row
        assert row["highlight"].endswith(".")
