#!/usr/bin/env python3
"""Biên dịch trọn bộ L. Dow Balliett (1908/1917, PUBLIC-DOMAIN US pre-1929) lên kệ Thư viện web
(`data/restored_books/balliett-philosophy-of-numbers/content.md`) & xuất bản PDF v2.0 A4.

Gồm 2 phần sạch chuẩn độc giả:
- Phần I (Tiếng Việt): hệ thống nguyên lý B0–B3, phương pháp Birth Digit, bảng 11 rung động
  (1–9 & 11, 22) kèm đối chiếu xung đột màu Cheiro, mẫu nguyên âm Ch.XX, ranh giới chống Barnum.
- Phần II (Nguyên tác tiếng Anh PD 1908/1917): làm sạch lỗi OCR Abbyy (gộp dòng vỡ, nối gạch
  nối cuối dòng, bỏ tiêu đề chạy trang/số trang, dùng tên chương sạch từ Index pp. vi–vii;
  giữ ghi chú trung thực khi OCR thiếu CHAPTER XVI và biểu đồ Life Song p.102).

Chạy:
    .venv/bin/python3 scripts/build_balliett_full_edition.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "data/restored_books/balliett-philosophy-of-numbers"
SRC_OCR = BOOK_DIR / "source/balliett-philosophy-of-numbers-ocr.txt"
SRC_JSON = ROOT / "data/than_so/master/balliett_tone_color.json"
OUT_MD = BOOK_DIR / "content.md"
OUT_MANIFEST = BOOK_DIR / "manifest.json"
OUT_PDF = ROOT / "data/published/balliett-philosophy-of-numbers-v2.0.pdf"
EDITION_DATE = "12/2026"

# Tên chương sạch theo Index pp. vi–vii (bản in 1917 Fifth Edition, LoC 08001111)
_CHAPTER_TITLES: dict[str, str] = {
    "CHAPTER I": "Your First Birth",
    "CHAPTER II": "Eventful Births",
    "CHAPTER III": "If We Have Individual Colors, When and How Did We First Receive Them?",
    "CHAPTER IV": "The Use of Birth Vibrations",
    "CHAPTER V": "The Meaning of Colors as Disclosed Through Vibration of Numbers (as Taught by Pythagoras)",
    "CHAPTER VI": "Exercises to Develop Your Own Vibration or Birth Digit — The First Trinity",
    "CHAPTER VII": "Exercises — Continued",
    "CHAPTER VIII": "Exercises — Continued — Free Numbers",
    "CHAPTER IX": "Your Name — Its Color and Sound",
    "CHAPTER X": "Reading Individual Name Vibrations — The First Trinity",
    "CHAPTER XI": "Reading Individual Name Numbers — 4, 5, 6, 7",
    "CHAPTER XII": "Free Numbers — 8, 9, 11, 22",
    "CHAPTER XIII": "What Have I Been Doing in the Past?",
    "CHAPTER XIV": "The Music of the Trees",
    "CHAPTER XV": "Of What Practical Use Are Colors and Notes?",
    "CHAPTER XVII": "Colors and Their Individual Meaning",
    "CHAPTER XVIII": "To Find the Controlling Color in Your Number",
    "CHAPTER XIX": "How to Find Your Life Song",
    "CHAPTER XX": "The Esoteric Value of Numbers",
    "CHAPTER XXI": "Money — Its Vibration",
    "CHAPTER XXII": "The Esoteric Value of Gems",
    "CHAPTER XXIII": "Furnishing Rooms in Their Own Colors",
    "CHAPTER XXIV": "The Colors and Possibilities of the States and the Character of the People They Attract",
    "CHAPTER XXV": "States That Vibrate 1 — Idaho, Michigan, Rhode Island, Connecticut, D.C., North Dakota",
    "CHAPTER XXVI": "The State That Vibrates 2 — Nevada",
    "CHAPTER XXVII": "States That Vibrate 3 — Iowa, New York, South Carolina, West Virginia, New Mexico, Arizona",
    "CHAPTER XXVIII": "States That Vibrate 4 — Alabama, Mississippi, New Hampshire, North Carolina, Washington, Oklahoma",
    "CHAPTER XXIX": "The 5 Vibration — Utah",
    "CHAPTER XXX": "States That Vibrate 6 — Delaware, Massachusetts, Missouri, Montana, Texas, Maine",
    "CHAPTER XXXI": "States That Vibrate 7 — California, Dakota, Maryland, New Jersey, Tennessee, Wyoming",
    "CHAPTER XXXII": "States That Vibrate 8 — Georgia, Nebraska, Pennsylvania, Vermont, Virginia, Wisconsin",
    "CHAPTER XXXIII": "States That Vibrate 9 — Alaska, Illinois",
    "CHAPTER XXXIV": "States That Vibrate 11 — Florida, Kansas, Kentucky, Louisiana, Minnesota, Ohio, Oregon, Colorado",
    "CHAPTER XXXV": "Our Island Possessions",
    "CHAPTER XXXVI": "To Find the Character of Different Parts of Cities or States",
}

_RUNNING_HEADER_RE = re.compile(
    r"^(?:\d{1,3}|[ivxlc]+|io|ll|i\d|\d{1,3}\s+the[:;]?\s+philosophy\s+of\s+numbers|the[:;]?\s+philosophy\s+of\s+numbers\s+\d{1,3}|"
    r"\(\s*\d{1,3}\s*\)|index\s*.*|philosophy\s+of\s+numbers)$",
    re.IGNORECASE,
)


def _strip_ocr_line_refs(ref: str) -> str:
    parts = [p.strip() for p in ref.split(";")]
    cleaned = [re.sub(r"\s*\(\s*~?\s*L\d+(?:-\d+)?\s*\)", "", p) for p in parts]
    cleaned = [re.sub(r"\s*~?\s*L\d+(?:-\d+)?", "", p).strip() for p in cleaned]
    return "; ".join(c for c in cleaned if c)


def _reflow_ocr_paragraphs(raw_lines: list[str]) -> str:
    """Gộp các dòng bị ngắt cột thành đoạn văn sạch, nối gạch nối cuối dòng, bỏ tiêu đề chạy trang."""
    paras: list[str] = []
    cur: list[str] = []

    def _flush() -> None:
        if not cur:
            return
        joined = ""
        for part in cur:
            if not joined:
                joined = part
            elif joined.endswith("-") and len(joined) >= 2 and joined[-2].isalpha() and part[:1].islower():
                joined = joined[:-1] + part
            else:
                joined += " " + part
        joined = re.sub(r"\s+", " ", joined).strip()
        if joined and not _RUNNING_HEADER_RE.match(joined):
            paras.append(joined)
        cur.clear()

    for ln in raw_lines:
        s = re.sub(r"\s+", " ", ln).strip()
        if not s:
            _flush()
            continue
        if _RUNNING_HEADER_RE.match(s):
            _flush()
            continue
        # Bỏ dòng tiêu đề chạy kiểu "24 the philosophy of numbers" / "philosophy of numbers 45"
        if "philosophy of numbers" in s.lower() and len(s) <= 45:
            _flush()
            continue
        # Chống markdown nhầm '#' / '|' / '```' / '####' từ nhiễu OCR
        s = s.replace("```", "").replace("####", "")
        if s.startswith(("#", ">")):
            s = s.lstrip("#> ").strip()
        if s:
            cur.append(s)
    _flush()
    return "\n\n".join(paras)


def _parse_ocr_chapters(ocr_text: str) -> tuple[str, list[tuple[str, str]]]:
    lines = ocr_text.splitlines()
    # Tìm ranh PREFACE và từng CHAPTER
    marks: list[tuple[int, str]] = []
    for i, ln in enumerate(lines):
        s = re.sub(r"\s+", " ", ln).strip()
        if s == "PREFACE":
            marks.append((i, "PREFACE"))
        elif re.fullmatch(r"CHAPTER [IVXLC]+", s):
            marks.append((i, s))

    preface = ""
    chapters: list[tuple[str, str]] = []
    for idx, (pos, label) in enumerate(marks):
        end = marks[idx + 1][0] if idx + 1 < len(marks) else len(lines)
        body_lines = lines[pos + 1 : end]
        # Bỏ 1–3 dòng tiêu đề chương thô ngay sau CHAPTER N (đã thay bằng _CHAPTER_TITLES sạch)
        if label.startswith("CHAPTER"):
            skipped = 0
            start_body = 0
            while start_body < len(body_lines) and skipped < 4:
                s = re.sub(r"\s+", " ", body_lines[start_body]).strip()
                if not s:
                    start_body += 1
                    continue
                # Chỉ bỏ dòng tiêu đề ngắn trước đoạn văn thật đầu tiên
                if len(s) <= 68 and skipped < 2 and not s.endswith("."):
                    skipped += 1
                    start_body += 1
                    continue
                break
            body_lines = body_lines[start_body:]
            clean_title = f"{label} — {_CHAPTER_TITLES.get(label, '').strip()}"
            if label == "CHAPTER XVII":
                # Ghi chú trung thực giữa XV và XVII
                chapters.append((
                    "Ghi chú đối soát: CHAPTER XVI",
                    "*Bản quét OCR Internet Archive (`philosophyofnum00ball`) bỏ khuyết tiêu đề CHAPTER XVI "
                    "giữa Chương XV và Chương XVII; ấn bản giữ nguyên văn gốc và không tự bịa nội dung thiếu.*",
                ))
            if label == "CHAPTER XIX":
                body_text = (
                    "> *Ghi chú biểu đồ:* Biểu đồ *Complete Life Song With Esoteric Key-note* (tr. 102 bản in) "
                    "bị mất trong lớp OCR gốc — không tự dựng lại.\n\n"
                    + _reflow_ocr_paragraphs(body_lines)
                )
            else:
                body_text = _reflow_ocr_paragraphs(body_lines)
            if body_text:
                chapters.append((clean_title, body_text))
        elif label == "PREFACE":
            preface = _reflow_ocr_paragraphs(body_lines)
    return preface, chapters


def _build_full_markdown() -> str:
    data = json.loads(SRC_JSON.read_text(encoding="utf-8"))
    ocr_text = SRC_OCR.read_text(encoding="utf-8", errors="replace")
    preface, chapters = _parse_ocr_chapters(ocr_text)

    parts: list[str] = [
        "# Triết Lý Của Những Con Số — Âm & Sắc (Trọn Bộ)",
        "",
        "> **L. Dow Balliett (1847–1929)** · *The Philosophy of Numbers: Their Tone and Colors* "
        "(1908; tái bản thứ 5, 1917 — Library of Congress `08001111`, Internet Archive `philosophyofnum00ball`). "
        "Phạm vi công cộng Hoa Kỳ (pre-1929). "
        f"{data.get('disclaimer_vi', '')}",
        "",
        "## Phần I — Khung Phương Pháp & Bảng Tra Nhanh (Tiếng Việt)",
        "",
        "### Vì sao Balliett là nền tảng của Thần Số Học Pytago hiện đại",
        "",
        "- Hệ thống hóa bảng quy đổi chữ cái tiếng Anh sang số (`A=1 … I=9`, lặp lại).",
        "- Phân tách rạch ròi **Số Ngày Sinh (Birth Digit)** và **Số Tên (Name Number)**.",
        "- Tách **nguyên âm** trong tên để đọc chiều nội tâm (gốc của *Soul Urge*).",
        "- Xác lập **11 và 22 là số chủ**, không rút gọn đơn thuần về 2 và 4.",
        "",
        "### Hệ thống nguyên lý cốt lõi",
        "",
    ]
    for p in data.get("name_vibration_principles", []):
        ch_ref = _strip_ocr_line_refs(str(p.get("ocr_ref") or ""))
        suffix = f" ({ch_ref})" if ch_ref else ""
        parts.append(f"- **{p['id']}**{suffix}: {p['text_vi']}")

    bd = data.get("birth_digit_method", {})
    if bd:
        parts.extend(["", "### Phương pháp tính Số Ngày Sinh (Balliett khác Decoz và Cheiro)", "", bd.get("doc_vi", "")])
        ex = bd.get("example") or {}
        if ex:
            bd_ref = _strip_ocr_line_refs(str(bd.get("ocr_ref") or ""))
            tag = f" ({bd_ref})" if bd_ref else ""
            parts.extend([
                "",
                f"> Ví dụ nguyên tác{tag}: *{ex.get('name')}* ({ex.get('dob')}) → tháng `{ex.get('month')}` "
                f"+ ngày rút gọn `{ex.get('day_digit')}` + năm rút gọn `{ex.get('year_digit')}` "
                f"= **Birth Digit `{ex.get('birth_digit')}`** (tách biệt với Name Digit `{ex.get('name_digit')}`).",
            ])

    order = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "11", "22"]
    nums = data.get("numbers", {})
    parts.extend([
        "",
        "### Bảng 11 Rung Động (1–9 & Số Chủ 11, 22)",
        "",
        "| Số | Âm (Nốt nhạc) | Sắc (Balliett) | Từ khóa đồng dạng | Đối chiếu hệ Cheiro |",
        "|---|---|---|---|---|",
    ])
    for k in order:
        item = nums.get(k, {})
        tones = ", ".join(item.get("tones") or [])
        colors = ", ".join(item.get("colors_vi") or [])
        kw = ", ".join((item.get("keywords_vi") or [])[:4])
        conflict = str(item.get("cheiro_color_conflict") or "Xem đối chiếu trong nguyên tác").replace("|", "/")
        parts.append(f"| **{k}** | {tones} | {colors} | {kw} | {conflict} |")

    parts.extend(["", "### Mẫu Nguyên Âm Trong Tên Số (Chương XX)", ""])
    ev = data.get("esoteric_vowel_patterns", {})
    if ev.get("patterns"):
        parts.extend([
            ev.get("doc_vi", ""),
            "",
            "| Số | Nguyên âm | Tổng nội hàm | Ghi chú |",
            "|---|---|---|---|",
        ])
        for k in order:
            pat = ev["patterns"].get(k)
            if not pat:
                continue
            parts.append(
                f"| {k} | `{pat.get('vowels', '')}` | {pat.get('esoteric_sum', '—')} | {pat.get('note_vi', '—')} |"
            )

    ls = data.get("life_song", {})
    sb = ls.get("spiritual_birthday") or {}
    parts.extend([
        "",
        "### Life Song, Ngày Luyện & Ranh Giới Áp Dụng",
        "",
        "- **Biểu đồ Life Song trang 102:** OCR gốc bị mất — tuyệt đối không tự bịa lại.",
        f"- **Nguyên lý:** {ls.get('principle_vi', '')}",
    ])
    if sb:
        parts.append(
            f"- **Spiritual Birthday:** {sb.get('method', '')} — Ví dụ: {sb.get('example', '')} (*{sb.get('yi', '')}*)."
        )
    parts.append("")
    for item in (data.get("practical_use_yi") or {}).get("yi_must_not", []):
        parts.append(f"- **Không dùng để:** {item}")

    parts.extend([
        "",
        "## Phần II — Nguyên Tác Tiếng Anh Đầy Đủ (Public Domain, 1908/1917)",
        "",
        "> *Lưu ý văn bản gốc:* Phần dưới giữ trọn bản số hóa Internet Archive (`philosophyofnum00ball`) "
        "sau khi gộp dòng, nối gạch nối cuối dòng và loại bỏ số trang/tiêu đề lặp. Một vài lỗi nhận dạng ký tự "
        "từ bản in cổ 1917 vẫn được giữ cẩn trọng để không làm sai lệch nguyên tác lịch sử. Riêng nội dung về "
        "cơ thể, tài chính hay đá quý trong sách gốc chỉ mang giá trị văn hóa – lịch sử đầu thế kỷ XX, "
        "không phải chỉ dẫn y khoa hay đầu tư.",
        "",
    ])
    if preface:
        parts.extend(["### Preface (Lời Tựa Nguyên Bản)", "", preface, ""])
    for ch_title, ch_body in chapters:
        parts.extend([f"### {ch_title}", "", ch_body, ""])

    return "\n".join(parts).strip() + "\n"


CSS = """
@page { size: A4; margin: 1.5cm 1.3cm 1.7cm 1.3cm;
  @bottom-center { content: counter(page); color:#9a7b3a; font-size:8.5pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: Georgia, "Times New Roman", "Arial Unicode MS", "Apple Symbols", serif;
  color:#2b2b2b; line-height:1.5; font-size:9.3pt; text-align:left; }
h1 { color:#ba4d00; font-size:16.5pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.22em; margin:1.2em 0 .5em; break-after: avoid; }
h2 { color:#ba4d00; font-size:13.5pt; border-bottom:1.5px solid #ba4d00;
  padding-bottom:.15em; margin:1.2em 0 .45em; page-break-before: always; break-after: avoid; }
h3 { color:#806000; font-size:10.6pt; margin:.9em 0 .32em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.5em .8em; margin:.7em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
table { border-collapse:collapse; width:100%; margin:.7em 0; font-size:8.2pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th,td { border:1px solid #d8d0c0; padding:.3em .4em; vertical-align:top; text-align:left; }
th { background:#fff3d6; color:#806000; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { background:#f4efe6; padding:.04em .2em; border-radius:2px; font-size:8pt; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { page-break-before: avoid; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.4; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
"""


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.startswith("data:"):
        import weasyprint
        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _build_pdf(content_md: str) -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    cover = (
        "---\n"
        'title: "TRIẾT LÝ CỦA NHỮNG CON SỐ — ÂM & SẮC (TRỌN BỘ)"\n'
        'subtitle: "The Philosophy of Numbers: Their Tone and Colors (L. Dow Balliett, 1908/1917 · Public Domain)"\n'
        'author: "L. Dow Balliett · YI-CHRONOS — Ấn bản song ngữ dẫn giải & nguyên tác"\n'
        f'date: "{EDITION_DATE}"\n'
        "lang: vi\n"
        'toc-title: "Mục lục"\n'
        "---\n\n"
    )
    # Bỏ H1 đầu của content_md vì cover YAML đã hiển thị tiêu đề
    body_lines = content_md.splitlines()
    if body_lines and body_lines[0].startswith("# "):
        body_md = "\n".join(body_lines[1:]).lstrip()
    else:
        body_md = content_md

    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "balliett_full.md"
        html_path = Path(td) / "balliett_full.html"
        md_path.write_text(cover + body_md, encoding="utf-8")
        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(html_path),
                "--from", "markdown+pipe_tables+blank_before_blockquote+yaml_metadata_block+lists_without_preceding_blankline",
                "--to", "html5", "--standalone", "--toc", "--toc-depth", "3",
                "--metadata", "lang=vi", "--embed-resources", "--sandbox",
            ],
            check=True,
        )
        html_text = html_path.read_text(encoding="utf-8")
        html_text = html_text.replace("</head>", f"<style>\n{CSS}\n</style>\n</head>", 1)
        html_path.write_text(html_text, encoding="utf-8")
        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))


def main() -> int:
    md = _build_full_markdown()
    OUT_MD.write_text(md, encoding="utf-8")
    byte_size = len(md.encode("utf-8"))

    manifest = json.loads(OUT_MANIFEST.read_text(encoding="utf-8"))
    manifest["public_domain"] = True
    manifest["source_license_spdx"] = "PUBLIC-DOMAIN"
    manifest["extractor"] = "lop_chu"
    manifest["bytes_utf8"] = byte_size
    manifest["bookflow_stage"] = (
        "6/6 (trọn bộ Phần I dẫn giải VN + Phần II nguyên tác EN 1908/1917 trên kệ web + PDF v2.0 A4; "
        "OCR thiếu CHAPTER XVI & biểu đồ Life Song tr.102 nên không tự bịa)"
    )
    manifest["published_pdf"] = "data/published/balliett-philosophy-of-numbers-v2.0.pdf"
    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _build_pdf(md)
    print(f"OK Balliett content.md={byte_size} B, PDF={OUT_PDF.stat().st_size} B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
