"""Kiểm thử Wave 193: Thượng Thư Chú Sớ (Khổng Dĩnh Đạt · 49 phần) & Ngoại Đài Bí Yếu Phương (Vương Đào · 44 phần)."""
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
    r"\b(?:Summary|Chapter|Conclusion|Introduction|Overview|The|And|For|From|With|Six|Five|Four|Seven|Eight|Nine|Foot|Hand|Page|Top|Extension|TODO|FIXME|vs|mod)\b"
)
_CAMPBELL_RE = re.compile(r"\b(?:campbell|your-days|balliett|cheiro)\b", re.I)
_DEV_LEAK_RE = re.compile(
    r"```|agy/|origin/main|\bPR\s*#?\d+|(?:engine|scripts|tests|docs|data|core|api|client)/"
    r"|ADR-\d+|Zero-PII|0-LLM|Zero-Storage|TIER_C|Iron Rule|t_now|PUBLIC-DOMAIN|\bPII\b|EXIT=0"
    r"|\bpytest\b|<think>|</think>|thẻ\s+SK|mã\s+SK|\bSKchar2?\b|SKQS_?\w*|\bPUA\b|\bOCR\b"
    r"|MediaWiki|pageid|wikisource",
    re.I,
)
_MF_DEV_LEAK_RE = re.compile(
    r"\b(?:SKchar2?|SKQS_?\w*|PUA|OCR|MediaWiki|pageid|wikisource)\b|thẻ\s+SK|mã\s+SK",
    re.I,
)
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

_EXPECTED_W193: dict[str, tuple[str, str, str, int]] = {
    "kinh-dich-thuong-thu-chu-so-khong-dinh-dat-pd": (
        "kinh_dich",
        "chu_dich",
        "chu_dich",
        10,
    ),
    "kinh-dich-ngoai-dai-bi-yeu-phuong-vuong-dao-pd": (
        "kinh_dich",
        "dong_y_van_khi",
        "dong_y_van_khi",
        10,
    ),
}


def test_w193_pd_shangshu_and_waitai() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W193.items():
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

        lex = unified_catalog.match_lexicon_4cot_for_book(bid, md_text, school_hint=expected_school)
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
            assert not ln.startswith("#### "), (bid, lno, ln)
            assert not (ln.startswith("|") and not ln.rstrip().endswith("|")), (bid, lno, ln)
            assert not re.search(r"\*\([^)]*\*[^)]*\*[^)]*\)\*", ln), (bid, lno, ln)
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
                assert doc.page_count >= expected_pages, (bid, doc.page_count)
                for pi, page in enumerate(doc):
                    txt = page.get_text()
                    assert txt.strip(), (bid, pi + 1)
                    assert not _CJK_RE.search(txt), (bid, pi + 1, _CJK_RE.findall(txt)[:5])
                    assert "#### " not in txt, (bid, pi + 1)
                    assert "*" not in txt, (bid, pi + 1, [ln for ln in txt.splitlines() if "*" in ln][:3])
                    for lnk in page.get_links():
                        assert not str(lnk.get("uri") or "").startswith("file://"), (bid, pi + 1)
                    for fnt in page.get_fonts():
                        assert "LastResort" not in str(fnt[3]), (bid, pi + 1, fnt[3])
            finally:
                doc.close()


def test_w193_domain_accuracy_and_negative_checks() -> None:
    ss = (
        _ROOT / "data" / "restored_books" / "kinh-dich-thuong-thu-chu-so-khong-dinh-dat-pd" / "content.md"
    ).read_text(encoding="utf-8")
    ss_mf = json.loads(
        (_ROOT / "data" / "restored_books" / "kinh-dich-thuong-thu-chu-so-khong-dinh-dat-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    for req in (
        "Khổng An Quốc",
        "Lục Đức Minh",
        "Khổng Dĩnh Đạt",
        "Tề Triệu Nam",
        "Thần Hạo",
        "49 phần",
        "49.590",
        "423.742",
        "803 B",
        "1.587 C–F",
        "179 lượt",
        "12 ô khuyết",
        "45.472",
        "32.681",
        "26.885",
        "11.669",
        "48.351",
        "39.990",
        "102.989",
        "58.850",
        "6.630",
        "Đông Ngu Di, Nam Giao, phương Tây Muội Cốc, Bắc Sóc Phương",
        "Tiên Vu Vọng Nhân",
        "Cảnh Thọ Xương thời Tuyên Đế",
        "Nhuận Nguyệt",
        "366 ngày",
        "Tuyền Cơ Ngọc Hành",
        "Nhân Tâm Duy Nguy",
        "Đạo Tâm Duy Vi",
        "Vũ Cống",
        "Hồng Phạm Cửu Trù",
        "Thiên nhất sinh Thủy",
        "Kim Đằng",
        "Lữ Hình",
        "3.000",
    ):
        assert req in ss, f"Missing marker in Thượng Thư Chú Sớ: {req}"
    for bad_ss in ("Nhâm Dần", "2.326 B", "Tây Bính Độ", "Tiên Đế", "thẻ SK", "mã SK"):
        assert bad_ss not in ss, bad_ss
    assert "49.590" in ss_mf.get("notes_vi", "")
    assert "803 B" in ss_mf.get("notes_vi", "")

    wt = (
        _ROOT / "data" / "restored_books" / "kinh-dich-ngoai-dai-bi-yeu-phuong-vuong-dao-pd" / "content.md"
    ).read_text(encoding="utf-8")
    wt_mf = json.loads(
        (_ROOT / "data" / "restored_books" / "kinh-dich-ngoai-dai-bi-yeu-phuong-vuong-dao-pd" / "manifest.json").read_text(
            encoding="utf-8"
        )
    )
    for req in (
        "Vương Đào",
        "Lâm Ức",
        "Tôn Triệu",
        "Thiên Bảo",
        "752",
        "44 phần",
        "154.611",
        "655.244",
        "2.738 B",
        "199 C–G",
        "384 lượt",
        "53 mã bản khắc",
        "78 ô",
        "1.104",
        "1.094",
        "Hoa Đà",
        "Thiên Trúc Kinh",
        "Xuất Nhãn Tật Hậu",
        "Thanh Thủy, Xích Thủy, Hoàng Thủy, Bạch Thủy, Hắc Thủy",
        "Thạch Thủy, Lý Thủy, Khí Thủy",
        "3376 Lại tại Q.15 L3919",
        "3587 Đậu Khấu",
        "3183 Bác",
        "4 lượt Thoa",
        "Nhũ Thạch",
        "666 huyệt",
        "Biện Cao Hoang",
    ):
        assert req in wt, f"Missing marker in Ngoại Đài Bí Yếu Phương: {req}"
    wt_low = wt.lower()
    for bad in ("vắt qua lưng bò", "663 huyệt", "2.914 B", "381 lượt", "52 mã", "Thảo Khấu", "thẻ SK", "mã SK", "*Trâm*"):
        assert bad.lower() not in wt_low, bad
    assert "154.611" in wt_mf.get("notes_vi", "")
    assert "666 huyệt" in wt_mf.get("notes_vi", "")
    assert "384 lượt" in wt_mf.get("notes_vi", "")

    client = TestClient(app)
    r_missing = client.get("/api/library/restored-books/khong-ton-tai-w193-pd/content")
    assert r_missing.status_code in (200, 400, 404, 422)
    if r_missing.status_code == 200:
        assert r_missing.json().get("status") == "not_found"
    r_bad_page = client.get("/api/library/restored-books/kinh-dich-ngoai-dai-bi-yeu-phuong-vuong-dao-pd/content?page=99")
    assert r_bad_page.status_code in (200, 400, 404, 422)
    if r_bad_page.status_code == 200:
        assert r_bad_page.json().get("status") == "not_found"
