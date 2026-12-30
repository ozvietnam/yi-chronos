"""Khóa tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` bao phủ đủ `45` chuyên khảo đã gộp (`01..45`) sau mốc `90` PR."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_index_covers_all_45_merged_monographs_and_90_prs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    merged_45 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 45
    )
    assert len(merged_45) == 45
    for name in merged_45:
        assert name in md, f"Missing {name} in index"
    for tok in (
        "mốc `90` PR", "Danh mục `45` chuyên khảo",
        "#453", "#454", "#456", "#457", "#462", "#470", "#471", "#472", "#473", "#476",
        "2.948", "100,00%", "1.536", "528", "144", "65,7407%",
        "#481", "#482", "#486",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "chờ ci" not in md.lower()
    assert "timeout" not in md.lower()
