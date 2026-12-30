"""Regression test for Đợt 24 Tử Vi: Lục Thư expansion `2.681 -> 2.721` (+40 chars).

Fixes 4 classic Traditional-vs-Simplified homograph collapses on Traditional pass-1 lookup (`須/發/獲/術` vs
`鬚/髮/穫/朮`; Simplified pass-2 still resolves to the earlier entry), Ming woodblock variants in *Đạo Tạng 1445 CE* (`尅/冨/衆/鷄/儘/饑/...`),
and completes `tuvidauso-zh` HTML missing glyphs (`延/扳/渺/垢/徽/巴/插/琪/詔/葺/屢`):
- `dao-tang-tu-vi-dau-so`: `98,94% -> 99,95%` (26.559/26.572)
- `tu-vi-dau-so-toan-thu-viet`: `99,54% -> 99,60%` (55.070/55.289)
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from engine.yi_wiki.char_etymology import load_char_etymology_pack, lookup_character_etymology

ROOT = Path(__file__).resolve().parents[1]
_HAN_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
_LEAK_RE = re.compile(
    r"\b(?:t_0|t_now|t_query|XNK|ADR-\d+|AST|JSON|pytest|worktree|commit|merge|branch|CEO|ozvietnam)\b",
    re.I,
)
_GLUED_CJK_RE = re.compile(r"[a-zA-ZÀ-ỹ][\u4e00-\u9fff]|[\u4e00-\u9fff][a-zA-ZÀ-ỹ]")


def test_dot24_luc_thu_near_100_coverage() -> None:
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 2721, f"Expected >= 2721 chars, got {len(chars)}"
    assert len({e["char"] for e in chars}) == len(chars), "Duplicate Traditional char!"

    for e in chars[2681:]:
        blob = " | ".join([e["ancientCoreSenseVi"], e["modernFalseFriendVi"], *e["eraOrSchoolShifts"]])
        assert not _LEAK_RE.search(blob), f"Leak in {e['char']}: {blob}"
        assert not _GLUED_CJK_RE.search(blob), f"Glued CJK-VN in {e['char']}: {blob}"
        assert e["sourceLicenseSpdx"] == "PUBLIC-DOMAIN"

    known = {e["char"] for e in chars} | {e["simplifiedChar"] for e in chars}
    dt_txt = (ROOT / "data/restored_books/dao-tang-tu-vi-dau-so/content.md").read_text(encoding="utf-8")
    dt_counts = Counter(_HAN_RE.findall(dt_txt))
    dt_cov = 100.0 * sum(n for ch, n in dt_counts.items() if ch in known) / sum(dt_counts.values())
    assert dt_cov >= 99.9, f"Expected >= 99.9% on Dao Tang, got {dt_cov:.2f}%"

    tt_txt = (ROOT / "data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md").read_text(encoding="utf-8")
    tt_counts = Counter(_HAN_RE.findall(tt_txt))
    tt_cov = 100.0 * sum(n for ch, n in tt_counts.items() if ch in known) / sum(tt_counts.values())
    assert tt_cov >= 99.58, f"Expected >= 99.58% on Toan Thu Viet, got {tt_cov:.2f}%"

    # Homograph collapse locks: Traditional pass 1 resolves distinct entries
    assert lookup_character_etymology("須")["radical"] == "頁"
    assert lookup_character_etymology("須")["lucThu"] == "HOI_Y"
    assert lookup_character_etymology("鬚")["radical"] == "髟"
    assert lookup_character_etymology("發")["radical"] == "癶"
    assert lookup_character_etymology("髮")["radical"] == "髟"
    assert lookup_character_etymology("獲")["radical"] == "犬"
    assert lookup_character_etymology("穫")["radical"] == "禾"
    assert lookup_character_etymology("術")["radical"] == "行"
    assert lookup_character_etymology("朮")["radical"] == "木"

    # Khang Hi verified radicals & Han-Viet readings
    assert lookup_character_etymology("尅")["radical"] == "寸"
    assert lookup_character_etymology("冨")["radical"] == "冖"
    assert lookup_character_etymology("衆")["radical"] == "血"
    assert lookup_character_etymology("廼")["radical"] == "廴"
    assert lookup_character_etymology("巴")["radical"] == "己"
    assert lookup_character_etymology("愴")["hanViet"] == "sảng"
    assert lookup_character_etymology("延")["hanViet"] == "diên"
    assert lookup_character_etymology("詔")["simplifiedChar"] == "诏"
    assert lookup_character_etymology("屢")["simplifiedChar"] == "屡"
    assert "Vũ Môn" in lookup_character_etymology("跳")["eraOrSchoolShifts"][0]
    assert "chúc họa" in lookup_character_etymology("屢")["eraOrSchoolShifts"][0]
