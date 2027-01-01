# -*- coding: utf-8 -*-
"""Đảm bảo luu_nien_gan trong tinh_duyen/reading.py dùng năm âm lịch hiện tại (không bỏ sót năm 2026 trước Tết Đinh Mùi)."""
from __future__ import annotations

import ast
from pathlib import Path
from unittest.mock import patch

from engine.tinh_duyen import reading

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "engine" / "tinh_duyen" / "reading.py"


def test_tinh_duyen_reading_luu_nien_gan_uses_nam_am_lich_hien_tai() -> None:
    txt = TARGET.read_text(encoding="utf-8")
    tree = ast.parse(txt, filename=str(TARGET))
    found = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == "cur_year":
                    src = ast.unparse(node.value)
                    assert src == "nam_am_lich_hien_tai()", f"Unexpected cur_year assignment: {src}"
                    found = True
    assert found, "Không tìm thấy phép gán cur_year trong engine/tinh_duyen/reading.py"


def test_dinh_thoi_passes_lunar_year_range_to_luu_nien_markers() -> None:
    seen: list[tuple[int, int]] = []

    def _spy(la_so, year_range=(0, 0), birth_year=None):
        seen.append(year_range)
        return []

    la_so = {"dai_van": [], "menh_index": 2, "sao_q2": {}, "sao_q1": {}, "tu_hoa": {}, "sat_tinh": {}}
    with (
        patch("engine.tu_vi.from_birth.nam_am_lich_hien_tai", return_value=2026),
        patch("engine.tu_vi.dai_van_luu_nien_phu_the.luu_nien_phu_the_markers", side_effect=_spy),
    ):
        reading._dinh_thoi(la_so, 36, 0)
    assert seen == [(2026, 2029)]
