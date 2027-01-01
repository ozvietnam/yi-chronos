# -*- coding: utf-8 -*-
"""Kiểm thử Wave 20: Thái Ất Bí Thư Toàn Tập (Tống Vương Tá) & Hà Lạc Tinh Uẩn Quyển 1–2 (Thanh Giang Vĩnh)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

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
_SAFETY_RE = re.compile(
    r"(?<!\w)(?:tự sát|tự tử|tự hại|tự vẫn|tự ải|tự hủy|tự huỷ|gieo mình|đầu sông|nhảy sông|trầm hà|chán sống)(?!\w)",
    re.IGNORECASE,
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

_EXPECTED_W20 = {
    "ky-mon-thai-at-bi-thu-vuong-ta-pd": ("ky_mon_thai_at", "thai_at", 10),
    "ha-lac-giang-vinh-tinh-uan-pd": ("ha_lac_hoang_cuc", "ha_lac", 10),
}


def test_w20_pd_taiyi_and_heluo() -> None:
    client = TestClient(app)
    books = {b["book_id"]: b for b in restored_books.list_books()}

    for bid, (expected_subj, expected_school, expected_pages) in _EXPECTED_W20.items():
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


def test_w20_domain_accuracy_and_classical_variants() -> None:
    ty = (
        _ROOT
        / "data"
        / "restored_books"
        / "ky-mon-thai-at-bi-thu-vuong-ta-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "10.155.505 toán",
        "1.938.145 toán",
        "số dư đúng bằng 265",
        "Canh Tý Nguyên Cục thứ 49",
        "Hoằng Trị nguyên niên Mậu Thân",
        "213 sách",
        "Gia Tĩnh Giáp Tý",
        "Vạn Lịch Kỷ Mão",
        "Đinh Sửu",
        "Khuyết Cục 60",
        "Thiên Thuận năm thứ 5",
        "Văn Xương lâm Đại Uy",
        "Càn — Âm Đức",
        "24 năm một chu kỳ",
        "Trường Hưng nguyên niên Canh Dần",
        "Thiên Hy tứ niên Canh Thân",
        "91 năm",
        "Chí Chính Tân Mão",
        "29 điều điềm lạ",
        "Ngũ Trận & Ngũ Kỳ",
    ):
        assert req in ty, req

    hl = (
        _ROOT
        / "data"
        / "restored_books"
        / "ha-lac-giang-vinh-tinh-uan-pd"
        / "content.md"
    ).read_text(encoding="utf-8")
    for req in (
        "Lư Văn Thiệu",
        "Kim Sĩ Tùng",
        "Tào Văn Thực",
        "Giang Vĩnh Tự Tự",
        "Phương Xương Cảo",
        "Càn Long thứ 40 Ất Mùi 1775",
        "Dịch tiền hữu Dịch",
        "Bính – Ất bằng 10",
        "Càn 9 · Đoài 4 · Ly 3 · Chấn 8 · Tốn 2 · Khảm 7 · Cấn 6 · Khôn 1",
        "Tổ Xung Chi",
        "Triệu Nhữ Môi",
        "Ám dụng số 7",
        "Ngũ Thanh",
        "đi theo Số Tiên Thiên",
        "Bát Quái Tương Thác",
        "Đế xuất hồ Chấn",
        "Liên Sơn",
        "Quy Tàng",
        "Hạng An Thế",
        "Giáp Tế",
        "Thủy có 1",
        "Thủy 1 Hỏa 1 Mộc 2 Kim 2 Thổ 2",
        "cơ 7 nhi ngẫu 2",
    ):
        assert req in hl, req
