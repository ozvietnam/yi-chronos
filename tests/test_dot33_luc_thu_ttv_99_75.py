"""Regression test for Đợt 33 Tử Vi: Lục Thư expansion `2.721 -> 2.773` (+52 chars).

Pushes *Toàn Thư Việt* (`tu-vi-dau-so-toan-thu-viet`) from `99,60%` (`55.070/55.289`) to
`99,75%` (`55.149/55.289`, only `128` unique missing chars / `140` tokens remaining),
while preserving *Đạo Tạng 1445 CE* at `99,95%` (`26.559/26.572`).
All 52 additions have Kangxi-verified radicals, zero duplicate Traditional entries,
and zero simplified pass-2 collisions.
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


def test_dot33_luc_thu_2773_and_ttv_99_75() -> None:
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 2773, f"Expected >= 2773 chars, got {len(chars)}"
    assert len({e["char"] for e in chars}) == len(chars)

    new_batch = chars[2721:2773]
    assert len(new_batch) == 52
    for e in new_batch:
        blob = " | ".join([e["ancientCoreSenseVi"], e["modernFalseFriendVi"], *e["eraOrSchoolShifts"]])
        assert not _LEAK_RE.search(blob), f"Leak in {e['char']}: {blob}"
        assert not _GLUED_CJK_RE.search(blob), f"Glued CJK-VN in {e['char']}: {blob}"
        assert e["sourceLicenseSpdx"] == "PUBLIC-DOMAIN"
        assert lookup_character_etymology(e["char"])["char"] == e["char"]

    known = {e["char"] for e in chars} | {e["simplifiedChar"] for e in chars}
    tt_txt = (ROOT / "data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md").read_text(encoding="utf-8")
    tt_counts = Counter(_HAN_RE.findall(tt_txt))
    tt_cov = 100.0 * sum(n for ch, n in tt_counts.items() if ch in known) / sum(tt_counts.values())
    assert tt_cov >= 99.74, f"Expected >= 99.74% on Toan Thu Viet, got {tt_cov:.4f}%"

    dt_txt = (ROOT / "data/restored_books/dao-tang-tu-vi-dau-so/content.md").read_text(encoding="utf-8")
    dt_counts = Counter(_HAN_RE.findall(dt_txt))
    dt_cov = 100.0 * sum(n for ch, n in dt_counts.items() if ch in known) / sum(dt_counts.values())
    assert dt_cov >= 99.95, f"Expected >= 99.95% on Dao Tang, got {dt_cov:.4f}%"

    # Audit fixes locked
    assert "tên riêng" in lookup_character_etymology("勃")["ancientCoreSenseVi"]
    assert "oán hận" in lookup_character_etymology("恨")["eraOrSchoolShifts"][0]
    assert "phủng trất" in lookup_character_etymology("櫛")["eraOrSchoolShifts"][0]
    assert "phủng trất" in lookup_character_etymology("輦")["eraOrSchoolShifts"][0]
    assert "Q2" in lookup_character_etymology("蜚")["eraOrSchoolShifts"][0]
    assert "Q2" in lookup_character_etymology("赴")["eraOrSchoolShifts"][0]
    assert "Q2" in lookup_character_etymology("茫")["eraOrSchoolShifts"][0]
    assert "Q2–Q3" in lookup_character_etymology("戎")["eraOrSchoolShifts"][0]
    assert "Q3" in lookup_character_etymology("嫉")["eraOrSchoolShifts"][0]
    assert "mục lục" in lookup_character_etymology("轂")["eraOrSchoolShifts"][0]

    # Verified Khang Hi radicals & readings
    assert lookup_character_etymology("旨")["radical"] == "日"
    assert lookup_character_etymology("厭")["radical"] == "厂"
    assert lookup_character_etymology("蜚")["radical"] == "虫"
    assert lookup_character_etymology("奉")["radical"] == "大"
    assert lookup_character_etymology("轂")["radical"] == "車"
    assert lookup_character_etymology("輦")["radical"] == "車"
    assert lookup_character_etymology("勃")["radical"] == "力"
    assert lookup_character_etymology("翅")["radical"] == "羽"
    assert lookup_character_etymology("戎")["radical"] == "戈"
    assert lookup_character_etymology("杻")["radical"] == "木"
    assert lookup_character_etymology("嫩")["radical"] == "女"
    assert lookup_character_etymology("況")["radical"] == "水"
