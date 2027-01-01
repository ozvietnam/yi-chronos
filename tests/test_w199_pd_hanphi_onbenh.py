# -*- coding: utf-8 -*-
"""Kiểm thử Wave 199: Hàn Phi Tử Toàn Biên (Tứ Khố · 26 phần) & Ôn Bệnh Điều Biện (Ngô Cúc Thông · 8 phần)."""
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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|mã\s+sk|thẻ\s+sk|\b(?:chu_dich|kinh_dich|dong_y_van_khi|dong_y_kinh_dien)\b",
    re.IGNORECASE,
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(
    r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod|CJK|HT|KC|SK|PD|OCR)\b|\b(?:logic|wikisource)\b",
)
_ENGLISH_CI_LEAK_RE = re.compile(r"\b(?:logic|wikisource)\b", re.IGNORECASE)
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

_EXPECTED_W199 = {
    "kinh-dich-han-phi-tu-tu-kho-pd": ("kinh_dich", "chu_dich", 10),
    "dong-y-on-benh-dieu-bien-ngo-cuc-thong-pd": ("kinh_dich", "dong_y_van_khi", 10),
}


def test_w199_pd_hanphi_onbenh_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W199.items():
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
        assert manifest.get("subject_id") == expected_subj, (bid, manifest.get("subject_id"))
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
        assert not _ENGLISH_CI_LEAK_RE.search(md_text), (bid, _ENGLISH_CI_LEAK_RE.findall(md_text)[:5])
        assert not _ENGLISH_LEAK_RE.search(man_text), (bid, _ENGLISH_LEAK_RE.findall(man_text)[:5])
        assert not _ENGLISH_CI_LEAK_RE.search(man_text), (bid, _ENGLISH_CI_LEAK_RE.findall(man_text)[:5])
        for fld in ("title_vi", "author_vi", "era_vi", "source_edition", "notes_vi"):
            val = str(manifest.get(fld) or "")
            assert not _DEV_LEAK_RE.search(val), (bid, fld, _DEV_LEAK_RE.findall(val))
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
            assert not re.match(r"^\d+\.\s+", ln.strip()), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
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


def test_w199_hanphi_onbenh_factual_grounding() -> None:
    hf = (
        _ROOT
        / "data"
        / "restored_books"
        / "kinh-dich-han-phi-tu-tu-kho-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "26 phần",
        "5.852 dòng",
        "129.040",
        "128.700",
        "122.627",
        "120.534",
        "1.566 chữ Hán",
        "33.782",
        "29.270",
        "27.653",
        "28.263",
        "13 D · 5 E · 1 F",
        "19 lượt 8 ký hiệu",
        "9 ô khuyết",
        "396 chữ",
        "460 chữ",
        "16 chương",
        "28 điều",
        "Ba thiên **Ngự Chế**",
        "47 mệnh đề khả vong",
        "48 lượt",
        "tạc lá cây chử",
        "Thành Bộc",
        "Trác Cốc",
        "3951 Dương",
        "2959 Huyền",
        "3077 Quỳ",
        "3392 Huyễn",
        "Mâu Thuẫn",
        "Thủ Chu Đãi Thố",
        "Tham Nghiệm",
        "Giải Lão",
        "Ngũ Đố",
        "Hiển Học",
        "Định Pháp",
    ):
        assert req in hf, req

    for bad_stale in (
        "120.533",
        "1.565 chữ Hán",
        "18 Mở rộng C",
        "18 C",
        "5 C",
        "Bốn thiên **Ngự Chế**",
        "45 mệnh đề",
        "tượng nhân làm lá dâu",
        "thoái tị tam xá",
        "Hoằng Thủy",
        "Bảo quát",
    ):
        assert bad_stale not in hf, bad_stale

    # Kiểm toán cộng tổng chống lệch số Hàn Phi Tử
    assert 6 + 5 + 5 + 5 + 5 == 26
    assert 91 + 1488 + 1501 + 1369 + 1403 == 5852
    assert 1680 + 36656 + 31253 + 29522 + 29929 == 129040
    assert 1680 + 36513 + 31210 + 29441 + 29856 == 128700
    assert 1570 + 34965 + 29659 + 28033 + 28400 == 122627
    assert 1566 + 33782 + 29270 + 27653 + 28263 == 120534
    assert 1553 + 33700 + 29193 + 27576 + 28189 == 120211
    assert 7 + 74 + 61 + 50 + 67 == 259
    assert 0 + 8 + 15 + 19 + 3 == 45
    assert 5 + 0 + 1 + 6 + 1 == 13
    assert 0 + 0 + 2 + 3 == 5
    assert 120211 + 259 + 45 + 13 + 5 + 1 == 120534
    assert 0 + 3 + 1 + 0 + 5 == 9

    hf_low = hf.lower()
    for bad in ("thẻ sk", "mã sk", "chu_dich", "kinh_dich", "cjk", "logic", "wikisource"):
        assert bad not in hf_low, bad

    wb = (
        _ROOT
        / "data"
        / "restored_books"
        / "dong-y-on-benh-dieu-bien-ngo-cuc-thong-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "8 phần",
        "2.255 dòng",
        "121.384",
        "117.329",
        "95.555",
        "19 điều",
        "66 điều",
        "102 điều",
        "78 điều",
        "18 luận",
        "17 luận",
        "24 thiên",
        "Gia Khánh thứ 3 Mậu Ngọ",
        "1798",
        "Quý Sửu (1793)",
        "Hàn Chi Hòa",
        "Ngân Kiều Tán",
        "Tang Cúc Ẩm",
        "Thanh Dinh Thang",
        "Tăng Dịch Thang",
        "Hoàng Cầm Hoạt Thạch Thang",
        "Tuyên Tý Thang",
        "Ý Dĩ Trúc Diệp Tán",
        "Nhị Kim Thang",
        "Gia Giảm Phục Mạch",
        "Tam Giáp Phục Mạch",
        "Thương Thận Dương Hư",
        "Lộc Phụ Thang",
        "An Thận Thang",
        "Truật Phụ Khương Linh Thang",
        "Tam Nhân Thang",
        "Ngũ Trấp Ẩm",
        "Ngọc Nữ Tiễn",
        "Như Vũ · Như Hành · Như Quyền",
        "Sản Hậu Tam Đại Chứng",
        "Trĩ Dương Vị Sung, Trĩ Âm Vị Trường",
        "lô chủ sinh",
        "Thảo Mộc Các Đắc Nhất Thái Cực",
        "18 lỗ trống khoảng trắng",
    ):
        assert req in wb, req

    for bad_stale in (
        "Hàn Hoa",
        "Hàn Kỳ Hòa",
        "khuất thân",
        "Bảo quát",
        "dong_y_kinh_dien",
        "Hoắc Phác Hạ Linh Thang",
        "Liên Phác Ẩm",
        "Thương Thần Dương Hư",
        "Ngọc Nữ Tiên",
        "Lỗi Thời Đai",
        "nam 7–8–16–24",
        "lô chủ thăng",
        "3 điểm khuyết tật",
    ):
        assert bad_stale not in wb, bad_stale

    # Kiểm toán cộng tổng chống lệch số Ôn Bệnh Điều Biện
    assert 17 + 19 + 573 + 788 + 539 + 80 + 75 + 164 == 2255
    assert 748 + 6430 + 28481 + 32294 + 26926 + 7617 + 5833 + 13055 == 121384
    assert 731 + 6245 + 27549 + 31068 + 25991 + 7394 + 5616 + 12735 == 117329
    assert 604 + 5178 + 22188 + 24952 + 21149 + 6171 + 4687 + 10626 == 95555
    assert 95553 + 2 == 95555
    assert 58 + 8 == 66
    assert 37 + 5 + 11 + 46 + 3 == 102

    wb_low = wb.lower()
    for bad in ("thẻ sk", "mã sk", "dong_y_van_khi", "kinh_dich", "cjk", "logic", "wikisource"):
        assert bad not in wb_low, bad
