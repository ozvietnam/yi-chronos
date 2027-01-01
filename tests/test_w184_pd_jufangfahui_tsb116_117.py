# -*- coding: utf-8 -*-
"""Kiểm thử Wave 184: Cục Phương Phát Huy (Chu Chấn Hanh) & Đồ Thư Biên Quyển 116–117 (Tứ Khố)."""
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

_EXPECTED_W184 = {
    "kinh-dich-cuc-phuong-phat-huy-chu-chan-hanh-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        "dong_y_van_khi",
        10,
    ),
    "lich-do-thu-bien-binh-che-su-quai-q116-117-pd": (
        "lich_phong_thuy",
        "phong_thuy",
        "phong_thuy",
        10,
    ),
}


def test_w184_pd_jufangfahui_and_tsb116_117() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W184.items():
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


def test_w184_domain_accuracy_and_scholarly_notes() -> None:
    jf = (
        _ROOT / "data" / "restored_books" / "kinh-dich-cuc-phuong-phat-huy-chu-chan-hanh-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Chu Chấn Hanh",
        "13.467 ký tự",
        "13.176 ký tự",
        "12.969 chữ Hán",
        "Tống Huy Tông",
        "tháng Mười",
        "Trương Giới Tân",
        "Tân Sửu (1781)",
        "Cốt Toái Bổ Hoàn",
        "Tiểu Tục Mệnh Thang",
        "Tam Sinh Ẩm",
        "Chư bạo cường trực giai thuộc ư Phong",
        "Thổ Toan",
        "Thôn Toan",
        "Tô Hợp Hương Hoàn",
        "Tiếp Khí Đan",
        "Ngưu Đan Phục Hồi",
        "10 cân Nhân Sâm Cao",
        "Khí Hải",
        "hữu thủ năng động",
        "Cách Ế",
        "sữa bò ấm",
        "Bồng Tiễn Hoàn",
        "Tỳ Vị hư nhược",
        "Bình Vị Tán",
        "Điều Vị Thừa Khí Thang",
        "Chu Bản Đạo",
        "Sắc Mục",
        "họ Tưởng",
        "Đào Hoa Hoàn",
        "Xá Lợi Biệt",
        "Kim Anh Tiễn",
        "Thần Tiên Tụ Bảo Đan",
        "Ngũ Tích Tán",
        "Hắc Thần Tán",
        "3392",
        "2959",
        "3951",
        "3615",
        "3591",
    ):
        assert req in jf, f"Missing marker in Cục Phương Phát Huy: {req}"
    for bad_jf in (
        "Đinh Hương □ Đế",
        "Vương An Đạo",
        "tháng Chạp",
        "bạo cường trực thuộc thấp",
        "Ôn Vị Khương Hợp Hoàn",
        "ngón tay bệnh nhân hơi cử động",
        "Trần Sư Văn",
        "Bùi Tông Nguyên",
        "niên hiệu Đại Quan",
        "Sharab",
        "Thái Âm Thấp Thổ",
        "hơn bảy mươi tiết",
        "32 phương",
        "gia Bạch Thược",
    ):
        assert bad_jf not in jf, bad_jf

    tsb = (
        _ROOT / "data" / "restored_books" / "lich-do-thu-bien-binh-che-su-quai-q116-117-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Chương Hoàng",
        "45.210 ký tự",
        "43.961 ký tự",
        "43.242 chữ Hán",
        "21.735 ký tự",
        "23.475 ký tự",
        "Binh Tào Tổng Tự",
        "Địa Trung Hữu Thủy, Sư",
        "Sư Quái Trận Ký",
        "Phục Hy",
        "Tích Tốt Trận Ký",
        "12 điểm sao",
        "vòng ngoài xếp 8 sao thành 8 doanh",
        "Trung Lũy",
        "Cửu Quân",
        "Chu Lễ",
        "75.000 quân",
        "1.000 chiến xa",
        "Quản Trọng",
        "30.000 tinh binh",
        "Nam Quân",
        "Bắc Quân",
        "634 Chiết Xung Phủ",
        "Chiết Xung Đô Úy",
        "Việt Kỵ",
        "9 đấu mạch phạn",
        "2 đấu gạo",
        "Chiên Mạo",
        "Khoách Kỵ",
        "Thôi Dận",
        "Tam Nha",
        "Bảo Giáp Pháp",
        "Quốc Triều Binh Chế",
        "39 Thân Quân Vệ",
        "21 Đô Chỉ Huy Sứ Ty",
        "29 lần ở Q.116",
        "Ngũ Quân Doanh",
        "3.000 tiểu cung thủ",
        "Thần Cơ Doanh",
        "Vu Khiêm",
        "12 Đoàn Doanh",
        "Phấn Vũ",
        "Quả Dũng",
        "Canh Tuất (1550)",
        "Dương Nhất Thanh",
        "93.000 tinh binh",
        "Tư Miễn",
        "Quyên",
        "Lý Mục",
        "Triệu Sung Quốc",
        "140 lượt",
        "26 mã riêng biệt",
        "1452",
        "2596",
        "3902",
        "3951",
    ):
        assert req in tsb, f"Missing marker in Đồ Thư Biên Q.116-117: {req}"
    for bad_tsb in (
        "304.889",
        "253 sở thuộc",
        "tán lãn",
        "nhạc tương an",
        "Phấn Uy",
        "Quả Uy",
        "bát bát dinh",
        "64 doanh nhỏ",
        "64 quẻ Trùng Quái",
        "Ngoại 64 doanh",
        "một đấu lương khô chín đấu gạo",
        "12 người đồng ở Hàm Dương",
        "Mông Cổ",
        "Thái Công – Quản Trọng – Tôn Vũ",
        "5 lũy",
    ):
        assert bad_tsb not in tsb, bad_tsb
    assert "\u25a1" not in jf
    assert "\u25a1" not in tsb
    assert "31 cặp vấn đáp" in jf
    assert "250 sở thuộc" in tsb
    assert "lạc tương cam dã" in tsb

    client = TestClient(app)
    r_missing = client.get("/api/library/restored-books/khong-ton-tai-w184-pd/content")
    assert r_missing.status_code == 200
    assert r_missing.json().get("status") == "not_found"

    r_bad_page = client.get("/api/library/restored-books/kinh-dich-cuc-phuong-phat-huy-chu-chan-hanh-pd/content?page=99")
    assert r_bad_page.status_code == 200
    assert r_bad_page.json().get("status") == "not_found"
