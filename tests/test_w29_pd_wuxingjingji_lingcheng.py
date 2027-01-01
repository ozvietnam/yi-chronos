# -*- coding: utf-8 -*-
"""Kiểm thử Wave 29: Ngũ Hành Tinh Kỷ (34 Q.) & Linh Thành Tinh Nghĩa (PUBLIC-DOMAIN)."""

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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|wikisource|pageid",
    re.IGNORECASE,
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(
    r"\b(?:Six|Five|Four|Seven|Eight|Nine|Foot|Hand|Chapter|Page|TODO|FIXME|vs|mod)\b"
)
_SAFETY_RE = re.compile(
    r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|tự hủy|tự huỷ|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống)(?!\w)",
    re.IGNORECASE,
)
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*+|:\*\*|:\s*|,\s*)$")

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

_EXPECTED_W29 = {
    "bat-tu-ngu-hanh-tinh-ky-lieu-trung-pd": ("bat_tu", "bat_tu", "bat_tu", 10),
    "phong-thuy-linh-thanh-tinh-nghia-ha-pho-pd": (
        "lich_phong_thuy",
        "phong_thuy",
        "phong_thuy",
        10,
    ),
}


def test_w29_pd_wuxingjingji_and_lingcheng() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (
        expected_subj,
        expected_school,
        expected_tag,
        expected_pages,
    ) in _EXPECTED_W29.items():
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
        assert expected_tag in resolved["school_tags"], (bid, resolved["school_tags"])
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
        assert _DEV_LEAK_RE.search(md_text) is None, (
            bid,
            _DEV_LEAK_RE.findall(md_text)[:5],
        )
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
            assert re.sub(r"^\*\s+", "", ln).replace("**", "").count("*") % 2 == 0, (
                bid,
                lno,
                ln,
            )
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s*\d+\.\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert not re.match(r"^#{1,6}\s+.*\*", ln), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not re.search(r"\*\([^)\n]*\*\*", ln), (bid, lno, ln)
            assert not re.search(r"\*\([^)]*\*[^)]*\*[^)]*\)\*", ln), (bid, lno, ln)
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
            s_md = re.sub(r"^[-*→]\s+", "", ln.strip())
            s_md = re.sub(r"^#{1,6}\s+", "", s_md)
            s_md = re.sub(r"^>\s?", "", s_md)
            rendered = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s_md)
            rendered = re.sub(
                r"(^|[^*])\*([^*\n]+)\*(?!\*)", r"\1<em>\2</em>", rendered
            )
            assert "*" not in rendered, (bid, lno, rendered)
            assert not re.search(r"<strong>[^<]*\s</strong>", rendered), (
                bid,
                lno,
                rendered,
            )
            assert "<strong></strong>" not in rendered, (bid, lno, rendered)
            rep_p = re.search(
                r"\b([A-Za-zÀ-ỹ]{2,}(?:\s+[A-Za-zÀ-ỹ]{2,}){0,3})\s*\(\1\)",
                ln,
                re.IGNORECASE,
            )
            assert rep_p is None, (bid, lno, rep_p.group(0))
            s = ln.strip()
            if s.startswith("#"):
                assert "*" not in s, (bid, lno, s)
                seen_hdrs[s] = seen_hdrs.get(s, 0) + 1
            for m in _HOAGIAP_RE.finditer(ln):
                stem, br = m.group(1), m.group(2)
                assert _STEM_IDX[stem] % 2 == _BRANCH_IDX[br] % 2, (
                    bid,
                    lno,
                    stem,
                    br,
                    ln[:100],
                )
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
                    assert not _CJK_RE.search(txt), (
                        bid,
                        pno + 1,
                        _CJK_RE.findall(txt)[:5],
                    )
                    assert "#### " not in txt, (bid, pno + 1)
                    assert "*" not in txt, (
                        bid,
                        pno + 1,
                        [ln for ln in txt.splitlines() if "*" in ln][:3],
                    )
                    for lnk in p.get_links():
                        assert not str(lnk.get("uri") or "").startswith("file://"), (
                            bid,
                            pno + 1,
                        )
                    for f in p.get_fonts():
                        assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])
            finally:
                doc.close()


def test_w29_wuxingjingji_and_lingcheng_domain_markers() -> None:
    wx = (
        _ROOT
        / "data"
        / "restored_books"
        / "bat-tu-ngu-hanh-tinh-ky-lieu-trung-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Liêu Trung",
        "Nhạc Kha",
        "Thiệu Định nguyên niên Mậu Tý 1228",
        "Chu Tất Đại",
        "Ngạc Quốc Công",
        "Thần Tàng Sát Một",
        "Tam Ngũ Liên Hợp",
        "Tòng Khôi để Thương Long chi Tú",
        "Thiên Cương vận chí Thiên Khôi",
        "Thiên Xá Nhật",
        "Mậu Dần",
        "Giáp Ngọ",
        "Mậu Thân",
        "Giáp Tý",
        "Thiên Ất Quý Nhân",
        "Mã Tụ Thiên Đình",
        "Mặc Trì Dũng Xuất Kim Tuyền",
        "Giáp Tý · Kỷ Mão · Giáp Ngọ · Kỷ Dậu",
        "Ất Bính Đinh Thiên Kỳ",
        "Giáp Mậu Canh Địa Kỳ",
        "Vô Lễ Hình",
        "Vô Ân Hình",
        "Thị Thế Hình",
        "Tự Hình",
        "Ngâm Thân Sát",
        "Tứ Đại Không Vong",
        "3.600 ngày",
        "Hoán Giáp Vận",
        "Hối Khí Nhập Môn",
    ):
        assert req in wx, req
    for forbidden in ("Trích Thiên Tủy của Nhậm Thiết Tiều", "tự sát"):
        assert forbidden not in wx, forbidden

    lc = (
        _ROOT
        / "data"
        / "restored_books"
        / "phong-thuy-linh-thanh-tinh-nghia-ha-pho-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Hà Phổ",
        "Lưu Cơ",
        "Ninh Ba Mạc Giảng Tăng",
        "540 năm",
        "Sơn Thừa Tú Khí",
        "Thủy Thừa Tích Khí",
        "Một ngưu xuy khí",
        "Tụ Giảng",
        "Hành Giảng",
        "Tọa Giảng",
        "Quyền Tinh",
        "Tôn Tinh",
        "Giải Tinh",
        "Ân Tinh",
        "Trụy Cung",
        "Toản Cung",
        "Ô Nguyệt Trầm Giang",
        "Lương Thượng Quải Kim Đấu",
        "Ma Trá Hình",
        "Cấn Bính · Đoài Đinh · Tốn Tân",
        "Bảo Kính Xuyên Sơn 72 Long",
        "Thái Tây Sơn Bình Phân 60 Long",
        "Song Kim Sát",
        "Chính Tý Ngọ",
        "Nhâm Tý Bính Ngọ",
        "Huyền Hiêu",
    ):
        assert req in lc, req
    for forbidden in ("Dương Công soạn trực tiếp vào năm 1890", "tự sát"):
        assert forbidden not in lc, forbidden
