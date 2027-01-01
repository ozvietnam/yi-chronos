"""Kiểm thử khóa hồi quy Đợt 189: ấn bản PDF `tu-vi-thuc-chung-tong-hop-v2.0.pdf`."""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

import pytest

from scripts import publish_tu_vi_thuc_chung_v2_pdf as pub

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "data/published/tu-vi-thuc-chung-tong-hop-v2.0.pdf"
SCRIPT = ROOT / "scripts/publish_tu_vi_thuc_chung_v2_pdf.py"

_LEAK_CHECKS: tuple[tuple[str, str], ...] = (
    ("PR_num", r"\bPR\s*#\d+|\bPR\b"),
    ("hash_PR", r"#\d{3,4}\b"),
    ("Iron_Rule", r"Iron\s+Rule|Iron\s*#\d"),
    ("ADR", r"ADR-\d*"),
    ("t_var", r"\bt_(?:now|0|query)\b"),
    ("founder", r"\bfounder\b|founder_verified"),
    ("anh_thang", r"(?:anh|CEO)\s*Thắng"),
    ("ai_memory", r"ai-memory"),
    ("wiki_sqlite", r"wiki\.sqlite3|\?mode=ro|sqlite3\.connect"),
    ("campbell", r"Florence\s+Campbell|Campbell\s+1931"),
    ("file_ext", r"\.(?:vue|py|json|md)\b"),
    ("raw_html", r"<(?:img|script|strong)\b|&lt;img"),
    ("internal_dirs", r"paradigm/|phu_the/|01-GIAI-PHAU"),
    ("Users_path", r"/Users/"),
    ("private_tmp", r"private/tmp"),
    ("IP_192", r"192\.168\."),
    ("raw_TeX", r"\\bmod|\\binom|\\qquad|\\bigl|\\bigr|\\frac"),
    ("file_uri", r"file:///"),
    ("worktree_word", r"yi-wt-|worktree"),
    ("mech_artifacts", r"đã gộp|bộ dữ liệu kiểm chứng|bài kiểm định lịch sử|dữ liệu kiểm chứng|mô-đun mô-đun|kho kho|kiểm định mù\s+Kiểm\s+mù|Kiểm\s+định\s+mù\s+đôi\s+kiểm\s+định\s+mù|kết luận kết luận|tư liệu thực chứng\s+và\s+tư liệu thực chứng|chỉ-đọc\s+chế độ chỉ đọc|nhãn nội bộ\s*/\s*nhãn nội bộ|phục dựngbản"),
    ("factual_56_161", r"khớp\s+\**`?56/161"),
    ("r3_tokens", r"da_thanh_adr_0002|embedded_data|tự\s*sát|Trạng thái khuyến nghị|mẫu 68[34]|<br\s*/?>|tu_tham_count|_PAIR_COMBO_MAP|avg_score_hung|avg_score_cat|GENDER_FEMALE_KEYS|_LABEL_MAP|__init__|sóng gió, sau sóng gió tình cảm|bắn thông điệp|import trực tiếp chung đối tượng"),
    ("sensitive_phrase", r"dễ ngoại tình"),
)
_PDF_ONLY_CHECKS: tuple[tuple[str, str], ...] = (
    ("literal_bold", r"\*\*[A-Za-zÀ-ỹ]"),
)


def test_pdf_v2_exists_and_valid_header() -> None:
    assert SCRIPT.is_file()
    assert PDF.is_file()
    raw = PDF.read_bytes()
    assert raw[:8].startswith(b"%PDF-1.")
    assert len(raw) > 500_000


def test_source_markdown_clean_before_render() -> None:
    md = pub._build_markdown()
    assert "Đồng thuận tuyệt đối ở **`6/10` can** (`Giáp, Ất, Bính, Đinh, Kỷ, Quý`)" in md
    for label, pat in _LEAK_CHECKS:
        hits = re.findall(pat, md, re.I)
        assert not hits, f"Markdown trước render còn rò {label}: {hits[:5]}"
    # Kiểm không còn dòng nào bị lẻ dấu backtick (bỏ qua khối ```code```)
    in_fence = False
    odd_lines: list[tuple[int, str]] = []
    for idx, ln in enumerate(md.splitlines(), 1):
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and ln.count("`") % 2 != 0:
            odd_lines.append((idx, ln[:80]))
    assert not odd_lines, f"Còn dòng lẻ dấu backtick: {odd_lines[:5]}"


def _extract_pdf_text(pdf: Path) -> str:
    if shutil.which("pdftotext") is not None:
        return subprocess.check_output(["pdftotext", str(pdf), "-"], text=True)
    fitz = pytest.importorskip("fitz")
    with fitz.open(pdf) as doc:
        return "\x0c".join(page.get_text("text") for page in doc)


def test_pdf_v2_clean_reader_text_and_unicode() -> None:
    txt = _extract_pdf_text(PDF)
    assert len(txt) > 100_000
    assert "TỬ VI THỰC CHỨNG" in txt
    # Bảo toàn bảng ánh xạ ToUnicode CMap tiếng Việt (không vỡ dấu thành 'Tân Bi n' / 'kiêủm')
    for phrase in ("đối chiếu", "Đầy đủ", "kiểm chứng", "hiện đại", "phương pháp"):
        assert phrase in txt, f"Vỡ dấu tiếng Việt trong ToUnicode PDF (thiếu {phrase!r})"
    assert len(re.findall(r"[\u4e00-\u9fff]+", txt)) >= 50
    for label, pat in _LEAK_CHECKS + _PDF_ONLY_CHECKS:
        hits = re.findall(pat, txt, re.I)
        assert not hits, f"PDF còn rò {label}: {hits[:5]}"

    # Không để trang nội dung cuối/giữa lẻ gần trống (< 350 ký tự, bỏ qua bìa & mục lục)
    pages = [p.strip() for p in txt.split("\x0c") if p.strip()]
    assert len(pages) >= 40
    short_body_pages = [(i + 1, len(p)) for i, p in enumerate(pages[3:], start=3) if len(p) < 350]
    assert not short_body_pages, f"Còn trang nội dung lẻ gần trống: {short_body_pages}"
    fitz = pytest.importorskip("fitz")
    with fitz.open(PDF) as doc:
        ftxt = "\n".join(pg.get_text("text") for pg in doc)
    bad = [f"U+{ord(c):04X}" for c in ftxt if ord(c) in (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)]
    assert not bad, f"PDF lỗi ký tự/glyph sau mũi tên: {bad[:8]}"
    assert not re.search(r"Kiểm\s+định\s+mù\s+đôi\s+kiểm\s+định\s+mù", ftxt, re.I)
