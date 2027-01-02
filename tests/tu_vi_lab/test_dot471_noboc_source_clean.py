"""Hồi quy: lọc 'Nô Bộc' không phân biệt hoa/thường trên api/tu_vi_routes.py (giữ nguyên canonical nội bộ ở loi_de/dong_dang)."""
from __future__ import annotations

import re
from pathlib import Path

from api.tu_vi_routes import _clean_ln12_text


def test_tu_vi_routes_no_boc_cleanup_is_case_insensitive():
    assert _clean_ln12_text("cung nô bộc") == "cung Cộng Sự"
    assert _clean_ln12_text("Nô bộc") == "Cộng Sự"
    assert _clean_ln12_text("NÔ BỘC") == "Cộng Sự"
    src = Path(__file__).resolve().parents[2] / "api" / "tu_vi_routes.py"
    txt = src.read_text(encoding="utf-8")
    assert 'replace("Nô Bộc", "Cộng sự")' not in txt
    assert 'replace("Nô Bộc", "Cộng Sự")' not in txt
    assert len(re.findall(r're\.sub\(r"nô bộc"', txt)) >= 4
