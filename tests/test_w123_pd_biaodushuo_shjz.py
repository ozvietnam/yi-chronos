# -*- coding: utf-8 -*-
"""Kiểm thử Wave 123: Biểu Độ Thuyết (Tứ Khố · Lịch Phong Thủy) & Thương Hàn Kiêm Chứng Tích Nghĩa (Tứ Khố · Đông Y Vận Khí)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog

try:
    import fitz  # PyMuPDF
except Exception:
    fitz = None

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
_SAFETY_RE = re.compile(r"\b(?:chữa khỏi ung thư|bỏ thuốc tây|chẩn đoán chắc chắn)\b", re.IGNORECASE)
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*)$")

_EXPECTED_W123 = {
    "lich-bieu-do-thuyet-hung-tam-bat-pd": ("lich_phong_thuy", "lich_phong_thuy", "trach_nhat", 10),
    "kinh-dich-thuong-han-kiem-chung-tich-nghia-truong-trac-pd": ("kinh_dich", "dong_y_van_khi", "dong_y_van_khi", 10),
}


def test_w123_pd_biaodushuo_and_shjz() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W123.items():
        assert bid in books, bid
        b = books[bid]
        assert b["subject_id"] == expected_subj, (bid, b["subject_id"])
        assert b["public_domain"] is True, bid
        assert b["source_license_spdx"] == "PUBLIC-DOMAIN", bid
        assert b["maturity_rung"] == "NAC_4_XUAT_BAN", bid
        assert b["is_reference_stub"] is False, bid

        manifest_path = _ROOT / "data" / "restored_books" / bid / "manifest.json"
        md_path = _ROOT / "data" / "restored_books" / bid / "content.md"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest.get("school") == expected_school, (bid, manifest.get("school"))
        assert manifest.get("subject_id") == expected_subj, (bid, manifest.get("subject_id"))
        assert manifest.get("title_vi"), (bid, manifest)
        resolved = unified_catalog.resolve_subject(bid, school_hint=expected_school)
        assert resolved["subject_id"] == expected_subj, (bid, resolved["subject_id"])
        assert expected_tag in resolved["school_tags"], (bid, resolved["school_tags"])
        assert manifest["pages"] == expected_pages
        assert manifest["total_pages"] == expected_pages
        assert manifest["page_range"] == [1, expected_pages]
        assert manifest.get("extractor") == "lop_chu", bid

        md_text = md_path.read_text(encoding="utf-8")
        assert manifest.get("bytes_utf8") == len(md_text.encode("utf-8")), bid
        assert len(md_text.encode("utf-8")) >= 20000, bid
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _CJK_RE.search(json.dumps(manifest, ensure_ascii=False)), bid
        assert not _ENGLISH_LEAK_RE.search(md_text), (bid, _ENGLISH_LEAK_RE.findall(md_text)[:5])
        assert not _CAMPBELL_RE.search(md_text), bid
        assert _DEV_LEAK_RE.search(md_text) is None, bid
        assert _MEDIAWIKI_RE.search(md_text) is None, bid
        assert _SAFETY_RE.search(md_text) is None, bid
        assert "?" not in md_text, bid
        assert '"' not in md_text, bid
        assert "\u2026" not in md_text, bid
        assert "..." not in md_text, bid
        assert ".." not in md_text, bid

        markers = [int(m) for m in re.findall(r"<!-- page (\d+) -->", md_text)]
        assert markers == list(range(1, expected_pages + 1)), (bid, markers)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            assert "`" not in ln, (bid, lno, ln)
            assert ln.count("(") == ln.count(")"), (bid, lno, ln)
            assert ln.count("**") % 2 == 0, (bid, lno, ln)
            assert "***" not in ln, (bid, lno, ln)
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s*\d+\.\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert not re.match(r"^#{1,6}\s+.*\*", ln), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)
            html = restored_books._apply_emphasis_linear(ln)
            assert "*" not in html, (bid, lno, html)
            for pat in (r"<em>[^<]*<strong>", r"<strong>[^<]*<em>", r"<strong>[^<]*<strong>", r"<em>[^<]*<em>"):
                assert not re.search(pat, html), (bid, lno, pat, html)
            s = ln.strip()
            if s.startswith("#"):
                seen_hdrs[s] = seen_hdrs.get(s, 0) + 1
        assert all(v == 1 for v in seen_hdrs.values()), (bid, {k: v for k, v in seen_hdrs.items() if v > 1})

        chunks = re.split(r"<!-- page \d+ -->", md_text)[1:]
        assert len(chunks) == expected_pages
        for idx, ch in enumerate(chunks, 1):
            non_empty = [ln.strip() for ln in ch.splitlines() if ln.strip()]
            assert non_empty and not _BAD_PAGE_END_RE.search(non_empty[-1]), (bid, idx, non_empty[-1])

        r_c = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_c.status_code == 200, (bid, r_c.status_code)
        payload = r_c.json()
        assert len(payload.get("lexicon_4cot") or []) >= 1, bid
        assert payload.get("subject_id") == expected_subj, bid

        if fitz is not None:
            r_pdf = client.get(f"/api/library/restored-books/{bid}/pdf")
            if r_pdf.status_code == 200:
                doc = fitz.open(stream=r_pdf.content, filetype="pdf")
                assert len(doc) >= 1
                doc.close()


def test_w123_domain_accuracy_and_scholarly_notes() -> None:
    bds = (
        _ROOT / "data/restored_books/lich-bieu-do-thuyet-hung-tam-bat-pd/content.md"
    ).read_text(encoding="utf-8")
    for token in (
        "12.053",
        "11.151",
        "chữ Hán thuộc bộ CJK chuẩn và mở rộng A–G",
        "Hùng Tam Bạt",
        "Chu Tử Ngu",
        "1614",
        "10 độ 04 phân",
        "3 độ 33 phân",
        "24 độ 04 phân",
        "40 độ 31 phân",
    ):
        assert token in bds, f"BDS missing: {token}"

    shjz = (
        _ROOT / "data/restored_books/kinh-dich-thuong-han-kiem-chung-tich-nghia-truong-trac-pd/content.md"
    ).read_text(encoding="utf-8")
    for token in (
        "28.547",
        "26.576",
        "chữ Hán thuộc bộ CJK chuẩn và mở rộng A–G",
        "xích thốn câu cường trực nhi phù",
        "bất khả khinh động kỳ huyết, thử vi thiết cấm",
        "Ngô Giang",
        "Trường Châu",
        "Vương Băng",
    ):
        assert token in shjz, f"SHJZ missing: {token}"
    assert "thẩm sát bệnh cơ" in shjz.lower()
