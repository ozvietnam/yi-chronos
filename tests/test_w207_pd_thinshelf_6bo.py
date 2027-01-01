# -*- coding: utf-8 -*-
"""Kiểm thử Wave 207 (6 kinh điển PD cho 4 kệ mỏng nhất: Mai Hoa/Lục Hào, Kỳ Môn, Bát Tự, Tử Vi)."""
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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b"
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

_EXPECTED_W207 = {
    "mai-hoa-chu-dich-phe-thuat-vuong-hoanh-soan-pd": ("mai_hoa_luc_hao", "mai_hoa", 10),
    "luc-hao-co-kim-boc-phe-quyen-543-548-pd": ("mai_hoa_luc_hao", "luc_hao", 10),
    "ky-mon-don-giap-nguyen-linh-kinh-hua-tung-nhu-pd": ("ky_mon_thai_at", "ky_mon", 10),
    "bat-tu-thien-nguyen-tu-khi-vu-ham-kinh-q566-pd": ("bat_tu", "bat_tu", 10),
    "bat-tu-lan-dai-dieu-tuyen-ma-huy-phu-pd": ("bat_tu", "bat_tu", 10),
    "tu-vi-co-kim-cam-duong-bich-ao-vong-dau-pd": ("tu_vi", "tu_vi", 10),
}


def _parse_int_groups(cell: str) -> list[int]:
    """Rút các chuỗi số nguyên (định dạng dấu chấm hàng nghìn Tiếng Việt) trong một ô bảng Markdown."""
    # Bỏ các phần ghi nhãn trong ngoặc như `(*001–002*)` trước khi rút số cộng tổng cột
    cleaned = re.sub(r"\(\*[^*]*\*?\)", " ", cell)
    cleaned = re.sub(r"\((?:11 mã|14 dòng|40 thiên|15 thiên|Q\.[^)]*)\)", " ", cleaned)
    return [int(tok.replace(".", "")) for tok in re.findall(r"\b\d{1,3}(?:\.\d{3})+\b|\b\d+\b", cleaned)]


def _verify_w207_book_tables(bid: str, md_text: str) -> None:
    """Kiểm tra chéo từng bảng Markdown: số cột đều nhau và hàng tổng khớp đúng tổng các hàng con."""
    lines = md_text.splitlines()
    i = 0
    table_idx = 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and lines[i + 1].startswith("| :---"):
            table_idx += 1
            header_cols = [c.strip() for c in lines[i].strip("|").split("|")]
            ncols = len(header_cols)
            j = i + 2
            rows: list[list[str]] = []
            while j < len(lines) and lines[j].startswith("|"):
                cols = [c.strip() for c in lines[j].strip("|").split("|")]
                assert len(cols) == ncols, (bid, table_idx, j + 1, len(cols), ncols)
                rows.append(cols)
                j += 1
            assert len(rows) >= 2, (bid, table_idx, len(rows))
            # Kiểm cộng tổng từng cột số (trừ cột đầu tiên là nhãn)
            for col_k in range(1, ncols):
                row_nums = [_parse_int_groups(r[col_k]) for r in rows[:-1]]
                tot_nums = _parse_int_groups(rows[-1][col_k])
                assert all(len(rn) == len(tot_nums) for rn in row_nums), (
                    bid,
                    table_idx,
                    col_k,
                    row_nums,
                    tot_nums,
                )
                for tuple_idx in range(len(tot_nums)):
                    assert sum(rn[tuple_idx] for rn in row_nums) == tot_nums[tuple_idx], (
                        bid,
                        table_idx,
                        col_k,
                        tuple_idx,
                        [rn[tuple_idx] for rn in row_nums],
                        tot_nums[tuple_idx],
                    )
            i = j
        else:
            i += 1
    assert table_idx >= 1, (bid, table_idx)


def test_w207_pd_thinshelf_6bo_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W207.items():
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

        _verify_w207_book_tables(bid, md_text)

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


def test_w207_thinshelf_6bo_verified_domain_metrics() -> None:
    expected_tokens = {
        "mai-hoa-chu-dich-phe-thuat-vuong-hoanh-soan-pd": (
            "5.556",
            "107.711",
            "107.107",
            "100.566",
            "97.374",
            "50",
            "69",
            "710",
            "Vương Hoành Soạn",
            "Đại Hữu chi Càn",
            "Sử Tô",
            "Kỳ Môn Bí Yếu",
            "Tiềm Hư",
        ),
        "luc-hao-co-kim-boc-phe-quyen-543-548-pd": (
            "3.341",
            "85.804",
            "85.730",
            "81.536",
            "64.888",
            "Quy Kinh",
            "Dịch Số Nhất Toát Kim",
            "Đoạn Dịch Thông Nguyên Phú",
            "Đơn hoạch",
            "Thiên Nguyên Phú",
        ),
        "ky-mon-don-giap-nguyen-linh-kinh-hua-tung-nhu-pd": (
            "1.185",
            "37.669",
            "36.404",
            "31.064",
            "Hứa Tùng Như",
            "Ẩn Khê Cư Sĩ",
            "1883",
            "Tiệt Lộ Không Vong",
            "Chi Tam Tỵ Ngũ",
            "651–714",
            "Quý Mùi",
        ),
        "bat-tu-thien-nguyen-tu-khi-vu-ham-kinh-q566-pd": (
            "813",
            "11.467",
            "10.515",
            "8.300",
            "Lạc Lục Tử",
            "Đăng Minh",
            "Tòng Khôi",
            "Công Tào",
            "Giáp Mộc",
            "Quý Thủy",
        ),
        "bat-tu-lan-dai-dieu-tuyen-ma-huy-phu-pd": (
            "600",
            "21.446",
            "21.434",
            "20.739",
            "16.954",
            "Ma Huy Phú",
            "Lan Đài Diệu Tuyển",
            "Tỵ Dậu",
            "Tài Mãn Tam Hiệp",
            "Đẩu Ngưu Kiến Nguyệt Lộ",
        ),
        "tu-vi-co-kim-cam-duong-bich-ao-vong-dau-pd": (
            "1.533",
            "65.523",
            "65.496",
            "63.686",
            "52.235",
            "Gia Luật Chân Kinh",
            "10–248",
            "8–144",
            "Mão – Tuất",
            "Cầm Đường Chỉ Kim Ca",
            "31292",
            "3734",
        ),
    }
    for bid, toks in expected_tokens.items():
        md = (_ROOT / "data" / "restored_books" / bid / "content.md").read_text(encoding="utf-8")
        for req in toks:
            assert req in md, (bid, req)
