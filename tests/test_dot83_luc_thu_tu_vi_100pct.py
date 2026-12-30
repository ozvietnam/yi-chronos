"""Khóa Đợt 83: mở rộng Tự điển Lục Thư `2.891 -> 2.904` (+13 chữ), đạt `100,00%` độ phủ toàn bộ `data/tu_vi/*.json`."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.yi_wiki.char_etymology import load_char_etymology_pack, lookup_character_etymology

ROOT = Path(__file__).resolve().parents[1]
_HAN_RE = re.compile(r"[\u4e00-\u9fff]")
_LEAK_RE = re.compile(
    r"\b(?:t_0|t_now|t_query|XNK|ADR-\d+|AST|JSON|pytest|worktree|commit|merge|branch|CEO|ozvietnam|modern)\b",
    re.I,
)
_GLUED_CJK_RE = re.compile(r"[a-zA-ZÀ-ỹ][\u4e00-\u9fff]|[\u4e00-\u9fff][a-zA-ZÀ-ỹ]")


def test_dot83_luc_thu_2904_covers_100pct_data_tu_vi() -> None:
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 2904
    assert len({e["char"] for e in chars}) == len(chars)

    added = chars[2891:2904]
    assert len(added) == 13
    expected_chars = {"龔", "魯", "霸", "鳴", "仄", "着", "押", "拿", "杳", "隅", "昳", "講", "躬"}
    assert {e["char"] for e in added} == expected_chars

    for e in added:
        blob = " | ".join([e["ancientCoreSenseVi"], e["modernFalseFriendVi"], *e["eraOrSchoolShifts"]])
        assert not _LEAK_RE.search(blob), f"Leak in {e['char']}: {blob}"
        assert not _GLUED_CJK_RE.search(blob), f"Glued CJK-VN in {e['char']}: {blob}"
        assert "?" not in blob, f"Uncertain mark in {e['char']}: {blob}"
        assert e["sourceLicenseSpdx"] == "PUBLIC-DOMAIN"
        assert lookup_character_etymology(e["char"])["char"] == e["char"]
        assert lookup_character_etymology(e["simplifiedChar"])["char"] == e["char"]

    known = {e["char"] for e in chars} | {e["simplifiedChar"] for e in chars}
    total_tok = 0
    missing: list[tuple[str, str]] = []
    for p in sorted((ROOT / "data" / "tu_vi").glob("*.json")):
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for ch in _HAN_RE.findall(txt):
            total_tok += 1
            if ch not in known:
                missing.append((p.name, ch))
    assert total_tok >= 13900
    assert missing == [], f"Still missing CJK chars in data/tu_vi/*.json: {missing[:20]}"
