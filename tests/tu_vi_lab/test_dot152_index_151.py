"""Kiểm thử khóa hồi quy Đợt 152:
- Mục 6 & Mục 7 trong 00-TONG-MUC-LUC-30-DOT.md khớp đúng số lượng PR (145 -> 151), số chuyên khảo (63 -> 65)
  và toàn bộ 65 tệp chuyên khảo tồn tại thật trên docs/nghien-cuu-tu-vi/.
- Đính chính số đo PR #556 (691 -> 0 vết lộ, tiêu đề PR: 71+) không còn ghi nhầm '310+'.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs/nghien-cuu-tu-vi"
INDEX = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_dot152_index_151_prs_and_65_monographs() -> None:
    text = INDEX.read_text(encoding="utf-8")
    assert "## 6. Mốc `145` PR & `63` Chuyên Khảo Đã Gộp" in text
    assert "## 7. Mốc `151` PR & `65` Chuyên Khảo Đã Gộp" in text
    assert "310+" not in text
    assert "691 → 0" in text
    assert "tiêu đề PR: `71+`" in text

    for pr_tag in ("#596", "#599", "#603", "#604", "#608", "#612"):
        assert pr_tag in text, f"Thiếu PR {pr_tag} trong Tổng Mục Lục"

    monographs = sorted(
        p.name for p in DOC_DIR.glob("[0-9][0-9]-*.md") if not p.name.startswith("00-")
    )
    assert len(monographs) >= 65
    for fname in (
        "64-KIEM-TOAN-INTERPRETATION-CUNG-READING-VA-DEEP-CUNG.md",
        "65-DAI-SO-DUYEN-DAO-HOA-VAN-VA-6-CUC-THAI-DO-SO-PHAN.md",
    ):
        assert fname in monographs
        assert fname in text
