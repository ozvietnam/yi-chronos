# -*- coding: utf-8 -*-
"""Kiểm thử Wave 203: Hiếu Kinh Chú Sớ (9 Quyển 18 Chương) & Tuân Tử Toàn Biên (20 Quyển 32 Thiên) PD."""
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
_ENGLISH_LEAK_RE = re.compile(r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod|Unicode|CJK|HT|KC|SK|PD|OCR|Redirect)\b")
_SHORTHAND_LINE_RE = re.compile(r"\bL\d+")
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

_EXPECTED_W203 = {
    "kinh-dich-hieu-kinh-chu-so-duong-minh-hoang-hinh-binh-tu-kho-pd": ("kinh_dich", "chu_dich", 10),
    "kinh-dich-tuan-tu-toan-bien-duong-luong-tu-kho-pd": ("kinh_dich", "chu_dich", 10),
}


def test_w203_pd_hieukinh_and_tuantu_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W203.items():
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
        assert not _ENGLISH_LEAK_RE.search(man_text), (bid, _ENGLISH_LEAK_RE.findall(man_text)[:5])
        assert not _SHORTHAND_LINE_RE.search(md_text), (bid, _SHORTHAND_LINE_RE.findall(md_text)[:5])
        assert not _SHORTHAND_LINE_RE.search(man_text), (bid, _SHORTHAND_LINE_RE.findall(man_text)[:5])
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


def test_w203_hieukinh_and_tuantu_verified_domain_metrics() -> None:
    hk = (_ROOT / "data" / "restored_books" / "kinh-dich-hieu-kinh-chu-so-duong-minh-hoang-hinh-binh-tu-kho-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    assert 5 + 9 + 13 == 27
    assert 369 + 1122 + 201 == 1692
    assert 10569 + 39530 + 2950 == 53049
    for req in (
        "27 tệp",
        "1.692",
        "57.903",
        "57.375",
        "55.617",
        "53.049",
        "46 lượt",
        "1 ô vuông",
        "015 dòng 11",
        "Thạch Đài",
        "Đường Huyền Tông",
        "Hình Bính",
        "Nguyên Hành Xung",
        "Lưu Tri Cơ",
        "Tư Mã Trinh",
        "Khuê Môn 24 chữ",
        "Ngũ Hình chi thuộc tam thiên",
        "Lý Thanh Thực",
        "Lưu Huyễn",
        "âm Sâm",
        "3271 Huyễn",
    ):
        assert req in hk, req
    hk_man = (_ROOT / "data" / "restored_books" / "kinh-dich-hieu-kinh-chu-so-duong-minh-hoang-hinh-binh-tu-kho-pd" / "manifest.json").read_text(
        encoding="utf-8"
    )
    assert "Vũ Anh Điện" in hk_man
    assert "Bạt Lý Thanh Thực năm 1776" not in hk_man
    for stale_hk in ("Lưu Huyền", "âm Tám/Sâm", "015 L11"):
        assert stale_hk not in hk, stale_hk

    xz = (_ROOT / "data" / "restored_books" / "kinh-dich-tuan-tu-toan-bien-duong-luong-tu-kho-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    assert 3 + 5 + 5 + 5 + 5 == 23
    assert 136 + 1532 + 1284 + 1328 + 1526 == 5806
    assert 1654 + 42594 + 33846 + 37223 + 43400 == 158717
    for req in (
        "23 tệp",
        "5.806",
        "176.248",
        "175.194",
        "169.144",
        "158.717",
        "69 lượt",
        "17 ô vuông",
        "Tuân Huống",
        "Dương Lượng",
        "Nguyên Hòa 13",
        "Mậu Tuất",
        "Thanh xuất chi ư lam",
        "Cô Bố Tử Khanh",
        "Thiên hành hữu thường",
        "chế thiên mệnh",
        "Lễ hữu tam bản",
        "Hư Nhất Nhi Tĩnh",
        "Ước Định Tục Thành",
        "Đồ chi nhân khả dĩ vi Vũ",
        "3932 Quỷ",
        "33 thiên 12 quyển",
        "Ủ Vu Kỳ",
        "Tạ Mị Thiệt",
        "017 dòng 57–64",
        "Đào Chúc Phụ",
        "Mở Rộng A–G",
    ):
        assert req in xz, req
    for stale in ("lệch 508", "Nhất mộc tam ác", "lớp 7 từ", "Unicode", "Vu Khư", "Cố Tịch Ma Thiệt", "Đào Chúc Phụ Không", "017 dòng 63"):
        assert stale not in xz, stale
