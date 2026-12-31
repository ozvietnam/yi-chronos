#!/usr/bin/env python3
"""Xuất bản ấn phẩm song ngữ Hán–Việt `Hoàng Cực Kinh Thế — Quan Vật Nội Ngoại Thiên Tinh Hoa` -> PDF A4.

Nguồn: `data/restored_books/ha-lac-hoang-cuc-kinh-the-quan-vat-pd/` (`PUBLIC-DOMAIN`, Thiệu Ung thời Bắc Tống).
Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_hoang_cuc_quan_vat_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "ha-lac-hoang-cuc-kinh-the-quan-vat-pd"
REL_PDF = "data/published/hoang-cuc-kinh-the-quan-vat-v1.0.pdf"

# Be Vietnam Pro + PingFang SC + Plangothic P1/P2 (OFL-1.1, CJK Ext-A/B/C) + Helvetica Neue .arrow-sym.
CSS = """
@page { size: A4; margin: 1.32cm 1.15cm 1.48cm 1.15cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8.3pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Plangothic P1", "Plangothic P2", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.45; font-size:8.5pt; text-align:left; }
h1 { color:#ba4d00; font-size:14.0pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.18em; margin:.95em 0 .42em; break-after: avoid; }
h2 { color:#806000; font-size:11.0pt; border-bottom:1px solid #e6b843;
  padding-bottom:.1em; margin:.82em 0 .3em; break-after: avoid; }
h3 { color:#806000; font-size:9.6pt; margin:.68em 0 .25em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.42em .7em; margin:.52em 0; color:#5a4a2a; }
ul, ol { margin:.32em 0 .48em 1.25em; padding:0; }
li { margin:.16em 0; }
table { border-collapse:collapse; width:100%; margin:.52em 0; font-size:7.6pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.24em .3em; vertical-align:top; text-align:left; overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Plangothic P1", "Plangothic P2", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.03em .12em; border-radius:2px; font-size:7.8pt; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.68em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13.4pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.4; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:1.0em; padding-top:.45em; border-top:1px solid #d9c89a;
  font-size:8.0pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
.arrow-sym { font-family: "Helvetica Neue", "Arial", sans-serif; font-style: normal; font-weight: normal; }
"""


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.lstrip().lower().startswith("data:"):
        import weasyprint
        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _clean_md(raw: str) -> str:
    txt = re.sub(r"<!--\s*page\s+\d+\s*-->", "", raw)
    txt = txt.replace(" <-> ", " ↔ ").replace(" -> ", " → ")
    txt = re.sub(r"^==\s*([^=\n]{1,60}?)\s*==\s*$", r"**\1**", txt, flags=re.M)
    txt = re.sub(r"==\s*([^=\n]{1,60}?)\s*==", r"«\1»", txt)
    lines = txt.splitlines()
    for i, ln in enumerate(lines[:5]):
        if ln.startswith("# "):
            lines = lines[i + 1 :]
            break
    while lines and (
        not lines[0].strip()
        or lines[0].strip().startswith("_皇極經世書")
        or re.fullmatch(r"-{3,}", lines[0].strip())
    ):
        lines.pop(0)
    txt = "\n".join(lines)
    txt = re.sub(r"\n-{3,}\s*\n+(?=#{1,3} )", "\n\n", txt)
    out: list[str] = []
    for ln in txt.splitlines():
        if (
            out
            and re.match(r"^\s*[-*]\s+", ln)
            and out[-1].strip()
            and not re.match(r"^\s*(?:[-*]\s+|\d+\.\s+|#|>)", out[-1])
        ):
            out.append("")
        out.append(ln)
    while out and (not out[-1].strip() or re.fullmatch(r"-{3,}", out[-1].strip())):
        out.pop()
    return "\n".join(out)


def main() -> int:
    book_dir = ROOT / "data/restored_books" / BOOK_ID
    manifest = json.loads((book_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("public_domain") is not True or manifest.get("source_license_spdx") != "PUBLIC-DOMAIN":
        raise RuntimeError(f"Chỉ xuất bản PDF cho sách PUBLIC-DOMAIN: {BOOK_ID}")

    title = manifest["title_vi"].replace('"', "'")
    title_orig = manifest.get("title_orig", "").replace('"', "'")
    author = manifest.get("author", "Thiệu Ung (Bắc Tống)").replace('"', "'")
    cover = (
        "---\n"
        f'title: "{title}"\n'
        f'subtitle: "{title_orig} — Triết Học Số Lý & Tổ Hợp Âm Dương Tống Nho (Phạm Vi Công Cộng)"\n'
        f'author: "{author}"\n'
        'date: "12/2026"\n'
        "lang: vi\n"
        'toc-title: "Mục lục"\n'
        "---\n\n"
        "> **Ghi chú biên tập & tôn trọng cổ nhân:** Ấn bản song ngữ Hán–Việt phục dựng từ *Hoàng Cực Kinh Thế — "
        "Quan Vật Nội Ngoại Thiên* thuộc **phạm vi công cộng** (thời Bắc Tống). Tư tưởng số lý "
        "Thiệu Ung được bảo lưu trung thực như di sản triết học — tổ hợp cổ điển phục vụ nghiên cứu đối chiếu học thuật.\n\n"
    )
    body = _clean_md((book_dir / "content.md").read_text(encoding="utf-8"))
    colophon = (
        '\n\n<div class="colophon">Ấn bản PDF song ngữ Hán–Việt phạm vi công cộng — '
        "Tủ sách Cổ Tịch Hà Lạc & Số Lý · YI-Chronos (12/2026).</div>\n"
    )
    full_md = cover + body + colophon

    out_pdf = ROOT / REL_PDF
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "quan_vat.md"
        html_path = Path(td) / "quan_vat.html"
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
        head_part, sep, body_part = html_text.partition("<body")
        if sep:
            body_part = re.sub(r"([↔→])[\ufe0e\ufe0f]?", r'<span class="arrow-sym">\1</span>', body_part)
            html_text = head_part + sep + body_part
        html_path.write_text(html_text, encoding="utf-8")

        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(out_pdf))
    print(f"OK {BOOK_ID} -> {REL_PDF} ({out_pdf.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
