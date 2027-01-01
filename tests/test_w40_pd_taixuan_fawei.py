"""Wave 40 — Thai Huyen Ban Chi (9Q, Diep Tu Ky) & Phat Vi Luan (1Q, Thai Nguyen Dinh)."""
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

_EXPECTED_W40 = {
    "ha-lac-thai-huyen-ban-chi-diep-tu-ky-pd": ("ha_lac_hoang_cuc", "ha_lac", "ha_lac", 10),
    "phong-thuy-phat-vi-luan-thai-nguyen-dinh-pd": ("lich_phong_thuy", "phong_thuy", "phong_thuy", 10),
}


def test_w40_pd_taixuan_and_fawei() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_tag, expected_pages) in _EXPECTED_W40.items():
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
        assert not _ENGLISH_LEAK_RE.search(md_text), (bid, _ENGLISH_LEAK_RE.findall(md_text)[:5])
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


def test_w40_domain_accuracy_and_scholarly_notes() -> None:
    tx = (_ROOT / "data" / "restored_books" / "ha-lac-thai-huyen-ban-chi-diep-tu-ky-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Thái Huyền Bản Chỉ",
        "Diệp Tử Kỳ",
        "1368",
        "Dương Hùng",
        "Tư Mã Quang",
        "Triều Thuyết Chi",
        "729 Tán",
        "26.244",
        "36 cọng",
        "Hư Tam",
        "Kỳ · Doanh",
        "Bát Điều Vị Thông",
        "Dĩ tam số chi",
        "(Vị trí Thủ - 1) nhân 9 + Vị trí Tán",
        "Tống Trung – Lục Tích",
        "Vương Bàng và Lâm Hy Dật",
        "Chu Hy",
        "nhân ba thành 9 bậc",
        "Hồn Khí Quy Thiên",
        "Cơ Thiện Ác",
        "Hiên–Nhàn",
        "Tự Quái Chu Dịch",
        "Từ Điển 4 Cột",
    ):
        assert req in tx, f"Missing marker in TaixuanBenzhi: {req}"
    for bad_tx in (
        "rút hết số chẵn",
        "nhân 9 trừ 2 chia đôi",
        "Vương Bảng",
        "Thất Khí Quy Thiên",
        "Kỷ Thiện Ác",
        "tự tự Chu Dịch",
        "Châu, Hàm, Đề",
        "sách Phụ Quảng",
        "ba bó đã xé",
    ):
        assert bad_tx not in tx, f"Stale regression in TaixuanBenzhi: {bad_tx}"

    fw = (_ROOT / "data" / "restored_books" / "phong-thuy-phat-vi-luan-thai-nguyen-dinh-pd" / "content.md").read_text(
        encoding="utf-8"
    )
    for req in (
        "Phát Vi Luận",
        "Thái Nguyên Định",
        "Thái Mục Đường",
        "14 lệ",
        "16 thiên",
        "Thủy bản động dục kỳ tĩnh",
        "Khẩu Tiêm",
        "Khẩu Viên",
        "Âm Tỏa Dương Quan",
        "Dương Tỏa Âm Quan",
        "Tam Phân Tam Hợp",
        "Bốn Cặp Đối Chiếu Nhanh Phù – Trầm",
        "nghiên xuy sửu hảo",
        "Tăng Văn Địch",
        "Nguyên Cảm Ứng",
        "Âm Địa Hảo Bất Như Tâm Địa Hảo",
        "Từ Điển 4 Cột",
    ):
        assert req in fw, f"Missing marker in Faweilun: {req}"
    for bad_fw in (
        "Năm Cặp Đối Chiếu",
        "Tằng Văn Xuyên",
        "nghiên si sửu hảo",
        "tâm bất thiện thì có gặp minh sư cũng vô ích",
        "lưu ý bản Tứ Khố ghi thiếu câu chốt cuối đoạn so với bản Địa Lý Đại Toàn",
    ):
        assert bad_fw not in fw, f"Stale regression in Faweilun: {bad_fw}"
