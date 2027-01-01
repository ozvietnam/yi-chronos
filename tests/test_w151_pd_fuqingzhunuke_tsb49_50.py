# -*- coding: utf-8 -*-
"""Kiểm thử Wave 151: Phó Thanh Chủ Nữ Khoa · Sản Hậu Biên (Phó Sơn) & Đồ Thư Biên Q.49–50 (Lưỡng Quảng · Hồ Quảng · Nam Cám & Triều Tiên · Nhật Bản · Lưu Cầu)."""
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
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f\u4dc0-\u4dff]"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|\(L\d+|Dòng\s+L\d+|Kho\s+PD|wikisource|pageid",
    re.IGNORECASE,
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(
    r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod|Unicode|UTF|Public|Domain|Extension|Wikisource|HTML|JSON|PDF|Salt|kinh_dich|dong_y_van_khi|lich_phong_thuy|phong_thuy)\b"
)
_SAFETY_RE = re.compile(
    r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|tự hủy|tự huỷ|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống)(?!\w)",
    re.IGNORECASE,
)
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*|\*+|_)$")

_STEM_IDX = {"Giáp": 0, "Ất": 1, "Bính": 2, "Đinh": 3, "Mậu": 4, "Kỷ": 5, "Canh": 6, "Tân": 7, "Nhâm": 8, "Quý": 9}
_BRANCH_IDX = {
    "Tý": 0, "Sửu": 1, "Dần": 2, "Mão": 3, "Thìn": 4, "Tỵ": 5,
    "Ngọ": 6, "Mùi": 7, "Thân": 8, "Dậu": 9, "Tuất": 10, "Hợi": 11,
}
_HOAGIAP_RE = re.compile(
    r"\b(Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý)\s+"
    r"(Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)\b"
)

_EXPECTED_W151 = {
    "dong-y-pho-thanh-chu-nu-khoa-san-hau-bien-pd": ("kinh_dich", "dong_y_van_khi", "dong_y_van_khi", 10),
    "lich-do-thu-bien-luong-quang-ho-quang-va-hai-phong-nhat-han-luu-cau-q49-50-pd": (
        "lich_phong_thuy",
        "phong_thuy",
        "phong_thuy",
        10,
    ),
}


def test_w151_pd_fuqingzhunuke_and_tsb49_50() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W151.items():
        assert bid in books, bid
        assert books[bid].get("is_reference_stub") is False
        assert books[bid].get("maturity_rung") == "NAC_4_XUAT_BAN"

        bdir = _ROOT / "data/restored_books" / bid
        manifest = json.loads((bdir / "manifest.json").read_text(encoding="utf-8"))
        md_path = bdir / "content.md"

        assert manifest.get("book_id") == bid
        assert manifest.get("public_domain") is True
        assert manifest.get("source_license_spdx") == "PUBLIC-DOMAIN"
        assert manifest.get("is_reference_stub") is False
        assert manifest.get("maturity_rung") == "NAC_4_XUAT_BAN"
        assert manifest.get("school") == expected_school
        assert manifest.get("subject_id") == expected_subj, (bid, manifest.get("subject_id"))
        assert manifest.get("title_vi"), (bid, manifest)
        assert manifest.get("author"), (bid, manifest)
        assert manifest.get("title_orig"), (bid, manifest)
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
            assert not re.match(r"^\s*\d+\.\s", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert not re.match(r"^#{1,6}\s+.*\*", ln), (bid, lno, ln)
            assert not re.search(r"\S\s+#{1,6}\s+", ln), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)
            html = restored_books._apply_emphasis_linear(ln)
            assert "*" not in html, (bid, lno, html)
            for pat in (r"<em>[^<]*<strong>", r"<strong>[^<]*<em>", r"<strong>[^<]*<strong>", r"<em>[^<]*<em>"):
                assert not re.search(pat, html), (bid, lno, pat, html)
            assert not re.search(r"<strong>[^<\n]*\([^\n)]*</strong>", html), (bid, lno, html)
            for m_hg in _HOAGIAP_RE.finditer(ln):
                assert (_STEM_IDX[m_hg.group(1)] % 2) == (_BRANCH_IDX[m_hg.group(2)] % 2), (bid, lno, m_hg.group(0))
            s = ln.strip()
            if s.startswith("#"):
                seen_hdrs[s] = seen_hdrs.get(s, 0) + 1
        assert all(v == 1 for v in seen_hdrs.values()), (bid, {k: v for k, v in seen_hdrs.items() if v > 1})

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

        r_c = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_c.status_code == 200, (bid, r_c.status_code)
        payload = r_c.json()
        assert payload.get("content_md") == md_text, bid
        assert len(payload.get("lexicon_4cot") or []) >= 1, bid
        assert payload.get("subject_id") == expected_subj, bid
        assert payload.get("author") == manifest["author"], bid
        assert payload.get("title_orig") == manifest["title_orig"], bid

        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, (bid, r_pdf.text)
        assert r_pdf.headers.get("content-type", "").startswith("application/pdf"), bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            try:
                assert len(doc) >= expected_pages, (bid, len(doc))
                for pno, p in enumerate(doc):
                    pt = p.get_text()
                    assert "#### " not in pt, (bid, pno + 1)
                    assert "*" not in pt, (bid, pno + 1)
                    assert not _CJK_RE.search(pt), (bid, pno + 1)
                    for f in p.get_fonts():
                        assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])
            finally:
                doc.close()


def test_w151_domain_accuracy_and_scholarly_notes() -> None:
    fq = (
        _ROOT / "data/restored_books/dong-y-pho-thanh-chu-nu-khoa-san-hau-bien-pd/content.md"
    ).read_text(encoding="utf-8")
    for token in (
        "66.996",
        "49.051",
        "Phó Sơn",
        "Phó Thanh Chủ",
        "Đới Mạch",
        "Hoàn Đới Thang",
        "Dịch Hoàng Thang",
        "Thanh Kinh Tán",
        "Lưỡng Địa Thang",
        "Thiên Sinh Tiên Cốt",
        "Dưỡng Tinh Chủng Ngọc Thang",
        "Giải Đố Ẩm",
        "Thương Truật phá thai",
        "Tạc Mộc Chi",
        "Hợp Cốc",
        "Thông Nhũ Đan",
        "Sinh Hóa Thang",
        "Hoạt Mệnh Đan",
        "Bổ Phao Ẩm",
        "Bảo Sản Vô Ưu Tán",
        "Cứu Tổn An Thai Thang",
        "Phù Khí Chỉ Đề Thang",
        "Tức Phần An Thai Thang",
        "bài trừ lầm tưởng huyết vượng",
        "gạo kê tức tiểu mễ",
        "Bảo Sản Thần Hiệu Phương",
        "Âm Thống – Ác Lộ – Nhũ Ung",
    ):
        assert token in fq, f"Fuqingzhu Nuke missing: {token}"

    tsb = (
        _ROOT
        / "data/restored_books/lich-do-thu-bien-luong-quang-ho-quang-va-hai-phong-nhat-han-luu-cau-q49-50-pd/content.md"
    ).read_text(encoding="utf-8")
    for token in (
        "36.642",
        "34.919",
        "163 cặp ngoặc",
        "Thương Ngô",
        "Đinh Bộ Lĩnh",
        "Vạn Thắng Vương",
        "Lục Thủy Trại",
        "Khâm Liêm Ô Thố",
        "Điền Nhữ Thành",
        "Hàn Ung",
        "Vương Thủ Nhân",
        "La Bàng",
        "Ngũ Khê Man",
        "Kiền Trấn",
        "Hoàng Minh Tổ Huấn",
        "Triều Tiên",
        "Khai Thành",
        "Bình Nhưỡng",
        "Vọng Hải Oa",
        "Lưu Giang",
        "Bình Tú Cát",
        "33 cảng thượng đẳng",
        "Đại Lưu Cầu",
        "36 họ người Mân",
        "Tử Kinh",
        "tạm gác Bát Trại lại mà đánh 63 Sơn trước",
        "4 Bố Chính Ty, 9 phủ, 1 châu",
        "điều trước 4 vạn Lang Binh",
        "Lý Nhân Nhân",
        "Vương Chuyên",
        "Phạm Văn Hổ",
        "59 thành",
        "biến nước thành muối",
    ):
        assert token in tsb, f"TSB Q49-50 missing: {token}"
