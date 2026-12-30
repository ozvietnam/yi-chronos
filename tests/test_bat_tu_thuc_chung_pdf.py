# -*- coding: utf-8 -*-
"""Verify compiled Bát Tự Thực Chứng compendium PDF v1.0 exists and is valid."""
from __future__ import annotations

from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]


def test_bat_tu_thuc_chung_pdf_v1_valid() -> None:
    pdf = _ROOT / "data/published/bat-tu-thuc-chung-tong-hop-v1.0.pdf"
    assert pdf.is_file(), pdf
    raw = pdf.read_bytes()
    assert raw.startswith(b"%PDF-")
    assert len(raw) > 50_000
