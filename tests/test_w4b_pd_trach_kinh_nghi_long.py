# -*- coding: utf-8 -*-
"""Kiểm thử Wave 4B: 5 bộ cổ tịch Phong Thủy & Bát Tự Public Domain toàn tập (30 trang gốc)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f]"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki"
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*)$")

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b")

_EXPECTED_W4B = {
    "phong-thuy-hoang-de-trach-kinh-pd": ("lich_phong_thuy", 6),
    "phong-thuy-ham-long-kinh-duong-quan-tung-pd": ("lich_phong_thuy", 11),
    "phong-thuy-nghi-long-kinh-thap-van-pd": ("lich_phong_thuy", 4),
    "phong-thuy-thanh-nang-tu-ao-ngu-to-thu-pd": ("lich_phong_thuy", 3),
    "bat-tu-ngoc-chieu-dinh-chan-kinh-pd": ("bat_tu", 6),
}


def _check_luc_thap_hoa_giap(text: str, bid: str) -> None:
    for lno, line in enumerate(text.splitlines(), 1):
        cleaned = re.sub(
            r"\b(?:Giáp\s+Ất|Ất\s+Giáp|Bính\s+Đinh|Mậu\s+Kỷ|Canh\s+Tân|Nhâm\s+Quý)\s+(?:Dần\s+Mão|Tỵ\s+Ngọ|Thìn\s+Tuất|Sửu\s+Mùi|Thân\s+Dậu|Hợi\s+Tý)\b",
            "",
            line,
        )
        cleaned = re.sub(r"\bCanh\s+Giáp\b|\bMậu\s+Đinh\b", "", cleaned)
        for m in _HOAGIAP_RE.finditer(cleaned):
            s, b = m.group(1), m.group(2)
            assert _STEM_IDX[s] % 2 == _BRANCH_IDX[b] % 2, (bid, lno, f"{s} {b}", line[:120])


def test_w4b_5_complete_pd_books_clean_prose_and_pdf_export() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_pages) in _EXPECTED_W4B.items():
        assert bid in books, bid
        b = books[bid]
        assert b["subject_id"] == expected_subj, (bid, b["subject_id"])
        assert b["public_domain"] is True, bid
        assert b["source_license_spdx"] == "PUBLIC-DOMAIN", bid
        assert b["maturity_rung"] == "NAC_4_XUAT_BAN", bid

        manifest_path = _ROOT / "data" / "restored_books" / bid / "manifest.json"
        md_path = _ROOT / "data" / "restored_books" / bid / "content.md"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["pages"] == expected_pages
        assert manifest["total_pages"] == expected_pages
        assert manifest["page_range"] == [1, expected_pages]
        assert manifest.get("extractor") == "lop_chu", bid

        md_text = md_path.read_text(encoding="utf-8")
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _CAMPBELL_RE.search(md_text), bid
        leak = _DEV_LEAK_RE.search(md_text)
        assert leak is None, (bid, leak.group(0))
        mw = _MEDIAWIKI_RE.search(md_text)
        assert mw is None, (bid, mw.group(0))
        assert "..." not in md_text, bid

        markers = [int(m) for m in re.findall(r"<!-- page (\d+) -->", md_text)]
        assert markers == list(range(1, expected_pages + 1)), (bid, markers)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            assert ln.count("`") % 2 == 0, (bid, lno, ln)
            assert ln.count("(") == ln.count(")"), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)
            rep_p = re.search(r"\b([A-Za-zÀ-ỹ]{2,}(?:\s+[A-Za-zÀ-ỹ]{2,}){0,3})\s*\(\1\)", ln, re.IGNORECASE)
            assert rep_p is None, (bid, lno, rep_p.group(0))
            s = ln.strip()
            if s.startswith("#"):
                seen_hdrs[s] = seen_hdrs.get(s, 0) + 1
        assert {h: c for h, c in seen_hdrs.items() if c > 1} == {}, (bid, seen_hdrs)

        for seg in md_text.split("<!-- page ")[1:]:
            pno = int(seg.split(" -->", 1)[0])
            body = seg.split(" -->", 1)[1].rsplit("\n---", 1)[0].strip()
            last_ln = body.splitlines()[-1].strip() if body else ""
            assert not last_ln.startswith("#"), (bid, pno, last_ln)
            assert not _BAD_PAGE_END_RE.search(last_ln), (bid, pno, last_ln)

        _check_luc_thap_hoa_giap(md_text, bid)

        r_content = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_content.status_code == 200, bid
        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        assert len(r_pdf.content) > 15_000, (bid, len(r_pdf.content))

        assert b"%%EOF" in r_pdf.content, bid

        try:
            import fitz  # type: ignore[import-not-found]
        except ImportError:
            fitz = None
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            for pno, p in enumerate(doc):
                ptxt = p.get_text()
                assert "#### " not in ptxt, (bid, pno + 1)
                for l in p.get_links():
                    assert not str(l.get("uri") or "").startswith("file://"), (bid, pno + 1)
                for f in p.get_fonts():
                    assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])
