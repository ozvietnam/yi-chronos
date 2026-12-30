"""Khóa tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` bao phủ đủ `57` chuyên khảo đã gộp (`01..57`) sau mốc `125` PR."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_index_covers_all_57_merged_monographs_and_125_prs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    merged_57 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 57
    )
    assert len(merged_57) == 57
    for name in merged_57:
        assert name in md, f"Missing {name} in index"
    for tok in (
        "Mốc `125` PR đã gộp", "`57` chuyên khảo",
        "#502", "#503", "#507", "#508", "#509", "#510", "#512", "#515", "#517", "#518",
        "#520", "#523", "#527", "#529", "#530", "#531", "#532", "#536", "#537",
        "#539", "#543", "#545", "#547", "#550", "#551", "#552",
        "HUNG THẮNG / CÁT THẮNG / HÒA", "Ca 303", "Ca 303b", "3.650 → 0", "36/240 → 0/240", "6.872 → 0",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "chờ ci" not in md.lower()
    assert "timeout" not in md.lower()
    assert "#499" not in md
    assert "Ca 302" not in md.split("## 5.")[1]
