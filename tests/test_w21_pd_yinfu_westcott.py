# -*- coding: utf-8 -*-
"""Kiểm thử Wave 21: Hoàng Đế Âm Phù Kinh Giảng Nghĩa (Hạ Nguyên Đỉnh, 1226) & Huyền Vi Con Số (Westcott, 1911)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog

_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f]"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|Wikisource|PUA",
    re.IGNORECASE,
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

_EXPECTED_W21 = {
    "kinh-dich-hoang-de-am-phu-kinh-giang-nghia-pd": ("kinh_dich", "chu_dich", 10),
    "tuong-so-huyen-vi-con-so-westcott-1911-pd": ("ha_lac_hoang_cuc", "than_so", 10),
}


def test_w21_pd_yinfu_and_westcott() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W21.items():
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
        resolved = unified_catalog.resolve_subject(bid, school_hint=expected_school)
        assert expected_school in resolved["school_tags"], (bid, resolved["school_tags"])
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
            assert re.sub(r"^\*\s+", "", ln).replace("**", "").count("*") % 2 == 0, (bid, lno, ln)
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s*\d+\.\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not re.search(r"\*\([^)\n]*\*\*", ln), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (bid, lno, ln)
            assert not (ln.startswith("|") and not ln.rstrip().endswith("|")), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)
            if ln.startswith("# "):
                assert ln not in seen_hdrs, (bid, ln, seen_hdrs[ln], lno)
                seen_hdrs[ln] = lno
            for stem, branch in _HOAGIAP_RE.findall(ln):
                assert (_STEM_IDX[stem] % 2) == (_BRANCH_IDX[branch] % 2), (
                    bid,
                    lno,
                    f"{stem} {branch}",
                    ln,
                )

        pages_split = re.split(r"<!-- page \d+ -->", md_text)[1:]
        assert len(pages_split) == expected_pages
        for idx, ptxt in enumerate(pages_split, 1):
            non_empty = [ln.strip() for ln in ptxt.splitlines() if ln.strip() and ln.strip() != "---"]
            assert non_empty, (bid, idx)
            assert not _BAD_PAGE_END_RE.search(non_empty[-1]), (bid, idx, non_empty[-1])

        detail = restored_books.get_book_content(bid)
        assert detail["status"] == "ok", bid
        assert b["total_pages"] == expected_pages
        assert len(re.findall(r"<!-- page (\d+) -->", detail["content_md"])) == expected_pages
        assert len(detail.get("lexicon_4cot") or []) >= 1, (bid, len(detail.get("lexicon_4cot") or []))

        r_content = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_content.status_code == 200, bid
        assert r_content.json()["title"] == b["title"], bid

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
                assert len(doc) >= expected_pages, (bid, len(doc))
                for pno, p in enumerate(doc):
                    pt = p.get_text()
                    assert "#### " not in pt, (bid, pno + 1)
                    assert "*" not in pt, (bid, pno + 1)
                    assert not _CJK_RE.search(pt), (bid, pno + 1)
                    assert not (p.number == 0 and _CAMPBELL_RE.search(pt)), bid
                    for lnk in p.get_links():
                        assert not str(lnk.get("uri") or "").startswith("file://"), (bid, pno + 1)
                    for f in p.get_fonts():
                        assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])
            finally:
                doc.close()


def test_w21_domain_accuracy_and_scholarly_notes() -> None:
    yf = (
        _ROOT / "data" / "restored_books" / "kinh-dich-hoang-de-am-phu-kinh-giang-nghia-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Lâu Phưởng",
        "Hạ Nguyên Đỉnh",
        "Bảo Khánh thứ 2",
        "Bính Tuất 1226",
        "Vương Cửu Vạn",
        "Đinh Hợi 1227",
        "Lưu Nguyên Cương",
        "Thôi Công Nhập Dược Kính",
        "243 chữ",
        "Tam Đạo",
        "Cửu Khiếu",
        "Tam Yếu",
        "Dĩ Thần Ngự Khí",
        "89 tuổi",
        "72 Hậu",
        "360 ngày",
        "khuyết nét khắc cổ",
    ):
        assert req in yf, f"Missing expected marker in Am Phu Kinh: {req}"

    ws = (
        _ROOT / "data" / "restored_books" / "tuong-so-huyen-vi-con-so-westcott-1911-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "William Wynn Westcott",
        "580 trước Công nguyên",
        "Crotona",
        "Pythagoras",
        "496",
        "28",
        "8.128",
        "220",
        "284",
        "Gematria",
        "Abram",
        "243",
        "Abraham",
        "248",
        "Sarai",
        "510",
        "Sarah",
        "505",
        "753",
        "Lạc Thư Cửu Cung",
        "Tetractys",
        "Sephiroth",
        "25.920",
        "2.160",
        "Bát Quái",
        "Hỏa · Phương Đông",
        "Thổ · Phương Nam",
        "Khí · Phương Tây",
        "Thủy · Phương Bắc",
        "Bát Âm",
    ):
        assert req in ws, f"Missing expected marker in Westcott 1911: {req}"

    # Phép kiểm toán học số Giao Hảo 220 & 284 trong chính văn Westcott 1911
    div_284 = sum(d for d in range(1, 284) if 284 % d == 0)
    div_220 = sum(d for d in range(1, 220) if 220 % d == 0)
    assert div_284 == 220
    assert div_220 == 284
    assert 243 + 510 == 753 and 248 + 505 == 753
