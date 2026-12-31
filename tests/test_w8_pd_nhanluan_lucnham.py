# -*- coding: utf-8 -*-
"""Kiểm thử Wave 8: Nhân Luân Đại Thống Phú (Tứ Khố) & Lục Nhâm Đại Toàn Quyển 3–4 (Tứ Khố)."""
from __future__ import annotations

import json
import re
from pathlib import Path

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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b"
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod)\b")
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*)$")

_EXPECTED_W8 = {
    "nhan-tuong-nhan-luan-dai-thong-phu-pd": ("nhan_tuong", 34, 10),
    "ky-mon-luc-nham-dai-toan-quyen-3-4-pd": ("ky_mon_thai_at", 10, 10),
}


def test_w8_pd_nhan_luan_and_luc_nham_q3_q4() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_pages, expected_range_end) in _EXPECTED_W8.items():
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
        assert manifest["page_range"] == [1, expected_range_end]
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
        assert markers == list(range(1, expected_range_end + 1)), (bid, markers)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            assert ln.count("`") % 2 == 0, (bid, lno, ln)
            assert ln.count("(") == ln.count(")"), (bid, lno, ln)
            assert ln.count("**") % 2 == 0, (bid, lno, ln)
            assert "***" not in ln, (bid, lno, ln)
            assert not re.match(r"^\s+\*\s+", ln), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)
            assert not re.search(r"\*\([^)]*\*[^)]*\*[^)]*\)\*", ln), (bid, lno, ln)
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

        r_content = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_content.status_code == 200, bid
        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        assert b"%%EOF" in r_pdf.content, bid
        assert len(r_pdf.content) > 20_000, (bid, len(r_pdf.content))

        try:
            import fitz  # type: ignore[import-not-found]
        except ImportError:
            fitz = None
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            try:
                for pno, p in enumerate(doc):
                    assert "#### " not in p.get_text(), (bid, pno + 1)
                    for l in p.get_links():
                        assert not str(l.get("uri") or "").startswith("file://"), (bid, pno + 1)
                    for f in p.get_fonts():
                        assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])
            finally:
                doc.close()


def test_w8_complete_sections_and_philological_markers() -> None:
    nl_md = (_ROOT / "data" / "restored_books" / "nhan-tuong-nhan-luan-dai-thong-phu-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for required in (
        "Trương Hành Giản",
        "Tiết Diên Niên",
        "Ngọc Chẩm",
        "Thập Quý",
        "Thiên La",
        "Phòng Huyền Linh",
        "Ban Siêu",
        "Phục Tê",
        "Thọ Hào",
        "Tâm Tướng",
        "Nữ Hữu Cửu Xú",
        "Khí Hình Đồ",
        "Tuyệt Tướng",
    ):
        assert required in nl_md, required

    ln_md = (_ROOT / "data" / "restored_books" / "ky-mon-luc-nham-dai-toan-quyen-3-4-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for required in (
        "Loạn Thủ",
        "Chuế Tế",
        "Chân Tam Quang",
        "Thập Nhị Thiên Tướng",
        "Nhị Tự Quyết",
        "Thông Thần Tập",
        "Ngũ Ác",
        "Cầu Y Phương Hướng",
        "Chiếu Đảm Bí Quyết Tập",
        "Hiên Viên Trửu Hậu Kinh",
        "Ngọc Thành Ca",
        "Tâm Ấn Phú",
        "Quát Nang Phú",
        "Vân Tiêu Phú",
        "Tam Tài Phú",
    ):
        assert required in ln_md, required
