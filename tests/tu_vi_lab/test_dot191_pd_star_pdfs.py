"""Kiểm thử khóa hồi quy Đợt 191: 3 ấn bản PDF cổ tịch Tinh Mệnh PUBLIC-DOMAIN."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from scripts.publish_tu_vi_pd_star_books_pdf import BOOKS

ROOT = Path(__file__).resolve().parents[2]
_LEAK_RE = re.compile(
    r"\bPR\s*#\d+|Iron\s+Rule|ADR-\d+|/Users/|private/tmp|192\.168\.|\bfounder\b|Campbell\s+1931|tự\s*(?:sát|vẫn|hại)|dễ\s+ngoại\s+tình",
    re.I,
)


@pytest.mark.parametrize("book_id,rel_pdf,_subtitle", BOOKS)
def test_pd_star_pdf_valid_clean_and_wired(book_id: str, rel_pdf: str, _subtitle: str) -> None:
    pdf = ROOT / rel_pdf
    manifest_path = ROOT / "data/restored_books" / book_id / "manifest.json"
    assert pdf.is_file(), pdf
    raw = pdf.read_bytes()
    assert raw[:8].startswith(b"%PDF-1.")
    # PR #856 (0042e569b) đổi sang font thuần Việt subset nên Q4–10 còn 84.818 B (đủ 10 trang sạch).
    assert len(raw) > 60_000

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest.get("public_domain") is True
    assert manifest.get("source_license_spdx") == "PUBLIC-DOMAIN"
    assert manifest.get("published_pdf") == rel_pdf

    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert rel_pdf in dockerfile
    dockerignore = (ROOT / ".dockerignore").read_text(encoding="utf-8")
    fname = Path(rel_pdf).name
    assert f"!data/published/{fname}" in dockerignore

    if shutil.which("pdftotext") is None:
        pytest.skip("pdftotext không có sẵn trong môi trường này")
    txt = subprocess.check_output(["pdftotext", str(pdf), "-"], text=True)
    assert len(txt) > 20_000
    for phrase in ("kinh nghiệm cổ nhân", "phạm vi công cộng"):
        assert phrase in txt, f"{book_id} thiếu cụm tiếng Việt {phrase!r} (kiểm ToUnicode)"
    assert not _LEAK_RE.findall(txt), f"{book_id} còn rò: {_LEAK_RE.findall(txt)[:5]}"
    assert not re.findall(r"\*\*[A-Za-zÀ-ỹ]", txt), f"{book_id} còn dấu ** thô"
    pages = [p.strip() for p in txt.split("\x0c")]
    if pages and pages[-1] == "":
        pages.pop()
    short_pages = [(i + 1, len(p)) for i, p in enumerate(pages[2:], start=2) if len(p) < 250]
    assert not short_pages, f"{book_id} còn trang trống/mồ côi (<250 ký tự): {short_pages}"
    fitz = pytest.importorskip("fitz")
    with fitz.open(pdf) as doc:
        ftxt = "\n".join(pg.get_text("text") for pg in doc)
    bad = [f"U+{ord(c):04X}" for c in ftxt if ord(c) in (0x0B09, 0x0A71, 0x07A1, 0x082F, 0x25CC, 0xFFFD, 0xFE0E, 0xFE0F)]
    assert not bad, f"{book_id} lỗi ký tự/glyph sau mũi tên: {bad[:8]}"

    client = TestClient(app)
    resp = client.get(f"/api/library/restored-books/{book_id}/export-pdf")
    assert resp.status_code == 200
    assert resp.headers.get("content-type", "").startswith("application/pdf")
    assert resp.content[:5] == b"%PDF-"
    assert len(resp.content) == len(raw)
