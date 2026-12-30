"""Khóa tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` bao phủ đủ `47` chuyên khảo đã gộp (`01..47`) sau mốc `100` PR."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_index_covers_all_47_merged_monographs_and_100_prs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    merged_47 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 47
    )
    assert len(merged_47) == 47
    for name in merged_47:
        assert name in md, f"Missing {name} in index"
    for tok in (
        "mốc `100` PR", "Danh mục `47` chuyên khảo",
        "#481", "#482", "#486", "#487", "#488", "#489", "#493", "#495", "#496", "#497", "#498",
        "Dần + Tuất", "16,6667%", "+0,5417", "2,37×", "56 → 60", "74 → 82",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "chờ ci" not in md.lower()
    assert "timeout" not in md.lower()
