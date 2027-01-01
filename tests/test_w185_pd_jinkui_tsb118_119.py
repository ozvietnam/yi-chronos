# -*- coding: utf-8 -*-
"""Kiểm thử Wave 185: Kim Quỹ Câu Huyền (Chu Chấn Hanh · Đái Nguyên Lễ) & Đồ Thư Biên Quyển 118–119 (Tứ Khố)."""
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

_EXPECTED_W185 = {
    "kinh-dich-kim-quy-cau-huyen-chu-chan-hanh-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        "dong_y_van_khi",
        10,
    ),
    "lich-do-thu-bien-bat-tran-ky-mon-q118-119-pd": (
        "ky_mon_thai_at",
        "ky_mon",
        "ky_mon",
        10,
    ),
}


def test_w185_pd_jinkui_and_tsb118_119() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W185.items():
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
            in_b = in_i = False
            ci = 0
            while ci < len(ln):
                if ln.startswith("**", ci):
                    assert not in_i, (bid, lno, "BOLD_INSIDE_ITALIC", ln)
                    in_b = not in_b
                    ci += 2
                elif ln[ci] == "*":
                    assert not in_b, (bid, lno, "ITALIC_INSIDE_BOLD", ln)
                    in_i = not in_i
                    ci += 1
                else:
                    ci += 1
            assert not in_b and not in_i, (bid, lno, ln)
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


def test_w185_domain_accuracy_and_scholarly_notes() -> None:
    jk = (
        _ROOT / "data" / "restored_books" / "kinh-dich-kim-quy-cau-huyen-chu-chan-hanh-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Chu Chấn Hanh",
        "Đái Nguyên Lễ",
        "Đái Tư Cung",
        "26.852 ký tự",
        "25.463 ký tự",
        "24.168 chữ Hán",
        "90 chú nhỏ",
        "Việt Cúc Hoàn",
        "Tả Kim Hoàn",
        "Lục Uất",
        "Lại Phong",
        "Túy Tiên Tán",
        "Thông Thiên Tái Tạo Tán",
        "Tiểu Vị Đan",
        "Thanh Mông Thạch Hoàn",
        "Nhuận Hạ Hoàn",
        "Thiên Mân Thang",
        "Tôn Lang Trung",
        "cháu nhỏ 8 tuổi",
        "cụ ông 70 tuổi",
        "Can Hoắc Loạn",
        "cấm cho uống nước cơm",
        "Trương Tử Nguyên",
        "Dũng Tuyền",
        "em bé trai mới 3 tuổi phát nhiệt vì uống rượu",
        "Ti Qua",
        "Bạch Thược",
        "Hỏa Khởi Quân Tướng Ngũ Chí Câu Hữu Luận",
        "Khí Thuộc Dương Động Tác Hỏa Luận",
        "Huyết Thuộc Âm Nan Thành Dịch Khuy Luận",
        "Trệ Hạ Biện Luận",
        "Tam Tiêu Chi Tật Táo Nhiệt Thắng Âm Luận",
        "Tiết Tả Kinh Thấp Trị Hữu Đa Phương Luận",
        "2959",
        "3392",
        "3755",
        "3112",
        "3183",
        "3282",
        "3904",
    ):
        assert req in jk, f"Missing marker in Kim Quỹ Câu Huyền: {req}"
    assert "Vương An Đạo" not in jk

    tsb = (
        _ROOT / "data" / "restored_books" / "lich-do-thu-bien-bat-tran-ky-mon-q118-119-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Chương Hoàng",
        "19.551 ký tự",
        "18.016 ký tự",
        "18.516 chữ Hán",
        "11.057 ký tự",
        "8.494 ký tự",
        "Phong Hậu Ác Kỳ Kinh",
        "Công Tôn Hoằng",
        "Ngư Phục",
        "309.760",
        "Cù Thái Tố",
        "10.800",
        "Lục Hoa Trận",
        "Trịnh Lâm",
        "Quý Dậu (1453)",
        "Nhạc Phi",
        "Uyên Ương Trận",
        "Điểu Súng",
        "Phúc Thuyền",
        "Hải Thương Thuyền",
        "Khai Lãng",
        "41 Duyên Hải Vệ Sở",
        "129 chiến thuyền",
        "Độc Luân Tiểu Xa",
        "Dư Tử Tuấn",
        "Lý Hiền",
        "Kỳ Môn Độn Giáp Tổng Tự",
        "Kỳ Môn Bố Cục Pháp",
        "Thiên Bồng",
        "Lạc Quy",
        "Dương Độn",
        "Âm Độn",
        "3751",
        "1841",
        "3387",
        "2025",
    ):
        assert req in tsb, f"Missing marker in Đồ Thư Biên Q.118-119: {req}"
    assert "304.889" not in tsb
    assert "Tiên Chân Trấn" not in tsb
    assert "Chu Tiên Trấn" in tsb
    assert "20 biểu hiện" in tsb
    assert "19 biểu hiện" not in tsb
    assert "Thích Kế Quang" not in tsb
    assert "Thuyền Ưởng" not in tsb
    assert "250 xe" not in tsb
    assert "nhất diện nhị thập ngũ lượng" in tsb
    assert "Tiên Ti" in tsb
    assert "Mướp Đắng" not in jk
    assert "Đại nộ khởi ở Can, Túy bão khởi ở Vị" in jk
    assert "Thiên Thuyền Thang" not in jk
    assert "Ba Đậu, Lưu Hoàng" not in jk
    assert "Ba Đậu và Náo Sa" in jk
    assert "Tam Đại Giáp Thời" not in tsb
    assert "Tứ Đại Thời" in tsb
    assert "Tuy Dương" in tsb
    jk_mf = json.loads(
        (_ROOT / "data" / "restored_books" / "kinh-dich-kim-quy-cau-huyen-chu-chan-hanh-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    tsb_mf = json.loads(
        (_ROOT / "data" / "restored_books" / "lich-do-thu-bien-bat-tran-ky-mon-q118-119-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    assert "26.852" in jk_mf.get("notes_vi", "")
    assert "19.551" in tsb_mf.get("notes_vi", "")
    assert "20 tín hiệu" in tsb_mf.get("notes_vi", "")
    assert "19 tín hiệu" not in tsb_mf.get("notes_vi", "")
    assert "\u25a1" not in jk
    assert "\u25a1" not in tsb

    client = TestClient(app)
    r_missing = client.get("/api/library/restored-books/khong-ton-tai-w185-pd/content")
    assert r_missing.status_code == 200
    assert r_missing.json().get("status") == "not_found"

    r_bad_page = client.get("/api/library/restored-books/kinh-dich-kim-quy-cau-huyen-chu-chan-hanh-pd/content?page=99")
    assert r_bad_page.status_code == 200
    assert r_bad_page.json().get("status") == "not_found"
