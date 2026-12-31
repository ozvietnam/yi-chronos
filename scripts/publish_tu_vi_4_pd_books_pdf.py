#!/usr/bin/env python3
"""Xuất bản 4 ấn phẩm Tử Vi PUBLIC-DOMAIN còn lại -> PDF A4 (`Be Vietnam Pro` + `Helvetica Neue`).

1. `cach-cuc-toan-thu-q1` -> `data/published/cach-cuc-toan-thu-q1-v1.0.pdf`
2. `chieu-dom-nhap-cot-q4` -> `data/published/chieu-dom-nhap-cot-q4-v1.0.pdf`
3. `so-tay-phep-an-tu-vi` -> `data/published/so-tay-phep-an-tu-vi-v1.0.pdf`
4. `toan-thu-q4-phu-thi` -> `data/published/toan-thu-q4-phu-thi-v1.0.pdf`

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_tu_vi_4_pd_books_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOKS: tuple[tuple[str, str, str], ...] = (
    (
        "cach-cuc-toan-thu-q1",
        "data/published/cach-cuc-toan-thu-q1-v1.0.pdf",
        "Khảo Chứng 134 Cách Cục & 6 Phép Chứng Minh Bất Khả Thi (Phạm Vi Công Cộng)",
    ),
    (
        "chieu-dom-nhap-cot-q4",
        "data/published/chieu-dom-nhap-cot-q4-v1.0.pdf",
        "Khảo Lục Hệ 18 Phi Tinh Quyển 4 (Phạm Vi Công Cộng)",
    ),
    (
        "so-tay-phep-an-tu-vi",
        "data/published/so-tay-phep-an-tu-vi-v1.0.pdf",
        "Đối Chiếu 86 Quy Tắc An Sao & 23 Điểm Khác Biệt (Phạm Vi Công Cộng)",
    ),
    (
        "toan-thu-q4-phu-thi",
        "data/published/toan-thu-q4-phu-thi-v1.0.pdf",
        "Hợp Tuyển 549 Dòng Phú Thi Quyển 4 Kèm Ghi Chú Lịch Sử (Phạm Vi Công Cộng)",
    ),
)

# Be Vietnam Pro + Helvetica Neue .arrow-sym đảm bảo ToUnicode tiếng Việt và glyph `↔` sạch 100%.
CSS = """
@page { size: A4; margin: 1.4cm 1.2cm 1.55cm 1.2cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8.3pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.45; font-size:8.3pt; text-align:left; }
h1 { color:#ba4d00; font-size:13.4pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.18em; margin:1.0em 0 .42em; break-after: avoid; }
h2 { color:#806000; font-size:10.8pt; border-bottom:1px solid #e6b843;
  padding-bottom:.1em; margin:.85em 0 .32em; break-after: avoid; }
h3 { color:#806000; font-size:9.3pt; margin:.65em 0 .22em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.42em .7em; margin:.55em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.35em 0 .5em 1.2em; padding:0; }
li { margin:.15em 0; }
table { border-collapse:collapse; width:100%; margin:.55em 0; font-size:7.3pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.22em .3em; vertical-align:top; text-align:left; overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.03em .14em; border-radius:2px; font-size:7.4pt; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.75em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13.4pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.38; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:1.0em; padding-top:.45em; border-top:1px solid #d9c89a;
  font-size:7.8pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
.arrow-sym { font-family: "Helvetica Neue", "Arial", sans-serif; font-style: normal; font-weight: normal; }
"""


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.lstrip().lower().startswith("data:"):
        import weasyprint
        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _clean_md(raw: str) -> str:
    txt = re.sub(r"<!--\s*page\s+\d+\s*-->", "", raw)
    txt = re.sub(r"\n-{3,}\s*\n+(?=# )", "\n\n", txt)
    out: list[str] = []
    for ln in txt.splitlines():
        if out and re.match(r"^\s*[-*]\s+", ln) and out[-1].strip() and not re.match(r"^\s*(?:[-*]\s+|\d+\.\s+|#|>)", out[-1]):
            out.append("")
        out.append(ln)
    while out and (not out[-1].strip() or re.fullmatch(r"-{3,}", out[-1].strip())):
        out.pop()
    return "\n".join(out)


def _strip_first_h1(md: str) -> str:
    lines = md.splitlines()
    for i, ln in enumerate(lines[:5]):
        if ln.startswith("# "):
            return "\n".join(lines[i + 1 :]).lstrip()
    return md


def build_one(book_id: str, rel_pdf: str, subtitle: str) -> None:
    book_dir = ROOT / "data/restored_books" / book_id
    manifest = json.loads((book_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("public_domain") is not True or manifest.get("source_license_spdx") != "PUBLIC-DOMAIN":
        raise RuntimeError(f"Chỉ xuất bản PDF cho sách PUBLIC-DOMAIN: {book_id}")
    title = manifest["title_vi"].replace('"', "'")
    author = manifest.get("author", "Viện Tử Vi Thực Chứng · YI-Chronos").replace('"', "'")
    title_orig = manifest.get("title_orig", "").replace('"', "'")
    cover = (
        "---\n"
        f'title: "{title}"\n'
        f'subtitle: "{title_orig + " — " if title_orig else ""}{subtitle}"\n'
        f'author: "{author}"\n'
        'date: "12/2026"\n'
        "lang: vi\n"
        'toc-title: "Mục lục"\n'
        "---\n\n"
        "> **Ghi chú biên tập & tôn trọng cổ nhân:** Văn bản phục dựng và khảo chứng thuộc **phạm vi công cộng**. "
        "Mọi quy luật và câu phú cổ truyền được lưu giữ trung thực như **kinh nghiệm cổ nhân** "
        "phục vụ nghiên cứu văn bản học và toán học tổ hợp — không dùng để phán định số phận cứng.\n\n"
    )
    body = _clean_md(_strip_first_h1((book_dir / "content.md").read_text(encoding="utf-8")))
    colophon = (
        '\n\n<div class="colophon">Ấn bản PDF phạm vi công cộng — '
        "Tủ sách Cổ Tịch & Thực Chứng · YI-Chronos (12/2026).</div>\n"
    )
    full_md = cover + body + colophon

    out_pdf = ROOT / rel_pdf
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / f"{book_id}.md"
        html_path = Path(td) / f"{book_id}.html"
        md_path.write_text(full_md, encoding="utf-8")
        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(html_path),
                "--from",
                "markdown+pipe_tables+blank_before_blockquote+yaml_metadata_block+fenced_code_blocks",
                "--to", "html5", "--standalone", "--toc", "--toc-depth", "2",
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
    print(f"OK {book_id} -> {rel_pdf} ({out_pdf.stat().st_size // 1024} KB)")


def main() -> int:
    for bid, rel_pdf, subtitle in BOOKS:
        build_one(bid, rel_pdf, subtitle)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
