"""Kiểm thử khóa hồi quy Đợt 194: ấn bản PDF song ngữ `Thuyết Văn Giải Tự` (15 quyển, 540 bộ thủ)."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from scripts.publish_thuyet_van_giai_tu_pdf import BOOK_ID, REL_PDF

ROOT = Path(__file__).resolve().parents[2]
_LEAK_RE = re.compile(
    r"\bPR\s*#\d+|Iron\s+Rule|ADR-\d+|/Users/|private/tmp|192\.168\.|\bfounder\b|Campbell\s+1931|dễ\s+ngoại\s+tình",
    re.I,
)


def test_thuyet_van_pdf_valid_clean_bilingual_and_served() -> None:
    pdf = ROOT / REL_PDF
    manifest_path = ROOT / "data/restored_books" / BOOK_ID / "manifest.json"
    assert pdf.is_file(), pdf
    raw = pdf.read_bytes()
    assert raw[:8].startswith(b"%PDF-1.")
    assert len(raw) > 250_000

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest.get("public_domain") is True
    assert manifest.get("source_license_spdx") == "PUBLIC-DOMAIN"
    assert manifest.get("published_pdf") == REL_PDF

    if shutil.which("pdftotext") is not None:
        txt = subprocess.check_output(["pdftotext", str(pdf), "-"], text=True)
    else:
        fitz_mod = pytest.importorskip("fitz")
        with fitz_mod.open(pdf) as doc:
            txt = "\x0c".join(pg.get_text("text") for pg in doc)
    assert len(txt) > 100_000
    assert len(re.findall(r"[\u4e00-\u9fff]+", txt)) >= 5_000
    for phrase in ("Lục Thư", "Hứa Thận", "phạm vi công cộng"):
        assert phrase in txt, f"Thiếu cụm tiếng Việt {phrase!r}"
    assert not _LEAK_RE.findall(txt), f"Còn rò: {_LEAK_RE.findall(txt)[:5]}"
    assert not re.findall(r"\*\*[A-Za-zÀ-ỹ]", txt), "Còn dấu ** thô"

    pages = [p.strip() for p in txt.split("\x0c")]
    if pages and pages[-1] == "":
        pages.pop()
    short_pages = [(i + 1, len(p)) for i, p in enumerate(pages[2:], start=2) if len(p) < 250]
    assert not short_pages, f"Còn trang trống/mồ côi (<250 ký tự): {short_pages}"

    fitz = pytest.importorskip("fitz")
    fonts_seen: set[str] = set()
    with fitz.open(pdf) as doc:
        ftxt = "\n".join(pg.get_text("text") for pg in doc)
        for pg in doc:
            for b in pg.get_text("dict")["blocks"]:
                for ln in b.get("lines", []):
                    for sp in ln.get("spans", []):
                        fonts_seen.add(sp["font"])
    assert not any("LastResort" in f for f in fonts_seen), f"Còn phông LastResort fallback: {fonts_seen}"
    src_md = (ROOT / "data/restored_books" / BOOK_ID / "content.md").read_text(encoding="utf-8")
    src_ext = set(re.findall(r"[\U00020000-\U0002EBEF]", src_md))
    pdf_ext = set(re.findall(r"[\U00020000-\U0002EBEF]", ftxt))
    missing_ext = sorted(src_ext - pdf_ext)
    assert not missing_ext, f"Thiếu {len(missing_ext)}/{len(src_ext)} chữ Hán Ext-B/C: {[hex(ord(c)) for c in missing_ext[:10]]}"
    bad = [f"U+{ord(c):04X}" for c in ftxt if ord(c) in (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)]
    assert not bad, f"Lỗi ký tự/glyph sau mũi tên: {bad[:8]}"

    client = TestClient(app)
    resp = client.get(f"/api/library/restored-books/{BOOK_ID}/export-pdf")
    assert resp.status_code == 200
    assert resp.headers.get("content-type", "").startswith("application/pdf")
    assert resp.content[:5] == b"%PDF-"
    assert len(resp.content) == len(raw)
