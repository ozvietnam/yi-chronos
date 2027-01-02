"""Hồi quy: không còn 'cung giao hữu' -> 'cung Nô Bộc' ở loi_de và lọc /nô bộc/i ở tu_vi_routes."""
from __future__ import annotations

import re

from engine.tinh_hoa import loi_de


def test_loi_de_replaces_giao_huu_with_cong_su():
    out = loi_de.de_doc("Tốt cho cung giao hữu và hợp tác lâu dài.")
    assert "nô bộc" not in out.lower()
    assert "cộng sự" in out.lower()


def test_tu_vi_routes_no_boc_cleanup_is_case_insensitive():
    from pathlib import Path
    from api.tu_vi_routes import _clean_ln12_text

    assert _clean_ln12_text("cung nô bộc") == "cung Cộng Sự"
    assert _clean_ln12_text("Nô bộc") == "Cộng Sự"
    src = Path(__file__).resolve().parents[2] / "api" / "tu_vi_routes.py"
    txt = src.read_text(encoding="utf-8")
    assert 'replace("Nô Bộc", "Cộng sự")' not in txt
    assert 'replace("Nô Bộc", "Cộng Sự")' not in txt
    assert len(re.findall(r're\.sub\(r"nô bộc"', txt)) >= 4
