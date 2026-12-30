"""Đợt 52 — Sửa 2 lỗi thật ở `engine/tu_vi/star_aliases.py`:
1. `detect_palaces("cung Phụ Thê")` không còn nhận nhầm thành `phu_mau` (`cung Phụ `).
2. `expand_search_terms()` khử trùng không phân biệt hoa/thường (`Khố tinh`, `Huyết tinh`),
   nhưng vẫn giữ `detect_stars()` khớp đủ cả chữ hoa lẫn chữ thường.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.star_aliases import detect_palaces, detect_stars, expand_search_terms


def test_detect_palaces_phu_the_not_confused_with_phu_mau() -> None:
    assert detect_palaces("cung Phụ Thê") == []
    assert detect_palaces("cung Phụ Thê có Tham Lang") == []
    assert detect_palaces("cung Phụ Mẫu") == ["phu_mau"]
    assert detect_palaces("cung Phụ có Thiên Tướng") == ["phu_mau"]
    assert detect_palaces("cung Phụ Thê và cung Phụ Mẫu") == ["phu_mau"]
    assert detect_palaces("cung Phụ Thê và ở Phụ Mẫu") == ["phu_mau"]
    assert detect_palaces("cung Phụ, cung Tài") == ["tai_bach", "phu_mau"]


def test_expand_search_terms_dedups_case_insensitively() -> None:
    tp = expand_search_terms("Thiên Phủ")
    assert sum(1 for t in tp if t.lower() == "khố tinh") == 1
    assert len({t.lower() for t in tp}) == len(tp)

    ts = expand_search_terms("Thất Sát")
    assert sum(1 for t in ts if t.lower() == "huyết tinh") == 1
    assert len({t.lower() for t in ts}) == len(ts)


def test_detect_stars_keeps_both_capitalizations() -> None:
    assert detect_stars("Khố tinh") == ["thien_phu"]
    assert detect_stars("khố tinh") == ["thien_phu"]
    assert detect_stars("Huyết tinh") == ["that_sat"]
    assert detect_stars("huyết tinh") == ["that_sat"]
