"""Khóa tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` bao phủ đủ 32 chuyên khảo đã gộp (`01..32`) sau mốc 60 PR."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_index_covers_all_32_merged_monographs_and_60_prs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    merged_32 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 32
    )
    assert len(merged_32) == 32
    for name in merged_32:
        assert name in md, f"Missing {name} in index"
    for tok in (
        "mốc `60` PR", "Danh mục `32` chuyên khảo", "71185", "168/168", "411 → 414", "1045654",
        "#399", "#405", "#407", "#408", "#409", "#410", "#412",
        "5834", "5903", "17760", "37/39", "86/98", "40/17",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "chờ ci" not in md.lower()
    assert "timeout" not in md.lower()
