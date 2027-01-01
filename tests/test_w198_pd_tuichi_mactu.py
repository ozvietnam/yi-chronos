# -*- coding: utf-8 -*-
"""Kiểm thử Wave 198: Tùy Thư Luật Lịch · Thiên Văn · Ngũ Hành Chí (19 phần) & Mặc Tử Toàn Biên (15 quyển)."""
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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|mã\s+sk|thẻ\s+sk|\b(?:trach_nhat|lich_phong_thuy|chu_dich|kinh_dich)\b",
    re.IGNORECASE,
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod|CJK)\b")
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

_EXPECTED_W198 = {
    "lich-tuy-thu-thien-van-luat-lich-ngu-hanh-chi-ly-thuan-phong-pd": ("lich_phong_thuy", "trach_nhat", 10),
    "kinh-dich-mac-tu-toan-bien-tu-kho-pd": ("kinh_dich", "chu_dich", 10),
}


def test_w198_pd_tuichi_mactu_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W198.items():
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
        for fld in ("title_vi", "author_vi", "era_vi", "source_edition", "notes_vi"):
            assert not _DEV_LEAK_RE.search(str(manifest.get(fld) or "")), (bid, fld)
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


def test_w198_tuichi_mactu_factual_grounding() -> None:
    sc = (
        _ROOT
        / "data"
        / "restored_books"
        / "lich-tuy-thu-thien-van-luat-lich-ngu-hanh-chi-ly-thuan-phong-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "7.076 dòng",
        "117.220",
        "116.688",
        "108.168",
        "107.654",
        "19 phần",
        "Lý Thuần Phong",
        "Trưởng Tôn Vô Kỵ",
        "Tống Thụ",
        "Hoàng Lãm",
        "Tề Triệu Nam",
        "Ánh Đẩu",
        "Tổ Xung Chi",
        "355",
        "3,1415926",
        "8 thốn 1/7",
        "Hoàng Cực Lịch",
        "Lưu Chước",
        "Đẳng Sai Phân",
        "836.848",
        "3.379.327,5",
        "864.995",
        "1.957.104",
        "790.099",
        "Tổ Hằng",
        "Kinh Phòng Tập Tinh Chương",
        "Thư Tự",
        "Nhĩ Nhã",
        "Q.81–83",
        "Cửu Cung Phân Dã",
        "Lục Nhâm Nhật Nguyệt",
        "Q.21 L290",
        "Lý Khải",
        "Hồng Phạm",
        "2959 Huyền",
        "Q.18 ×25",
        "8 ô vuông",
        "10.126",
        "15.017",
        "14.115",
        "17.077",
        "13.596",
        "14.830",
        "9.916",
        "8.849",
    ):
        assert req in sc, req

    for bad_stale in (
        "116.742",
        "14.832",
        "Tống Hoãn",
        "Hoàng Giám",
        "84 điệu",
        "Tô Quỳ",
        "8 thốn 7 phân 1/10",
        "Q.81–82",
        "Tiết Xương",
        "Nam Sử",
        "Q.18 ×24",
    ):
        assert bad_stale not in sc, bad_stale

    # Kiem toan cong tong chong lech so Tùy Thư
    assert 162 + 6732 + 182 == 7076
    assert 2139 + 112667 + 2414 == 117220
    assert 2139 + 112146 + 2403 == 116688
    assert 1973 + 103974 + 2221 == 108168
    assert 1949 + 103526 + 2179 == 107654
    assert 10126 + 15017 + 14115 + 17077 + 13596 + 14830 + 9916 + 8849 == 103526

    sc_low = sc.lower()
    for bad in ("thẻ sk", "mã sk", "trach_nhat", "lich_phong_thuy", "cjk"):
        assert bad not in sc_low, bad

    mz = (
        _ROOT
        / "data"
        / "restored_books"
        / "kinh-dich-mac-tu-toan-bien-tu-kho-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "245 dòng",
        "77.072",
        "76.753",
        "76.314",
        "76.213",
        "14.512",
        "8.353",
        "20.902",
        "12.860",
        "15 quyển",
        "53 Thiên Còn",
        "8 thiên ghi thẻ Khuyết",
        "Sở Nhiễm",
        "Thượng Hiền",
        "Thượng Đồng",
        "Kiêm Ái",
        "Phi Công",
        "Tam Biểu",
        "Mặc Biện",
        "Cảnh đáo tại ngọ",
        "Tiểu Thủ",
        "Công Thâu",
        "Cầm Hoạt Ly",
        "Nghênh Địch Từ",
        "Tạp Thủ",
        "Lũng",
        "3578 Manh",
        "3281 Phanh",
        "56 ký tự",
        "21 ô vuông",
        "2959 Huyền",
    ):
        assert req in mz, req

    for bad_stale in (
        "19.949",
        "14.523",
        "8.364",
        "12.886",
        "3578 Minh",
        "3281 Hưởng",
    ):
        assert bad_stale not in mz, bad_stale

    assert 14512 + 8353 + 20902 + 5726 + 12860 + 6490 + 7370 == 76213
    assert 4726 + 4684 + 5102 == 14512
    assert 4614 + 3739 == 8353
    assert 4036 + 5989 + 4991 + 5886 == 20902
    assert 4845 + 4391 + 3624 == 12860

    mz_low = mz.lower()
    for bad in ("thẻ sk", "mã sk", "chu_dich", "kinh_dich", "cjk"):
        assert bad not in mz_low, bad
