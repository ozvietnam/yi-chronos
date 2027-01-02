#!/usr/bin/env python3
"""Tái sinh ấn bản công khai `client/webapp/public/GIEO-DUYEN.pdf` từ `client/webapp/src/content/gieo-duyen.md`.

Yêu cầu môi trường: `pandoc` và `weasyprint` (đã có trong `.venv`).
Chạy:
    .venv/bin/python3 scripts/build_gieo_duyen_pdf.py
"""
from __future__ import annotations

import html as html_mod
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_MD = ROOT / "client/webapp/src/content/gieo-duyen.md"
OUT_PDF = ROOT / "client/webapp/public/GIEO-DUYEN.pdf"

BOOK_TITLE = "GIEO DUYÊN"
BOOK_SUBTITLE = "Một cuộc hôn nhân soi qua ba hệ Đông phương"
BOOK_SYSTEMS = "Tử Vi Đẩu Số · Bát Tự Tứ Trụ · Kinh Dịch – Hà Lạc"
BOOK_TAGLINE = "Đúc kết sau khi đọc nhiều sách và tự phản biện"
BOOK_AUTHOR = "Nhóm biên soạn · Đồng tác giả"
BOOK_EDITION = "Ấn bản 2027"

CSS = """
@page {
  size: A4;
  margin: 1.9cm 1.9cm 2.0cm 1.9cm;
  @top-center {
    content: "GIEO DUYÊN";
    font-family: "Be Vietnam Pro", "Songti TC", "Arial Unicode MS", sans-serif;
    font-size: 8pt;
    letter-spacing: 0.18em;
    color: #8f7a63;
  }
  @bottom-left {
    content: "Đọc đồng dạng · Mệnh là động từ";
    font-family: "Be Vietnam Pro", "Songti TC", "Arial Unicode MS", sans-serif;
    font-size: 8pt;
    color: #8f7a63;
  }
  @bottom-right {
    content: counter(page) " / " counter(pages);
    font-family: "Be Vietnam Pro", "Songti TC", "Arial Unicode MS", sans-serif;
    font-size: 8pt;
    color: #8f7a63;
  }
}

@page :first {
  margin: 0;
  @top-center { content: ""; }
  @bottom-left { content: ""; }
  @bottom-right { content: ""; }
}

@page toc {
  @top-center { content: "GIEO DUYÊN"; }
}

* { box-sizing: border-box; }

body {
  font-family: "Be Vietnam Pro", "Songti TC", "Arial Unicode MS", sans-serif;
  font-size: 10.2pt;
  line-height: 1.58;
  color: #2b2420;
  margin: 0;
}

.cover {
  width: 210mm;
  height: 297mm;
  padding: 26mm 22mm 24mm 22mm;
  background: linear-gradient(180deg, #fcf8f2 0%, #f4eadb 100%);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  text-align: center;
  page-break-after: always;
}

.cover-frame {
  border: 1.4pt solid #c9b08a;
  padding: 36mm 18mm;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.cover-kicker {
  font-size: 9pt;
  letter-spacing: 0.24em;
  text-transform: uppercase;
  color: #8b3a2b;
  font-weight: 600;
}

.cover-title {
  font-size: 40pt;
  font-weight: 700;
  letter-spacing: 0.14em;
  color: #6f2318;
  margin: 14mm 0 6mm 0;
  line-height: 1.15;
}

.cover-rule {
  width: 42mm;
  height: 1.4pt;
  background: #b8914f;
  margin: 0 auto 8mm auto;
}

.cover-subtitle {
  font-size: 14.5pt;
  font-weight: 600;
  color: #3a2f28;
  margin: 0 0 5mm 0;
  line-height: 1.45;
}

.cover-systems {
  font-size: 10.5pt;
  color: #7a5c29;
  letter-spacing: 0.04em;
  margin: 0 0 6mm 0;
}

.cover-tagline {
  font-size: 10pt;
  font-style: italic;
  color: #6a5a4d;
  margin: 0;
}

.cover-meta {
  font-size: 10pt;
  color: #5b4c40;
  line-height: 1.8;
}

.cover-meta strong {
  color: #6f2318;
  font-weight: 600;
}

.toc-page {
  page: toc;
  page-break-after: always;
}

.toc-title {
  font-size: 15pt;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #6f2318;
  border-bottom: 1.2pt solid #c9b08a;
  padding-bottom: 3mm;
  margin: 0 0 7mm 0;
}

.toc-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.toc-item {
  margin: 0 0 2.6mm 0;
}

.toc-item.level-3 {
  margin-left: 6mm;
  font-size: 8.8pt;
}

.toc-item a {
  text-decoration: none;
  color: #2b2420;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  border-bottom: 0.5pt dotted #d4c4ac;
  padding-bottom: 1mm;
}

.toc-item.level-2 a {
  font-weight: 600;
  color: #3f281f;
}

.toc-item a::after {
  content: target-counter(attr(href), page);
  color: #8b3a2b;
  font-weight: 600;
  font-size: 8.5pt;
  margin-left: 4mm;
  flex-shrink: 0;
}

.book-body h2 {
  font-size: 13.5pt;
  font-weight: 700;
  color: #6f2318;
  border-bottom: 1pt solid #d9c29e;
  padding-bottom: 1.8mm;
  margin: 7mm 0 4mm 0;
  line-height: 1.32;
  page-break-after: avoid;
  break-after: avoid;
}

.book-body h2.chapter-break {
  page-break-before: always;
  break-before: page;
  margin-top: 0;
}

.book-body h3 {
  font-size: 10.6pt;
  font-weight: 700;
  color: #7a4b1f;
  margin: 5.5mm 0 2.5mm 0;
  line-height: 1.35;
  page-break-after: avoid;
  break-after: avoid;
}

.book-body p {
  margin: 0 0 3.2mm 0;
  text-align: justify;
  orphans: 3;
  widows: 3;
}

.book-body blockquote {
  margin: 3.5mm 0;
  padding: 3mm 4mm;
  border-left: 2.6pt solid #b8914f;
  background: #faf5ec;
  color: #4a3c2f;
  break-inside: avoid;
}

.book-body blockquote p:last-child {
  margin-bottom: 0;
}

.book-body blockquote ul {
  margin: 1.5mm 0 1.5mm 4.5mm;
  padding: 0;
}

.book-body ul, .book-body ol {
  margin: 2.2mm 0 3.5mm 0;
  padding-left: 5.5mm;
}

.book-body li {
  margin-bottom: 1.8mm;
  text-align: justify;
}

.book-body table {
  width: 100%;
  border-collapse: collapse;
  margin: 4mm 0;
  font-size: 8.6pt;
  break-inside: avoid;
}

.book-body th, .book-body td {
  border: 0.6pt solid #d9cab3;
  padding: 2mm 2.6mm;
  vertical-align: top;
  text-align: left;
}

.book-body th {
  background: #f5ebd8;
  color: #6f2318;
  font-weight: 600;
}

.book-body strong {
  color: #3d2219;
  font-weight: 600;
}

.book-body em {
  font-style: italic;
}

.book-body hr {
  border: none;
  border-top: 0.8pt solid #d9c29e;
  margin: 6mm 0 4mm 0;
}

.book-body .cjk {
  font-family: "Songti TC", "Arial Unicode MS", sans-serif;
}

.book-body .sym {
  font-family: "Arial Unicode MS", sans-serif;
  font-weight: 400;
  font-style: normal;
}

.colophon {
  margin-top: 4mm;
  font-size: 8.6pt;
  color: #5e4f42;
  font-style: italic;
  line-height: 1.55;
  break-inside: avoid;
}
"""


def _strip_front_title(md_text: str) -> str:
    """Bỏ phần tiêu đề lặp ở đầu manuscript vì đã có trang bìa riêng."""
    parts = re.split(r"\n---\s*\n", md_text, maxsplit=1)
    if len(parts) == 2 and parts[0].lstrip().startswith("# GIEO DUYÊN"):
        return parts[1].lstrip()
    return md_text


def _normalize_md_for_pdf(md_text: str) -> str:
    """Chuẩn hóa ký tự/dòng để pandoc + WeasyPrint kết xuất sạch, không thiếu glyph."""
    body = _strip_front_title(md_text)
    # Thay ⟷ (U+27F7, thiếu trong font CID phổ biến) bằng ↔ (U+2194)
    body = body.replace("⟷", "↔")
    # Đảm bảo danh sách (thường hoặc trong blockquote) có dòng trống phía trước để pandoc tách <ul> sạch
    lines = body.splitlines()
    out: list[str] = []
    for i, line in enumerate(lines):
        if re.match(r"^>\s*-\s+", line) and i > 0 and lines[i - 1].startswith(">") and not re.match(r"^>\s*($|-\s+)", lines[i - 1]):
            out.append(">")
        if re.match(r"^>\s*[^-\s>]", line) and i > 0 and re.match(r"^>\s*-\s+", lines[i - 1]):
            out.append(">")
        if re.match(r"^-\s+", line) and i > 0 and lines[i - 1].strip() and not re.match(r"^(-\s+|---)", lines[i - 1]):
            out.append("")
        out.append(line)
    return "\n".join(out) + "\n"


def _add_heading_ids_and_toc(body_html: str) -> tuple[str, str]:
    """Gắn id ổn định cho h2/h3, thêm ngắt trang chương, và dựng mục lục HTML."""
    toc_items: list[tuple[int, str, str]] = []
    counter = 0

    def _repl(match: re.Match[str]) -> str:
        nonlocal counter
        level = int(match.group(1))
        inner = match.group(2)
        plain = html_mod.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        counter += 1
        sec_id = f"sec-{counter}"
        toc_items.append((level, sec_id, plain))
        return f'<h{level} id="{sec_id}">{inner}</h{level}>'

    updated = re.sub(r"<h([23])[^>]*>(.*?)</h\1>", _repl, body_html, flags=re.S)
    # Tách đoạn colophon cuối (sau <hr />) nếu có
    updated = re.sub(
        r"<hr\s*/?>\s*<p><em>(GIEO DUYÊN —.*?)</em></p>\s*$",
        r'<hr /><p class="colophon">\1</p>',
        updated,
        flags=re.S,
    )
    # Bọc ký tự Hán bằng span.cjk và mũi tên bằng span.sym (font Regular có đủ glyph, không rơi LastResort)
    updated = re.sub(r"([\u4e00-\u9fff]+)", r'<span class="cjk">\1</span>', updated)
    updated = re.sub(r"([↔→])", r'<span class="sym">\1</span>', updated)

    toc_li = "\n".join(
        f'<li class="toc-item level-{lvl}"><a href="#{sid}"><span>{html_mod.escape(txt)}</span></a></li>'
        for lvl, sid, txt in toc_items
    )
    toc_html = f'<nav class="toc-page" aria-label="Mục lục"><h2 class="toc-title">Mục lục</h2><ul class="toc-list">{toc_li}</ul></nav>'
    return updated, toc_html


def build_html(src_md: Path = SRC_MD) -> str:
    """Dựng toàn bộ HTML xuất bản (cover + TOC + nội dung) từ tệp Markdown nguồn."""
    raw = src_md.read_text(encoding="utf-8")
    norm = _normalize_md_for_pdf(raw)
    proc = subprocess.run(
        [
            "pandoc",
            "--from",
            "markdown+pipe_tables+blank_before_blockquote+smart",
            "--to",
            "html5",
            "--no-highlight",
        ],
        input=norm,
        text=True,
        capture_output=True,
        check=True,
    )
    body_html, toc_html = _add_heading_ids_and_toc(proc.stdout)

    cover_html = f"""
<section class="cover">
  <div class="cover-frame">
    <div>
      <div class="cover-kicker">Chuyên khảo Đông phương học</div>
      <h1 class="cover-title">{html_mod.escape(BOOK_TITLE)}</h1>
      <div class="cover-rule"></div>
      <p class="cover-subtitle">{html_mod.escape(BOOK_SUBTITLE)}</p>
      <p class="cover-systems">{html_mod.escape(BOOK_SYSTEMS)}</p>
      <p class="cover-tagline">{html_mod.escape(BOOK_TAGLINE)}</p>
    </div>
    <div class="cover-meta">
      <div><strong>{html_mod.escape(BOOK_AUTHOR)}</strong></div>
      <div>{html_mod.escape(BOOK_EDITION)}</div>
    </div>
  </div>
</section>
"""

    return f"""<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <title>{html_mod.escape(BOOK_TITLE)} — {html_mod.escape(BOOK_SUBTITLE)}</title>
  <meta name="author" content="Nhóm biên soạn">
  <meta name="subject" content="Đạo phu thê soi qua Tử Vi Đẩu Số, Bát Tự Tứ Trụ và Kinh Dịch – Hà Lạc">
  <style>{CSS}</style>
</head>
<body>
{cover_html}
{toc_html}
<main class="book-body">
{body_html}
</main>
</body>
</html>
"""


def build_pdf(src_md: Path = SRC_MD, out_pdf: Path = OUT_PDF) -> Path:
    """Biên dịch Markdown -> HTML5 -> PDF qua WeasyPrint."""
    from weasyprint import HTML

    doc_html = build_html(src_md)
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".html", mode="w", encoding="utf-8", delete=False) as tf:
        tf.write(doc_html)
        tmp_html = Path(tf.name)
    try:
        HTML(filename=str(tmp_html)).write_pdf(str(out_pdf))
    finally:
        tmp_html.unlink(missing_ok=True)
    return out_pdf


def main() -> int:
    out = build_pdf()
    print(f"OK: {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
