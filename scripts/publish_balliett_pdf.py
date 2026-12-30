#!/usr/bin/env python3
"""Xuất bản sách Public-Domain: L. Dow Balliett (~1908/1917) -> PDF v1.0 (WeasyPrint A5).

Nguồn duy nhất:
- data/restored_books/balliett-philosophy-of-numbers/content.md
- data/than_so/master/balliett_tone_color.json (đúc kết B0–B3, đối chiếu Cheiro/Decoz)
- data/restored_books/balliett-philosophy-of-numbers/source/balliett-philosophy-of-numbers-ocr.txt
  (phạm vi công cộng, Library of Congress 08001111, Internet Archive philosophyofnum00ball)

Chạy:
    .venv/bin/python3 scripts/publish_balliett_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "data/restored_books/balliett-philosophy-of-numbers"
SRC_MD = BOOK_DIR / "content.md"
SRC_OCR = BOOK_DIR / "source/balliett-philosophy-of-numbers-ocr.txt"
SRC_JSON = ROOT / "data/than_so/master/balliett_tone_color.json"
OUT_PDF = ROOT / "data/published/balliett-philosophy-of-numbers-v1.0.pdf"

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


def _extract_preface_and_chapters(ocr_text: str) -> tuple[str, list[str]]:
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

    chapters: list[str] = []
    for idx, line in enumerate(lines):
        s = re.sub(r"\s+", " ", line).strip()
        if re.fullmatch(r"CHAPTER [IVXLC]+", s):
            nxt = ""
            for j in range(idx + 1, min(idx + 4, len(lines))):
                cand = re.sub(r"\s+", " ", lines[j]).strip()
                if cand:
                    nxt = cand
                    break
            chapters.append(f"- **{s}** — {nxt}" if nxt else f"- **{s}**")
    return preface, chapters


def _build_markdown() -> str:
    data = json.loads(SRC_JSON.read_text(encoding="utf-8"))
    base_md = SRC_MD.read_text(encoding="utf-8").strip()
    ocr_text = SRC_OCR.read_text(encoding="utf-8", errors="replace")
    preface, chapters = _extract_preface_and_chapters(ocr_text)

    parts: list[str] = [COVER.format(date=datetime.now().strftime("%d/%m/%Y"))]
    parts.append(
        "> **Lưu ý bản quyền & phương pháp:** Nguyên tác *The Philosophy of Numbers: Their Tone and Colors* "
        "(L. Dow Balliett, 1908; ấn bản thứ 5, 1917 — Library of Congress `08001111`, Internet Archive "
        "`philosophyofnum00ball`) thuộc **phạm vi công cộng (`PUBLIC-DOMAIN`)**. "
        f"{data.get('disclaimer_vi', '')}\n"
    )
    parts.append(base_md)

    parts.append("\n# V. Hệ Thống Nguyên Lý Cốt Lõi (Đúc Kết Vòng B0–B3)\n")
    for p in data.get("name_vibration_principles", []):
        parts.append(f"- **{p['id']}** ({p.get('ocr_ref', '')}): {p['text_vi']}")

    bd = data.get("birth_digit_method", {})
    if bd:
        parts.append("\n## Phương pháp tính Số Ngày Sinh (Balliett ≠ Decoz ≠ Cheiro)\n")
        parts.append(bd.get("doc_vi", ""))
        ex = bd.get("example") or {}
        if ex:
            parts.append(
                f"\n> Ví dụ nguyên tác ({ex.get('ocr_ref', '')}): *{ex.get('name')}* ({ex.get('dob')}) "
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
        conflict = str(item.get("cheiro_color_conflict") or "Không xung đột lớn / xem nguyên tác").replace("|", "/")
        parts.append(f"| **{k}** | {tones} | {colors} | {kw} | {conflict} |")

    parts.append("\n## Mô tả đồng dạng từng số\n")
    for k in order:
        item = nums.get(k, {})
        parts.append(f"### Số {k}\n")
        parts.append(f"- **Hình mẫu:** {item.get('archetype_vi', '')}")
        parts.append(f"- **Độ tin cậy OCR:** `{item.get('ocr_confidence', '')}`")
        if item.get("notes"):
            parts.append(f"- **Ghi chú biên khảo:** {item['notes']}")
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
    parts.append(f"- **Tình trạng biểu đồ trang 102:** `{ls.get('chart_status', 'missing_ocr')}` (OCR mất biểu đồ gốc — tuyệt đối không tự bịa lại).")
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
    parts.append("## Mục lục chương nhận diện từ OCR gốc\n")
    parts.extend(chapters)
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

        HTML(filename=str(html_path)).write_pdf(str(OUT_PDF))
        size_kb = OUT_PDF.stat().st_size // 1024
        print(f"OK PDF: {OUT_PDF} ({size_kb} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
