# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 59: toàn bộ từ điển `engine.bat_tu.concept_glossary` sạch tiếng Anh kỹ thuật
và không rò mã nội bộ (`Iron Rule`, `Engine ... .py`, `Day Master`, `DM`, `Paradigm`, `case `)
ra giao diện người dùng.
"""
from __future__ import annotations

import re

from engine.bat_tu.concept_glossary import (
    GLOSSARY,
    auto_highlight_text,
    glossary_explain,
    render_concept_markdown,
)

_FORBIDDEN_RE = re.compile(
    r"(Day Master|\bDM\b|Iron Rule|\bEngine\b|\.py\b|\bwire\b|\bdominant\b|\bconfirm\b|\bparadigm\b|\bcase\s+\d+)",
    re.IGNORECASE,
)


def test_glossary_clean_vietnamese_for_all_entries() -> None:
    assert len(GLOSSARY) >= 30
    leaks: list[str] = []
    for key, cd in GLOSSARY.items():
        fields = [
            cd.ten_han_viet,
            cd.nghia_co_ban,
            cd.han_viet_explained,
            cd.iron_rule_link,
            render_concept_markdown(key),
        ]
        for ts in cd.trich_sach:
            fields.append(ts.get("sach", ""))
            fields.append(ts.get("noi_dung", ""))
        for txt in fields:
            m = _FORBIDDEN_RE.search(txt or "")
            if m:
                leaks.append(f"{key}: {m.group(0)!r} in {txt[:100]!r}")
    assert not leaks, "\n".join(leaks)


def test_glossary_lookup_and_highlight_still_work() -> None:
    tip = glossary_explain("nhật_chủ", depth="tooltip")
    assert tip is not None and "Nhật Chủ" in tip["ten"]
    hits = auto_highlight_text("Lá này xét Nhật Chủ và Tòng Cách để chọn Dụng Thần.")
    keys = {h["key"] for h in hits}
    assert {"nhật_chủ", "tòng_cách", "dụng_thần"}.issubset(keys)
