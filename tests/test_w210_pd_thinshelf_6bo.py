# -*- coding: utf-8 -*-
"""Kiểm thử Wave 210 (6 kinh điển PD cho 4 kệ mỏng nhất: Mai Hoa/Lục Hào, Kỳ Môn, Bát Tự, Tử Vi)."""
from __future__ import annotations

import json
import os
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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|\bW21\d\b"
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(
    r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod|Unicode|CJK|HT|KC|SK|PD|OCR|Redirect|clean|Top|raw|repo|draft|Also|PUA|IDS)\b"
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

_EXPECTED_W210 = {
    "luc-hao-boc-phe-bo-kinh-tich-dien-che-q541-pd": ("mai_hoa_luc_hao", "luc_hao", 10),
    "mai-hoa-van-hien-thong-khao-chiem-phe-q219-220-pd": ("mai_hoa_luc_hao", "mai_hoa", 10),
    "ky-mon-don-giap-thap-bat-cuc-duong-am-q709-712-pd": ("ky_mon_thai_at", "ky_mon", 10),
    "ky-mon-nhat-gia-tich-thanh-q713-714-pd": ("ky_mon_thai_at", "ky_mon", 10),
    "bat-tu-nguyet-dam-phu-menh-ly-co-dien-pd": ("bat_tu", "bat_tu", 10),
    "tu-vi-truong-qua-tinh-tong-trinh-do-tinh-an-q584-585-pd": ("tu_vi", "tu_vi", 10),
}


def _parse_int_groups(cell: str) -> list[int]:
    """Rút các số nguyên (định dạng dấu chấm hàng nghìn Tiếng Việt) trong một ô bảng Markdown."""
    cleaned = re.sub(r"\([^)]*\)", " ", cell)
    return [int(tok.replace(".", "")) for tok in re.findall(r"\b\d{1,3}(?:\.\d{3})+\b|\b\d+\b", cleaned)]


def _parse_han_pair(cell: str) -> tuple[int, int]:
    """Rút cặp số (Hán tổng, Hán thông dụng) trong ô Chữ Hán gốc."""
    total_m = re.search(r"(\d+(?:\.\d{3})*)\s+Hán\b", cell)
    common_m = re.search(r"(\d+(?:\.\d{3})*)\s+thông dụng\b", cell)
    assert total_m and common_m, cell
    return (
        int(total_m.group(1).replace(".", "")),
        int(common_m.group(1).replace(".", "")),
    )


def _extract_tables(md_text: str) -> list[list[list[str]]]:
    """Trích toàn bộ bảng Markdown (gồm các dòng dữ liệu) theo đúng thứ tự xuất hiện."""
    lines = md_text.splitlines()
    tables: list[list[list[str]]] = []
    i = 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and lines[i + 1].startswith("| :---"):
            ncols = len([c.strip() for c in lines[i].strip("|").split("|")])
            j = i + 2
            rows: list[list[str]] = []
            while j < len(lines) and lines[j].startswith("|"):
                cols = [c.strip() for c in lines[j].strip("|").split("|")]
                assert len(cols) == ncols, (i + 1, j + 1, len(cols), ncols)
                rows.append(cols)
                j += 1
            tables.append(rows)
            i = j
        else:
            i += 1
    return tables


def _verify_w210_book_tables(bid: str, md_text: str) -> None:
    """Kiểm tra chéo từng bảng và đối soát cân bằng số liệu giữa bảng trang 1 và bảng trang 9."""
    tables = _extract_tables(md_text)
    assert len(tables) == 2, (bid, len(tables))

    t1, t2 = tables
    assert len(t1) >= 2 and "Tổng cộng" in t1[-1][0], (bid, t1[-1][0])

    # Bảng 1: tổng các hàng con khớp hàng Tổng cộng trên Tệp, Dòng sạch, Thô/Bỏ thẻ/Không trắng và Hán/Thông dụng
    for col_k in (1, 2, 3):
        row_nums = [_parse_int_groups(r[col_k]) for r in t1[:-1]]
        tot_nums = _parse_int_groups(t1[-1][col_k])
        assert all(len(rn) == len(tot_nums) for rn in row_nums), (bid, col_k, row_nums, tot_nums)
        for idx in range(len(tot_nums)):
            assert sum(rn[idx] for rn in row_nums) == tot_nums[idx], (bid, col_k, idx, row_nums, tot_nums)

    t1_han_pairs = [_parse_han_pair(r[4]) for r in t1[:-1]]
    t1_han_tot = _parse_han_pair(t1[-1][4])
    assert sum(p[0] for p in t1_han_pairs) == t1_han_tot[0], (bid, t1_han_pairs, t1_han_tot)
    assert sum(p[1] for p in t1_han_pairs) == t1_han_tot[1], (bid, t1_han_pairs, t1_han_tot)

    # Bảng 2: tổng các hàng theo tệp trên trang 9 khớp đúng hàng Tổng cộng ở bảng trang 1
    assert len(t2) == _parse_int_groups(t1[-1][1])[0], (bid, len(t2), t1[-1][1])
    for t2_col, t1_col in ((2, 2), (3, 3)):
        t2_nums = [_parse_int_groups(r[t2_col]) for r in t2]
        t1_tot = _parse_int_groups(t1[-1][t1_col])
        assert all(len(rn) == len(t1_tot) for rn in t2_nums), (bid, t2_col, t2_nums, t1_tot)
        for idx in range(len(t1_tot)):
            assert sum(rn[idx] for rn in t2_nums) == t1_tot[idx], (bid, t2_col, idx, t2_nums, t1_tot)

    t2_han_pairs = [_parse_han_pair(r[4]) for r in t2]
    assert sum(p[0] for p in t2_han_pairs) == t1_han_tot[0], (bid, t2_han_pairs, t1_han_tot)
    assert sum(p[1] for p in t2_han_pairs) == t1_han_tot[1], (bid, t2_han_pairs, t1_han_tot)


def test_w210_pd_thinshelf_6bo_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W210.items():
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
        assert manifest.get("lang") == "vi", bid
        assert manifest.get("is_reference_stub") is False, bid

        md_text = md_path.read_text(encoding="utf-8")
        man_text = manifest_path.read_text(encoding="utf-8")
        assert manifest.get("bytes_utf8") == len(md_text.encode("utf-8")), bid
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _CJK_RE.search(man_text), (bid, _CJK_RE.findall(man_text)[:5])
        assert _ENGLISH_LEAK_RE.search(man_text) is None, bid
        assert not _ENGLISH_LEAK_RE.search(md_text), (bid, _ENGLISH_LEAK_RE.findall(md_text)[:5])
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

        _verify_w210_book_tables(bid, md_text)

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
            for hm in _HOAGIAP_RE.finditer(ln):
                stem, br = hm.group(1), hm.group(2)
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
            if os.environ.get("YI_REQUIRE_FITZ") == "1":
                raise
            fitz = None
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            try:
                assert doc.page_count >= expected_pages, (bid, doc.page_count)
                last_chars = len(doc[-1].get_text().strip())
                assert last_chars >= 400, (bid, last_chars)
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


def test_w210_thinshelf_6bo_verified_domain_metrics() -> None:
    expected_tokens = {
        "luc-hao-boc-phe-bo-kinh-tich-dien-che-q541-pd": (
            "270",
            "24.987",
            "24.974",
            "24.629",
            "19.334",
            "19.330",
            "219",
            "182",
            "183",
            "Hồng Phạm",
            "Chu Lễ",
            "Nghi Lễ",
            "Thái Bốc",
            "Quy Nhân",
            "Phệ Nhân",
            "Chiêm Nhân",
        ),
        "mai-hoa-van-hien-thong-khao-chiem-phe-q219-220-pd": (
            "647",
            "9.857",
            "9.174",
            "9.160",
            "9.147",
            "Mã Đoan Lâm",
            "Triều Công Vũ",
            "Trần Chấn Tôn",
            "Kinh Phòng",
            "Tiêu Diên Thọ",
            "4.096",
            "Hỏa Châu Lâm",
            "Linh Kỳ Kinh",
            "Quách Ung",
            "Chu Hy",
            "Ngũ Tuế Tái Nhuận",
            "Tử Đường Tiên Sinh",
            "794",
            "Chu Ích Công",
            "Từ, Dĩnh",
            "Tiên Ngạc Kinh",
        ),
        "ky-mon-don-giap-thap-bat-cuc-duong-am-q709-712-pd": (
            "3.094",
            "94.433",
            "94.429",
            "81.304",
            "64.708",
            "64.685",
            "1.080",
            "Dương Độn Nhất Cục",
            "Dương Độn Ngũ Cục",
            "Âm Độn Cửu Cục",
            "Âm Độn Nhất Cục",
            "Thanh Long Phản Thủ",
            "Tị Ngũ",
            "488",
            "526",
            "701",
            "615",
            "672",
            "can Dương",
            "Kỷ Mùi",
        ),
        "ky-mon-nhat-gia-tich-thanh-q713-714-pd": (
            "731",
            "11.913",
            "10.821",
            "9.740",
            "8.146",
            "8.141",
            "120",
            "Bài Sơn Chưởng",
            "Thái Xung Thiên Mã",
            "Thiên Ất",
            "Nhiếp Đề",
            "2421–2480",
            "2481–2540",
            "2476",
            "130",
            "74",
            "200",
        ),
        "bat-tu-nguyet-dam-phu-menh-ly-co-dien-pd": (
            "15",
            "3.822",
            "3.807",
            "3.169",
            "Nguyệt Đàm Phú",
            "Thương Quan",
            "Dương Nhẫn",
            "Tài Quan",
            "Phò Ức",
            "Thủy Bột",
            "Hỏa La",
            "Thần Tàng Sát Một",
        ),
        "tu-vi-truong-qua-tinh-tong-trinh-do-tinh-an-q584-585-pd": (
            "848",
            "19.357",
            "19.011",
            "18.159",
            "15.230",
            "15.223",
            "38",
            "Trịnh Hy Thành",
            "Đỗ Toàn",
            "Thất Chính Tứ Dư",
            "24 hồ sơ",
            "20 bài",
            "620–640",
            "643",
            "644–659",
            "641–642",
            "157",
        ),
    }
    for bid, toks in expected_tokens.items():
        md = (_ROOT / "data" / "restored_books" / bid / "content.md").read_text(encoding="utf-8")
        for req in toks:
            assert req in md, (bid, req)
