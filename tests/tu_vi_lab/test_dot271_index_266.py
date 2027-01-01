"""Khóa đối chiếu Tổng Mục Lục Mục 14 (`266` PR · `85` chuyên khảo · `47` PDF / `831` trang · `127` PDF Docker · Campbell 1931 mở khóa)."""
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


def test_master_index_section_14_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 14. Mốc `266` PR"
    assert marker in txt
    end = txt.index("## 15.") if "## 15." in txt else len(txt)
    sec14 = txt[txt.index(marker):end]

    for tok in (
        "266", "85", "47", "831", "17.852.458 B", "127", "35",
        "#1024", "e285f4ac0",
        "#1029", "5a55cc4fa",
        "#1049", "3e714ea35",
        "#1053", "8a6ed70c3",
        "#1067", "aee14ce41",
        "#1318", "564ef73f4",
        "#1314", "5c58310a9",
        "#1326", "b27e22cc3",
        "#1327", "335b8562d",
        "hoang-de-am-phu-kinh-giang-nghia-v1.0.pdf",
        "huyen-vi-con-so-westcott-1911-v1.0.pdf",
        "campbell-1931-inclusion-tham-chieu-viet-v1.0.pdf",
        "87.849 B",
    ):
        assert tok in sec14, f"Thiếu mốc trong Mục 14: {tok}"

    expected_pdfs = (
        ("hoang-de-am-phu-kinh-giang-nghia-v1.0.pdf", 10, 76_419),
        ("huyen-vi-con-so-westcott-1911-v1.0.pdf", 11, 92_818),
        ("campbell-1931-inclusion-tham-chieu-viet-v1.0.pdf", 5, 87_849),
    )
    for fname, exp_pages, exp_bytes in expected_pdfs:
        path = ROOT / "data/published" / fname
        doc = fitz.open(str(path))
        try:
            assert len(doc) == exp_pages, f"{fname}: {len(doc)} != {exp_pages}"
        finally:
            doc.close()
        assert path.stat().st_size == exp_bytes, f"{fname}: {path.stat().st_size} != {exp_bytes}"

    numbered = [p for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9][0-9]-*.md") if not p.name.startswith("00-")]
    assert len(numbered) >= 85, len(numbered)
    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    copied = mod._extract_embedded_pdf_copies(dockerfile)
    assert len(copied) >= 127
    assert mod._count_stage2_layers(dockerfile) <= 50

    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_campbell_1931_gate.py"), "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    gate = json.loads(proc.stdout)
    assert gate["violations"] == []
    assert gate["status"] == "allowed"
    assert gate["unlocked"] is True
