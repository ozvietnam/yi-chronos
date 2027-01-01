"""Khóa đối chiếu Tổng Mục Lục Mục 13 (`257` PR · `85` chuyên khảo · `44` PDF / `805` trang · `70` PDF Docker)."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "docs/nghien-cuu-tu-vi/00-TONG-MUC-LUC-30-DOT.md"


def _load_embedded_helper():
    spec = importlib.util.spec_from_file_location(
        "test_published_pdf_embedded",
        ROOT / "tests/test_published_pdf_embedded.py",
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_master_index_section_13_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 13. Mốc `257` PR"
    assert marker in txt
    sec13 = txt[txt.index(marker):].split("## 14.", 1)[0]

    for tok in (
        "257", "85", "44", "805", "17.595.372 B", "70", "35",
        "#913", "b3cfec7e",
        "#919", "ea7c246d",
        "#924", "513eadf4",
        "#927", "88ba4581",
        "#938", "68ea1cd5",
        "#1015", "8f2a6de1",
        "#1016", "f0a4ef54",
        "#1020", "1e4990e6",
        "#1022", "956918ed",
        "tu-dien-luc-thu-hu-tu-song-ngu-v1.0.pdf",
        "5.038.744 B",
    ):
        assert tok in sec13, f"Thiếu mốc trong Mục 13: {tok}"

    # Xác minh PDF #44 sống khớp chính xác số trang & dung lượng
    pdf44 = ROOT / "data/published/tu-dien-luc-thu-hu-tu-song-ngu-v1.0.pdf"
    doc = fitz.open(str(pdf44))
    try:
        assert len(doc) == 138
    finally:
        doc.close()
    assert pdf44.stat().st_size == 5_038_744

    # Xác minh đủ >= 85 chuyên khảo & Docker >= 70 PDF (35 layer Stage 2)
    numbered = [p for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9][0-9]-*.md") if not p.name.startswith("00-")]
    assert len(numbered) >= 85, len(numbered)
    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    copied = mod._extract_embedded_pdf_copies(dockerfile)
    assert len(copied) >= 70
    assert mod._count_stage2_layers(dockerfile) <= 50

    # Xác minh cổng khóa Campbell 1931 chạy thật sạch vi phạm (không truyền --as-of)
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_campbell_1931_gate.py"), "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    gate = json.loads(proc.stdout)
    assert gate["violations"] == []
    assert gate["status"] in ("locked_clean", "allowed")
