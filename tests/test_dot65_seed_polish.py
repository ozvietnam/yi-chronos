# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 65: dọn 2 ghi chú P3 cuối ở `thieu_vi_hoa_paradigm.json` (dùng bởi
`tam_nguyen_cuu_van.build_context(2026)`) và `balliett_tone_color.json`.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.yi_wiki.tam_nguyen_cuu_van import build_context

ROOT = Path(__file__).resolve().parents[1]


def test_tam_nguyen_2026_no_engine_jargon() -> None:
    out = build_context(2026)
    assert "Engine" not in out
    assert "YI-Chronos" not in out
    assert "sáng tỏ tri thức dịch học" in out


def test_balliett_tone_color_paradigm_clean() -> None:
    data = json.loads((ROOT / "data/than_so/master/balliett_tone_color.json").read_text(encoding="utf-8"))
    p = data["paradigm"]
    for bad in ("quan-sát", "GAP", "predict", "Multi-school", "layer"):
        assert bad not in p, p
