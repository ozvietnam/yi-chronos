# -*- coding: utf-8 -*-
"""Verify compiled Bát Tự Thực Chứng compendium PDF v15.0 layout, fonts, links & hygiene (0 *.py / *.json)."""
from __future__ import annotations

import json
import re
from pathlib import Path

try:
    import fitz
except ImportError:  # pragma: no cover - fallback when PyMuPDF is absent in minimal envs
    fitz = None

_ROOT = Path(__file__).resolve().parents[1]

_DEV_LEAK_RE = re.compile(
    r"(?:#(?:460|463|475)\b|Zero-PII|0[\s-]LLM|ADR-\d+|Iron Rules?\s*#|\bCEO\b|"
    r"agy/|report_html\.py|report_pdf\.py|ThanSoPanel\.vue|QuickTasksPanel\.vue|"
    r"overall\.base_rate_note|hệ thống đối soát\s*→\s*hệ thống đối soát|"
    r"bộ dữ liệu kiểm chứng\s*→\s*bộ dữ liệu kiểm chứng|"
    r"Ma trận\s+ma trận tương hợp|chuẩn\s+chuẩn học thuật trích dẫn|"
    r"Viện Bát Tự Thực Chứng\s*·\s*Viện Bát Tự Thực Chứng|"
    r"zero_pii|zero_llm|Bát Tựthap_than|vat_ly_kien_truc\.py|thap_than\.py|"
    r"test_kiem_chung_bat_tu_dot_1[01]\.py|kiem_chung_bat_tu_dot_1[01]\.py|\b2 passed\b)"
)


def test_bat_tu_thuc_chung_pdf_v2_quality_and_hygiene() -> None:
    pdf_path = _ROOT / "data/published/bat-tu-thuc-chung-tong-hop-v15.0.pdf"
    content_md = _ROOT / "data/restored_books/bat-tu-thuc-chung-tong-hop/content.md"
    manifest_path = _ROOT / "data/restored_books/bat-tu-thuc-chung-tong-hop/manifest.json"
    assert pdf_path.is_file(), pdf_path
    assert content_md.is_file(), content_md
    assert manifest_path.is_file(), manifest_path
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest.get("published_pdf") == "data/published/bat-tu-thuc-chung-tong-hop-v15.0.pdf"

    raw = pdf_path.read_bytes()
    assert raw.startswith(b"%PDF-")
    assert b"%%EOF" in raw[-1024:]
    assert len(raw) > 50_000

    md_text = content_md.read_text(encoding="utf-8")
    md_leaks = _DEV_LEAK_RE.findall(md_text)
    assert md_leaks == [], f"Dev leak in content.md: {md_leaks[:10]}"
    assert re.findall(r"[A-Za-z0-9_./-]+\.py\b", md_text) == [], "Còn tên tệp .py trong content.md"
    assert re.findall(r"[A-Za-z0-9_./-]+\.md\b", md_text, flags=re.I) == [], "Còn tên tệp .md trong content.md"

    if fitz is None:
        return

    doc = fitz.open(str(pdf_path))
    assert len(doc) >= 25, len(doc)

    file_uris: list[str] = []
    last_resort_fonts: list[str] = []
    overflows: list[tuple[int, float, float]] = []
    pdf_leaks: list[str] = []
    min_chars = min((len(p.get_text().strip()), i + 1) for i, p in enumerate(doc))
    max_tbl_w = 0.0

    for pno, page in enumerate(doc):
        txt = page.get_text()
        found = _DEV_LEAK_RE.findall(txt)
        if found:
            pdf_leaks.extend(f"p{pno + 1}:{m}" for m in found)
        for link in page.get_links():
            uri = str(link.get("uri") or "")
            if uri.startswith("file://"):
                file_uris.append(f"p{pno + 1}:{uri}")
        for font in page.get_fonts():
            fname = str(font[3])
            if "LastResort" in fname:
                last_resort_fonts.append(f"p{pno + 1}:{fname}")
            for bad_font in ("Menlo", "Times-New-Roman", "Georgia", "Courier"):
                assert bad_font not in fname, f"p{pno + 1} still embeds {bad_font}: {fname}"
        max_x1 = max((b[2] for b in page.get_text("blocks")), default=0.0)
        if max_x1 > page.rect.width - 28.0:
            overflows.append((pno + 1, round(max_x1, 1), round(page.rect.width, 1)))
        for d in page.get_drawings():
            if d["rect"].height < 40 and d["rect"].width > max_tbl_w:
                max_tbl_w = d["rect"].width

    assert pdf_leaks == [], f"Dev leak in PDF: {pdf_leaks[:10]}"
    full_text = "\n".join(p.get_text("text") for p in doc)
    pdf_md_leaks = re.findall(r"[A-Za-z0-9_./-]+\.md\b", full_text, flags=re.I)
    assert pdf_md_leaks == [], f"Còn tên tệp .md trong PDF: {pdf_md_leaks[:10]}"
    assert re.findall(r"\.md(?![A-Za-z0-9_])", re.sub(r"\s+", "", full_text), flags=re.I) == [], (
        "Còn đuôi tệp .md bị ngắt dòng trong PDF"
    )
    assert file_uris == [], file_uris[:5]
    assert last_resort_fonts == [], last_resort_fonts[:5]
    # Khóa chống hồi quy Menlo / ToUnicode <> / Devanagari-Bengali-Gurmukhi (hậu #736/#780)
    bad_glyph_re = re.compile(
        r"[\x80-\x9f\u00a4\u00ac\u00b6\u00c5\u0162\u0163\u0172\u0780-\u0aff\u25cc\ufffd\ufe0e\ufe0f]"
    )
    bad_glyphs = bad_glyph_re.findall(full_text)
    assert bad_glyphs == [], f"PDF contains broken glyphs: {bad_glyphs[:10]}"
    empty_touni = 0
    for xref in range(1, doc.xref_length()):
        if "/ToUnicode" in doc.xref_object(xref):
            m = re.search(r"/ToUnicode\s+(\d+)\s+0\s+R", doc.xref_object(xref))
            if m:
                st = doc.xref_stream(int(m.group(1))).decode("latin1", errors="ignore")
                empty_touni += len(re.findall(r"<[0-9A-Fa-f]+>\s*<>", st))
    assert empty_touni == 0, f"PDF contains {empty_touni} empty /ToUnicode <> mappings"
    assert overflows == [], overflows[:5]
    # Full A4 printable width (Pandoc's 36em cap must stay overridden)
    assert max_tbl_w >= 500.0, round(max_tbl_w, 1)
    assert min_chars[0] >= 150, min_chars
    assert len(doc.get_toc()) >= 50, len(doc.get_toc())
    assert len(doc[-1].get_text().strip()) > 120

    # Đảm bảo ấn bản PDF v15.0 có đủ Chuyên khảo 10–40 và 0 tên tệp .py / .json / tzdb / thuật ngữ kỹ thuật nội bộ
    for required in (
        "Chương 10", "Chương 11", "Chương 12", "Chương 13", "Chương 14", "Chương 15", "Chương 16", "Chương 17",
        "Chương 18", "Chương 19", "Chương 20", "Chương 21", "Chương 22", "Chương 23", "Chương 24",
        "Chương 25", "Chương 26", "Chương 27", "Chương 28", "Chương 29", "Chương 30",
        "Chương 31", "Chương 32", "Chương 33", "Chương 34", "Chương 35", "Chương 36", "Chương 37",
        "Chương 38", "Chương 39", "Chương 40",
        "Lập Xuân", "Cửu Tử", "47,22%", "10,38%", "55.152", "25,20%", "354", "0,967", "91,67%",
        "525.600", "12.053", "79,90%", "19,61%", "94,0025", "50,01%", "0,004",
        "3.653", "81,25%", "89,71%", "23,45%", "83/83",
        "31,4250", "0,019211", "40,00%", "31,37%", "+40,36", "46,65%", "4,42%", "12/12",
        "69,43%", "30,57%", "7,72%", "115.200", "73,05%", "18,71%", "0,44%", "42,13%",
        "40,34%", "64,35%", "4,86%", "14,70%", "46,29%", "12,50%",
        "−18,48", "0,025599", "−29,14", "0,671811", "23,1169", "0,2380", "61,48%", "0,006053",
        "33,33%", "80,25%", "51,77%", "12,63%", "6,29%", "88,42%",
        "68,36%", "31,64%", "35,81%", "22,97%", "27,27%",
        "249", "8,01%", "0,31%", "3,694",
        "0/36", "0,2016", "20,00%", "−24,74", "0,0885",
        "0,090895", "0,084146", "6,5411", "0,5722", "62,81%",
        "43,59%", "73,13%", "0,000052", "0,008688", "59,82%", "0,000330",
        "62,38%", "42,49%", "41,10%", "40,59%", "15,98%", "42,59%", "0,000009",
        "−24,20", "−20,72", "−59,30", "0,9726", "0,909033", "42,77%", "27,81%",
        "14,17%", "26,67%", "83,33%", "37,50%", "0,217680", "0,297560", "0,115709",
        "55,45%", "98,02%", "−41,82", "33,89%", "43,51%", "35,81%", "0,5767", "65,84%",
        "50.009", "13.898", "36.111", "72,21%", "34,34%", "8.965", "46.656", "20,37%", "0,138850",
        "114.858", "22,16%", "34.662", "3.211", "359.932", "158.468", "−0,0170", "−0,0009", "0,989771",
        "9,78×", "52,86%", "9,60×", "52,00%", "0,909754", "0,097696", "68,49%",
        "0,0483", "40.821", "2.296", "47.490", "46,97%", "40,83%", "6,14%", "9,77%", "50.672",
        "69,04%", "22,66%", "8,12%", "357.902", "72,22%", "50,98%", "0,310667", "+0,80",
    ):
        assert required in full_text, f"PDF v15.0 thiếu nội dung mới: {required!r}"
    assert re.findall(r"[A-Za-z0-9_./-]+\.py\b", full_text) == [], "Còn tên tệp .py trong PDF v15.0"
    assert re.findall(r"[A-Za-z0-9_.*-]+\.json\b", full_text) == [], "Còn tên tệp .json trong PDF v15.0"
    for bad in (
        "ADR-0002", "ADR-0040", "Iron Rules", "Iron Rule #", "EXIT=0", "Zero-PII", "agy/", "tzdb",
        "zero_pii", "zero_llm", "Bát Tựthap_than", "vat_ly_kien_truc.py",
        "thap_than.py", "test_kiem_chung_bat_tu_dot_11.py", "2 passed", "so-lieu-dot-",
        "−0,57", "van_xung_natal", "*", "#917", "#922", "40 Đợt",
    ):
        assert bad not in full_text, f"PDF v15.0 còn rò cụm kỹ thuật: {bad!r}"
    assert re.findall(r"\bĐợt\s+\d+", full_text) == [], "Còn nhãn Đợt <số> trong PDF v15.0"
    assert re.findall(r"\bĐợt\s+\d+", md_text) == [], "Còn nhãn Đợt <số> trong content.md"
    assert "#917" not in md_text and "#922" not in md_text, "Còn mã PR #917/#922 trong content.md"
