"""Kiểm thử khóa hồi quy Đợt 164:
- Mục 8 trong 00-TONG-MUC-LUC-30-DOT.md khớp đúng mốc 161 PR & 69 chuyên khảo (01..69),
  đủ 10 PR mới (#614..#633) và đủ 4 tệp chuyên khảo 66..69 tồn tại thật.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs/nghien-cuu-tu-vi"
INDEX = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_dot164_index_161_prs_and_69_monographs() -> None:
    text = INDEX.read_text(encoding="utf-8")
    assert "## 7. Mốc `151` PR & `65` Chuyên Khảo Đã Gộp" in text
    assert "## 8. Mốc `161` PR & `69` Chuyên Khảo Đã Gộp" in text
    for pr_tag in ("#614", "#616", "#617", "#619", "#620", "#623", "#625", "#628", "#629", "#633"):
        assert pr_tag in text, f"Thiếu PR {pr_tag} trong Tổng Mục Lục"

    monographs = sorted(
        p.name for p in DOC_DIR.glob("[0-9][0-9]-*.md") if not p.name.startswith("00-")
    )
    assert len(monographs) == 69
    for fname in (
        "66-DAI-SO-SONG-HANH-LUU-TRU-VA-DO-PHU-DOC-TIEN-TRINH.md",
        "67-DAI-SO-DAU-QUAN-THIEN-LECH-VONG-DOI-GIA-DAO-VA-THAN-CU.md",
        "68-DAI-SO-DV-PHU-THE-NIEN-GIAI-CHET-VA-THIEN-QUAN-36.md",
        "69-KIEM-TOAN-SOAT-BAI-NGU-HANH-NEN-VA-BIEN-TAP.md",
    ):
        assert fname in monographs
        assert fname in text
