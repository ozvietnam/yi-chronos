#!/usr/bin/env python3
"""Xuất bản sách Public-Domain: L. Dow Balliett (~1908/1917) -> PDF v1.0 (WeasyPrint A5).

Nguồn duy nhất:
- data/restored_books/balliett-philosophy-of-numbers/content.md
- data/than_so/master/balliett_tone_color.json (đúc kết B0–B3, đối chiếu Cheiro/Decoz)
- data/restored_books/balliett-philosophy-of-numbers/source/balliett-philosophy-of-numbers-ocr.txt
  (tác giả mất 1929; nguyên tác 1908/1917 thuộc phạm vi công cộng US pre-1929)

Chạy:
    .venv/bin/python3 scripts/publish_balliett_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "data/restored_books/balliett-philosophy-of-numbers"
SRC_MD = BOOK_DIR / "content.md"
SRC_OCR = BOOK_DIR / "source/balliett-philosophy-of-numbers-ocr.txt"
SRC_JSON = ROOT / "data/than_so/master/balliett_tone_color.json"
OUT_PDF = ROOT / "data/published/balliett-philosophy-of-numbers-v1.0.pdf"

EDITION_DATE = "12/2026"

CSS = """
@page { size: A5; margin: 1.8cm 1.5cm 2cm 1.5cm;
  @bottom-center { content: counter(page); color:#9a7b3a; font-size:9pt; } }
@page :first { @bottom-center { content: ""; } }
body { font-family: Georgia, "Times New Roman", "Noto Serif", serif;
  color:#2b2b2b; line-height:1.6; font-size:10pt; text-align:justify; }
h1 { color:#ba4d00; font-size:17pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.25em; margin:1.3em 0 .6em; page-break-before: always; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:13pt; border-bottom:1px solid #e6b843;
  padding-bottom:.15em; margin:1.1em 0 .5em; }
h3 { color:#806000; font-size:11pt; margin:.9em 0 .35em; }
blockquote { border-left:4px solid #d9a449; background:#fff9e3;
  padding:.6em .9em; margin:.9em 0; font-style:italic; color:#5a4a2a; }
table { border-collapse:collapse; width:100%; margin:.9em 0; font-size:8.6pt; }
th,td { border:1px solid #ddd; padding:.35em .45em; vertical-align:top; text-align:left; }
th { background:#fff3d6; color:#806000; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { background:#f4efe6; padding:.05em .3em; border-radius:3px; font-size:8.5pt; }
hr { border:none; border-top:1px solid #e0d4b8; margin:1.3em 0; }
#TOC { page-break-after: always; }
#TOC ul { list-style:none; padding-left:1em; } #TOC a { color:#806000; text-decoration:none; }
"""

COVER = """---
title: "TRIẾT LÝ CỦA NHỮNG CON SỐ — ÂM & SẮC"
subtitle: "The Philosophy of Numbers: Their Tone and Colors (L. Dow Balliett, 1908/1917 · Public Domain)"
author: "L. Dow Balliett · YI-CHRONOS — Ấn bản nghiên cứu đối chiếu (bản đồ hóa EN→VI)"
date: "{date}"
lang: vi
---

"""

# Mục lục chương rút gọn, làm sạch lỗi OCR từ trang Index (pp. vi–vii) bản 1917
_INDEX_ENTRIES: tuple[tuple[str, str], ...] = (
    ("9", "Your First Birth"),
    ("15", "Eventful Births"),
    ("21", "If We Have Individual Colors, When and How Did We First Receive Them?"),
    ("25", "The Use of Birth Vibrations"),
    ("28", "The Meaning of Colors as Disclosed Through Vibration of Numbers (as Taught by Pythagoras)"),
    ("32", "Exercises to Develop Your Own Vibration or Birth Digit — The First Trinity"),
    ("37", "Exercises — Continued"),
    ("42", "Exercises — Continued — Free Numbers"),
    ("46", "Your Name — Its Color and Sound"),
    ("49", "Reading Individual Name Vibrations — The First Trinity (1, 2, 3)"),
    ("56", "Reading Individual Name Numbers — 4, 5, 6, 7"),
    ("68", "Free Numbers — 8, 9, 11, 22"),
    ("79", "What Have I Been Doing in the Past?"),
    ("81", "How Does the Balliett System of Numbers Adjust Itself to Other Languages?"),
    ("82", "The Music of the Trees"),
    ("85", "Of What Practical Use Are Colors and Notes?"),
    ("89", "The Spiritual Birthday"),
    ("95", "Colors and Their Individual Meaning"),
    ("96", "To Find the Controlling Color in Your Number"),
    ("99", "John Wanamaker's Color Scheme"),
    ("100", "How to Find Your Life Song"),
    ("102", "Complete Life Song With Esoteric Key-note *(biểu đồ gốc bị mất trong bản OCR)*"),
    ("104", "The Esoteric Value of Numbers"),
    ("106", "Money — Its Vibration *(chỉ xét nghĩa biểu trưng)*"),
    ("107", "The Esoteric Value of Gems *(chỉ xét nghĩa biểu trưng)*"),
    ("110", "Furnishing Rooms in Their Own Colors"),
    ("113–148", "The Colors and Possibilities of the States (1, 2, 3, 4, 5, 6, 7, 8, 9, 11)"),
    ("149", "Our Island Possessions"),
    ("152", "To Find the Character of Different Parts of Cities or States"),
)


def _strip_ocr_line_refs(ref: str) -> str:
    """Chỉ giữ nhãn chương (vd. Ch.II, Preface), loại bỏ số dòng ~L lệch tệp OCR."""
    parts = [p.strip() for p in ref.split(";")]
    cleaned = [re.sub(r"\s*\(\s*~?\s*L\d+(?:-\d+)?\s*\)", "", p) for p in parts]
    cleaned = [re.sub(r"\s*~?\s*L\d+(?:-\d+)?", "", p).strip() for p in cleaned]
    return "; ".join(c for c in cleaned if c)


def _extract_preface(ocr_text: str) -> str:
    lines = ocr_text.splitlines()
    preface_lines: list[str] = []
    in_preface = False
    for line in lines:
        s = re.sub(r"\s+", " ", line).strip()
        if s == "PREFACE":
            in_preface = True
            continue
        if in_preface and s.startswith("CHAPTER I"):
            break
        if in_preface and s:
            preface_lines.append(s)
    preface = " ".join(preface_lines[:40]).strip()
    if len(preface) > 1600:
        preface = preface[:1600].rsplit(" ", 1)[0] + "…"
    return preface


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.startswith("data:"):
        import weasyprint
        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _build_markdown() -> str:
    data = json.loads(SRC_JSON.read_text(encoding="utf-8"))
    base_md = SRC_MD.read_text(encoding="utf-8").strip()
    ocr_text = SRC_OCR.read_text(encoding="utf-8", errors="replace")
    preface = _extract_preface(ocr_text)

    parts: list[str] = [COVER.format(date=EDITION_DATE)]
    parts.append(
        "> **Lưu ý bản quyền & phương pháp:** Nguyên tác *The Philosophy of Numbers: Their Tone and Colors* "
        "(L. Dow Balliett, 1847–1929; xuất bản 1908, tái bản thứ 5 năm 1917 — Library of Congress `08001111`, "
        "Internet Archive `philosophyofnum00ball`) thuộc **phạm vi công cộng (`PUBLIC-DOMAIN`, US pre-1929)**. "
        f"{data.get('disclaimer_vi', '')}\n"
    )
    parts.append(base_md)

    parts.append("\n# V. Hệ Thống Nguyên Lý Cốt Lõi (Đúc Kết Vòng B0–B3)\n")
    for p in data.get("name_vibration_principles", []):
        ch_ref = _strip_ocr_line_refs(str(p.get("ocr_ref") or ""))
        suffix = f" ({ch_ref})" if ch_ref else ""
        parts.append(f"- **{p['id']}**{suffix}: {p['text_vi']}")

    bd = data.get("birth_digit_method", {})
    if bd:
        parts.append("\n## Phương pháp tính Số Ngày Sinh (Balliett ≠ Decoz ≠ Cheiro)\n")
        parts.append(bd.get("doc_vi", ""))
        ex = bd.get("example") or {}
        if ex:
            bd_ref = _strip_ocr_line_refs(str(bd.get("ocr_ref") or ""))
            ref_tag = f" ({bd_ref})" if bd_ref else ""
            parts.append(
                f"\n> Ví dụ nguyên tác{ref_tag}: *{ex.get('name')}* ({ex.get('dob')}) "
                f"→ tháng `{ex.get('month')}` + ngày rút gọn `{ex.get('day_digit')}` + năm rút gọn `{ex.get('year_digit')}` "
                f"= **Birth Digit `{ex.get('birth_digit')}`** (tách biệt với Name Digit `{ex.get('name_digit')}`)."
            )

    parts.append("\n# VI. Bảng 11 Rung Động (1–9 & Số Chủ 11, 22)\n")
    parts.append(
        "| Số | Âm (Nốt nhạc) | Sắc (Balliett) | Từ khóa đồng dạng | Ghi chú đối chiếu Cheiro |\n"
        "|---|---|---|---|---|"
    )
    order = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "11", "22"]
    nums = data.get("numbers", {})
    for k in order:
        item = nums.get(k, {})
        tones = ", ".join(item.get("tones") or [])
        colors = ", ".join(item.get("colors_vi") or [])
        kw = ", ".join((item.get("keywords_vi") or [])[:4])
        conflict = str(item.get("cheiro_color_conflict") or "Xem đối chiếu trong nguyên tác").replace("|", "/")
        parts.append(f"| **{k}** | {tones} | {colors} | {kw} | {conflict} |")

    parts.append("\n## Mô tả đồng dạng từng số\n")
    for k in order:
        item = nums.get(k, {})
        tones = ", ".join(item.get("tones") or [])
        colors = ", ".join(item.get("colors_vi") or [])
        parts.append(f"### Số {k}\n")
        parts.append(f"- **Âm / Sắc:** {tones} · {colors}")
        parts.append(f"- **Hình mẫu:** {_strip_ocr_line_refs(str(item.get('archetype_vi', '')))}")
        if item.get("cheiro_color_conflict"):
            parts.append(f"- **Khác biệt với hệ Cheiro:** {item['cheiro_color_conflict']}")
        parts.append("")

    ev = data.get("esoteric_vowel_patterns", {})
    if ev.get("patterns"):
        parts.append("\n# VII. Mẫu Nguyên Âm Trong Tên Số (Chương XX)\n")
        parts.append(ev.get("doc_vi", ""))
        parts.append("\n| Số | Nguyên âm | Tổng nội hàm | Ghi chú |\n|---|---|---|---|")
        for k in order:
            pat = ev["patterns"].get(k)
            if not pat:
                continue
            parts.append(
                f"| {k} | `{pat.get('vowels', '')}` | {pat.get('esoteric_sum', '—')} | {pat.get('note_vi', '—')} |"
            )

    ls = data.get("life_song", {})
    parts.append("\n# VIII. Life Song & Ngày Luyện (Spiritual Birthday)\n")
    parts.append(f"- **Tình trạng biểu đồ trang 102:** `{ls.get('chart_status', 'missing_ocr')}` (bản OCR gốc mất biểu đồ — tuyệt đối không tự bịa lại).")
    parts.append(f"- **Nguyên lý:** {ls.get('principle_vi', '')}")
    sb = ls.get("spiritual_birthday") or {}
    if sb:
        parts.append(f"- **Spiritual Birthday:** {sb.get('method', '')} — Ví dụ: {sb.get('example', '')} (*{sb.get('yi', '')}*).")

    parts.append("\n## Ranh giới cấm áp dụng (Chống ngụy khoa học & Barnum)\n")
    for item in (data.get("practical_use_yi") or {}).get("yi_must_not", []):
        parts.append(f"- {item}")

    parts.append("\n# IX. Trích Lục Nguồn Gốc Public-Domain (1908/1917)\n")
    if preface:
        parts.append("## Lời tựa nguyên bản (Preface)\n")
        parts.append(f"> {preface}\n")
    parts.append("## Mục lục nguyên bản (theo Index pp. vi–vii)\n")
    parts.append(
        "> *Ghi chú đối soát OCR:* Bản OCR Internet Archive (`philosophyofnum00ball`) thiếu tiêu đề `CHAPTER XVI` "
        "và có một số từ bị lỗi nhận dạng chữ cổ (đã chuẩn hóa chính tả theo Index gốc; không tự bổ sung nội dung thiếu).\n"
    )
    parts.append("| Trang | Mục nội dung |\n|---|---|")
    for page, title in _INDEX_ENTRIES:
        parts.append(f"| {page} | {title} |")
    parts.append(
        "\n\n---\n*Bản quyền nguồn gốc: Public Domain (US pre-1929). Biên mục thực chứng tại YI-Chronos.*\n"
    )
    return "\n".join(parts) + "\n"


def main() -> int:
    for p in (SRC_MD, SRC_OCR, SRC_JSON):
        if not p.exists():
            print(f"THIẾU nguồn: {p}", file=sys.stderr)
            return 1
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    master_md = _build_markdown()

    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "balliett.md"
        html_path = Path(td) / "balliett.html"
        css_path = Path(td) / "book.css"
        md_path.write_text(master_md, encoding="utf-8")
        css_path.write_text(CSS, encoding="utf-8")

        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(html_path),
                "--from", "markdown+pipe_tables+blank_before_blockquote+yaml_metadata_block",
                "--to", "html5", "--standalone", "--toc", "--toc-depth", "2",
                "--metadata", "lang=vi", "--css", str(css_path),
                "--embed-resources",
            ],
            check=True,
        )
        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))
        size_kb = OUT_PDF.stat().st_size // 1024
        print(f"OK PDF: {OUT_PDF} ({size_kb} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
