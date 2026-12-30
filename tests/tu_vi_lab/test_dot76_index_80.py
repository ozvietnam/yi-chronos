"""Khóa tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` bao phủ đủ `42` chuyên khảo đã gộp (`01..42`) sau mốc `80` PR."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_index_covers_all_42_merged_monographs_and_80_prs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    merged_42 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 42
    )
    assert len(merged_42) == 42
    for name in merged_42:
        assert name in md, f"Missing {name} in index"
    for tok in (
        "mốc `80` PR", "Danh mục `42` chuyên khảo",
        "#421", "#424", "#425", "#427", "#428", "#430", "#432", "#433",
        "#434", "#437", "#439", "#440", "#441", "#443", "#445", "#449", "#451",
        "1.224 / 6.312", "26.208", "144.000", "27,7778%", "#453", "#454", "#456",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "chờ ci" not in md.lower()
    assert "timeout" not in md.lower()
