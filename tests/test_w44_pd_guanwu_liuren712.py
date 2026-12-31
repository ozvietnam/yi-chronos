"""Wave 44 — Quan Vat Ngoai Thien Dien Nghia 9Q (SKQS 804) & Luc Nham Dai Toan Q7-12 (SKQS 808)."""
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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|wikisource|pageid",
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

_EXPECTED_W44 = {
    "ha-lac-quan-vat-ngoai-thien-dien-nghia-pd": ("ha_lac_hoang_cuc", "ha_lac", "ha_lac", 10),
    "ky-mon-luc-nham-dai-toan-quyen-7-12-pd": ("ky_mon_thai_at", "dai_luc_nham", "dai_luc_nham", 10),
}


def test_w44_pd_guanwu_and_liuren712() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W44.items():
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


def test_w44_domain_accuracy_and_scholarly_notes() -> None:
    gw = (_ROOT / "data" / "restored_books" / "ha-lac-quan-vat-ngoai-thien-dien-nghia-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Trương Hành Thành",
        "Vĩnh Lạc Đại Điển",
        "Ngụy Liễu Ông",
        "Đại Hữu",
        "282.110.990.745.600.000.000",
        "9.403.699.691.520.000.000",
        "7,95866 × 10^40",
        "2,652887 × 10^39",
        "44 quẻ = 264 hào",
        "252 ngày",
        "264",
        "Lý Đĩnh Chí",
        "Tuyên Dạ",
        "Tâm Bảo Lạc",
        "Mệnh Môn",
        "7/10",
        "Từ Điển 4 Cột",
    ):
        assert req in gw, f"Missing marker in GuanwuYanyi: {req}"
    assert "944" not in gw
    assert "10^31" not in gw

    lr = (_ROOT / "data" / "restored_books" / "ky-mon-luc-nham-dai-toan-quyen-7-12-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Lục Nhâm Đại Toàn",
        "Tất Pháp Phú",
        "Lăng Phúc Chi",
        "Ngũ Viên",
        "Phạm Lãi",
        "Vu Dâm Khóa",
        "Cửu Xú Khóa",
        "Gián Truyền",
        "Thần Tàng Sát Một",
        "Thập Ác Đại Bại",
        "27 Sơ Độ",
        "Nữ 2° → Nguy 11°",
        "An Nam Vệ",
        "An Nam Trưởng Quan Ty",
        "Từ Điển 4 Cột",
    ):
        assert req in lr, f"Missing marker in LiuRen712: {req}"

    for req in (
        "Tập 804",
        "56 quẻ đảo ngược (= 28 cặp)",
        "36 quẻ đại biểu",
        "bất lụy ư vật",
        "Lạc Hạ Hoành",
        "tinh tú chia 10 phần sáng dùng 7",
        "Mặt Trời chia 12 phần dùng 7",
    ):
        assert req in gw, f"Missing corrected GW marker: {req}"
    assert "Tứ Khố Q.807" not in gw
    assert "56 cặp đảo ngược" not in gw
    assert "vô lụy bởi thực vật" not in gw

    for req in (
        "Tập 808",
        "Can Canh·Tân",
        "Can Nhâm·Quý",
        "lùi 1 Chi, vị trí -1",
        "Thoát Khí",
        "tỉnh Hà Nam",
        "cung Trường Sinh của Nhật Can",
    ):
        assert req in lr, f"Missing corrected LR marker: {req}"
    assert "Tập 804" in json.loads(
        (_ROOT / "data" / "restored_books" / "ha-lac-quan-vat-ngoai-thien-dien-nghia-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )["author"]
    assert "807" not in json.loads(
        (_ROOT / "data" / "restored_books" / "ha-lac-quan-vat-ngoai-thien-dien-nghia-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )["author"]
    assert "Tập 808" in json.loads(
        (_ROOT / "data" / "restored_books" / "ky-mon-luc-nham-dai-toan-quyen-7-12-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )["author"]
    assert "Thân·Dậu gặp Đinh Mã" not in lr
    assert "cách Thái Tuế trước 1 chi" not in lr
    assert "Thoái Khí" not in lr
