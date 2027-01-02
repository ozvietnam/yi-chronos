# -*- coding: utf-8 -*-
"""Kiểm thử Wave 208: 6 Kinh Điển Public Domain cho 4 Kệ Mỏng Nhất (Mai Hoa/Lục Hào · Kỳ Môn/Thái Ất · Bát Tự · Tử Vi)."""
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
    r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod|Unicode|CJK|HT|KC|SK|GJ|PD|OCR|Redirect|clean|Top|raw|repo|draft|Also|PUA|IDS|Engine)\b"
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

_EXPECTED_W208 = {
    "mai-hoa-dai-dien-sach-an-dinh-dich-dong-tu-kho-pd": ("mai_hoa_luc_hao", "mai_hoa", 10),
    "luc-hao-su-ky-quy-sach-va-co-luan-boc-phe-q542-558-pd": ("mai_hoa_luc_hao", "luc_hao", 10),
    "ky-mon-thai-at-nhan-dao-menh-phap-q697-702-pd": ("ky_mon_thai_at", "thai_at", 10),
    "ky-mon-canh-huu-phu-ung-va-xuyen-nham-q705-708-pd": ("ky_mon_thai_at", "ky_mon", 10),
    "bat-tu-ngoc-chieu-tu-binh-va-tinh-menh-tong-luan-q565-630-pd": ("bat_tu", "bat_tu", 10),
    "tu-vi-thong-chiem-dai-tuong-lich-tinh-kinh-pd": ("tu_vi", "tu_vi", 10),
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
    ext_parts = re.findall(r"([\d.]+)\s+(?:thông dụng|tương thích|[A-G])\b", m_ext.group(1))
    assert ext_parts, cell
    ext_sum = sum(_vi_int(x) for x in ext_parts)
    assert ext_sum == han_total, (han_total, ext_sum, cell)
    return han_total, ext_sum


def _verify_w208_book_tables(
    md_text: str,
    *,
    expected_groups: int,
    expected_files: int,
    expected_lines: int,
    expected_han: int,
) -> None:
    p1_rows = _extract_page_table_rows(md_text, 1)
    assert len(p1_rows) == expected_groups + 1, (len(p1_rows), expected_groups + 1)
    groups, total = p1_rows[:expected_groups], p1_rows[expected_groups]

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


def test_w208_pd_thinshelf_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W208.items():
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
        assert expected_school in resolved["school_tags"], (bid, resolved)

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
                assert len(doc[-1].get_text().strip()) >= 400, (bid, len(doc[-1].get_text().strip()))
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


def test_w208_thinshelf_verified_domain_metrics() -> None:
    def _read_book(bid: str) -> str:
        return (_ROOT / "data" / "restored_books" / bid / "content.md").read_text(encoding="utf-8")

    # B1: Đại Diễn Sách Ẩn (Tứ Khố · 5 tệp)
    b1 = _read_book("mai-hoa-dai-dien-sach-an-dinh-dich-dong-tu-kho-pd")
    _verify_w208_book_tables(b1, expected_groups=3, expected_files=5, expected_lines=1123, expected_han=19459)
    for req in (
        "5 tệp",
        "1.123",
        "20.978",
        "20.865",
        "19.694",
        "19.459",
        "36 đồ mục Nguyên Diễn",
        "29 đồ mục Dực Diễn",
        "57 nhà luận số",
        "Đinh Dịch Đông",
        "Nguyên Dương thư viện",
        "Chu Di Tôn",
        "Vương Hoành Soạn",
        "Hàn Khang Bá",
        "19 năm 7 tháng nhuận",
        "Dương Thị Hà Nam",
        "1.225",
        "876",
        "292",
        "1 ô khuyết chữ",
        "Thái Uyên",
        "72 Mở rộng A" if "72 Mở rộng A" in b1 else "72 A",
        "3256 Tiềm",
        "1 Mở rộng D",
    ):
        assert req in b1, req
    for bad in ("0 ô vuông", "870", "tự thừa vẫn ra", "tự thừa chia 25 vẫn ra", "Sái Uyên", "W208"):
        assert bad not in b1, bad

    # B2: Sử Ký Quy Sách & Bốc Phệ Bộ Tổng Luận (Q.542 & Q.558 · 2 tệp)
    b2 = _read_book("luc-hao-su-ky-quy-sach-va-co-luan-boc-phe-q542-558-pd")
    _verify_w208_book_tables(b2, expected_groups=2, expected_files=2, expected_lines=1473, expected_han=27142)
    for req in (
        "1.473",
        "35.403",
        "35.364",
        "33.863",
        "27.142",
        "Tư Mã Thiên",
        "Chử Thiếu Tôn",
        "Bát Danh Quy",
        "Dự Thư",
        "Vệ Bình",
        "Giả chi Ngọc Linh Phu Tử",
        "Linh Quy Bốc Chúc",
        "1991 Sách",
        "24 đầu sách",
        "29 tiết tổng luận",
        "Trương Hành Thành",
        "Nguyên Bao 36 cỏ thi",
        "Tiềm Hư 70 cỏ thi",
        "Chương Tuấn Khanh",
        "Lưu Tĩnh Tu",
        "Hùng Bằng Lai",
        "0, 1, 3, 5, 6 hào biến",
        "Thái Mặc",
        "Sách Ẩn",
        "Chương Hoàng",
    ):
        assert req in b2, req
    for bad in ("0 ô vuông", "2, 3, 4", "Tác Ẩn", "Sái Mặc", "Quyển 543–548", "Q.549–556", "W208"):
        assert bad not in b2, bad

    # B3: Thái Ất Nhân Đạo Mệnh Pháp (Q.697–702 · 6 tệp)
    b3 = _read_book("ky-mon-thai-at-nhan-dao-menh-phap-q697-702-pd")
    _verify_w208_book_tables(b3, expected_groups=3, expected_files=6, expected_lines=4316, expected_han=65851)
    for req in (
        "4.316",
        "85.457",
        "85.207",
        "79.090",
        "65.851",
        "20 đồ hình",
        "5 khảo chứng",
        "Gia Tĩnh 43 (1564)",
        "Thiên Khải 4 (1624)",
        "Khang Hy 23 (1684)",
        "Đỗ Tắc Trung Ngũ",
        "Đại Hạn",
        "Sửu 5 · Dậu 6",
        "Yểm · Tù · Kích · Bức · Cách · Đối · Quan · Tứ Quách Cố · Tứ Quách Đỗ · Đề Hiệp",
        "Thuần Dương (3 · 9)",
        "7 tinh quân đứng đầu",
        "9 tinh quân còn lại",
        "Thuấn Vũ Nhất Đường",
        "Tật Ách Cung (dòng 729)",
        "Tướng Mạo Cung (dòng 778)",
        "Phụ Mẫu Cung (dòng 802)",
        "dòng 826",
        "16 Thần Lâm Nữ Mệnh",
        "Lưu Niên Chư Phi Tinh",
        "Thái Ất Bí Thư (Vương Tá)",
        "Thái Ất Kim Kính Thức Kinh (Vương Hi Minh)",
    ):
        assert req in b3, req
    for bad in ("0 ô vuông", "Ách · Phát", "Thái Ất Cẩm Nang", "Thái Ất Cục", "Vương Tả", "W208"):
        assert bad not in b3, bad

    # B4: Cảnh Hựu Độn Giáp Phù Ứng Kinh · Xuyên Nhâm & Bát Môn (Q.705–708 · 4 tệp)
    b4 = _read_book("ky-mon-canh-huu-phu-ung-va-xuyen-nham-q705-708-pd")
    _verify_w208_book_tables(b4, expected_groups=3, expected_files=4, expected_lines=2247, expected_han=39704)
    for req in (
        "2.247",
        "52.442",
        "52.363",
        "49.389",
        "39.704",
        "Cảnh Hựu nguyên niên Giáp Tuất (1034)",
        "55 mục",
        "Vương Chương",
        "Tam Nguyên Kinh",
        "Đình Đình Bạch Gian",
        "Độn Giáp Xuyên Nhâm",
        "Ngoại Tam Truyền",
        "Ngũ Bất Ngộ Thời",
        "Cô Hư Pháp",
        "Kỳ Môn Nguyên Lãm Thích Nghĩa",
        "Tân Chế Kỳ Tử Thể Thức",
        "Vạn Lịch Kỷ Sửu (1589)",
        "Chính Thụ sang Siêu Thần, Nhuận Kỳ rồi Tiếp Khí",
        "Kỳ Môn Độn Giáp Thống Tông Yên Ba Điếu Tẩu Ca",
        "Độn Giáp Diễn Nghĩa",
    ):
        assert req in b4, req
    for bad in ("0 ô vuông", "Q.703–704", "Hoàng Đế Thái Ất Thần Kinh", "W208"):
        assert bad not in b4, bad

    # B5: Ngọc Chiếu Từ Tử Bình Chú & Tinh Mệnh Bộ Tổng Luận (Q.565, 629–630 · 3 tệp)
    b5 = _read_book("bat-tu-ngoc-chieu-tu-binh-va-tinh-menh-tong-luan-q565-630-pd")
    _verify_w208_book_tables(b5, expected_groups=3, expected_files=3, expected_lines=1748, expected_han=33372)
    for req in (
        "1.748",
        "43.689",
        "43.667",
        "41.726",
        "33.372",
        "Ngọc Chiếu Thần Ứng Chân Kinh",
        "Từ Tử Bình",
        "Khôi Cương",
        "Thập Nhị Nguyệt Tướng cổ",
        "Liêu Trung",
        "Tam Hình Vô Ân Dần – Tỵ – Thân",
        "Hồng Mại Tùy Bút",
        "Tam Mệnh Thông Hội Tự",
        "Vương Nột",
        "Thái Trì Chính",
        "Lỗ Trang Công",
        "Tống Liêm",
        "Lộc Mệnh Biện",
        "Đô Lợi Duật Tư Kinh",
        "Huy Chủ Dư Thoại",
        "Thái Nguyên Độ",
        "Lộc tận chi tuế",
        "Tô Đông Pha & Hàn Dũ",
        "Di Trai Bách Trung Kinh",
        "Tào Đông Dã",
        "Tử Đường Quyết",
        "Lễ Hải Tập",
        "Dương Nhẫn",
        "Tinh Thuật Thiên Bàn Thập Nhị Cung",
        "100 năm 6 tháng",
        "518.400 lá số",
        "720 cặp năm–tháng",
        "Từ Cư Dịch",
        "Từ Ngạn Thăng",
        "Tựu Nguyệt Lục",
    ):
        assert req in b5, req
    for bad in (
        "0 ô vuông",
        "Vương Xử Nột",
        "Sái Trì Chính",
        "Sái Nguyên Độ",
        "Văn Thiên Tường Biện Đô",
        "Lãi Hải Tập",
        "30 ngày × 12 giờ",
        "W208",
    ):
        assert bad not in b5, bad

    # B6: Thông Chiêm Đại Tượng Lịch Tinh Kinh (Chính Thống Đạo Tạng · 2 phần trong 1 tệp)
    b6 = _read_book("tu-vi-thong-chiem-dai-tuong-lich-tinh-kinh-pd")
    _verify_w208_book_tables(b6, expected_groups=2, expected_files=2, expected_lines=192, expected_han=9006)
    for req in (
        "192",
        "11.405",
        "11.213",
        "9.006",
        "100 phần trăm chữ Hán thông dụng",
        "Chính Thống Đạo Tạng",
        "Khuyết một tờ đầu quyển thượng",
        "Tứ Phụ 4 sao",
        "Diệu Quỷ Bảo",
        "Diệu Phách Bảo",
        "Đệ 5 Xung",
        "Mẫn Dương",
        "Ngọc Xung",
        "Thái Nhất",
        "Đông Phương Thất Tú, 33 tinh, 75 độ",
        "Thiên Tú Cung",
        "Quán Tác vào Vĩ 1 độ",
        "Thiên Thị Viên bên trái vào Vĩ 1 độ",
        "Thiên Thị Viên 56 sao",
        "Bắc Phương Thất Tú 35 tinh",
        "Cửu Khảm 9 sao",
        "12 sao Chư Hầu",
        "Đông Bích 2 sao",
        "Vũ Lâm Quân 45 sao",
        "20 dấu chấm tròn",
        "1 ký tự bộ thủ tại dòng 76",
        "không chép Tây Phương và Nam Phương 14 tú",
    ):
        assert req in b6, req
    for bad in (
        "0 ô vuông",
        "Đệ 5 Hành",
        "Thiên Túc Cung",
        "Tân Nữ",
        "Tam Quân Tinh",
        "Quán Tác vào Tâm",
        "0 chữ bị mất dấu",
        "W208",
    ):
        assert bad not in b6, bad
