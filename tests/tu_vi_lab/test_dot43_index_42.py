"""Khóa tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` bao phủ đủ 22 chuyên khảo đã gộp (`01..22`)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_index_covers_all_22_merged_monographs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    all_22 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 22
    )
    assert len(all_22) == 22
    for name in all_22:
        assert name in md, f"Missing {name} in index"
    for tok in (
        "2.841", "2.891", "99,87%", "99,95%", "99,96%", "69,0 KB", "47", "323.196 B",
        "#331", "#332", "#344", "#347", "#348", "#349", "#350", "#353", "#355", "#356",
        "#359", "#360", "#366", "#368", "#370",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "timeout" not in md.lower()
