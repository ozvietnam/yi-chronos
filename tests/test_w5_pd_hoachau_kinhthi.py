# -*- coding: utf-8 -*-
"""Kiểm thử Wave 5: Hoả Châu Lâm (luc_hao) & Kinh Thị Dịch Truyện (chu_dich) Public Domain."""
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
_ENGLISH_LEAK_RE = re.compile(r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME)\b")
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*)$")

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b")

_EXPECTED_W5 = {
    "luc-hao-hoa-chau-lam-pd": ("mai_hoa_luc_hao", 12),
    "chu-dich-kinh-thi-dich-truyen-pd": ("kinh_dich", 10),
}


def test_w5_2_complete_pd_books_clean_prose_and_pdf_export() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_pages) in _EXPECTED_W5.items():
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
        assert manifest.get("bytes_utf8") == len(md_text.encode("utf-8")), bid
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _ENGLISH_LEAK_RE.search(md_text), (bid, _ENGLISH_LEAK_RE.findall(md_text)[:5])
        assert not _CAMPBELL_RE.search(md_text), bid
        assert _DEV_LEAK_RE.search(md_text) is None, bid
        assert _MEDIAWIKI_RE.search(md_text) is None, bid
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
            for m in _HOAGIAP_RE.finditer(ln):
                stem, br = m.group(1), m.group(2)
                assert _STEM_IDX[stem] % 2 == _BRANCH_IDX[br] % 2, (bid, lno, stem, br, ln[:100])
        assert {h: c for h, c in seen_hdrs.items() if c > 1} == {}, (bid, seen_hdrs)

        for seg in md_text.split("<!-- page ")[1:]:
            pno = int(seg.split(" -->", 1)[0])
            body = seg.split(" -->", 1)[1].rsplit("\n---", 1)[0].strip()
            last_ln = body.splitlines()[-1].strip() if body else ""
            assert not last_ln.startswith("#"), (bid, pno, last_ln)
            assert not _BAD_PAGE_END_RE.search(last_ln), (bid, pno, last_ln)

        r_content = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_content.status_code == 200, bid
        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        assert len(r_pdf.content) > 20_000, (bid, len(r_pdf.content))

        assert b"%%EOF" in r_pdf.content, bid

        try:
            import fitz  # type: ignore[import-not-found]
        except ImportError:
            fitz = None
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            for pno, p in enumerate(doc):
                assert "#### " not in p.get_text(), (bid, pno + 1)
                for l in p.get_links():
                    assert not str(l.get("uri") or "").startswith("file://"), (bid, pno + 1)
                for f in p.get_fonts():
                    assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])


def test_w5_kinh_thi_60_hoa_giap_ngu_tinh_and_28_tu_cycles() -> None:
    """Đảm bảo mọi hàng Bát Cung Kinh Thị tuân đúng nghịch vòng 60 Hoa Giáp hoặc có chú thích nguyên bản Tứ Khố."""
    hoa_giap = [f"{_STEMS[i % 10]} {_BRANCHES[i % 12]}" for i in range(60)]
    hg_idx = {pair: i for i, pair in enumerate(hoa_giap)}

    md_text = (_ROOT / "data" / "restored_books" / "chu-dich-kinh-thi-dich-truyen-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    pair_re = re.compile(
        rf"((?:{'|'.join(_STEMS)})\s+(?:{'|'.join(_BRANCHES)}))(?:\s+(?:Kim|Mộc|Thủy|Hỏa|Thổ))?\s*->\s*"
        rf"((?:{'|'.join(_STEMS)})\s+(?:{'|'.join(_BRANCHES)}))"
    )
    rows_checked = 0
    for ln in md_text.splitlines():
        if not ln.startswith("| **"):
            continue
        cols = [c.strip() for c in ln.strip("|").split("|")]
        if len(cols) < 7 or cols[0] not in {
            "**Bản Cung**",
            "**Nhất Thế**",
            "**Nhị Thế**",
            "**Tam Thế**",
            "**Tứ Thế**",
            "**Ngũ Thế**",
            "**Du Hồn**",
            "**Quy Hồn**",
        }:
            continue
        rows_checked += 1
        tich_toan = cols[5]
        m = pair_re.search(tich_toan)
        assert m is not None, ln
        a, b = m.group(1), m.group(2)
        is_prev = (hg_idx[a] - 1) % 60 == hg_idx[b]
        assert is_prev or "nguyên bản Tứ Khố" in ln, (a, b, ln)
        assert any(p in cols[6] for p in ("Tuế Tinh", "Huỳnh Hoặc", "Trấn Tinh", "Thái Bạch", "Thái Âm")), ln
        assert "Tú (" in cols[6], ln
    assert rows_checked == 64
