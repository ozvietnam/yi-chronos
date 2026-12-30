"""Khóa tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` bao phủ đủ 29 chuyên khảo đã gộp (`01..29`) sau 53 đợt."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_index_covers_all_29_merged_monographs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    merged_29 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 29
    )
    assert len(merged_29) == 29
    for name in merged_29:
        assert name in md, f"Missing {name} in index"
    for tok in (
        "53", "2.891", "99,96%", "99,95%", "8.928", "9,87×", "167",
        "109 / 109", "101 / 109", "92,66%", "1.405.840", "670", "106",
        "203", "20", "16", "Lục nhật:",
        "1.401.973 B", "1.434.390 B", "Đã gộp", "#373", "#393", "#383",
        "#366", "#370", "#375", "#377", "#378", "#382", "#384", "#386", "#388", "#391",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "chờ ci" not in md.lower()
    assert "timeout" not in md.lower()
