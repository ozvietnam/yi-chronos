# -*- coding: utf-8 -*-
"""Kiểm thử Wave 200: Lễ Ký Chú Sớ (63 Quyển 49 Thiên) & Quản Tử Toàn Biên (24 Quyển 86 Thiên) PD."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(
    r"[\u2ff0-\u2ffb\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003347f\U0001d300-\U0001d35f]"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b"
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod)\b")
_SAFETY_RE = re.compile(
    r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|tự hủy|tự huỷ|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống)(?!\w)",
    re.IGNORECASE,
)
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*)$")

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b")

_EXPECTED_W200 = {
    "kinh-dich-le-ky-chu-so-tu-kho-pd": ("kinh_dich", "chu_dich", 10),
    "kinh-dich-quan-tu-toan-bien-tu-kho-pd": ("kinh_dich", "chu_dich", 10),
}


def test_w200_pd_leky_and_quantu_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W200.items():
        assert bid in books, bid
        b = books[bid]
        assert b["subject_id"] == expected_subj, (bid, b["subject_id"])
        assert b["public_domain"] is True, bid
        assert b["source_license_spdx"] == "PUBLIC-DOMAIN", bid
        assert b["maturity_rung"] == "NAC_4_XUAT_BAN", bid

        manifest_path = _ROOT / "data" / "restored_books" / bid / "manifest.json"
        md_path = _ROOT / "data" / "restored_books" / bid / "content.md"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest.get("school") == expected_school, (bid, manifest.get("school"))
        assert manifest["pages"] == expected_pages
        assert manifest["total_pages"] == expected_pages
        assert manifest["page_range"] == [1, expected_pages]
        assert manifest.get("extractor") == "lop_chu", bid

        md_text = md_path.read_text(encoding="utf-8")
        man_text = manifest_path.read_text(encoding="utf-8")
        assert manifest.get("bytes_utf8") == len(md_text.encode("utf-8")), bid
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _CJK_RE.search(man_text), (bid, _CJK_RE.findall(man_text)[:5])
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
        assert bid not in md_text, bid

        markers = [int(m) for m in re.findall(r"<!-- page (\d+) -->", md_text)]
        assert markers == list(range(1, expected_pages + 1)), (bid, markers)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            assert "`" not in ln, (bid, lno, ln)
            assert ln.count("(") == ln.count(")"), (bid, lno, ln)
            assert ln.count("**") % 2 == 0, (bid, lno, ln)
            assert "***" not in ln, (bid, lno, ln)
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\d+\.\s+", ln.strip()), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (bid, lno, ln)
            assert not (ln.startswith("|") and not ln.rstrip().endswith("|")), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)
            assert not re.search(r"\*\([^)]*\*[^)]*\*[^)]*\)\*", ln), (bid, lno, ln)
            res_em = restored_books._apply_emphasis_linear(ln)
            assert "*" not in res_em, (bid, lno, res_em)
            assert "<em></em>" not in res_em and "<strong></strong>" not in res_em, (bid, lno, res_em)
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
        assert b"%%EOF" in r_pdf.content, bid
        assert len(r_pdf.content) > 20_000, (bid, len(r_pdf.content))

        try:
            import fitz  # type: ignore[import-not-found]
        except ImportError:
            fitz = None
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            try:
                assert doc.page_count >= expected_pages, (bid, doc.page_count)
                for pno, p in enumerate(doc):
                    txt = p.get_text()
                    assert not _CJK_RE.search(txt), (bid, pno + 1, _CJK_RE.findall(txt)[:5])
                    assert "#### " not in txt, (bid, pno + 1)
                    assert "*" not in txt, (bid, pno + 1, [ln for ln in txt.splitlines() if "*" in ln][:3])
                    for lnk in p.get_links():
                        assert not str(lnk.get("uri") or "").startswith("file://"), (bid, pno + 1)
                    for f in p.get_fonts():
                        assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])
            finally:
                doc.close()


def test_w200_leky_and_quantu_verified_domain_metrics() -> None:
    lk = (_ROOT / "data" / "restored_books" / "kinh-dich-le-ky-chu-so-tu-kho-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    assert 6 + 10 + 10 + 10 + 10 + 10 + 13 + 65 == 134
    assert 737 + 6017 + 5972 + 5238 + 4465 + 4596 + 5726 + 2902 == 35653
    assert 19123 + 205635 + 207651 + 179152 + 150231 + 148852 + 185664 + 49213 == 1145521
    for req in (
        "35.653",
        "1.238.602",
        "1.233.598",
        "1.197.654",
        "1.145.521",
        "304 lượt",
        "58 ô",
        "Thái tể, Thái tông, Thái sử, Thái chúc, Thái sĩ, Thái bốc",
        "Đông Tự",
        "Cổ Tông",
        "Thượng Tường",
        "Kinh Giải",
        "39/40 ô vuông ở Quyển 58",
        "Mộc–Nhân, Kim–Nghĩa, Hỏa–Lễ, Thủy–Tín, Thổ–Trí",
        "Ngũ Hình – Tam Hựu",
        "Thái Học – Tiểu Học",
        "142 lượt chữ cổ Mở rộng A/B",
        "32 chữ duy nhất: 20 A và 12 B",
        "Tam Tự",
        "Phường Ký (Q.51 L338)",
        "Q.51–Q.63 gồm 13 quyển",
        "Âm Nghĩa Lục Đức Minh tại L389",
        "Âm Nghĩa Q.58 L389",
        "họ kép thành Hoàng Phủ Khản",
        "**10** G (*0 H*)",
        "48 cổ hiếm C–G",
    ):
        assert req in lk, req
    for stale in (
        "Thái sử, Thái chúc, Thái sử",
        "39/58 ô vuông của cả bộ sách",
        "Nhận biết Nhan Hồi",
        "Lục Hình",
        "Tiêu Học",
        "Ngũ Tự đại phu",
        "Ngũ Tự của đại phu",
        "33 chữ Mở rộng",
        "Mười quyển cuối",
        "1 ô trong Trịnh chú",
        "in thiếu nét",
        "G/H",
        "C–H",
    ):
        assert stale not in lk, stale

    qt = (_ROOT / "data" / "restored_books" / "kinh-dich-quan-tu-toan-bien-tu-kho-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    assert 5 + 6 + 6 + 6 + 6 == 29
    assert 300 + 1922 + 2168 + 1629 + 2307 == 8326
    assert 4112 + 46491 + 57264 + 42203 + 47239 == 197309
    for req in (
        "8.326",
        "218.918",
        "218.411",
        "209.333",
        "197.309",
        "25 lượt",
        "31 ô",
        "Trương Nghiệt (1139)",
        "Dương Thầm (1044)",
        "Triệu Dụng Hiền (1582)",
        "Đốc Danh",
        "thiếu bán",
        "76 cân 12 lạng 19 thù 2 lũy",
        "28.000 dặm",
        "26.000 dặm",
        "Q.1 L5–244",
        "Q.3 L5–403",
        "Q.15 L92–325",
        "Bản Đồ / Phó Đồ",
        "Lục Hành thời tiết",
        "2 thước, 3 thước, 5 thước xuống tới 20 thi = 140 thước",
        "18 bậc thổ chất suốt L58–131",
        "(Cốc 1 – Lẫm 10)",
        "lỗi, tự, diêu",
    ):
        assert req in qt, req
    for stale in (
        "Trương Tiêu",
        "ít rưỡi",
        "dao kéo",
        "từ 5 thốn",
        "Thủy hành/Chính đồ",
        "Q.1 L5–153",
        "Q.3 L5–306",
        "Q.15 L92–277",
        "Ngũ Cốc 1 – Lẫm 10",
        "lỗi, tỷ, diêu",
    ):
        assert stale not in qt, stale
