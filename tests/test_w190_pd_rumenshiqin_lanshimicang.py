# -*- coding: utf-8 -*-
"""Kiểm thử Wave 190: Nho Môn Sự Thân (Trương Tòng Chính) & Lan Thất Bí Tàng (Lý Cảo) — Tứ Khố PD."""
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
_ENGLISH_LEAK_RE = re.compile(
    r"\b(?:Summary|Chapter|Conclusion|Introduction|Overview|The|And|For|From|With|Six|Five|Four|Seven|Eight|Nine|Foot|Hand|Page|Top|Extension|TODO|FIXME|vs|mod)\b"
)
_MF_DEV_LEAK_RE = re.compile(r"\b(?:SKchar2?|SKQS_?\w*|PUA|OCR|MediaWiki|pageid|wikisource)\b", re.IGNORECASE)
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

_EXPECTED_W190 = {
    "kinh-dich-nho-mon-su-than-truong-tong-chinh-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        "dong_y_van_khi",
        10,
    ),
    "kinh-dich-lan-that-bi-tang-ly-cao-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        "dong_y_van_khi",
        10,
    ),
}


def test_w190_pd_rumenshiqin_and_lanshimicang() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W190.items():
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
        assert _MF_DEV_LEAK_RE.search(mf_text) is None, bid
        assert "PUBLIC-DOMAIN" not in manifest.get("notes_vi", ""), bid
        assert "PUBLIC-DOMAIN" not in manifest.get("title_vi", ""), bid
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
        assert "\u25a1" not in md_text, bid
        assert "\u25a1" not in mf_text, bid
        assert "?" not in md_text, bid
        assert '"' not in md_text, bid
        assert "\u2026" not in md_text, bid
        assert "..." not in md_text, bid
        assert ".." not in md_text, bid

        lex = unified_catalog.match_lexicon_4cot_for_book(bid, md_text, school_hint=expected_school)
        assert len(lex.get("terms", [])) >= 1, (bid, lex)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            assert "`" not in ln, (bid, lno, ln)
            assert ln.count("(") == ln.count(")"), (bid, lno, ln)
            assert ln.count("**") % 2 == 0, (bid, lno, ln)
            assert "***" not in ln, (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert re.sub(r"^\*\s+", "", ln).replace("**", "").count("*") % 2 == 0, (bid, lno, ln)
            assert not re.match(r"^\s*\*\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s*\d+\.\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert not re.match(r"^#{1,6}\s+.*\*", ln), (bid, lno, ln)
            if "<!--" not in ln:
                assert "->" not in ln, (bid, lno, ln)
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
            assert not (ln.startswith("|") and not ln.rstrip().endswith("|")), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)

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


def test_w190_domain_accuracy_and_scholarly_notes() -> None:
    nm = (
        _ROOT / "data" / "restored_books" / "kinh-dich-nho-mon-su-than-truong-tong-chinh-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Trương Tòng Chính",
        "Đới Nhân",
        "8.737 dòng",
        "156.646",
        "136.668 ký tự",
        "136.660 chữ Hán",
        "523 Mở rộng A",
        "118 lượt gọi 22 mã",
        "6 ô khuyết chữ",
        "Thiệu Phụ",
        "Gia Tĩnh Tân Sửu (1541)",
        "Càn Long 43 (1778)",
        "Ma Tri Kỷ",
        "Mục Tử Chiêu",
        "Ngũ Chí Tương Thắng",
        "Bổ Luận 29",
        "Thập Hình Tam Liệu",
        "139 y án thực tế",
        "Sân trướng",
        "Tràng phích",
        "Đại Ma Tử",
        "61 tuổi",
        "439 chú nhỏ",
        "465 chú nhỏ",
        "18 đầu mục liên hoàn",
        "Phá Thương Phong Tà Đệ Thập Tam",
        "Ngũ Khổ Lục Tân",
        "3557",
        "3392",
        "2959",
    ):
        assert req in nm, f"Missing marker in Nho Môn Sự Thân: {req}"
    assert "tự tử" not in nm.lower()
    assert "lước trước" not in nm
    assert "bạclận" not in nm
    assert "bội bạc lận tài" in nm
    assert "nhảy thẳng từ" not in nm
    assert "Trần Nhĩ L89" not in nm

    lt = (
        _ROOT / "data" / "restored_books" / "kinh-dich-lan-that-bi-tang-ly-cao-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Lý Cảo",
        "Đông Viên Lão Nhân",
        "4.230 dòng",
        "65.608",
        "47.419 ký tự",
        "47.418 chữ Hán",
        "1.865 chú nhỏ",
        "43 lượt gọi",
        "1 ô khuyết chữ",
        "La Thiên Ích",
        "Càn Long 44",
        "21 Môn",
        "Hứa Dận Tông",
        "Lá Sen",
        "Quẻ Chấn",
        "5 cái tội lớn của Hắc Khiên Ngưu",
        "Thảo Đậu Khấu Hoàn",
        "Tào Thông Phủ",
        "Đinh Mùi (1247)",
        "Quách Đại Phương",
        "Thông U Thang",
        "Thông Quan Hoàn",
        "Thanh Phế Ẩm Tử",
        "Diêm Hiếu Trung",
        "Ích Hoàng Tán",
        "Thăng Dương Ích Huyết Thang",
        "41 đầu mục gồm 2 thiên luận và 39 phương",
        "Án Quý Mão (1243) nhà Bạch Xu Phán",
        "Tán Thũng Hội Kiên Thang",
        "Điều Vệ Thang",
        "2825",
        "3948",
    ):
        assert req in lt, f"Missing marker in Lan Thất Bí Tàng: {req}"
    assert "Wave 190" not in lt

    client = TestClient(app)
    assert client.get("/api/library/restored-books/khong-ton-tai-w190-pd/content").json().get("status") == "not_found"
    assert client.get("/api/library/restored-books/kinh-dich-nho-mon-su-than-truong-tong-chinh-pd/content?page=99").json().get("status") == "not_found"
