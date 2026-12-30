"""Regression test for Đợt 40 Tử Vi: Lục Thư expansion `2.841 -> 2.891` (+50 chars).

Pushes *Toàn Thư Việt* (`tu-vi-dau-so-toan-thu-viet`) to `99,96%` (`55.267/55.289`,
only 10 glyphs left: 2 homographs `锺`/`着` + 8 OCR/woodblock variants `轝`/`茍`/`玫`/`淜`/`浽`/`租`/`溅`/`侦`)
while preserving *Đạo Tạng 1445 CE* at `99,95%` (`26.559/26.572`, 6 OCR glyphs).
Combined coverage across both Ming canonical corpora: `81.826 / 81.861 = 99,96%`.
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


def test_dot40_luc_thu_2891_complete_ming_corpora() -> None:
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 2891, f"Expected >= 2891 chars, got {len(chars)}"
    assert len({e["char"] for e in chars}) == len(chars)

    new_batch = chars[2841:2891]
    assert len(new_batch) == 50
    for e in new_batch:
        blob = " | ".join([e["ancientCoreSenseVi"], e["modernFalseFriendVi"], *e["eraOrSchoolShifts"]])
        assert not _LEAK_RE.search(blob), f"Leak in {e['char']}: {blob}"
        assert not _GLUED_CJK_RE.search(blob), f"Glued CJK-VN in {e['char']}: {blob}"
        assert e["sourceLicenseSpdx"] == "PUBLIC-DOMAIN"
        assert lookup_character_etymology(e["char"])["char"] == e["char"]
        assert lookup_character_etymology(e["simplifiedChar"])["char"] == e["char"]

    known = {e["char"] for e in chars} | {e["simplifiedChar"] for e in chars}
    tt_txt = (ROOT / "data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md").read_text(encoding="utf-8")
    tt_counts = Counter(_HAN_RE.findall(tt_txt))
    tt_cov = 100.0 * sum(n for ch, n in tt_counts.items() if ch in known) / sum(tt_counts.values())
    assert tt_cov >= 99.95, f"Expected >= 99.95% on Toan Thu Viet, got {tt_cov:.4f}%"

    dt_txt = (ROOT / "data/restored_books/dao-tang-tu-vi-dau-so/content.md").read_text(encoding="utf-8")
    dt_counts = Counter(_HAN_RE.findall(dt_txt))
    dt_cov = 100.0 * sum(n for ch, n in dt_counts.items() if ch in known) / sum(dt_counts.values())
    assert dt_cov >= 99.95, f"Expected >= 99.95% on Dao Tang, got {dt_cov:.4f}%"

    # Verified tricky PRC simplifications & Khang Hi radicals
    assert lookup_character_etymology("殞")["simplifiedChar"] == "殒"
    assert lookup_character_etymology("殞")["radical"] == "歹"
    assert lookup_character_etymology("御")["radical"] == "彳"
    assert lookup_character_etymology("臏")["radical"] == "肉"
    assert lookup_character_etymology("梵")["radical"] == "木"
    assert lookup_character_etymology("黜")["radical"] == "黑"
    assert lookup_character_etymology("監")["radical"] == "皿"
    assert lookup_character_etymology("敷")["radical"] == "攴"
    assert lookup_character_etymology("趙")["radical"] == "走"
    # Audit R1 fixes locked
    assert "biên địch kiều" in lookup_character_etymology("宋")["eraOrSchoolShifts"][0]
    assert "biên địch kiều" in lookup_character_etymology("編")["eraOrSchoolShifts"][0]
    assert "Q3" in lookup_character_etymology("殞")["eraOrSchoolShifts"][0]
    assert lookup_character_etymology("朵")["lucThu"] == "TUONG_HINH"
    assert lookup_character_etymology("疢")["lucThu"] == "HOI_Y"
    assert lookup_character_etymology("卸")["lucThu"] == "HOI_Y"
    assert lookup_character_etymology("御")["lucThu"] == "HOI_Y"
