"""Wave 50 — Hoanh Cu Dich Thuyet 3Q & Tu Ha Dich Truyen 11Q (SKQS Vol 7-8)."""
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
    r"|\bpytest\b|<think>|</think>|SKchar|MediaWiki|\bOCR\b|wikisource|pageid|hengqu_|zixia_",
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

_EXPECTED_W50 = {
    "kinh-dich-hoanh-cu-dich-thuyet-truong-tai-pd": ("kinh_dich", "dich_hoc", "chu_dich", 10),
    "kinh-dich-tu-ha-dich-truyen-skqs-pd": ("kinh_dich", "dich_hoc", "chu_dich", 10),
}


def test_w50_pd_hengqu_and_zixia() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W50.items():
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


def test_w50_domain_accuracy_and_scholarly_notes() -> None:
    hq = (
        _ROOT / "data" / "restored_books" / "kinh-dich-hoanh-cu-dich-thuyet-truong-tai-pd" / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Trương Tải",
        "Lữ Đại Lâm",
        "Hậu bất tỉnh phương",
        "Càn Khôn vô hình",
        "Cốc thần",
        "Sắc dĩ Ly kiến, thanh dĩ Chấn văn, xú dĩ Tốn tri, vị dĩ Khảm đạt",
        "Vô vọng chi tật",
        "muốn vọng động mà không dám vọng",
        "Luy thỉ",
        "Trung Phu Sơ Cửu",
        "Lục Ngũ nhu trung",
        "Lý Đức Dụ",
        "Đông lân chính là hào Thượng Lục",
        "Tây lân chính là hào Lục Tứ",
        "Nhất vật lưỡng thể",
        "tắc thứ 5",
        "Trình Hạo",
        "kỳ công",
        "Từ Điển 4 Cột",
    ):
        assert req in hq, f"Missing marker in HengquYishuo: {req}"
    for bad in ("Doanh thỉ", "Trình Hiệu", "Thần Thoát Ly Khí", "Quẻ *Cửu Nhị* với *Lục Tứ*"):
        assert bad not in hq, f"Stale erroneous marker in HengquYishuo: {bad}"

    zx = (_ROOT / "data" / "restored_books" / "kinh-dich-tu-ha-dich-truyen-skqs-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Bốc Tử Hạ",
        "ngụy trung sinh ngụy",
        "Tuân Húc",
        "Truyền Dịch Đường Ký",
        "Trương Hồ",
        "Chu Di Tôn",
        "Tiết Ngu",
        "Cổ Cửu Nhị",
        "Lục Tứ *Hổ thị đam đam",
        "Lão phu đắc kỳ nữ thê",
        "Lục Tứ *Tôn tửu quỹ nhị",
        "Phu Tử Chế Nghĩa",
        "Phụ nhân trinh cát",
        "Dĩ nhật nãi phu",
        "Đỉnh hoàng nhĩ kim lợi trinh",
        "bả năng lý",
        "chi mệ",
        "Hoán kỳ cung vô hối",
        "Hoán vương cư vô cữu",
        "Nguyên bản khuyết truyện",
        "Ích Lục Tứ",
        "Lữ Cửu Tam",
        "Tản Trai 3 ngày",
        "Lâm đại Khôn chi Nhị",
        "28 cặp đối lập biện chứng",
        "Đại Quá điên",
        "Tổn là gốc của Thịnh, Ích là mầm của Suy",
        "Từ Điển 4 Cột",
    ):
        assert req in zx, f"Missing marker in ZixiaYizhuan: {req}"
    for bad in (
        "Tuân Úc",
        "Truyện Dịch Đường Ký",
        "Cổ Lục Nhị",
        "Lão phụ đắc kỳ nữ thê",
        "Cửu Tứ *Tôn tửu quỹ nhị",
        "Phụ Tử Chế Nghĩa",
        "Phu nhân trinh cát",
        "Kỷ nhật nãi phu",
        "Hoán kỳ cung vô cữu",
        "32 cặp đối lập",
        "Đại Quá đảnh",
    ):
        assert bad not in zx, f"Stale erroneous marker in ZixiaYizhuan: {bad}"
