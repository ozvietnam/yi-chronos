# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 431: làm sạch trích dẫn chấn thương cá nhân (`đứt gân`, `founder`,
`Nhật chủ`) trong `engine/bat_tu/suc_khoe_sau.py`, giữ nguyên ánh xạ `CHAN_THUONG_MAP`.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.suc_khoe_sau import (
    CHAN_THUONG_MAP,
    ELEMENT_HEALTH_DEEP,
    analyze_suc_khoe_sau,
    render_suc_khoe_sau_markdown,
)

_ROOT = Path(__file__).resolve().parent.parent


def test_dot431_suc_khoe_sau_source_and_outputs_clean() -> None:
    src = (_ROOT / "engine/bat_tu/suc_khoe_sau.py").read_text(encoding="utf-8").lower()
    for bad in ("đứt gân", "mới mổ", "founder", "anh duyệt", "nhật chủ"):
        assert bad not in src, bad

    # Vẫn giữ nguyên khóa tra cứu phổ quát trong CHAN_THUONG_MAP
    assert "gân" in CHAN_THUONG_MAP
    assert "đầu gối" in CHAN_THUONG_MAP
    assert "mộc" in ELEMENT_HEALTH_DEEP

    tu_tru = cast_bat_tu(
        birth_datetime_local="1990-07-08T10:30:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )["tu_tru"]
    res = analyze_suc_khoe_sau(tu_tru, chan_thuong="mỏi gân đầu gối", current_age=36)
    raw = json.dumps(res.to_dict(), ensure_ascii=False).lower()
    md = render_suc_khoe_sau_markdown(res).lower()
    for bad in ("đứt gân", "founder", "nhật chủ"):
        assert bad not in raw, bad
        assert bad not in md, bad
    assert "bản mệnh (can ngày)" in md
    assert len(res.chan_thuong_analysis["matches"]) >= 2
