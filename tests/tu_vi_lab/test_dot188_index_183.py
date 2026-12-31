"""Kiểm thử khóa hồi quy Đợt 188:
- Mục 9 trong 00-TONG-MUC-LUC-30-DOT.md khớp đúng mốc 183 PR & 79 chuyên khảo (01..79),
  đủ 22 PR mới (#643..#698) và đủ 10 tệp chuyên khảo 70..79 tồn tại thật.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs/nghien-cuu-tu-vi"
INDEX = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"


def test_dot188_index_183_prs_and_79_monographs() -> None:
    text = INDEX.read_text(encoding="utf-8")
    assert "## 8. Mốc `161` PR & `69` Chuyên Khảo Đã Gộp" in text
    assert "## 9. Mốc `183` PR & `79` Chuyên Khảo Đã Gộp" in text
    prs_22 = (
        "#643", "#645", "#647", "#648", "#649", "#655", "#659", "#662", "#665", "#668", "#669",
        "#671", "#674", "#679", "#681", "#683", "#684", "#686", "#691", "#694", "#696", "#698",
    )
    assert len(prs_22) == 22
    for pr_tag in prs_22:
        assert pr_tag in text, f"Thiếu PR {pr_tag} trong Tổng Mục Lục"

    monographs = sorted(
        p.name for p in DOC_DIR.glob("[0-9][0-9]-*.md") if not p.name.startswith("00-")
    )
    assert len(monographs) >= 79
    for fname in (
        "70-KIEM-TOAN-DO-NAM-SVG-XUAT-XU-DANH-MUC-VA-CDK-CACH-CUC.md",
        "71-KIEM-TOAN-HOA-LINH-CHU-DE-LOI-HAN-VA-DOC-SAU-NEN.md",
        "72-KIEM-TOAN-PHU-THE-TRAITS-DANG-SON-TRUC-VA-FEEDBACK.md",
        "73-KIEM-TOAN-VIET-NAMES-ALIASES-BO-PHU-TINH-VA-VONG-SAO.md",
        "74-KIEM-TOAN-SUA-CUNG-LUAT-VAN-VA-CONCEPT-DICT.md",
        "75-KIEM-TOAN-HOA-KY-MIEU-VUONG-HAM-VA-DEEP-PDF.md",
        "76-KIEM-TOAN-CAU-SACH-CHIEU-DOM-CACH-CUC-VA-FROM-BIRTH.md",
        "77-KIEM-TOAN-5-MO-DUN-GOC-CUOI-ENGINE-TU-VI.md",
        "78-KIEM-TOAN-CUNG-SAU-NGU-UAN-VA-PARADIGM.md",
        "79-KIEM-TOAN-PHU-THE-SUBPACKAGE-56-LUAT.md",
    ):
        assert fname in monographs
        assert fname in text
