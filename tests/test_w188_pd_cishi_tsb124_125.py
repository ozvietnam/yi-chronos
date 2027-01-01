"""Kiểm thử Wave 188: Thử Sự Nan Tri (2Q, Tự, Đề Yếu) & Đồ Thư Biên Q.124–125."""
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

_EXPECTED_W188: dict[str, tuple[str, str, str, int]] = {
    "kinh-dich-thu-su-nan-tri-vuong-hao-co-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        "dong_y_van_khi",
        10,
    ),
    "lich-do-thu-bien-cong-tao-thuy-loi-xa-che-q124-125-pd": (
        "lich_phong_thuy",
        "phong_thuy",
        "phong_thuy",
        10,
    ),
}


def test_w188_pd_cishi_and_tsb124_125() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W188.items():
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
            assert not body.splitlines()[-1].strip().startswith("#"), (bid, pno)
            last_ln = body.splitlines()[-1].strip()
            assert not re.search(r"(?:\*\s*\*+|:\*\*|:\s*|,\s*)$", last_ln), (bid, pno, last_ln)

        seen_hdrs: set[str] = set()
        for lno, ln in enumerate(md_text.splitlines(), 1):
            m_hdr = re.match(r"^(#{1,3})\s+(.+)$", ln)
            if m_hdr:
                h_key = m_hdr.group(2).strip()
                assert h_key not in seen_hdrs, (bid, lno, f"duplicate_header:{h_key}")
                seen_hdrs.add(h_key)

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
        except ImportError:
            fitz = None
        if fitz is not None:
            doc = fitz.open(stream=r_pdf.content, filetype="pdf")
            try:
                assert doc.page_count >= 1, (bid, doc.page_count)
                for pi in range(doc.page_count):
                    assert doc.load_page(pi).get_text().strip(), (bid, pi)
            finally:
                doc.close()


def test_w188_domain_accuracy_and_negative_checks() -> None:
    cs = (
        _ROOT / "data" / "restored_books" / "kinh-dich-thu-su-nan-tri-vuong-hao-co-pd" / "content.md"
    ).read_text(encoding="utf-8")
    cs_mf = json.loads(
        (_ROOT / "data" / "restored_books" / "kinh-dich-thu-su-nan-tri-vuong-hao-co-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    for req in (
        "Vương Hảo Cổ",
        "Hải Tàng",
        "Chí Đại nguyên niên 1308",
        "Càn Long 45",
        "Lý Cảo",
        "Tôn Nhất Khuê",
        "28.666",
        "27.763",
        "27.751",
        "4 ô khuyết",
        "8 dấu tròn",
        "54 thẻ",
        "2959",
        "3516",
        "3951",
        "3392",
        "14 Âm",
        "16 Lạc Mạch",
        "Hư Lý",
        "13 Tạng Phủ",
        "Cửu Vị Khương Hoạt Thang",
        "Trương Nguyên Tố",
        "Lưỡng Cảm Tà",
        "Bình Đán Triều Nhiệt",
        "Nhật Bô Triều Nhiệt",
        "Thiên Nguyên Đồ",
        "Địa Nguyên Đồ",
        "Nhân Nguyên Lệ",
        "Đại Tiếp Kinh",
        "Nạp Giáp",
        "Viên Minh Cao",
        "0 ký tự vùng riêng",
    ):
        assert req in cs, f"Missing marker in Thử Sự Nan Tri: {req}"

    for bad_cs in (
        "〈",
        "Đông Viên sáng tác trọn vẹn",
        "Mạng Cảo",
        "Lô Thị Cương",
    ):
        assert bad_cs not in cs, f"Unexpected marker in Thử Sự Nan Tri: {bad_cs}"
    assert "28.666" in cs_mf.get("notes_vi", "")
    assert "Chí Đại" in cs_mf.get("notes_vi", "")

    tsb = (
        _ROOT
        / "data"
        / "restored_books"
        / "lich-do-thu-bien-cong-tao-thuy-loi-xa-che-q124-125-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    tsb_mf = json.loads(
        (
            _ROOT
            / "data"
            / "restored_books"
            / "lich-do-thu-bien-cong-tao-thuy-loi-xa-che-q124-125-pd"
            / "manifest.json"
        ).read_text(encoding="utf-8")
    )
    for req in (
        "Chương Hoàng",
        "31.198",
        "30.782",
        "30.765",
        "0 ô khuyết",
        "13 Quẻ Chế Khí",
        "Dương Thành Trai",
        "Thổ Tư Không",
        "Doanh Thất",
        "Thổ Khuê",
        "1 thước 5 tấc",
        "Úng Thành",
        "Nê Phôi",
        "Tần Chiêu Vương",
        "Hoạt Áp",
        "Quát Bản",
        "Lưu Thiên Hòa",
        "Từ Hữu Trinh",
        "Ngô Tùng Giang",
        "Từ Trinh Minh",
        "Hà Thừa Củ",
        "Lưu Yến",
        "11.775",
        "Như Ý Xa",
        "2959",
        "3951",
        "2753",
        "0 ký tự vùng riêng",
    ):
        assert req in tsb, f"Missing marker in Đồ Thư Biên Q.124-125: {req}"

    for bad_tsb in (
        "Triệu Tương Vương",
        "2 ô khuyết",
        "〈",
        "Vạn Lịch năm 40 xuất xưởng",
        "sớ Tiền Phú",
        "Tề Trạch Trung Đồ Đại",
        "Tam Thạch Khai Cừ",
        "Sách Lược 7 Không",
        "Lục Bật",
        "Trịnh Tiêu",
        "chu vi 15.000 dặm",
    ):
        assert bad_tsb not in tsb, f"Unexpected marker in Đồ Thư Biên Q.124-125: {bad_tsb}"
    assert "31.198" in tsb_mf.get("notes_vi", "")
    assert "Lục Bí" in tsb
    assert "Trịnh Tiều" in tsb
    assert "Sách Lược 5 Không" in tsb

    client = TestClient(app)
    r_missing = client.get("/api/library/restored-books/khong-ton-tai-w188-pd/content")
    assert r_missing.status_code == 200
    assert r_missing.json().get("status") == "not_found"

    r_bad_page = client.get("/api/library/restored-books/kinh-dich-thu-su-nan-tri-vuong-hao-co-pd/content?page=99")
    assert r_bad_page.status_code == 200
    assert r_bad_page.json().get("status") == "not_found"
