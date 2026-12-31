# -*- coding: utf-8 -*-
"""Kiểm thử Wave 24: Hoàng Cực Kinh Thế Sách Ẩn (Trương Hành Thành) & Ngự Định Kỳ Môn Bảo Giám."""

from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog

_ROOT = Path(__file__).resolve().parents[1]
_CJK_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f]"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|Wikisource|PUA",
    re.IGNORECASE,
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(
    r"\b(?:Six|Five|Four|Seven|Eight|Nine|Chapter|Page|TODO|FIXME|vs|mod)\b"
)
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*)$")

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = (
    "Tý",
    "Sửu",
    "Dần",
    "Mão",
    "Thìn",
    "Tỵ",
    "Ngọ",
    "Mùi",
    "Thân",
    "Dậu",
    "Tuất",
    "Hợi",
)
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(
    r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b"
)

_EXPECTED_W24 = {
    "ha-lac-hoang-cuc-kinh-the-sach-an-pd": ("ha_lac_hoang_cuc", "hoang_cuc", 10),
    "ky-mon-ngu-dinh-bao-giam-tu-dao-phu-pd": ("ky_mon_thai_at", "ky_mon", 10),
}


def test_w24_pd_huangji_and_qimen_baojian() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W24.items():
        assert bid in books, bid
        b = books[bid]
        assert b["subject_id"] == expected_subj, (bid, b["subject_id"])
        assert b["public_domain"] is True, bid
        assert b["source_license_spdx"] == "PUBLIC-DOMAIN", bid
        assert b["maturity_rung"] == "NAC_4_XUAT_BAN", bid
        assert b["is_reference_stub"] is False, bid

        manifest_path = _ROOT / "data" / "restored_books" / bid / "manifest.json"
        md_path = _ROOT / "data" / "restored_books" / bid / "content.md"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest.get("school") == expected_school, (bid, manifest.get("school"))
        resolved = unified_catalog.resolve_subject(bid, school_hint=expected_school)
        assert resolved["subject_id"] == expected_subj, (bid, resolved["subject_id"])
        assert expected_school in resolved["school_tags"], (
            bid,
            resolved["school_tags"],
        )
        assert manifest["pages"] == expected_pages
        assert manifest["total_pages"] == expected_pages
        assert manifest["page_range"] == [1, expected_pages]
        assert manifest.get("extractor") == "lop_chu", bid

        md_text = md_path.read_text(encoding="utf-8")
        assert manifest.get("bytes_utf8") == len(md_text.encode("utf-8")), bid
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _ENGLISH_LEAK_RE.search(md_text), (
            bid,
            _ENGLISH_LEAK_RE.findall(md_text)[:5],
        )
        assert not _CAMPBELL_RE.search(md_text), bid
        assert _DEV_LEAK_RE.search(md_text) is None, bid
        assert _MEDIAWIKI_RE.search(md_text) is None, bid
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
            assert re.sub(r"^\*\s+", "", ln).replace("**", "").count("*") % 2 == 0, (
                bid,
                lno,
                ln,
            )
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s*\d+\.\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not re.search(r"\*\([^)\n]*\*\*", ln), (bid, lno, ln)
            no_bold = re.sub(r"^\*\s+", "", ln.strip())
            no_bold = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", no_bold)
            rendered = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", r"<i>\1</i>", no_bold)
            assert "*" not in rendered, (bid, lno, ln)
            assert not re.search(r"</i>\([^)]*\)<i>", rendered), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (
                bid,
                lno,
                ln,
            )
            assert not (ln.startswith("|") and not ln.rstrip().endswith("|")), (
                bid,
                lno,
                ln,
            )
            assert not ln.startswith("#### "), (bid, lno, ln)
            assert not re.search(r"—\s*[).,]|,\s*\)|\(\s*—|—\s*$", ln), (bid, lno, ln)
            if ln.startswith("# "):
                assert ln not in seen_hdrs, (bid, ln, seen_hdrs[ln], lno)
                seen_hdrs[ln] = lno
            for stem, branch in _HOAGIAP_RE.findall(ln):
                assert (_STEM_IDX[stem] % 2) == (_BRANCH_IDX[branch] % 2), (
                    bid,
                    lno,
                    f"{stem} {branch}",
                    ln,
                )

        pages_split = re.split(r"<!-- page \d+ -->", md_text)[1:]
        assert len(pages_split) == expected_pages
        for idx, ptxt in enumerate(pages_split, 1):
            non_empty = [
                ln.strip()
                for ln in ptxt.splitlines()
                if ln.strip() and ln.strip() != "---"
            ]
            assert non_empty, (bid, idx)
            assert not _BAD_PAGE_END_RE.search(non_empty[-1]), (bid, idx, non_empty[-1])

        detail = restored_books.get_book_content(bid)
        assert detail["status"] == "ok", bid
        assert b["total_pages"] == expected_pages
        assert (
            len(re.findall(r"<!-- page (\d+) -->", detail["content_md"]))
            == expected_pages
        )
        assert len(detail.get("lexicon_4cot") or []) >= 1, (
            bid,
            len(detail.get("lexicon_4cot") or []),
        )

        r_content = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_content.status_code == 200, bid
        assert r_content.json()["title"] == b["title"], bid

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
                assert len(doc) >= expected_pages, (bid, len(doc))
                for pno, p in enumerate(doc):
                    pt = p.get_text()
                    assert "#### " not in pt, (bid, pno + 1)
                    assert "*" not in pt, (bid, pno + 1)
                    assert not _CJK_RE.search(pt), (bid, pno + 1)
                    assert not (p.number == 0 and _CAMPBELL_RE.search(pt)), bid
                    for lnk in p.get_links():
                        assert not str(lnk.get("uri") or "").startswith("file://"), (
                            bid,
                            pno + 1,
                        )
                    for f in p.get_fonts():
                        assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])
            finally:
                doc.close()


def test_w24_domain_accuracy_and_scholarly_notes() -> None:
    hj = (
        _ROOT
        / "data"
        / "restored_books"
        / "ha-lac-hoang-cuc-kinh-the-sach-an-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Trương Hành Thành",
        "Vĩnh Lạc Đại Điển",
        "129.600",
        "138.240",
        "122.880",
        "112 Thanh Dụng",
        "152 Âm Dụng",
        "17.024",
        "256 quẻ",
        "512 vị",
        "Quải Nhất Chi Thi",
        "Vọng Tri",
        "Địch Nhân Kiệt",
        "Trương Lương",
        "Văn Nhiêu",
        "Dĩ nhất chí vật nhi đương nhất chí nhân",
        "Tứ Phủ của Thánh Nhân",
        "Dịch sinh dân",
        "Sở] Tử",
        "Nội Thiên 7",
        "Nội Thiên 8",
        "Nội Thiên 9",
        "Nội Thiên 10",
        "Nội Thiên 11",
        "289.816.576",
    ):
        assert req in hj, f"Missing marker in Huangji Suoyin: {req}"
    for bad in (
        "Quán Vật Cư Sĩ",
        "Thông Biến và",
        "Bác tử",
        "quẻ bói Quải Nhất Chi Thi",
    ):
        assert bad not in hj, f"Unexpected stale marker in Huangji Suoyin: {bad}"

    qm = (
        _ROOT
        / "data"
        / "restored_books"
        / "ky-mon-ngu-dinh-bao-giam-tu-dao-phu-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Từ Đạo Phù",
        "Dương Duy Đức",
        "Vương Thủ Nhân",
        "Lý Thành Ngô",
        "Lâm Sĩ Trưng",
        "Đào Trọng Văn",
        "162 Đồ",
        "Tam Kỳ Đắc Sử",
        "Tam Kỳ Du Lục Nghi",
        "Ngọc Nữ Thủ Môn",
        "Khôi Tinh Nạp Giáp",
        "Đình Đình",
        "Bạch Gian",
        "Hỗn Hợp Bách Thần",
        "Chuyên Chinh Phú",
        "Thiên Bảo thứ 3",
        "Giáp Thìn",
        "Bính Ngọ",
        "Cung 1–2–3 lưới thấp",
        "Thanh Long Đào Tẩu",
        "Bạch Hổ Xương Cuồng",
        "Mười Điều Phàm Lệ",
        "mười một thiên/mục",
        "Đầu Giang · Yêu Kiểu thì KHÔNG cần kiêng",
        "hữu thỉ vô chung",
    ):
        assert req in qm, f"Missing marker in Qimen Baojian: {req}"
    for bad in (
        "Độc Tỵ",
        "Đảo Tẩu",
        "Đoài Khích",
        "Tiểu Trung Nguyên",
        "hửu thỉ",
        "Giáp Tý · Kỷ Tỵ",
        "Thương Khai",
        "Chín Điều Phàm Lệ",
        "chín thiên",
    ):
        assert bad not in qm, f"Unexpected stale marker in Qimen Baojian: {bad}"
