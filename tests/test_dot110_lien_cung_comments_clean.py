"""Hồi quy Đợt 110: dọn nốt ghi chú cá nhân trong docstring/comment và mã 'Q40' ở lien_cung.py."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIEN_CUNG = ROOT / "engine/tu_vi/phu_the/lien_cung.py"

FORBIDDEN_COMMENTS = re.compile(
    r"founder\s+confirm|anh\s+confirm|\b2026-06-08\b|chân dung anh|lá số anh|Q40 'Phùng Tướng|"
    r"\banh\s+có\b|\bem\s+verdict\b|\bengine\s+em\b",
    re.I,
)


def test_lien_cung_entire_file_clean_of_personal_notes_and_q40_display() -> None:
    text = LIEN_CUNG.read_text(encoding="utf-8")
    hits = FORBIDDEN_COMMENTS.findall(text)
    assert not hits, f"Còn ghi chú riêng/mã nội bộ trong lien_cung.py: {hits}"
    assert "Phép 'Phùng Tướng khán Phủ'" in text
