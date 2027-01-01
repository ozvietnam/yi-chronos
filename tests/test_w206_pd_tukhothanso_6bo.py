# -*- coding: utf-8 -*-
"""Kiểm thử Wave 206: 3 Kinh Điển Tứ Khố (Bác Vật Chí · Tục Bác Vật Chí · Văn Tâm Điêu Long) & 3 Thần Số PD."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog

_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(
    r"[\u2ff0-\u2ffb\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003347f\U0001d300-\U0001d35f\u25a1]"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b"
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(
    r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod|Unicode|CJK|HT|KC|SK|PD|OCR|Redirect|clean|Top|raw|repo|draft|Also|PUA|IDS|Engine)\b"
)
_SHORTHAND_LINE_RE = re.compile(r"\bL\d+|\bd\.\s*\d+\b")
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

_EXPECTED_W206 = {
    "kinh-dich-bac-vat-chi-truong-hoa-tu-kho-pd": ("kinh_dich", "dich_hoc", 10),
    "kinh-dich-tuc-bac-vat-chi-ly-thach-tu-kho-pd": ("kinh_dich", "dich_hoc", 10),
    "kinh-dich-van-tam-dieu-long-luu-hiep-tu-kho-pd": ("kinh_dich", "dich_hoc", 10),
    "tuong-so-kabala-nhung-con-so-sepharial-1920-pd": ("ha_lac_hoang_cuc", "than_so", 10),
    "tuong-so-ngay-tri-tue-rung-dong-con-so-1917-pd": ("ha_lac_hoang_cuc", "than_so", 10),
    "tuong-so-cham-ngon-vang-pythagoras-olivet-1917-pd": ("ha_lac_hoang_cuc", "than_so", 10),
}


def _vi_int(token: str) -> int:
    return int(token.replace(".", ""))


def _extract_page_table_rows(md_text: str, page_num: int) -> list[list[str]]:
    marker = f"<!-- page {page_num} -->"
    assert marker in md_text, f"Thiếu {marker}"
    section = md_text.split(marker, 1)[1].split("<!-- page ", 1)[0]
    rows: list[list[str]] = []
    for ln in section.splitlines():
        s = ln.strip()
        if not s.startswith("|") or s.startswith("| :---") or ":---" in s:
            continue
        cells = [c.strip() for c in s.strip("|").split("|")]
        rows.append(cells)
    assert len(rows) >= 2, (page_num, rows)
    return rows[1:]


def _parse_han_ext_sum(cell: str) -> tuple[int, int]:
    m_han = re.search(r"\*\*([\d.]+)\s+Hán\*\*", cell)
    assert m_han, cell
    han_total = _vi_int(m_han.group(1))
    m_ext = re.search(r"\(\*([^*]+)\*\)", cell)
    assert m_ext, cell
    ext_parts = re.findall(r"([\d.]+)\s+(?:thông dụng|[A-G])\b", m_ext.group(1))
    assert ext_parts, cell
    ext_sum = sum(_vi_int(x) for x in ext_parts)
    assert ext_sum == han_total, (han_total, ext_sum, cell)
    return han_total, ext_sum


def _verify_skqs_book_tables(
    md_text: str,
    *,
    expected_files: int,
    expected_lines: int,
    expected_han: int,
) -> None:
    p1_rows = _extract_page_table_rows(md_text, 1)
    assert len(p1_rows) == 4, len(p1_rows)
    groups, total = p1_rows[:3], p1_rows[3]

    g_sums = [0, 0, 0, 0, 0, 0]
    for r in groups:
        f_cnt = _vi_int(r[1].strip("*"))
        l_cnt = _vi_int(r[2].strip("*"))
        m_tri = re.match(r"\*\*([\d.]+)\s*/\s*([\d.]+)\s*/\s*([\d.]+)\*\*", r[3])
        assert m_tri, r[3]
        raw_c, notag_c, nows_c = (_vi_int(m_tri.group(i)) for i in (1, 2, 3))
        han_c, _ = _parse_han_ext_sum(r[4])
        for idx, val in enumerate((f_cnt, l_cnt, raw_c, notag_c, nows_c, han_c)):
            g_sums[idx] += val

    m_tot_tri = re.match(r"\*\*([\d.]+)\s*/\s*([\d.]+)\s*/\s*([\d.]+)\*\*", total[3])
    assert m_tot_tri, total[3]
    tot_han, _ = _parse_han_ext_sum(total[4])
    tot_vals = [
        _vi_int(total[1].strip("*")),
        _vi_int(total[2].strip("*")),
        _vi_int(m_tot_tri.group(1)),
        _vi_int(m_tot_tri.group(2)),
        _vi_int(m_tot_tri.group(3)),
        tot_han,
    ]
    assert g_sums == tot_vals, (g_sums, tot_vals)
    assert tot_vals[0] == expected_files, tot_vals
    assert tot_vals[1] == expected_lines, tot_vals
    assert tot_vals[5] == expected_han, tot_vals

    p9_rows = _extract_page_table_rows(md_text, 9)
    assert len(p9_rows) == expected_files, (len(p9_rows), expected_files)
    p9_lines = sum(_vi_int(r[2].strip("*")) for r in p9_rows)
    p9_han = 0
    for r in p9_rows:
        mh = re.search(r"\*\*([\d.]+)\s+Hán\*\*", r[3])
        assert mh, r[3]
        p9_han += _vi_int(mh.group(1))
    assert p9_lines == expected_lines, (p9_lines, expected_lines)
    assert p9_han == expected_han, (p9_han, expected_han)


def test_w206_pd_tukhothanso_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W206.items():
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

        resolved = unified_catalog.resolve_subject(bid, school_hint=manifest.get("school"))
        assert resolved["subject_id"] == expected_subj, (bid, resolved)
        if expected_school == "than_so":
            assert "than_so" in resolved["school_tags"], (bid, resolved)

        md_text = md_path.read_text(encoding="utf-8")
        man_text = manifest_path.read_text(encoding="utf-8")
        assert manifest.get("bytes_utf8") == len(md_text.encode("utf-8")), bid
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _CJK_RE.search(man_text), (bid, _CJK_RE.findall(man_text)[:5])
        assert _ENGLISH_LEAK_RE.search(man_text) is None, (bid, _ENGLISH_LEAK_RE.findall(man_text)[:5])
        assert not _ENGLISH_LEAK_RE.search(md_text), (bid, _ENGLISH_LEAK_RE.findall(md_text)[:5])
        assert not _SHORTHAND_LINE_RE.search(md_text), (bid, _SHORTHAND_LINE_RE.findall(md_text)[:5])
        assert not _SHORTHAND_LINE_RE.search(man_text), (bid, _SHORTHAND_LINE_RE.findall(man_text)[:5])
        assert not _CAMPBELL_RE.search(md_text), bid
        assert _DEV_LEAK_RE.search(md_text) is None, (bid, _DEV_LEAK_RE.findall(md_text)[:5])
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
            assert not re.search(r"\*\*([^*]+)\*\*\s*\(\*\1\*\)", ln), (bid, lno, ln)
            res_em = restored_books._apply_emphasis_linear(ln)
            assert "*" not in res_em, (bid, lno, res_em)
            assert "<em></em>" not in res_em and "<strong></strong>" not in res_em, (bid, lno, res_em)
            s = ln.strip()
            if s.startswith("#"):
                assert "*" not in s, (bid, lno, s)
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
        if os.environ.get("YI_REQUIRE_FITZ") == "1":
            assert fitz is not None, "PyMuPDF (fitz) bắt buộc khi bật YI_REQUIRE_FITZ=1"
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


def test_w206_tukhothanso_verified_domain_metrics() -> None:
    def _read_book(bid: str) -> str:
        return (_ROOT / "data" / "restored_books" / bid / "content.md").read_text(encoding="utf-8")

    bwz = _read_book("kinh-dich-bac-vat-chi-truong-hoa-tu-kho-pd")
    _verify_skqs_book_tables(bwz, expected_files=10, expected_lines=427, expected_han=16809)
    for req in (
        "10 tệp",
        "427",
        "17.937",
        "17.434",
        "16.880",
        "16.809",
        "33 lượt (10 mã)",
        "0 ô vuông",
        "Trương Hoa",
        "Chu Nhật Dụng",
        "Tấn Vũ Đế",
        "400 quyển",
        "Đường Mông",
        "Bùi Tùng Chi",
        "Lưu Chiêu",
        "Kỷ Quân",
        "3452 Uế",
        "Nghệ Văn Loại Tụ",
        "Bân Thoái Lục",
    ):
        assert req in bwz, req
    for stale_bwz in ("17.452", "16.898", "16.822", "3452 Điểu", "Ngọc Tiện", "Thủy Kinh Chú", "d.51"):
        assert stale_bwz not in bwz, stale_bwz

    xbwz = _read_book("kinh-dich-tuc-bac-vat-chi-ly-thach-tu-kho-pd")
    _verify_skqs_book_tables(xbwz, expected_files=11, expected_lines=485, expected_han=22291)
    for req in (
        "11 tệp",
        "485",
        "23.624",
        "22.899",
        "22.367",
        "22.291",
        "56 lượt (18 mã)",
        "0 ô vuông",
        "Lý Thạch",
        "Uông Sĩ Hán",
        "Khang Hy Mậu Thân (1668)",
        "Tống Thái Tổ",
        "Tăng Công Lượng",
        "Vương An Thạch",
        "Lục Điền",
        "Nhị Thập Bát Tú",
        "Liên Sơn",
        "Quy Tàng",
        "Nhĩ · Tiệm",
    ):
        assert req in xbwz, req
    for stale_xbwz in ("22.918", "22.386", "22.305", "Tiêu (Khước", "d.20", "d.16"):
        assert stale_xbwz not in xbwz, stale_xbwz

    wxdl = _read_book("kinh-dich-van-tam-dieu-long-luu-hiep-tu-kho-pd")
    _verify_skqs_book_tables(wxdl, expected_files=11, expected_lines=280, expected_han=39817)
    for req in (
        "11 tệp",
        "280",
        "83 dòng",
        "40.382",
        "40.232",
        "39.843",
        "39.817",
        "289 chữ Mở rộng hiếm",
        "13 lượt (6 mã)",
        "0 ô vuông",
        "Lưu Hiệp",
        "50 thiên",
        "Trưng Thánh đệ 2",
        "3435 Phức",
        "Tụng Tán đệ 9",
        "2974 Huyễn",
        "3062 Trí",
        "Nam Tề",
        "502",
        "Thẩm Ước",
        "Mã Dung",
        "Trịnh Huyền",
        "Tùy Thư Kinh Tịch Chí",
    ):
        assert req in wxdl, req
    for stale_wxdl in (
        "106 Dòng",
        "106 dòng",
        "298 chữ",
        "Chinh Thánh",
        "3435 Phục",
        "2974 Huyền",
        "3062 Độ",
        "3271 Huyễn &",
        "001 dòng 11–18",
    ):
        assert stale_wxdl not in wxdl, stale_wxdl

    sep = _read_book("tuong-so-kabala-nhung-con-so-sepharial-1920-pd")
    for req in (
        "264.431",
        "11.635",
        "6.495",
        "45.052",
        "19 Chương",
        "Sepharial",
        "Walter Gorn Old",
        "Phenylisocyanide",
        "Tarot",
        "22 Ấn",
        "Giordano Bruno",
        "3,14159",
        "Kepler",
        "Plato",
    ):
        assert req in sep, req

    bal = _read_book("tuong-so-ngay-tri-tue-rung-dong-con-so-1917-pd")
    for req in (
        "225.645",
        "6.760",
        "4.923",
        "35.553",
        "29 Đề Mục",
        "L. Dow Balliett",
        "Atlantic City",
        "John Tyson Moore",
        "Hai Số Chủ 11 · 22",
        "4/4",
        "Richard Wagner",
        "John Milton",
        "Bộ Máy Tính Thần Số",
    ):
        assert req in bal, req
    for stale_bal in ("27 Tiểu Mục", "Engine", "TCN"):
        assert stale_bal not in bal, stale_bal

    pyt = _read_book("tuong-so-cham-ngon-vang-pythagoras-olivet-1917-pd")
    for req in (
        "670.887",
        "12.256",
        "10.132",
        "98.153",
        "5137–5476",
        "5489–12193",
        "9966–12193",
        "37 Bài Khảo",
        "XXV–XXXVII",
        "Fabre d'Olivet",
        "Nayán Louise Redfield",
        "71 câu",
        "Lysis",
        "Hierocles",
        "Galen",
        "1 + 2 + 3 + 4",
        "Khổng Tử",
        "Tam Tài",
        "Eumolpique",
        "Plato",
        "Synesius",
        "Tatian",
    ):
        assert req in pyt, req
    for stale_pyt in (
        "36 Bài Khảo",
        "39 Bài Khảo",
        "XXV–XXXVI**",
        "XXV–XXXIX",
        "5165–5470",
        "5362–5465",
        "5489–12256",
        "9966–12256",
        "Nguyên Lý Âm (*Yin*",
    ):
        assert stale_pyt not in pyt, stale_pyt
