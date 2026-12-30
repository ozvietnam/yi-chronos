"""Kiểm thử Đợt 30: tổng mục lục `00-TONG-MUC-LUC-30-DOT.md` khớp tệp
đã gộp (`01`..`18`) và sửa guard `r.get("can")` trong `kiem_chung_dot_3.py`.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs" / "nghien-cuu-tu-vi"
INDEX_PATH = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"
DOT3_PATH = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_3.py"


def test_dot30_index_covers_all_merged_monographs() -> None:
    md = INDEX_PATH.read_text(encoding="utf-8")
    merged_01_18 = sorted(
        p.name for p in DOC_DIR.glob("*.md")
        if p.name[:2].isdigit() and 1 <= int(p.name[:2]) <= 18
    )
    assert len(merged_01_18) == 18
    for name in merged_01_18:
        assert name in md, f"Missing {name} in index"
    for tok in ("99,95%", "100,00%", "2.721", "51047", "10018", "10228"):
        assert tok in md, f"Missing token {tok!r}"


def test_dot3_uses_truthy_can_guard() -> None:
    src = DOT3_PATH.read_text(encoding="utf-8")
    assert 'if "can" in r and la_obj.can not in r["can"]:' not in src
    assert 'if r.get("can") and la_obj.can not in r["can"]:' in src
