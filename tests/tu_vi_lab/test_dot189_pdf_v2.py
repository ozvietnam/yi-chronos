"""Kiểm thử khóa hồi quy Đợt 189: ấn bản PDF `tu-vi-thuc-chung-tong-hop-v2.0.pdf`."""
from __future__ import annotations

import shutil
import subprocess
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "data/published/tu-vi-thuc-chung-tong-hop-v2.0.pdf"
SCRIPT = ROOT / "scripts/publish_tu_vi_thuc_chung_v2_pdf.py"


def test_pdf_v2_exists_and_valid_header() -> None:
    assert SCRIPT.is_file()
    assert PDF.is_file()
    raw = PDF.read_bytes()
    assert raw[:8].startswith(b"%PDF-1.")
    assert len(raw) > 500_000


def test_pdf_v2_clean_reader_text() -> None:
    if shutil.which("pdftotext") is None:
        return
    txt = subprocess.check_output(["pdftotext", str(PDF), "-"], text=True)
    assert len(txt) > 100_000
    assert "TỬ VI THỰC CHỨNG" in txt
    assert len(re.findall(r"[\u4e00-\u9fff]+", txt)) >= 50
    for label, pat in (
        ("PR_num", r"\bPR\s*#\d+"),
        ("Iron_Rule", r"Iron\s+Rule|Iron\s*#\d"),
        ("ADR", r"ADR-\d+"),
        ("Users_path", r"/Users/"),
        ("private_tmp", r"private/tmp"),
        ("IP_192", r"192\.168\."),
        ("founder_verified", r"founder_verified"),
        ("raw_TeX", r"\\bmod|\\binom|\\qquad|\\bigl|\\bigr|\\frac"),
        ("file_uri", r"file:///"),
        ("worktree_word", r"yi-wt-|worktree"),
    ):
        hits = re.findall(pat, txt, re.I)
        assert not hits, f"PDF còn rò {label}: {hits[:5]}"
