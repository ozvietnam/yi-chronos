#!/usr/bin/env python3
"""Xuất bản 2 ấn phẩm PDF A4 từ Wave 21 (`#779`, `PUBLIC-DOMAIN`):
1. `data/published/hoang-de-am-phu-kinh-giang-nghia-v1.0.pdf`
   (`kinh-dich-hoang-de-am-phu-kinh-giang-nghia-pd`, Hạ Nguyên Đỉnh 1226)
2. `data/published/huyen-vi-con-so-westcott-1911-v1.0.pdf`
   (`tuong-so-huyen-vi-con-so-westcott-1911-pd`, William Wynn Westcott 1911)

Chạy:
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. .venv/bin/python3 scripts/publish_w21_two_pdfs.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

BOOKS = [
    {
        "book_id": "kinh-dich-hoang-de-am-phu-kinh-giang-nghia-pd",
        "rel_pdf": "data/published/hoang-de-am-phu-kinh-giang-nghia-v1.0.pdf",
        "subtitle": "Tứ Khố Toàn Thư · Đạo Gia Cổ Điển · Bốn Quyển & Nhập Dược Kính (Phạm Vi Công Cộng)",
        "note": (
            "Ấn bản phục dựng khảo cứu tác phẩm *Hoàng Đế Âm Phù Kinh Giảng Nghĩa* "
            "(Hạ Nguyên Đỉnh, Nam Tống 1226–1227) cùng phần *Nhập Dược Kính*, thuộc "
            "**phạm vi công cộng**. Nội dung gìn giữ **kinh nghiệm cổ nhân** trong triết học "
            "tự nhiên Đông phương — không khẳng định phán định số phận cứng."
        ),
        "colophon": "Ấn bản PDF phạm vi công cộng — Tủ sách Kinh Dịch &amp; Đạo Học Cổ Điển · YI-Chronos (12/2026).",
    },
    {
        "book_id": "tuong-so-huyen-vi-con-so-westcott-1911-pd",
        "rel_pdf": "data/published/huyen-vi-con-so-westcott-1911-v1.0.pdf",
        "subtitle": "Pythagoras, Kabalah & Tượng Số Cổ Đại · Ấn Bản Thứ 3 Năm 1911 (Phạm Vi Công Cộng)",
        "note": (
            "Ấn bản phục dựng khảo cứu *Numbers: Their Occult Power and Mystic Virtues* "
            "(William Wynn Westcott, ấn bản thứ 3 năm 1911), thuộc **phạm vi công cộng**. "
            "Nội dung trình bày **kinh nghiệm cổ nhân** về lịch sử tượng số phương Tây — "
            "không khẳng định phán định số phận cứng."
        ),
        "colophon": "Ấn bản PDF phạm vi công cộng — Tủ sách Tượng Số &amp; Hà Lạc Đối Chiếu · YI-Chronos (12/2026).",
    },
]

CSS = """
@page { size: A4; margin: 1.35cm 1.22cm 1.45cm 1.22cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8.5pt; } }
@page :first { margin: 1.2cm; @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "Kaiti TC", "Plangothic P1", "Plangothic P2", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.58; font-size:9.65pt; text-align:left; }
header#title-block-header {
  border: 2pt solid #8b2500;
  outline: 0.8pt solid #d9a449;
  outline-offset: -7pt;
  background: linear-gradient(180deg, #fffdf7 0%, #fbf5e6 100%);
  padding: 5.5cm 1.4cm 5.2cm;
  text-align: center;
  min-height: 15.2cm;
  page-break-after: always;
}
header#title-block-header h1.title {
  border-bottom: 2pt solid #8b2500;
  font-size: 20pt;
  line-height: 1.28;
  color: #8b2500;
  padding-bottom: 0.45cm;
  margin: 0 0 0.55cm;
}
header#title-block-header p.subtitle { font-size: 10.6pt; color: #5b492c; margin: 0 0 0.5cm; }
header#title-block-header p.author { font-size: 9.2pt; color: #3f3422; margin: 0 0 0.35cm; }
header#title-block-header p.date { font-size: 8.8pt; color: #806000; font-weight: bold; margin-top: 0.8cm; }
h1 { color:#8b2500; font-size:14.2pt; border-bottom:2px solid #8b2500;
  padding-bottom:.16em; margin:.85em 0 .32em; break-after: avoid; }
h2 { color:#806000; font-size:11.0pt; border-bottom:1px solid #e6b843;
  padding-bottom:.1em; margin:.7em 0 .24em; break-after: avoid; }
h3 { color:#806000; font-size:9.55pt; margin:.52em 0 .18em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.4em .68em; margin:.46em 0; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.24em 0 .4em 1.35em; padding:0; }
li { margin:.15em 0; }
table { border-collapse:collapse; width:100%; margin:.48em 0; font-size:7.8pt; table-layout: fixed; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.22em .28em; vertical-align:top; text-align:left; overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
em { color:#446690; font-style:italic; } strong { color:#8b2500; }
code { font-family: "Be Vietnam Pro", "Kaiti TC", "Plangothic P1", "Plangothic P2", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.04em .14em; border-radius:2px; font-size:8.0pt; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.55em 0; }
#TOC { page-break-after: always; }
#TOC h2 { color:#8b2500; font-size:13.6pt; border-bottom:2px solid #8b2500; }
#TOC ul { list-style:none; padding-left:1.1em; line-height:1.34; font-size:8.2pt; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:1.1em; padding-top:.5em; border-top:1px solid #d9c89a;
  font-size:8.1pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
.arrow-sym { font-family: "Arial", "Helvetica Neue", sans-serif; font-style: normal; font-weight: normal; }
"""


def _fix_ol_start(html_text: str) -> str:
    return re.sub(
        r'<ol(?![^>]*\bstyle=)([^>]*\bstart="(\d+)"[^>]*)>',
        lambda m: f'<ol{m.group(1)} style="counter-reset: list-item {int(m.group(2)) - 1};">',
        html_text,
    )


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.lstrip().lower().startswith("data:"):
        import weasyprint

        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _clean_md(raw: str) -> str:
    txt = re.sub(r"<!--\s*page\s+\d+\s*-->", "", raw)
    txt = re.sub(r"\n-{3,}\s*\n+(?=#{1,3} )", "\n\n", txt)
    txt = txt.replace(" <-> ", " ↔ ").replace(" -> ", " → ")
    txt = re.sub(r":\*\*([^\s*])", r":** \1", txt)
    fixed_lines: list[str] = []
    for ln in txt.splitlines():
        m_h3 = re.match(r"^###\s+(.+)$", ln)
        if m_h3 and len(m_h3.group(1)) > 110:
            ln = m_h3.group(1)
        if (re.match(r"^>\s+\*[^*]", ln) and ln.rstrip().endswith("*")) or re.search(
            r"(?<!\*)\*[^*\n]+\*\([^)\n]+\)\*[^*\n]*\*(?!\*)", ln
        ):
            ln = re.sub(r"\*\(([^)\n]+)\)\*", r"(\1)", ln)
        if "*(" in ln and ").*" in ln:
            ln = re.sub(
                r"\*\(([^)\n]+)\)\.\*",
                lambda m: "*(" + re.sub(r"\*([^*\n]+)\*", r"«\1»", m.group(1)) + ").*",
                ln,
            )
        fixed_lines.append(ln)
    txt = "\n".join(fixed_lines)
    out: list[str] = []
    for ln in txt.splitlines():
        if (
            out
            and re.match(r"^\s*(?:[-*]|\d+\.)\s+", ln)
            and out[-1].strip()
            and not re.match(r"^\s*(?:[-*]\s+|\d+\.\s+|#|>)", out[-1])
        ):
            out.append("")
        out.append(ln)
    while out and (not out[-1].strip() or re.fullmatch(r"-{3,}", out[-1].strip())):
        out.pop()
    return "\n".join(out)


def _yaml_escape(val: str) -> str:
    return val.replace("\\", "\\\\").replace('"', '\\"').replace("\r", " ").replace("\n", " ")


def build_one(spec: dict[str, str]) -> dict[str, object]:
    import fitz
    import weasyprint

    book_dir = ROOT / "data/restored_books" / spec["book_id"]
    manifest = json.loads((book_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("public_domain") is not True or manifest.get("source_license_spdx") != "PUBLIC-DOMAIN":
        raise RuntimeError(f"Chỉ xuất bản PDF cho sách PUBLIC-DOMAIN: {spec['book_id']}")

    title = _yaml_escape(manifest["title_vi"])
    author = _yaml_escape(manifest["author"])
    subtitle = _yaml_escape(spec["subtitle"])
    cover = (
        "---\n"
        f'title: "{title}"\n'
        f'subtitle: "{subtitle}"\n'
        f'author: "{author}"\n'
        'date: "12/2026"\n'
        "lang: vi\n"
        'toc-title: "Mục lục"\n'
        "---\n\n"
        f"> **Ghi chú biên tập & tôn trọng cổ nhân:** {spec['note']}\n\n"
    )
    body = _clean_md((book_dir / "content.md").read_text(encoding="utf-8"))
    colophon = f'\n\n<div class="colophon">{spec["colophon"]}</div>\n'
    full_md = cover + body + colophon

    out_pdf = ROOT / spec["rel_pdf"]
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "book.md"
        html_path = Path(td) / "book.html"
        md_path.write_text(full_md, encoding="utf-8")
        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(html_path),
                "--from",
                "markdown+pipe_tables+blank_before_blockquote+yaml_metadata_block+fenced_code_blocks",
                "--to", "html5", "--standalone", "--toc", "--toc-depth", "3",
                "--metadata", "lang=vi", "--embed-resources", "--sandbox",
            ],
            check=True,
        )
        html_text = html_path.read_text(encoding="utf-8")
        html_text = html_text.replace("</head>", f"<style>\n{CSS}\n</style>\n</head>", 1)
        html_text = _fix_ol_start(html_text)
        m_body = re.search(r"(<body\b[^>]*>)(.*)(</body>)", html_text, re.DOTALL)
        if m_body:
            b_inner = re.sub(
                r"([→↔⇒⇔])", r'<span class="arrow-sym">\1</span>', m_body.group(2)
            )
            html_text = html_text[: m_body.start(2)] + b_inner + html_text[m_body.end(2) :]
        weasyprint.HTML(
            string=html_text,
            base_url="about:blank",
            url_fetcher=_blocked_url_fetcher,
        ).write_pdf(str(out_pdf))

    doc = fitz.open(str(out_pdf))
    pages = len(doc)
    doc.close()
    size = out_pdf.stat().st_size
    print(f"OK {spec['rel_pdf']}: {pages} pages, {size:,} B")
    return {"rel_pdf": spec["rel_pdf"], "pages": pages, "bytes": size}


def main() -> int:
    for spec in BOOKS:
        build_one(spec)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
