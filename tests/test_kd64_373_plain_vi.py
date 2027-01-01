# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [373-KD64-01]: sạch 'Insight' & từ khởi nghiệp tiếng Anh trên đủ 64 quẻ Kinh Dịch."""
from __future__ import annotations

import re

from engine.yi_wiki.luan_sau_kinhdich import get_hexagram, list_hexagrams

_BAD_RE = re.compile(
    r"(Insight|project|feedback loop|AI-led|mentor|leader|organizer|"
    r"Stock crash|underlying|Startup|founding team|hire enterprise|CEO|\bIPO\b|paradigm|\bscale\b)",
    re.I,
)


def test_all_64_hexagrams_clean_373() -> None:
    hexas = list_hexagrams()
    assert len(hexas) == 64
    hits: list[str] = []
    for h in hexas:
        d = get_hexagram(h["slug"])
        assert d is not None
        blob = (d.get("description") or "") + "\n" + (d.get("body_markdown") or "")
        for m in _BAD_RE.findall(blob):
            hits.append(f"{h['slug']}:{m}")
    assert hits == [], f"Còn rò [373-KD64-01]: {hits[:20]}"
