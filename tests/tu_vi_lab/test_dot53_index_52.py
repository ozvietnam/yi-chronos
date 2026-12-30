"""Khóa tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` bao phủ đủ 27 chuyên khảo đã gộp (`01..27`) + 2 chờ CI (`28..29`)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_index_covers_all_27_merged_and_2_pending_monographs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    merged_27 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 27
    )
    assert len(merged_27) == 27
    for name in merged_27:
        assert name in md, f"Missing {name} in index"
    for pending in (
        "28-DOI-CHIEU-85-BIET-DANH-CO-TICH-VA-STAR-ALIASES.md",
        "29-KIEM-TOAN-Q4-CHIEU-DOM-KINH-VA-NHAP-COT-TIEN-KINH.md",
    ):
        assert pending in md, f"Missing pending {pending} in index"
    for tok in (
        "49", "2.891", "99,96%", "99,95%", "8.928", "9,87×", "167",
        "#366", "#370", "#375", "#377", "#378", "#382", "#384", "#386", "#388", "#391",
    ):
        assert tok in md, f"Missing token {tok!r}"
    assert "timeout" not in md.lower()
