"""Regression test for Đợt 39 Tử Vi: Lục Thư expansion `2.773 -> 2.841` (+68 chars).

Pushes *Toàn Thư Việt* (`tu-vi-dau-so-toan-thu-viet`) from `99,75%` (`55.149/55.289`) to
`99,87%` (`55.217/55.289`, only `60` unique chars / `72` tokens remaining, incl. OCR variants),
while preserving *Đạo Tạng 1445 CE* at `99,95%` (`26.559/26.572`).
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from engine.yi_wiki.char_etymology import load_char_etymology_pack, lookup_character_etymology

ROOT = Path(__file__).resolve().parents[1]
_HAN_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
_LEAK_RE = re.compile(
    r"\b(?:t_0|t_now|t_query|XNK|ADR-\d+|AST|JSON|pytest|worktree|commit|merge|branch|CEO|ozvietnam|modern)\b",
    re.I,
)
_GLUED_CJK_RE = re.compile(r"[a-zA-ZÀ-ỹ][\u4e00-\u9fff]|[\u4e00-\u9fff][a-zA-ZÀ-ỹ]")


def test_dot39_luc_thu_2841_and_ttv_99_87() -> None:
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 2841, f"Expected >= 2841 chars, got {len(chars)}"
    assert len({e["char"] for e in chars}) == len(chars)

    new_batch = chars[2773:2841]
    assert len(new_batch) == 68
    for e in new_batch:
        blob = " | ".join([e["ancientCoreSenseVi"], e["modernFalseFriendVi"], *e["eraOrSchoolShifts"]])
        assert not _LEAK_RE.search(blob), f"Leak in {e['char']}: {blob}"
        assert not _GLUED_CJK_RE.search(blob), f"Glued CJK-VN in {e['char']}: {blob}"
        assert e["sourceLicenseSpdx"] == "PUBLIC-DOMAIN"
        assert lookup_character_etymology(e["char"])["char"] == e["char"]
        assert lookup_character_etymology(e["simplifiedChar"])["char"] == e["char"]

    # Audit fixes locked
    assert lookup_character_etymology("蒞")["hanViet"] == "lỵ"
    assert "lỵ chính sự" in lookup_character_etymology("蒞")["eraOrSchoolShifts"][0]
    assert "心/小" not in lookup_character_etymology("慕")["modernFalseFriendVi"]
    assert "thảng" in lookup_character_etymology("帑")["modernFalseFriendVi"]

    known = {e["char"] for e in chars} | {e["simplifiedChar"] for e in chars}
    tt_txt = (ROOT / "data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md").read_text(encoding="utf-8")
    tt_counts = Counter(_HAN_RE.findall(tt_txt))
    tt_cov = 100.0 * sum(n for ch, n in tt_counts.items() if ch in known) / sum(tt_counts.values())
    assert tt_cov >= 99.86, f"Expected >= 99.86% on Toan Thu Viet, got {tt_cov:.4f}%"

    dt_txt = (ROOT / "data/restored_books/dao-tang-tu-vi-dau-so/content.md").read_text(encoding="utf-8")
    dt_counts = Counter(_HAN_RE.findall(dt_txt))
    dt_cov = 100.0 * sum(n for ch, n in dt_counts.items() if ch in known) / sum(dt_counts.values())
    assert dt_cov >= 99.95, f"Expected >= 99.95% on Dao Tang, got {dt_cov:.4f}%"

    # Verified Khang Hi radicals (including tricky ones)
    for ch, rad in (
        ("彀", "弓"), ("靡", "非"), ("孛", "子"), ("帑", "巾"), ("戾", "戶"),
        ("黨", "黑"), ("髡", "髟"), ("厥", "厂"), ("獻", "犬"), ("肯", "肉"),
        ("韓", "韋"), ("臥", "臣"), ("蠟", "虫"), ("箔", "竹"), ("釧", "金"), ("榴", "木"),
    ):
        assert lookup_character_etymology(ch)["radical"] == rad, ch
