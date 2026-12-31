"""Kiểm thử khóa hồi quy Đợt 189: ấn bản PDF `tu-vi-thuc-chung-tong-hop-v2.0.pdf`."""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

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
        pytest.skip("pdftotext không có sẵn trong môi trường này")
    txt = subprocess.check_output(["pdftotext", str(PDF), "-"], text=True)
    assert len(txt) > 100_000
    assert "TỬ VI THỰC CHỨNG" in txt
    assert len(re.findall(r"[\u4e00-\u9fff]+", txt)) >= 50
    for label, pat in (
        ("PR_num", r"\bPR\s*#\d+|\bPR\b"),
        ("hash_PR", r"#\d{3,4}\b"),
        ("Iron_Rule", r"Iron\s+Rule|Iron\s*#\d"),
        ("ADR", r"ADR-\d*"),
        ("t_var", r"\bt_(?:now|0|query)\b"),
        ("founder", r"\bfounder\b|founder_verified"),
        ("anh_thang", r"(?:anh|CEO)\s*Thắng"),
        ("ai_memory", r"ai-memory"),
        ("wiki_sqlite", r"wiki\.sqlite3"),
        ("campbell", r"Florence\s+Campbell|Campbell\s+1931"),
        ("file_ext", r"\.(?:vue|py|json|md)\b"),
        ("raw_html", r"<(?:img|script)\b"),
        ("Users_path", r"/Users/"),
        ("private_tmp", r"private/tmp"),
        ("IP_192", r"192\.168\."),
        ("raw_TeX", r"\\bmod|\\binom|\\qquad|\\bigl|\\bigr|\\frac"),
        ("file_uri", r"file:///"),
        ("worktree_word", r"yi-wt-|worktree"),
        ("mech_da_gop", r"đã gộp|bộ dữ liệu kiểm chứng|bài kiểm định lịch sử"),
    ):
        hits = re.findall(pat, txt, re.I)
        assert not hits, f"PDF còn rò {label}: {hits[:5]}"

    # Không để trang nội dung cuối/giữa lẻ gần trống (< 350 ký tự, bỏ qua bìa & mục lục)
    pages = [p.strip() for p in txt.split("\x0c") if p.strip()]
    assert len(pages) >= 40
    short_body_pages = [(i + 1, len(p)) for i, p in enumerate(pages[3:], start=3) if len(p) < 350]
    assert not short_body_pages, f"Còn trang nội dung lẻ gần trống: {short_body_pages}"
