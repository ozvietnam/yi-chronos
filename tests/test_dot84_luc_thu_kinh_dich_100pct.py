"""Khóa Đợt 84: mở rộng Tự điển Lục Thư `2.904 -> 2.948` (+44 chữ), đạt `100,00%` độ phủ *Kinh Dịch Tâm Pháp*."""
from __future__ import annotations

import re
from pathlib import Path

from engine.yi_wiki.char_etymology import load_char_etymology_pack, lookup_character_etymology

ROOT = Path(__file__).resolve().parents[1]
_HAN_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
_LEAK_RE = re.compile(
    r"\b(?:t_0|t_now|t_query|XNK|ADR-\d+|AST|JSON|pytest|worktree|commit|merge|branch|CEO|ozvietnam|modern)\b",
    re.I,
)
_GLUED_CJK_RE = re.compile(r"[a-zA-ZÀ-ỹ][\u4e00-\u9fff]|[\u4e00-\u9fff][a-zA-ZÀ-ỹ]")


def test_dot84_luc_thu_2948_covers_100pct_kinh_dich_tam_phap() -> None:
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 2948
    assert len({e["char"] for e in chars}) == len(chars)

    added = chars[2904:2948]
    assert len(added) == 44
    for e in added:
        blob = " | ".join([e["ancientCoreSenseVi"], e["modernFalseFriendVi"], *e["eraOrSchoolShifts"]])
        assert not _LEAK_RE.search(blob), f"Leak in {e['char']}: {blob}"
        assert not _GLUED_CJK_RE.search(blob), f"Glued CJK-VN in {e['char']}: {blob}"
        assert "?" not in blob, f"Uncertain mark in {e['char']}: {blob}"
        assert e["sourceLicenseSpdx"] == "PUBLIC-DOMAIN"
        assert e["schools"] == ["chu_dich"]
        assert lookup_character_etymology(e["char"])["char"] == e["char"]
        assert lookup_character_etymology(e["simplifiedChar"])["char"] == e["char"]

    known = {e["char"] for e in chars} | {e["simplifiedChar"] for e in chars}
    kd_txt = (ROOT / "data/published_books/kinh-dich-tam-phap/Kinh-Dich-Tam-Phap-v1.0.md").read_text(encoding="utf-8")
    all_han = _HAN_RE.findall(kd_txt)
    missing = sorted({ch for ch in all_han if ch not in known})
    assert len(all_han) >= 2200
    assert missing == [], f"Still missing CJK chars in Kinh-Dich-Tam-Phap: {missing}"
