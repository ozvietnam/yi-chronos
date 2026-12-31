#!/usr/bin/env python3
"""Xuất bản ấn phẩm `Khâm Định Hiệp Kỷ Biện Phương Thư — Bản Nguyên & Nghĩa Lệ` -> PDF A4.

Nguồn: `data/restored_books/lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd/` (`PUBLIC-DOMAIN`, 1741).
Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_hiep_ky_ban_nguyen_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd"
REL_PDF = "data/published/hiep-ky-bien-phuong-ban-nguyen-v1.0.pdf"

CSS = """
@page { size: A4; margin: 1.18cm 1.06cm 1.32cm 1.06cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8.2pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Plangothic P1", "Plangothic P2", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.41; font-size:8.3pt; text-align:left; }
h1 { color:#ba4d00; font-size:12.6pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.14em; margin:.8em 0 .28em; break-after: avoid; }
h2 { color:#806000; font-size:10.0pt; border-bottom:1px solid #e6b843;
  padding-bottom:.07em; margin:.66em 0 .2em; break-after: avoid; }
h3 { color:#806000; font-size:8.9pt; margin:.5em 0 .16em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.36em .64em; margin:.42em 0; color:#5a4a2a; }
ul, ol { margin:.22em 0 .36em 1.3em; padding:0; }
li { margin:.12em 0; }
table { border-collapse:collapse; width:100%; margin:.42em 0; font-size:7.1pt; table-layout: fixed; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.19em .25em; vertical-align:top; text-align:left; overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Plangothic P1", "Plangothic P2", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.03em .12em; border-radius:2px; font-size:7.5pt; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.52em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13.4pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.3; font-size:7.9pt; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:1.0em; padding-top:.44em; border-top:1px solid #d9c89a;
  font-size:8.0pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
.arrow-sym { font-family: "Helvetica Neue", "Arial", sans-serif; font-style: normal; font-weight: normal; }
"""


def _fix_ol_start(html: str) -> str:
    """Bù lỗi WeasyPrint 68.1 bỏ qua thuộc tính start='N' trên thẻ <ol>."""
    return re.sub(
        r'<ol([^>]*\bstart="(\d+)"[^>]*)>',
        lambda m: f'<ol{m.group(1)} style="counter-reset: list-item {int(m.group(2)) - 1};">',
        html,
    )


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.lower().startswith("data:"):
        import weasyprint
        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _clean_md(raw: str) -> str:
    txt = re.sub(r"<!--\s*page\s+\d+\s*-->", "", raw)
    txt = re.sub(r"\n-{3,}\s*\n+(?=#{1,3} )", "\n\n", txt)
    txt = txt.replace(" <-> ", " ↔ ").replace(" -> ", " → ")
    fixed_lines: list[str] = []
    for ln in txt.splitlines():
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


def main() -> int:
    book_dir = ROOT / "data/restored_books" / BOOK_ID
    manifest = json.loads((book_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("public_domain") is not True or manifest.get("source_license_spdx") != "PUBLIC-DOMAIN":
        raise RuntimeError(f"Chỉ xuất bản PDF cho sách PUBLIC-DOMAIN: {BOOK_ID}")

    title = _yaml_escape(manifest["title_vi"])
    author = _yaml_escape(manifest.get("author", "Doãn Lộc · Mai Cốc Thành (1741)"))
    cover = (
        "---\n"
        f'title: "{title}"\n'
        'subtitle: "Triều Thanh (1741) · Âm Dương Ngũ Hành · Lục Giáp Nạp Âm · Nhị Thập Tứ Sơn (Phạm Vi Công Cộng)"\n'
        f'author: "{author}"\n'
        'date: "12/2026"\n'
        "lang: vi\n"
        'toc-title: "Mục lục"\n'
        "---\n\n"
        "> **Ghi chú biên tập & tôn trọng cổ nhân:** Ấn bản phục dựng *Khâm Định Hiệp Kỷ Biện Phương Thư* "
        "(Bản Nguyên & Nghĩa Lệ, soạn năm 1741), thuộc **phạm vi công cộng**. Nội dung trình bày trung thực "
        "hệ lịch pháp, thiên văn cổ điển và phép Trạch Nhật như **kinh nghiệm cổ nhân** — không phán định số phận cứng.\n\n"
    )
    body = _clean_md((book_dir / "content.md").read_text(encoding="utf-8"))
    colophon = (
        '\n\n<div class="colophon">Ấn bản PDF phạm vi công cộng — '
        "Tủ sách Lịch Pháp &amp; Trạch Nhật Cổ Điển · YI-Chronos (12/2026).</div>\n"
    )
    full_md = cover + body + colophon

    out_pdf = ROOT / REL_PDF
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "hiep_ky_1.md"
        html_path = Path(td) / "hiep_ky_1.html"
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
        html_text = re.sub(r"([↔→])[\ufe0e\ufe0f]?", r'<span class="arrow-sym">\1</span>', html_text)
        html_path.write_text(html_text, encoding="utf-8")

        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(out_pdf))
    print(f"OK {BOOK_ID} -> {REL_PDF} ({out_pdf.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
