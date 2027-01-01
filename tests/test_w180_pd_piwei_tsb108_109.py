# -*- coding: utf-8 -*-
"""Kiểm thử Wave 180: Tỳ Vị Luận (Lý Cảo tức Lý Đông Viên) & Đồ Thư Biên Quyển 108–109 (Tứ Khố)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog

_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(
    r"[\u2e80-\u2eff\u2ff0-\u2fff\u3000-\u303f\u31c0-\u31ef\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U000323af\U0001d300-\U0001d35f]"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|SKchar|SKQS_|MediaWiki|\bOCR\b|wikisource|pageid|\bPUA\b",
    re.IGNORECASE,
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(r"\b(?:Six|Five|Four|Seven|Eight|Nine|Foot|Hand|Chapter|Page|TODO|FIXME|vs|mod)\b")
_SAFETY_RE = re.compile(
    r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|tự hủy|tự huỷ|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống)(?!\w)",
    re.IGNORECASE,
)
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*+|:\*\*|:\s*|,\s*)$")

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b")

_EXPECTED_W180 = {
    "kinh-dich-ty-vi-luan-ly-cao-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        "dong_y_van_khi",
        10,
    ),
    "lich-do-thu-bien-gia-le-quan-hon-q108-109-pd": (
        "lich_phong_thuy",
        "phong_thuy",
        "phong_thuy",
        10,
    ),
}


def test_w180_pd_piwei_and_tsb108_109() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W180.items():
        assert bid in books, bid
        b = books[bid]
        assert b["subject_id"] == expected_subj, (bid, b["subject_id"])
        assert b["public_domain"] is True, bid
        assert b["source_license_spdx"] == "PUBLIC-DOMAIN", bid
        assert b["maturity_rung"] == "NAC_4_XUAT_BAN", bid
        assert b["is_reference_stub"] is False, bid

        manifest_path = _ROOT / "data" / "restored_books" / bid / "manifest.json"
        md_path = _ROOT / "data" / "restored_books" / bid / "content.md"
        mf_text = manifest_path.read_text(encoding="utf-8")
        manifest = json.loads(mf_text)
        assert not _CJK_RE.search(mf_text), (bid, _CJK_RE.findall(mf_text)[:5])
        assert _SAFETY_RE.search(mf_text) is None, bid
        assert manifest.get("school") == expected_school, (bid, manifest.get("school"))
        resolved = unified_catalog.resolve_subject(bid, school_hint=expected_school)
        assert resolved["subject_id"] == expected_subj, (bid, resolved["subject_id"])
        assert expected_tag in resolved["school_tags"], (bid, resolved["school_tags"])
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

        lex = unified_catalog.match_lexicon_4cot_for_book(bid, md_text)
        assert len(lex.get("terms", [])) >= 1, (bid, lex)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            assert "`" not in ln, (bid, lno, ln)
            assert ln.count("(") == ln.count(")"), (bid, lno, ln)
            assert ln.count("**") % 2 == 0, (bid, lno, ln)
            assert "***" not in ln, (bid, lno, ln)
            assert re.sub(r"^\*\s+", "", ln).replace("**", "").count("*") % 2 == 0, (bid, lno, ln)
            assert not re.match(r"^\s*\*\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s*\d+\.\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert not re.match(r"^#{1,6}\s+.*\*", ln), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not re.search(r"\*\([^)\n]*\*\*", ln), (bid, lno, ln)
            assert not re.search(r"\*\([^)]*\*[^)]*\*[^)]*\)\*", ln), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (bid, lno, ln)
            assert not (ln.startswith("|") and not ln.rstrip().endswith("|")), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)

            s_no_bold = re.sub(r"\*\*[^*\n]+?\*\*", "", ln)
            s_strip = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", "", s_no_bold)
            assert "*" not in s_strip, (bid, lno, ln)

            for m_hg in _HOAGIAP_RE.finditer(ln):
                si, bi = _STEM_IDX[m_hg.group(1)], _BRANCH_IDX[m_hg.group(2)]
                assert (si % 2) == (bi % 2), (bid, lno, m_hg.group(0))

            s = ln.strip()
            if s.startswith("#"):
                assert s not in seen_hdrs, (bid, lno, seen_hdrs[s], s)
                seen_hdrs[s] = lno

        chunks = re.split(r"<!-- page \d+ -->", md_text)
        assert len(chunks) == expected_pages + 1, bid
        assert not chunks[0].strip(), bid
        for pno in range(1, expected_pages + 1):
            pbody = chunks[pno].strip()
            assert pbody, (bid, pno)
            if pno < expected_pages:
                assert pbody.endswith("---"), (bid, pno, pbody[-40:])
                before_hr = [x.strip() for x in pbody[:-3].strip().splitlines() if x.strip()]
                last_line = before_hr[-1] if before_hr else ""
                assert not _BAD_PAGE_END_RE.search(last_line), (bid, pno, last_line)

        emph = restored_books._apply_emphasis_linear(md_text)
        assert "*" not in emph, bid
        html = restored_books._markdown_to_safe_pdf_html(manifest["title_vi"], "", md_text)
        assert not any(t in html for t in ("<em></em>", "<strong></strong>", "<p></p>")), bid

        r_c = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_c.status_code == 200, (bid, r_c.text)
        assert r_c.json().get("content_md") == md_text, bid

        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, (bid, r_pdf.text)
        assert r_pdf.headers.get("content-type", "").startswith("application/pdf"), bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        try:
            import fitz  # PyMuPDF
        except Exception:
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


def test_w180_domain_accuracy_and_scholarly_notes() -> None:
    pw = (
        _ROOT / "data" / "restored_books" / "kinh-dich-ty-vi-luan-ly-cao-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Lý Cảo",
        "Đông Viên Lão Nhân",
        "39.585 ký tự",
        "36.577 ký tự",
        "35.452 chữ Hán",
        "241 chú nhỏ",
        "47 thẻ bản khắc",
        "1 ô khuyết chữ",
        "10.897 ký tự",
        "12.047 ký tự",
        "16.029 ký tự",
        "La Thiên Ích",
        "Nguyên Hiếu Vấn",
        "Nhâm Thìn chi biến",
        "Hỏa với Nguyên Khí",
        "18 ngày",
        "Đương tề hữu động khí",
        "Bổ Tỳ Vị Tả Âm Hỏa Thăng Dương Thang",
        "Thăng Dương Ích Vị Thang",
        "Bổ Trung Ích Khí Thang",
        "Thanh Thử Ích Khí Thang",
        "Ngũ Vị Tử",
        "Canh Đại Trường",
        "Trúng Thử",
        "Trúng Nhiệt",
        "Đương Quy Bổ Huyết Thang",
        "Trọng Cường",
        "72 độ",
        "Quý Mão",
        "1243",
        "23 vị",
        "Bán Hạ Bạch Truật Thiên Ma Thang",
        "Cát Hoa Giải Tỉnh Thang",
        "Chỉ Truật Hoàn",
        "Thần Thánh Phục Khí Thang",
        "Uất Lý Nhân",
        "Tỉnh Ngôn Châm",
        "2825",
        "3001",
        "2959",
        "3587",
        "3403",
        "Minh/Mính",
        "35.167 BMP",
        "94 B",
        "10 D",
        "17 phương",
        "bản vị mặn",
    ):
        assert req in pw, f"Missing marker in Tỳ Vị Luận: {req}"
    for bad in ("Quý Mùi", "Mộng", "21 vị", "khổng", "35.060", "204 B", "2959 Huyền*×11", "14 phương", "vị ngọt hàm kiêm 5 vị"):
        assert bad not in pw, f"Unexpected stale marker in Tỳ Vị Luận: {bad}"
    assert "\u25a1" not in pw

    tsb = (
        _ROOT
        / "data"
        / "restored_books"
        / "lich-do-thu-bien-gia-le-quan-hon-q108-109-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    assert "\u25a1" not in tsb
    for req in (
        "Chương Hoàng",
        "17.234 ký tự",
        "16.757 ký tự",
        "16.439 chữ Hán",
        "159 chú nhỏ",
        "7.117 ký tự",
        "6.939 chữ Hán",
        "10.117 ký tự",
        "9.500 chữ Hán",
        "Chu Tử Gia Lễ",
        "Khâu Tuấn",
        "Từ Đường",
        "4 Kham",
        "Hồng Vũ thứ 17",
        "Hồng Vũ thứ 31",
        "Vương Dương Minh",
        "Phổ Giang",
        "Dịch Sinh",
        "Trịnh Hoàn Công Hữu",
        "Lỗ Quý Hữu",
        "Chiêu Thường Vi Chiêu, Mục Thường Vi Mục",
        "Ngũ Tông Pháp",
        "Quán Lễ",
        "Tam Gia",
        "Tiêu Lễ",
        "Mệnh Tự",
        "Hồng Vũ Năm Thứ 5",
        "Vấn Danh",
        "Nạp Thái",
        "Nạp Chinh",
        "Thân Nghênh",
        "Hợp Cẩn",
        "2912",
        "3681",
        "371",
        "1974",
        "nhi huệ (371)",
        "Chỉ Phúc Vi Hôn",
        "Chính Hòa năm thứ 8",
        "67 ngày",
        "Tang Phục Tiểu Ký",
        "Phủ Hải",
        "Tấn Giả",
        "Tuấn",
    ):
        assert req in tsb, f"Missing marker in Đồ Thư Biên Q.108-109: {req}"
    for bad in ("Khiêm/Liêm", "huệ/khiêm", "Tăng Tử Tiểu Ký", "1 món mâm 1 chén trầu rượu", "Hoan Giả", "Hàm Phủ", "Khẳng"):
        assert bad not in tsb, f"Unexpected stale marker in Đồ Thư Biên Q.108-109: {bad}"

    client = TestClient(app)
    r_missing = client.get("/api/library/restored-books/khong-ton-tai-w180-pd/content")
    assert r_missing.status_code == 200
    assert r_missing.json().get("status") == "not_found"

    r_bad_page = client.get("/api/library/restored-books/kinh-dich-ty-vi-luan-ly-cao-pd/content?page=99")
    assert r_bad_page.status_code == 200
    assert r_bad_page.json().get("status") == "not_found"
