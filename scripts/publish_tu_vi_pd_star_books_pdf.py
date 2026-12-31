#!/usr/bin/env python3
"""Xuất bản 3 cổ tịch Tinh Mệnh / Thất Chính Tứ Dư thuộc phạm vi công cộng -> PDF A4.

Danh mục (100% PUBLIC-DOMAIN từ `data/restored_books/`):
1. `tu-vi-truong-qua-tinh-tong-pd` -> `data/published/tu-vi-truong-qua-tinh-tong-v1.0.pdf`
2. `tu-vi-tinh-hoc-dai-thanh-quyen-1-3-pd` -> `data/published/tu-vi-tinh-hoc-dai-thanh-quyen-1-3-v1.0.pdf`
3. `tu-vi-tinh-hoc-dai-thanh-quyen-4-10-pd` -> `data/published/tu-vi-tinh-hoc-dai-thanh-quyen-4-10-v1.0.pdf`

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_tu_vi_pd_star_books_pdf.py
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
        "tu-vi-truong-qua-tinh-tong-pd",
        "data/published/tu-vi-truong-qua-tinh-tong-v1.0.pdf",
        "Thất Chính Tứ Dư (Cổ Tịch Phạm Vi Công Cộng)",
    ),
    (
        "tu-vi-tinh-hoc-dai-thanh-quyen-1-3-pd",
        "data/published/tu-vi-tinh-hoc-dai-thanh-quyen-1-3-v1.0.pdf",
        "Khâm Định Tinh Học Đại Thành — Quyển 1–3 (Tứ Khố Toàn Thư)",
    ),
    (
        "tu-vi-tinh-hoc-dai-thanh-quyen-4-10-pd",
        "data/published/tu-vi-tinh-hoc-dai-thanh-quyen-4-10-v1.0.pdf",
        "Khâm Định Tinh Học Đại Thành — Quyển 4–10 (Tứ Khố Toàn Thư)",
    ),
)

# Be Vietnam Pro + Helvetica Neue .arrow-sym đảm bảo ToUnicode tiếng Việt sạch & loại bỏ U+FE0E của Pandoc.
CSS = """
@page { size: A4; margin: 1.48cm 1.26cm 1.62cm 1.26cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8.3pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.56; font-size:9.35pt; text-align:left; }
h1 { color:#ba4d00; font-size:13.8pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.18em; margin:1.15em 0 .45em; break-after: avoid; }
h1:first-of-type { margin-top: .2em; }
h2 { color:#806000; font-size:11.5pt; border-bottom:1px solid #e6b843;
  padding-bottom:.12em; margin:.85em 0 .35em; break-after: avoid; }
h3 { color:#806000; font-size:10.2pt; margin:.7em 0 .25em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.48em .75em; margin:.65em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.4em 0 .55em 1.25em; padding:0; }
li { margin:.18em 0; }
table { border-collapse:collapse; width:100%; margin:.65em 0; font-size:8.4pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.28em .38em; vertical-align:top; text-align:left; overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Courier New", "PingFang SC", "Arial Unicode MS", monospace;
  background:#f4efe6; padding:.04em .16em; border-radius:2px; font-size:8.2pt; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.85em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:14pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.4; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:1.1em; padding-top:.5em; border-top:1px solid #d9c89a;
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
    # Xóa đường kẻ `---` ngay trước tiêu đề `# ` để không sinh trang trắng hay trang mồ côi
    txt = re.sub(r"\n-{3,}\s*\n+(?=# )", "\n\n", txt)
    txt = txt.replace(" <-> ", " ↔ ").replace(" -> ", " → ")
    # Tách dòng trống trước danh sách Markdown để tránh xuất `**` thô
    out: list[str] = []
    for ln in txt.splitlines():
        if out and re.match(r"^\s*(?:[-*]|\d+\.)\s+", ln) and out[-1].strip() and not re.match(r"^\s*(?:[-*]\s+|\d+\.\s+|#|>)", out[-1]):
            out.append("")
        out.append(ln)
    while out and (not out[-1].strip() or re.fullmatch(r"-{3,}", out[-1].strip())):
        out.pop()
    return "\n".join(out)


def build_one(book_id: str, rel_pdf: str, subtitle: str) -> None:
    book_dir = ROOT / "data/restored_books" / book_id
    manifest = json.loads((book_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("public_domain") is not True or manifest.get("source_license_spdx") != "PUBLIC-DOMAIN":
        raise RuntimeError(f"Chỉ xuất bản PDF cho sách PUBLIC-DOMAIN: {book_id}")
    title = manifest["title_vi"].replace('"', "'")
    author = manifest.get("author", "Cổ tịch khuyết danh").replace('"', "'")
    cover = (
        "---\n"
        f'title: "{title}"\n'
        f'subtitle: "{subtitle}"\n'
        f'author: "{author}"\n'
        'date: "12/2026"\n'
        "lang: vi\n"
        'toc-title: "Mục lục"\n'
        "---\n\n"
        "> **Ghi chú biên tập & tôn trọng cổ nhân:** Văn bản phục dựng thuộc **phạm vi công cộng**. "
        "Mọi quy luật tinh mệnh cổ điển được lưu giữ trung thực như **kinh nghiệm cổ nhân** "
        "phục vụ nghiên cứu lịch sử thiên văn và văn hóa Đông phương — không dùng để phán định số phận cứng.\n\n"
    )
    body = _clean_md((book_dir / "content.md").read_text(encoding="utf-8"))
    colophon = (
        '\n\n<div class="colophon">Ấn bản PDF phạm vi công cộng — '
        "Tủ sách Cổ Tịch · YI-Chronos (12/2026).</div>\n"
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
        html_text = _fix_ol_start(html_text)
        html_text = re.sub(r"([↔→])[\ufe0e\ufe0f]?", r'<span class="arrow-sym">\1</span>', html_text)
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
