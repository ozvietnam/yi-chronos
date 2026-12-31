# -*- coding: utf-8 -*-
"""Kiểm thử Wave 23: Tố Vấn Nhập Thức Vận Khí Luận Áo (Kèm Di Thiên) & Lục Nhâm Đại Toàn (Q.7–12)."""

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

_EXPECTED_W23 = {
    "kinh-dich-to-van-nhap-thuc-van-khi-luan-ao-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        10,
    ),
    "ky-mon-luc-nham-dai-toan-quyen-7-12-pd": ("ky_mon_thai_at", "dai_luc_nham", 10),
}


def test_w23_pd_yunqi_and_luren() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W23.items():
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


def test_w23_domain_accuracy_and_scholarly_notes() -> None:
    sw = (
        _ROOT
        / "data"
        / "restored_books"
        / "kinh-dich-to-van-nhap-thuc-van-khi-luan-ao-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Lưu Ôn Thư",
        "1099",
        "29 đồ",
        "31 luận",
        "87,5 khắc",
        "tử giai năng vi mẫu phục thù",
        "Tiêu Bản",
        "Phu Hòa",
        "Nam Chính",
        "Bắc Chính",
        "Hồ Nguyên",
        "Tân Dậu",
        "Thích Pháp Luận",
        "Bản Bệnh Luận",
        "Cương Nhu Thất Thủ",
        "Hoàng Chung",
        "Thái Thốc",
        "Cô Tẩy",
        "Lâm Chung",
        "Nhuy Tân",
        "Nam Lữ",
        "Di Tắc",
        "châm duy nhất huyệt Phế Du",
        "Tam Hư",
        "Thủy bất cập",
        "Đắc Thủ Giả Sinh",
        "Thốn tại Nam · Xích tại Bắc",
        "Thốn tại Bắc · Xích tại Nam",
        "Đại nhi Phù",
        "Đoản nhi Sáp",
        "Đại nhi Trường",
        "Xuân Huyền · Hạ Hồng · Thu Mao · Đông Thạch",
    ):
        assert req in sw, f"Missing marker in Suwen Yunqi: {req}"
    assert "Mậu Tuất Thổ" not in sw
    assert "Lao Cung / Ngư Tế" not in sw
    assert "Thiên Hình · Vận Lâm Thiên · Thuận Hóa · Tiểu Nghịch · Bất Hòa" not in sw
    assert "Tế / Thực / Hư" not in sw

    lr = (
        _ROOT
        / "data"
        / "restored_books"
        / "ky-mon-luc-nham-dai-toan-quyen-7-12-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Lăng Phúc Nghiêu",
        "Quách Tái Lai",
        "Nguyên Thủ",
        "Trùng Thẩm",
        "Tri Nhất",
        "Thiệp Hại",
        "Mão Tinh",
        "Hổ Thị Chuyển Bồng",
        "Đông Xà Yểm Mục",
        "5 ngày Can Chi đồng cung",
        "Quý Sửu · Giáp Dần · Đinh Mùi · Kỷ Mùi · Canh Thân",
        "10 ngày",
        "Mậu Tý · Mậu Ngọ · Nhâm Tý · Nhâm Ngọ · Ất Mão · Ất Dậu · Kỷ Mão · Kỷ Dậu · Tân Mão · Tân Dậu",
        "Đại Cát",
        "Tứ Lập",
        "Tứ Tuyệt",
        "Tứ Ly",
        "Nguyệt Túc",
        "Đẩu Cương Thìn lâm Nhật Bản",
        "Dương thần",
        "đứng SAU",
        "Tha Đà cách",
        "Dần → Mão → Thìn",
        "Mão → Dần → Sửu",
        "Tỉnh Lan Xạ",
        "Tất Pháp Phú",
        "100 Pháp",
        "Đệ Ngũ Thập Tam",
        "chính văn Quyển 11",
        "chú giải Quyển 12",
        "Trạch Tỷ",
        "Thụ Hổ Khắc Thần",
        "Chế Quỷ Lương Y",
        "Hợp Trung Phạm Sát",
        "Định Chương",
        "Tăng Môn",
        "Trung · Mạt truyền mất lực hành truyền",
        "Độc Túc quái",
        "Dậu → Dậu → Dậu",
        "Mùi → Sửu → Tuất",
        "Khảo Sơ Thời",
        "Thiên Tâm · Hồi Hoàn",
        "Dĩ Hung Chế Hung",
    ):
        assert req in lr, f"Missing marker in Luren Q7-12: {req}"
    assert "Dương thần dẫn trước Quý Nhân" not in lr
    assert "lấy nhầm Thiệp Hại thay cho Tặc Khắc" not in lr
    assert "Kỷ nhật lấy Ngọ thượng" not in lr
    for bad in (
        "Cổn Chương",
        "Chính Thời",
        "Tản Băng Bão Dương",
        "Áp Sát",
        "Áp sát",
        "Thất Linh",
        "Đảo Hồi",
        "cầu mưa",
        "Đính Ngoa",
        "Quán Nguyệt",
        "Hồ Hoàn",
        "Tùy Thời",
    ):
        assert bad not in lr, f"Unexpected stale marker in Luren Q7-12: {bad}"
