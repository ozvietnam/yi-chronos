# -*- coding: utf-8 -*-
"""Kiểm thử Wave 17: Hoài Nam Tử (4 Thiên Thiên Văn · Địa Hình · Thời Tắc · Tinh Thần) & Thương Hàn Luận (10 Quyển · 22 Thiên)."""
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
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*\*|:\*\*|:\s*|,\s*)$")

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b")

_EXPECTED_W17 = {
    "kinh-dich-hoai-nam-tu-thien-van-dia-hinh-pd": ("kinh_dich", "chu_dich", 12),
    "kinh-dich-truong-trong-canh-thuong-han-luan-pd": ("kinh_dich", "dong_y_van_khi", 10),
}


def test_w17_pd_hoainam_and_thuonghan() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W17.items():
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
        resolved = unified_catalog.resolve_subject(bid, school_hint=manifest.get("school"))
        assert resolved["subject_id"] == expected_subj, (bid, resolved)
        assert expected_school in resolved["school_tags"], (bid, resolved["school_tags"])
        assert manifest["pages"] == expected_pages
        assert manifest["total_pages"] == expected_pages
        assert manifest["page_range"] == [1, expected_pages]
        assert manifest.get("extractor") == "lop_chu", bid

        md_text = md_path.read_text(encoding="utf-8")
        assert manifest.get("bytes_utf8") == len(md_text.encode("utf-8")), bid
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _ENGLISH_LEAK_RE.search(md_text), (bid, _ENGLISH_LEAK_RE.findall(md_text)[:5])
        assert not _CAMPBELL_RE.search(md_text), bid
        assert _DEV_LEAK_RE.search(md_text) is None, (bid, _DEV_LEAK_RE.findall(md_text)[:5])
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
            assert not re.match(r"^\s+\*\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (bid, lno, ln)
            assert not (ln.startswith("|") and not ln.rstrip().endswith("|")), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)
            assert not re.search(r"\*\([^)]*\*[^)]*\*[^)]*\)\*", ln), (bid, lno, ln)
            s_md = re.sub(r"^[-*→]\s+", "", ln.strip())
            s_md = re.sub(r"^#{1,6}\s+", "", s_md)
            s_md = re.sub(r"^>\s?", "", s_md)
            rendered = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s_md)
            rendered = re.sub(r"(^|[^*])\*([^*\n]+)\*(?!\*)", r"\1<em>\2</em>", rendered)
            assert "*" not in rendered, (bid, lno, rendered)
            assert not re.search(r"<strong>[^<]*\s</strong>", rendered), (bid, lno, rendered)
            assert "<strong></strong>" not in rendered, (bid, lno, rendered)
            rep_p = re.search(r"\b([A-Za-zÀ-ỹ]{2,}(?:\s+[A-Za-zÀ-ỹ]{2,}){0,3})\s*\(\1\)", ln, re.IGNORECASE)
            assert rep_p is None, (bid, lno, rep_p.group(0))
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


def test_w17_hoainam_and_thuonghan_domain_markers() -> None:
    hnz = (_ROOT / "data" / "restored_books" / "kinh-dich-hoai-nam-tu-thien-van-dia-hinh-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Thái Chiêu / Hư Khuếch",
        "1 trượng 3 thước",
        "365,25 độ",
        "1.520 năm",
        "Hoàng Chung (81)",
        "Ứng Chung (42)",
        "Nhiếp Đề Cách",
        "Xích Phấn Nhược",
        "19 năm đặt 7 tháng nhuận",
        "Cửu Châu (9 Châu)",
        "Thủy viên chiết giả hữu châu, phương chiết giả hữu ngọc",
        "9 × 9 = 81 → 1 chủ Nhật",
        "Giáp Tề · Ất Đông Di",
        "Yểm Châu · Tịnh Thổ",
        "Tứ Thủ",
        "Mặt cúi gù",
        "Hôi Dê (Chiên)",
        "Cửu Cửu Bát Thập Nhất",
        "Tráng · Lão · Sinh · Tù · Tử",
        "12 Nguyệt Lệnh",
        "Lục Hợp",
        "Đông Tỉnh (30 độ trong bản truyền; cổ lịch chuẩn là 33 độ)",
        "362,25 độ",
        "635 ngày",
        "366 Khớp",
    ):
        assert req in hnz, req

    shl = (_ROOT / "data" / "restored_books" / "kinh-dich-truong-trong-canh-thuong-han-luan-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Trương Cơ",
        "Thu mạch **Phù**, Đông mạch **Trầm**",
        "Nạn Kinh (Đệ Tứ Nạn)",
        "8 phép gia giảm",
        "mạch **Thốn Phù/Trầm thực**",
        "nhiễm nước lạnh mùa hè",
        "Bán Hạ nửa cân",
        "Kim Quỹ Yếu Lược",
        "Cương Kính",
        "Vương Thúc Hòa",
        "Lâm Ức",
        "Thành Vô Kỷ",
        "397 Pháp",
        "113 phương",
        "Phu Dương",
        "Quế Chi Thang",
        "Ma Hoàng Thang",
        "Tiểu Sài Hồ Thang",
        "Ngũ Linh Tán",
        "Đào Hạch Thừa Khí Thang",
        "Đại Hãm Hung Thang",
        "Đại Thừa Khí Thang",
        "Chích Cam Thảo Thang",
        "Bạch Hổ Thang",
        "Tứ Nghịch Thang",
        "Hoàng Liên A Giao Thang",
        "Ô Mai Hoàn",
        "Lý Trung Hoàn",
        "Thiêu Côn Tán",
        "Trúc Diệp Thạch Cao Thang",
        "Tỵ · Ngọ · Mùi",
        "Thân · Dậu · Tuất",
        "Dần · Mão · Thìn",
        "Hợi · Tý · Sửu",
        "Tý · Sửu · Dần",
        "Sửu · Dần · Mão",
    ):
        assert req in shl, req
