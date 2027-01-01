# -*- coding: utf-8 -*-
"""Kiểm thử Wave 175: Thuyết Uyển Toàn Biên (Lưu Hướng · 20 Quyển) & Đồ Thư Biên Quyển 98–99."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog

_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U000323af\U0001d300-\U0001d35f]"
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

_EXPECTED_W175 = {
    "kinh-dich-thuyet-uyen-luu-huong-pd": ("kinh_dich", "dich_hoc", "dich_hoc", 10),
    "lich-do-thu-bien-mieu-tu-de-cap-q98-99-pd": (
        "lich_phong_thuy",
        "phong_thuy",
        "phong_thuy",
        10,
    ),
}


def test_w175_pd_shuoyuan_and_tsb98_99() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W175.items():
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


def test_w175_domain_accuracy_and_scholarly_notes() -> None:
    sy = (
        _ROOT / "data" / "restored_books" / "kinh-dich-thuyet-uyen-luu-huong-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Lưu Hướng",
        "Tử Chính",
        "Tăng Củng",
        "114.471 ký tự",
        "108.813 chữ Hán",
        "113.384 ký tự",
        "107.791 chữ Hán",
        "6 ô khuyết chữ",
        "69 thẻ ký tự đặc biệt",
        "Hà Gian Hiến Vương",
        "Diệp Đại Khánh",
        "Hoàng Triều Anh",
        "Triệu Tương Tử – Khổng Tử",
        "Quách Ngỗi",
        "Tư Thành Tử Hãn",
        "Công Tôn Chi",
        "Bách Lý Hề",
        "Lục Chính – Lục Tà",
        "Hình □ Hội",
        "Lộ Ôn Thư",
        "Dương Châm",
        "Trương Mạnh Đàm",
        "Bác Dương Hầu",
        "Nghĩa Tuyệt Anh",
        "Ế Tang Chi Ngạ Nhân",
        "Mật Tử Tiện",
        "Ngũ Gián",
        "Mao Tiêu",
        "Mai Thừa",
        "Kim Nhân Tam Giam Kỳ Khẩu",
        "Thụ dục tĩnh nhi phong bất chỉ",
        "Việt Nhân Ca",
        "0x29731",
        "Công Tử Kết",
        "Phòng Hoạt",
        "Đường Thư",
        "Lục Giả",
        "Từ Phúc",
        "Giang Ất",
        "An Lăng Triền",
        "Trịnh Hoàn Công",
        "Diên Lăng Quý Tử",
        "Huân Dục Nhung Thị",
        "Nhan Hồi",
        "Bồng sinh tỷ trung",
        "chích □",
        "Biển Thước",
        "Lục Chí",
        "12 Ống Luật Hoàng Chung",
        "Quẻ Bí",
        "3932",
        "2959",
        "3329",
        "3951",
        "3473",
        "3947",
        "3531",
    ):
        assert req in sy, f"Missing marker in Thuyết Uyển Toàn Biên: {req}"

    for bad_sy in (
        "Bàng Thúc Hề",
        "Lý Lý",
        "Tưởng Hùng",
        "64 hộp ảo vật",
        "Kiều Tức",
        "Thứ Phi Quắc",
        "Yển Cù",
        "châu châu □",
        "Hoài Nam Tử Hạn",
        "Dương Xuân Chi Khúc",
        "Lão Hài Tử",
        "Dương Chu (",
        "Tôn Mạnh Đàm",
        "Bát Dương Hầu",
        "Mục Công nước Lữ",
        "Bạch Bột",
        "Thái Bá – Quý Trát",
        "thành Tần Di",
        "Bành sinh ma trung",
        "Ngụy/Tấn Bình Công",
    ):
        assert bad_sy not in sy, f"Unexpected stale hallucination in Thuyết Uyển: {bad_sy}"

    tsb = (
        _ROOT
        / "data"
        / "restored_books"
        / "lich-do-thu-bien-mieu-tu-de-cap-q98-99-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Chương Hoàng",
        "43.100 ký tự",
        "40.492 ký tự",
        "42.969 chữ Hán",
        "12.260 ký tự",
        "30.839 ký tự",
        "0 ô khuyết chữ",
        "2 thẻ ký tự đặc biệt",
        "Thất Miếu",
        "Cửu Hiến",
        "15 vị",
        "17 vị",
        "6 miếu (Nhân – Tuyên – Anh – Hiến – Hiếu – Vũ)",
        "Gia Tĩnh",
        "Đế Cáp Tổng Tự",
        "Trịnh Huyền",
        "Hoàng Đế",
        "Đế Khốc",
        "Nhan Chân Khanh",
        "Hàn Dũ",
        "Bùi Xu",
        "Trương Tiến",
        "Lý Thiện Trường",
        "Phùng Tống Công Thắng",
        "Phó Dĩnh Công Hữu Đức",
        "Vương An Thạch",
        "Chu Hy",
        "Triệu Nhữ Ngu",
        "Hoàng Sơ Tổ Đế Thần",
        "Thân Thân",
        "Tôn Tôn",
        "Hiền Hiền",
        "Kiến Văn Đế",
        "Cảnh Thái Đế",
        "Hưng Hiến Đế",
        "Tả Tổ Hữu Xã",
        "3951",
        "2673",
    ):
        assert req in tsb, f"Missing marker in Đồ Thư Biên Q.98-99: {req}"

    for bad_tsb in (
        "6 đời (Nhân Tông đến Mục Tông)",
        "Bùi Úc – Lý Vanh – Liễu Miện xin tách miếu riêng",
        "Trương Tiến xin giấu vào hốc đá",
    ):
        assert bad_tsb not in tsb, f"Unexpected stale claim in Đồ Thư Biên Q.98-99: {bad_tsb}"
