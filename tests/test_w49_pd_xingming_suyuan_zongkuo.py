"""Wave 49 — Xingming Zongkuo 3Q & Xingming Suyuan 5Q (SKQS 809)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog

_ROOT = Path(__file__).resolve().parent.parent
_CJK_RE = re.compile(
    r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uac00-\ud7af\ue000-\uf8ff\U00020000-\U0003134a\U0001d300-\U0001d35f]"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|wikisource|pageid|zongkuo_|suyuan_",
    re.IGNORECASE,
)
_MEDIAWIKI_RE = re.compile(r"\{\||\|\}|\|-|\|\||\{\{|\}\}")
_ENGLISH_LEAK_RE = re.compile(r"\b(?:Six|Five|Four|Seven|Eight|Nine|Foot|Hand|Chapter|Page|TODO|FIXME|vs|mod)\b")
_SAFETY_RE = re.compile(
    r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|tự hủy|tự huỷ|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống)(?!\w)",
    re.IGNORECASE,
)
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*+|:\*\*|:\s*|,\s*)$")

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b")

_EXPECTED_W49 = {
    "tu-vi-tinh-menh-tong-quat-gia-luat-thuan-pd": ("tu_vi", "tu_vi", "tu_vi", 10),
    "tu-vi-tinh-menh-to-nguyen-trinh-hy-thanh-pd": ("tu_vi", "tu_vi", "tu_vi", 10),
}


def test_w49_pd_xingming_zongkuo_and_suyuan() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W49.items():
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
        assert md_text.endswith("\n"), bid
        assert not _CJK_RE.search(md_text), (bid, _CJK_RE.findall(md_text)[:5])
        assert not _ENGLISH_LEAK_RE.search(md_text), (bid, _ENGLISH_LEAK_RE.findall(md_text)[:5])
        assert not _ENGLISH_LEAK_RE.search(manifest.get("notes_vi", "")), bid
        assert not _CAMPBELL_RE.search(md_text), bid
        assert _DEV_LEAK_RE.search(md_text) is None, bid
        assert _MEDIAWIKI_RE.search(md_text) is None, bid
        assert _SAFETY_RE.search(md_text) is None, bid
        assert "?" not in md_text, bid
        assert '"' not in md_text, bid
        assert "\u2026" not in md_text, bid
        assert "..." not in md_text, bid
        assert ".." not in md_text, bid
        assert "  " not in md_text, bid

        markers = [int(m) for m in re.findall(r"<!-- page (\d+) -->", md_text)]
        assert markers == list(range(1, expected_pages + 1)), (bid, markers)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            assert "`" not in ln, (bid, lno, ln)
            assert ln.count("(") == ln.count(")"), (bid, lno, ln)
            assert ln.count("**") % 2 == 0, (bid, lno, ln)
            assert "***" not in ln, (bid, lno, ln)
            assert re.sub(r"^\*\s+", "", ln).replace("**", "").count("*") % 2 == 0, (bid, lno, ln)
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s*\d+\.\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert not re.match(r"^#{1,6}\s+.*\*", ln), (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            assert not re.search(r"\*\([^)\n]*\*\*", ln), (bid, lno, ln)
            assert not re.search(r"\*\([^)]*\*[^)]*\*[^)]*\)\*", ln), (bid, lno, ln)
            assert not (not ln.strip().startswith("<!--") and "->" in ln), (bid, lno, ln)
            assert not (ln.startswith("|") and not ln.rstrip().endswith("|")), (bid, lno, ln)
            assert not ln.startswith("#### "), (bid, lno, ln)
            s_no_bold = re.sub(r"\*\*[^*\n]+?\*\*", "", ln)
            s_strip = re.sub(r"(?<!\*)\*([^*\n]+?)\*(?!\*)", "", s_no_bold)
            assert "*" not in s_strip, (bid, lno, ln)
            for m_hg in _HOAGIAP_RE.finditer(ln):
                si, bi = _STEM_IDX[m_hg.group(1)], _BRANCH_IDX[m_hg.group(2)]
                assert (si % 2) == (bi % 2), (bid, lno, m_hg.group(0))
            s = ln.strip()
            if s.startswith("#"):
                assert s not in seen_hdrs, (bid, lno, seen_hdrs[s], s)
                seen_hdrs[s] = lno

        chunks = re.split(r"<!-- page \d+ -->", md_text)
        assert len(chunks) == expected_pages + 1, bid
        assert not chunks[0].strip(), bid
        for pno in range(1, expected_pages + 1):
            pbody = chunks[pno].strip()
            assert pbody, (bid, pno)
            if pno < expected_pages:
                assert pbody.endswith("---"), (bid, pno, pbody[-40:])
                before_hr = [x.strip() for x in pbody[:-3].strip().splitlines() if x.strip()]
                last_line = before_hr[-1] if before_hr else ""
                assert not _BAD_PAGE_END_RE.search(last_line), (bid, pno, last_line)

        r_pages = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_pages.status_code == 200, (bid, r_pages.text)
        assert r_pages.json().get("content_md") == md_text, bid

        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, (bid, r_pdf.text)
        assert r_pdf.headers.get("content-type", "").startswith("application/pdf"), bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        try:
            import fitz  # PyMuPDF
        except Exception:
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
                        assert not str(lnk.get("uri") or "").startswith("file://"), (bid, pno + 1)
                    for f in p.get_fonts():
                        assert "LastResort" not in str(f[3]), (bid, pno + 1, f[3])
            finally:
                doc.close()


def test_w49_domain_accuracy_and_scholarly_notes() -> None:
    zq = (_ROOT / "data" / "restored_books" / "tu-vi-tinh-menh-tong-quat-gia-luat-thuan-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Gia Luật Thuần",
        "Quốc Sư Cao Ly",
        "Vĩnh Lạc Đại Điển",
        "1 Thái Dương · 5 Thái Âm · 6 Mộc · 6 Thổ · 6 Thủy · 2 Hỏa · 2 Kim",
        "Đồng cung thiên lý",
        "Thái Âm Cửu Hành",
        "Thổ Hãm Sơn Băng",
        "Liễu Chi Lạc Căn",
        "Trường Giang Hạo Đãng",
        "Lạn Phủ Tú Châm",
        "Chước Hỏa Đại Minh",
        "Động Nguyên Kinh",
        "Hạn tịnh chư sát",
        "Nhất Tinh Triều Hậu",
        "Chẩn Thủy (8° Thìn)",
        "Án nguyên bản khuyết Tý cung",
        "Nhàn cung",
        "sinh giờ Tý lúc Mặt Trời đóng tại Giác 0 độ",
        "15 độ",
        "Từ Điển 4 Cột",
    ):
        assert req in zq, f"Missing marker in XingmingZongkuo: {req}"
    for bad_zq in ("Hạn tinh chư sát", "Chủy – Bích – Chẩn* ở Tỵ", "thiêu Thủy mệnh", "Tử Sĩ / Mệnh", "Hạn cung nhàn cực"):
        assert bad_zq not in zq, f"Forbidden regression in XingmingZongkuo: {bad_zq}"

    sy = (_ROOT / "data" / "restored_books" / "tu-vi-tinh-menh-to-nguyen-trinh-hy-thanh-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Tinh Mệnh Tố Nguyên",
        "Trịnh Hy Thành",
        "Đỗ Mục",
        "Vương Sung",
        "Hàn Dũ",
        "Chính Khí Quả Lão",
        "Hóa Khí Thiên Quan",
        "Tỉnh 25°",
        "Trú Sinh",
        "Nhân Bàn",
        "Huyết Nhận",
        "Triền Tiết Cư Sân",
        "Cầm Đường Nội Ngoại Đài",
        "Cung chủ du nhân gia",
        "72 ngày",
        "Chân Ca La",
        "A Tăng Kỳ",
        "Tam Dương Khai Thái",
        "Quan Khôi",
        "Xung · Hình · Áp · Bức",
        "Từ Điển 4 Cột",
    ):
        assert req in sy, f"Missing marker in XingmingSuyuan: {req}"
    for bad_sy in (
        "Chú Sinh",
        "Bàn Nhân",
        "Thổ Cư Sân",
        "Cầm Đài Nội Ngoại",
        "Cung chủ do nhân gia",
        "Tinh 25°",
        "Thủy phiêu Bạch Dương)**",
        "Thủy ở Mão sợ Kim Thủy",
    ):
        assert bad_sy not in sy, f"Forbidden regression in XingmingSuyuan: {bad_sy}"
