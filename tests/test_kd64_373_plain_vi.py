# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [373-KD64-01]: sạch 'Insight' & từ khởi nghiệp tiếng Anh trên đủ 64 quẻ Kinh Dịch."""
from __future__ import annotations

import re

from engine.yi_wiki.luan_sau_kinhdich import (
    _HEXAGRAM_TO_FILE,
    extract_loi_kinh_and_hao_brief,
    get_hexagram,
    list_hexagrams,
)

_BAD_RE = re.compile(
    r"(Insight|project|feedback loop|AI-led|mentor|leader|organizer|"
    r"Stock crash|underlying|Startup|founding team|hire enterprise|\bCEO\b|\bIPO\b|paradigm|\bscale\b|"
    r"\bnewbie\b|\bsponsor\b|\bpanic\b|\bclique\b|\bfaction\b|\bintern\b|\bguest\b|\bhire\b|"
    r"\bcommunication\b|\bloyal\b|\bmodern\b|ngươi tin|Góc nhìn cốt lõi chấn động|"
    r"\bscope\b|\bfreelancer\b|\bdemo\b|\brepetition\b)",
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
        if h["slug"] == "thai":
            assert "Đây là điểm sâu sắc nhất" in blob
            assert "Đây là Điểm sâu sắc nhất" not in blob
        if h["slug"] == "quan":
            assert "nguyên tắc vòng phản hồi cốt lõi" in blob
        if h["slug"] == "lam":
            assert "Điểm sâu sắc" in blob
            assert "Góc nhìn cốt lõi ĐẮT" not in blob
        if h["slug"] == "lu":
            assert "khách vãng lai" in blob
            assert "thực tập sinh, khách)" not in blob
            assert "Người làm tự do cho 1 bản thử nhỏ" in blob
        if h["slug"] == "khue":
            assert "phạm vi vừa sức" in blob
        if h["slug"] == "ton-hexagram":
            assert "Giao tiếp = lặp lại đều đặn" in blob
    assert hits == [], f"Còn rò [373-KD64-01]: {hits[:20]}"


def test_extract_insight_cot_preserved_373() -> None:
    with_insight = []
    for (upper, lower), rel in _HEXAGRAM_TO_FILE.items():
        res = extract_loi_kinh_and_hao_brief(upper, lower, 1)
        if res["insight_cot"]:
            with_insight.append(rel)
    assert len(with_insight) >= 16, f"Mất insight_cot, chỉ còn {len(with_insight)}/64: {with_insight}"
