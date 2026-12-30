# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 43: chiến lược sức khỏe 3 tháng / 1 năm động theo 5 hành Nhật chủ,
không còn gắn cứng hồ sơ Mộc / đau nửa đầu trái / Lập Hạ cho mọi người dùng."""
from __future__ import annotations

from engine.dong_y.health_synthesis import build_health_synthesis, render_synthesis_markdown


def test_health_strategy_differs_across_all_five_elements() -> None:
    samples = [
        "1990-01-10T09:30:00",
        "1990-01-12T09:30:00",
        "1990-01-14T09:30:00",
        "1990-01-16T09:30:00",
        "1990-01-18T09:30:00",
    ]
    elements: set[str] = set()
    strats_3m: set[str] = set()
    strats_1y: set[str] = set()
    for dt in samples:
        syn = build_health_synthesis(dt, "Asia/Ho_Chi_Minh", current_year=2027)
        md = render_synthesis_markdown(syn)
        elements.add(syn.day_master_element)
        strats_3m.add(syn.chien_luoc_3_thang)
        strats_1y.add(syn.chien_luoc_1_nam)
        for bad in ("đau nửa đầu trái", "Lập Hạ → Tiểu Thử", "640 + 260.50.30.80", "Chưa input", "TTT ch.26"):
            assert bad not in md, (dt, bad)
        assert syn.day_master_element.title() in syn.chien_luoc_3_thang
        assert "2027" in syn.chien_luoc_1_nam
    assert elements == {"mộc", "hỏa", "thổ", "kim", "thủy"}
    assert len(strats_3m) == 5
    assert len(strats_1y) == 5
