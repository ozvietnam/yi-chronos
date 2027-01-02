# -*- coding: utf-8 -*-
"""Kiểm thử Wave 209 (6 kinh điển PD cho 4 kệ mỏng nhất: Mai Hoa/Lục Hào, Kỳ Môn/Thái Ất/Lục Nhâm, Bát Tự, Tử Vi)."""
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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|\bW20\d\b"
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

_EXPECTED_W209 = {
    "luc-hao-boc-phe-bo-liet-truyen-ky-su-q559-564-pd": ("mai_hoa_luc_hao", "luc_hao", 10),
    "luc-hao-boc-phe-toan-thu-xien-u-than-sat-q556-557-pd": ("mai_hoa_luc_hao", "luc_hao", 10),
    "ky-mon-kim-quy-ngoc-hanh-va-long-thu-kinh-q715-pd": ("ky_mon_thai_at", "dai_luc_nham", 10),
    "ky-mon-thai-at-dao-kim-ca-va-thuat-so-tong-luan-q687-745-746-pd": ("ky_mon_thai_at", "thai_at", 10),
    "bat-tu-lac-luc-tu-tam-gia-chu-dam-oanh-tu-kho-pd": ("bat_tu", "tu_binh", 10),
    "tu-vi-su-ky-thien-quan-thu-va-tan-thu-thien-van-chi-tu-kho-pd": ("tu_vi", "tu_vi", 10),
}


def _ints_in(cell: str) -> list[int]:
    return [int(tok.replace(".", "")) for tok in re.findall(r"\b\d{1,3}(?:\.\d{3})+\b|\b\d+\b", cell)]


def _extract_labeled_count(cell: str, label_pat: str) -> int:
    return sum(int(m.replace(".", "")) for m in re.findall(rf"\*\*([\d.]+)\s+{label_pat}", cell))


def _verify_w209_book_tables(bid: str, md_text: str) -> None:
    """Kiểm tra chặt chẽ 2 bảng Page 1 và Page 9: cân cột và khớp tổng chính xác."""
    lines = md_text.splitlines()
    tables: list[tuple[list[str], list[list[str]]]] = []
    i = 0
    while i < len(lines):
        if lines[i].startswith("|") and i + 1 < len(lines) and lines[i + 1].startswith("| :---"):
            hdr = [c.strip() for c in lines[i].strip("|").split("|")]
            j = i + 2
            rows: list[list[str]] = []
            while j < len(lines) and lines[j].startswith("|"):
                cols = [c.strip() for c in lines[j].strip("|").split("|")]
                assert len(cols) == len(hdr), (bid, len(tables) + 1, j + 1, len(cols), len(hdr))
                rows.append(cols)
                j += 1
            tables.append((hdr, rows))
            i = j
        else:
            i += 1
    assert len(tables) == 2, (bid, len(tables))

    _, rows1 = tables[0]
    assert len(rows1) >= 2, bid
    sub1, tot1 = rows1[:-1], rows1[-1]
    assert tot1[0].startswith("**Toàn"), (bid, tot1[0])
    assert sum(_ints_in(r[1])[0] for r in sub1) == _ints_in(tot1[1])[0], bid
    assert sum(_ints_in(r[2])[0] for r in sub1) == _ints_in(tot1[2])[0], bid
    for k in range(3):
        assert sum(_ints_in(r[3])[k] for r in sub1) == _ints_in(tot1[3])[k], (bid, k)
    for pat in (
        "thông dụng",
        "Mở rộng A",
        "Mở rộng B",
        "Mở rộng C",
        "Mở rộng D",
        "Mở rộng F",
        "chữ cổ",
        "lượt Tứ Khố",
        "đồ hình",
        "khảo chứng",
        "ký tự vùng riêng",
    ):
        assert sum(_extract_labeled_count(r[4], pat) for r in sub1) == _extract_labeled_count(tot1[4], pat), (bid, pat)

    _, rows2 = tables[1]
    assert sum(_ints_in(r[2])[0] for r in rows2) == _ints_in(tot1[2])[0], (bid, "p9 lines")
    p1_total_han = sum(
        _extract_labeled_count(tot1[4], pat)
        for pat in ("thông dụng", "Mở rộng A", "Mở rộng B", "Mở rộng C", "Mở rộng D", "Mở rộng F")
    )
    assert sum(_extract_labeled_count(r[3], "Hán") for r in rows2) == p1_total_han, (bid, "p9 han")


def test_w209_pd_thinshelf_6bo_contracts_and_pdf() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W209.items():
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

        _verify_w209_book_tables(bid, md_text)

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


def test_w209_thinshelf_6bo_verified_domain_metrics() -> None:
    expected_tokens = {
        "luc-hao-boc-phe-bo-liet-truyen-ky-su-q559-564-pd": (
            "4.333",
            "103.915",
            "103.720",
            "99.299",
            "78.898",
            "Quách Yển",
            "Quản Lộ",
            "Quách Phác",
            "Toàn Dần",
            "Khổng Thành Tử",
            "Thẩm Cảnh Dương",
            "Kê Cốt Bốc",
            "16 ký hiệu quẻ",
        ),
        "luc-hao-boc-phe-toan-thu-xien-u-than-sat-q556-557-pd": (
            "715",
            "14.685",
            "14.668",
            "13.861",
            "11.545",
            "Quan Nhân Đoán Pháp",
            "Liễu Thần Kinh",
            "Sưu Tinh Lục Hào",
            "Thuyền Gia Trạch",
            "Yêu Nghiệt Phú",
            "Thiên Nhĩ",
            "Khai Ngục",
            "Thiên Thiên Hợp",
        ),
        "ky-mon-kim-quy-ngoc-hanh-va-long-thu-kinh-q715-pd": (
            "973",
            "22.283",
            "21.257",
            "17.615",
            "Bất trị Khôi Cương",
            "Mão Tinh",
            "Thiên Địa Phục Ngâm",
            "Quy Ương Cửu Xú",
            "Bế Khẩu",
            "Tam Quang Tịnh Lập",
            "Sử Tô Kinh",
        ),
        "ky-mon-thai-at-dao-kim-ca-va-thuat-so-tong-luan-q687-745-746-pd": (
            "2.061",
            "54.420",
            "54.340",
            "52.102",
            "42.177",
            "Lưu Dưỡng Côn",
            "Đỗ Tắc",
            "Dương Cửu",
            "Tam Cơ",
            "2183",
            "Hồn Thiên Khi Khí",
            "Chúc Bí",
            "Lưu Cơ",
            "Chu Kiệt",
        ),
        "bat-tu-lac-luc-tu-tam-gia-chu-dam-oanh-tu-kho-pd": (
            "1.573",
            "31.191",
            "31.137",
            "29.556",
            "29.240",
            "Thích Đàm Oánh",
            "Vương Đình Quang",
            "Lý Toàn",
            "1123",
            "1127",
            "Vô Hợp Hữu Hợp",
            "Ngũ Hổ Độn",
            "Cô Thần",
        ),
        "tu-vi-su-ky-thien-quan-thu-va-tan-thu-thien-van-chi-tu-kho-pd": (
            "3.568",
            "81.069",
            "80.889",
            "77.180",
            "75.155",
            "Tư Mã Thiên",
            "Lý Thuần Phong",
            "Trần Trác",
            "283",
            "1.464",
            "Diệu Phách Bảo",
            "Mã Tích",
            "Tuyên Dạ",
            "35 sao",
            "Thập Nhị Thứ Độ Số",
        ),
    }
    for bid, toks in expected_tokens.items():
        md = (_ROOT / "data" / "restored_books" / bid / "content.md").read_text(encoding="utf-8")
        for req in toks:
            assert req in md, (bid, req)
