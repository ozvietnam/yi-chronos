"""Kiểm thử Wave 187: Nạn Kinh Bản Nghĩa (2Q · 81 Nạn · 11 phân mục) & Đồ Thư Biên Q.122–123."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog

_ROOT = Path(__file__).resolve().parent.parent

_CJK_RE = re.compile(
    r"[\u2e80-\u2eff\u2ff0-\u2fff\u3000-\u303f\u31c0-\u31ef\u3400-\u4dbf"
    r"\u4e00-\u9fff\uf900-\ufaff\U00020000-\U000323af\uac00-\ud7af"
    r"\ue000-\uf8ff\U000f0000-\U0010ffff]"
)
_ENGLISH_LEAK_RE = re.compile(
    r"\b(?:Summary|Chapter|Conclusion|Introduction|Overview|The|And|For|From|With|Six|Five|Four|Seven|Eight|Nine|Foot|Hand|Page|TODO|FIXME|vs|mod)\b"
)
_BAD_PAGE_END_RE = re.compile(r"(?:\*\s*\*+|:\*\*|:\s*|,\s*)$")
_CAMPBELL_RE = re.compile(r"\b(?:campbell|your-days|balliett|cheiro)\b", re.I)
_DEV_LEAK_RE = re.compile(r"\b(?:SKchar2?|SKQS_?\w*|PUA|OCR|MediaWiki|pageid|wikisource|PUBLIC-DOMAIN)\b", re.I)
_MF_DEV_LEAK_RE = re.compile(r"\b(?:SKchar2?|SKQS_?\w*|PUA|OCR|MediaWiki|pageid|wikisource)\b", re.I)
_SAFETY_RE = re.compile(
    r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|tự hủy|tự huỷ|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống)(?!\w)",
    re.I,
)
_FIN_MED_LEAK_RE = re.compile(r"(?:giao[- ]?dich|mua[- ]?ban|tai[- ]?chinh|y[- ]?te[- ]?thay[- ]?the)", re.I)
_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
_STEM_IDX = {s: i for i, s in enumerate(_STEMS)}
_BRANCH_IDX = {b: i for i, b in enumerate(_BRANCHES)}
_HOAGIAP_RE = re.compile(r"\b(" + "|".join(_STEMS) + r")\s+(" + "|".join(_BRANCHES) + r")\b")

_EXPECTED_W187: dict[str, tuple[str, str, str, int]] = {
    "kinh-dich-nan-kinh-ban-nghia-hoat-tho-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        "dong_y_van_khi",
        10,
    ),
    "lich-do-thu-bien-hinh-tao-luat-toan-q122-123-pd": (
        "lich_phong_thuy",
        "phong_thuy",
        "phong_thuy",
        10,
    ),
}


def test_w187_pd_nanjing_and_tsb122_123() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W187.items():
        assert bid in books, bid
        b = books[bid]
        assert b["subject_id"] == expected_subj, (bid, b["subject_id"])
        assert b["public_domain"] is True, bid
        assert b["source_license_spdx"] == "PUBLIC-DOMAIN", bid
        assert b["maturity_rung"] == "NAC_4_XUAT_BAN", bid
        assert b["is_reference_stub"] is False, bid

        manifest_path = _ROOT / "data" / "restored_books" / bid / "manifest.json"
        md_path = _ROOT / "data" / "restored_books" / bid / "content.md"
        mf_text = manifest_path.read_text(encoding="utf-8")
        manifest = json.loads(mf_text)
        assert not _CJK_RE.search(mf_text), (bid, _CJK_RE.findall(mf_text)[:5])
        assert _MF_DEV_LEAK_RE.search(mf_text) is None, bid
        assert "PUBLIC-DOMAIN" not in manifest.get("notes_vi", ""), bid
        assert "PUBLIC-DOMAIN" not in manifest.get("title_vi", ""), bid
        assert _SAFETY_RE.search(mf_text) is None, bid
        assert _FIN_MED_LEAK_RE.search(mf_text) is None, bid
        assert "\u25a1" not in mf_text, bid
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
        assert not _ENGLISH_LEAK_RE.search(md_text), (bid, _ENGLISH_LEAK_RE.findall(md_text)[:5])
        assert not _CAMPBELL_RE.search(md_text), bid
        assert _DEV_LEAK_RE.search(md_text) is None, bid
        assert _SAFETY_RE.search(md_text) is None, bid
        assert _FIN_MED_LEAK_RE.search(md_text) is None, bid
        assert "\u25a1" not in md_text, bid
        assert "?" not in md_text, bid
        assert '"' not in md_text, bid
        assert "\u2026" not in md_text, bid
        assert "..." not in md_text, bid
        assert ".." not in md_text, bid

        page_nums = [int(m) for m in re.findall(r"^<!--\s*page\s+(\d+)\s*-->$", md_text, re.M)]
        assert page_nums == list(range(1, expected_pages + 1)), (bid, page_nums)

        lex = unified_catalog.match_lexicon_4cot_for_book(bid, md_text)
        assert len(lex.get("terms", [])) >= 1, (bid, lex)

        seen_hdrs: dict[str, int] = {}
        for lno, ln in enumerate(md_text.splitlines(), 1):
            assert "`" not in ln, (bid, lno, ln)
            assert ln.count("(") == ln.count(")"), (bid, lno, ln)
            assert ln.count("**") % 2 == 0, (bid, lno, ln)
            assert "***" not in ln, (bid, lno, ln)
            assert all("*" not in seg for seg in ln.split("**")[1::2]), (bid, lno, ln)
            in_b = in_i = False
            ci = 0
            while ci < len(ln):
                if ln.startswith("**", ci):
                    assert not in_i, (bid, lno, "BOLD_INSIDE_ITALIC", ln)
                    in_b = not in_b
                    ci += 2
                elif ln[ci] == "*":
                    assert not in_b, (bid, lno, "ITALIC_INSIDE_BOLD", ln)
                    in_i = not in_i
                    ci += 1
                else:
                    ci += 1
            assert not in_b and not in_i, (bid, lno, ln)
            assert re.sub(r"^\*\s+", "", ln).replace("**", "").count("*") % 2 == 0, (bid, lno, ln)
            assert not re.match(r"^\s*\*\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s+[-*]\s+", ln), (bid, lno, ln)
            assert not re.match(r"^\s*\d+\.\s+", ln), (bid, lno, ln)
            assert not re.match(r"^Quyển\s+\d+", ln.strip()), (bid, lno, ln)
            assert not re.match(r"^#{1,6}\s+.*\*", ln), (bid, lno, ln)
            if "<!--" not in ln:
                assert "->" not in ln, (bid, lno, ln)
            s = ln.strip()
            if s.startswith("#"):
                assert s not in seen_hdrs, (bid, lno, seen_hdrs[s], s)
                seen_hdrs[s] = lno
            for m_hg in _HOAGIAP_RE.finditer(ln):
                si, bi = _STEM_IDX[m_hg.group(1)], _BRANCH_IDX[m_hg.group(2)]
                assert (si % 2) == (bi % 2), (bid, lno, m_hg.group(0))

        r_content = client.get(f"/api/library/restored-books/{bid}/content")
        assert r_content.status_code == 200, (bid, r_content.status_code)
        payload = r_content.json()
        assert payload["status"] == "ok", (bid, payload)
        assert len(payload.get("content_md", "")) > 10_000, bid
        for seg in md_text.split("<!-- page ")[1:]:
            pno = int(seg.split(" -->", 1)[0])
            body = seg.split(" -->", 1)[1].rsplit("\n---", 1)[0].strip()
            assert body, (bid, pno)
            last_ln = body.splitlines()[-1].strip()
            assert not last_ln.startswith("#"), (bid, pno, last_ln)
            assert not _BAD_PAGE_END_RE.search(last_ln), (bid, pno, last_ln)

        emph = restored_books._apply_emphasis_linear(md_text)
        assert "*" not in emph, bid
        html = restored_books._markdown_to_safe_pdf_html(manifest["title_vi"], "", md_text)
        assert not any(t in html for t in ("<em></em>", "<strong></strong>", "<p></p>")), bid
        r_pdf = client.get(f"/api/library/restored-books/{bid}/export-pdf")
        assert r_pdf.status_code == 200, (bid, r_pdf.text)
        assert r_pdf.headers.get("content-type", "").startswith("application/pdf"), bid
        assert r_pdf.content.startswith(b"%PDF-"), bid
        try:
            import fitz  # type: ignore[import-not-found]
        except Exception:
            fitz = None
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            try:
                assert doc.page_count >= expected_pages, (bid, doc.page_count)
                for pno, p in enumerate(doc):
                    pt = p.get_text()
                    assert not _CJK_RE.search(pt), (bid, pno + 1, _CJK_RE.findall(pt)[:5])
                    assert "#### " not in pt, (bid, pno + 1)
                    assert "*" not in pt, (bid, pno + 1)
                    for lnk in p.get_links():
                        assert not str(lnk.get("uri") or "").startswith("file://"), (bid, pno + 1)
            finally:
                doc.close()


def test_w187_domain_accuracy_and_negative_checks() -> None:
    nj = (
        _ROOT / "data" / "restored_books" / "kinh-dich-nan-kinh-ban-nghia-hoat-tho-pd" / "content.md"
    ).read_text(encoding="utf-8")
    nj_mf = json.loads(
        (_ROOT / "data" / "restored_books" / "kinh-dich-nan-kinh-ban-nghia-hoat-tho-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    for req in (
        "Hoạt Thọ",
        "Bá Nhân",
        "Anh Ninh Sinh",
        "Càn Long năm thứ 46 tháng 10",
        "Vương Cư Trung",
        "Cao Động Dương",
        "42.954",
        "42.808",
        "42.799",
        "9 ô khuyết chữ",
        "42 thẻ",
        "2959",
        "3392",
        "2686",
        "3001",
        "Lưu Ôn Thư",
        "Ngũ Vận Lục Khí",
        "13.500",
        "810 trượng",
        "16 trượng 2 thước",
        "Thất Xung Môn",
        "Bát Hội Huyệt",
        "Tả Nam Phương",
        "Bổ Bắc Phương",
        "Thất Truyền",
        "Gián Tạng",
        "70 Nạn",
        "30A47",
        "0 ký tự vùng riêng",
    ):
        assert req in nj, f"Missing marker in Nạn Kinh Bản Nghĩa: {req}"

    for bad_nj in (
        "Kỷ Vân",
        "Trương Thọ",
        "Trương Tán",
        "11688",
        "〈",
        "học trực tiếp Lý Đông Viên ở Giang Nam",
    ):
        assert bad_nj not in nj, f"Unexpected marker in Nạn Kinh: {bad_nj}"
    assert "Lục Tích Hùng" in nj
    assert "42.954" in nj_mf.get("notes_vi", "")
    assert "Càn Long 46" in nj_mf.get("notes_vi", "")

    tsb = (
        _ROOT
        / "data"
        / "restored_books"
        / "lich-do-thu-bien-hinh-tao-luat-toan-q122-123-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    tsb_mf = json.loads(
        (
            _ROOT
            / "data"
            / "restored_books"
            / "lich-do-thu-bien-hinh-tao-luat-toan-q122-123-pd"
            / "manifest.json"
        ).read_text(encoding="utf-8")
    )
    for req in (
        "Chương Hoàng",
        "35.205",
        "33.840",
        "33.837",
        "0 ô khuyết chữ",
        "Quán Tác",
        "Quán Thành",
        "Hoằng Trị 14",
        "460",
        "Tống Liêm",
        "Lưu Duy Khiêm",
        "Đường Âm Quyết Sự",
        "Tiền Nhược Thủy",
        "Từ Hữu Công",
        "Bao Hiếu Túc",
        "Trình Thuần Công",
        "Giao Châu",
        "3001",
        "3183",
        "2912",
        "3951",
        "Thẻ loại 2 — 0824",
    ):
        assert req in tsb, f"Missing marker in Đồ Thư Biên Q.122–123: {req}"
    for bad_tsb in (
        "269313",
        "773134",
        "269316",
        "773137",
        "mã trang",
        "mã bản",
        "Khu mục",
        "Khu Mục",
        "Hầu tước Tiết Huống",
        "Vô Khâu",
        "Thần Long",
        "Q.122 dòng 138",
        "Q.122 dòng 169",
    ):
        assert bad_tsb not in tsb, f"Unexpected marker in Đồ Thư Biên Q.122–123: {bad_tsb}"
    assert "35.205" in tsb_mf.get("notes_vi", "")

    client = TestClient(app)
    r_missing = client.get("/api/library/restored-books/khong-ton-tai-w187-pd/content")
    assert r_missing.status_code in (200, 400, 404, 422)
    if r_missing.status_code == 200:
        assert r_missing.json().get("status") == "not_found"
    r_bad_page = client.get("/api/library/restored-books/kinh-dich-nan-kinh-ban-nghia-hoat-tho-pd/content?page=99")
    assert r_bad_page.status_code in (200, 400, 404, 422)
    if r_bad_page.status_code == 200:
        assert r_bad_page.json().get("status") == "not_found"
