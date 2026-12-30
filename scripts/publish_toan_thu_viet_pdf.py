#!/usr/bin/env python3
"""Xuất bản `Tử Vi Đẩu Số Toàn Thư` (bản dịch Việt cổ điển La Hồng Tiên, PUBLIC-DOMAIN) → PDF A5.

Pipeline: `data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md` (107 trang, 345.937 ký tự)
  → chuẩn hóa 6 tiêu đề Quyển–Phần thành `# ` (loại bỏ dòng trùng để mục lục clickable đúng 6 mục)
  → pandoc HTML5 standalone + CSS serif song ngữ Việt–Hán (`BiauKaiTC` / `Apple LiSung`)
  → WeasyPrint → `data/published/tu-vi-dau-so-toan-thu-viet-v1.0.pdf`.

Cách chạy:
    .venv/bin/python3 scripts/publish_toan_thu_viet_pdf.py
    # hoặc chỉ định thư mục nguồn ngoài worktree:
    .venv/bin/python3 scripts/publish_toan_thu_viet_pdf.py --src <duong-dan-content.md>
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import unicodedata
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = ROOT / "data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md"
OUT = ROOT / "data/published"

CSS = """
@page {
  size: A5;
  margin: 1.7cm 1.5cm 1.9cm 1.5cm;
  @bottom-center { content: counter(page); color: #8c6d3f; font-size: 8.5pt; }
}
@page :first { @bottom-center { content: ""; } }
body {
  font-family: Georgia, "Times New Roman", "BiauKaiTC", "Apple LiSung", "Arial Unicode MS", serif;
  color: #2b2620;
  line-height: 1.56;
  font-size: 9.6pt;
  text-align: left;
}
h1 {
  color: #9e3f08;
  font-size: 15.5pt;
  border-bottom: 1.5pt solid #9e3f08;
  padding-bottom: .22em;
  margin: 1.1em 0 .6em;
  page-break-before: always;
}
h1:first-of-type { page-break-before: avoid; }
h2 {
  color: #705014;
  font-size: 11.5pt;
  border-bottom: 0.75pt solid #d8c08d;
  padding-bottom: .12em;
  margin: .9em 0 .35em;
}
p { margin: .34em 0; }
.abstract {
  border-left: 3pt solid #c49746;
  background: #faf5e8;
  padding: .6em .9em;
  margin: 1.1em 0;
  font-size: 8.9pt;
  color: #4f422b;
}
.abstract-title { font-weight: bold; color: #705014; margin-bottom: .25em; }
#TOC { page-break-after: always; }
#TOC ul { list-style: none; padding-left: 1em; }
#TOC a { color: #705014; text-decoration: none; }
.title-block-header { text-align: center; }
"""

COVER = """---
title: "TỬ VI ĐẨU SỐ TOÀN THƯ (BẢN SONG NGỮ VIỆT)"
subtitle: "La Hồng Tiên · Song ngữ Hán cổ & Hán-Việt · Dị bản đối chiếu cùng Toàn Thư Hán & Đạo Tạng"
author: "Phạm vi công cộng (PUBLIC-DOMAIN) · YI-Chronos — Thư viện Đông phương học thực chứng"
date: "{date}"
lang: vi
abstract-title: "Ghi chú nhận thức & bản quyền"
abstract: "Tác phẩm phục dựng nguyên trạng từ văn bản lớp chữ chuẩn (107 trang nguồn, 345.937 ký tự Hán – Hán-Việt), thuộc phạm vi công cộng (PUBLIC-DOMAIN). Đây là dị bản lịch sử để đối chiếu văn bản học với Toàn Thư Hán và Đạo Tạng (1445 CE). Mọi diễn giải cổ thư được giữ như di sản văn hóa và kinh nghiệm cổ nhân mang tính xác suất tham khảo — không phải phán định số phận tuyệt đối."
---

"""


def _normalize_markdown(raw: str) -> str:
    """Chuyển 6 tiêu đề Quyển–Phần thành `# ` để tạo mục lục clickable đúng 6 mục."""
    lines: list[str] = []
    for ln in raw.splitlines():
        nfc = unicodedata.normalize("NFC", ln.strip())
        m = re.match(r"^\*\*Tử Vi Đẩu Số Toàn Thư\s*[-–]\s*(Quyển[^*]+)\*\*$", nfc)
        if m:
            lines.append("")
            lines.append(f"# Tử Vi Đẩu Số Toàn Thư — {m.group(1).strip()}")
            lines.append("")
            continue
        if re.match(r"^[—–―\-_=]{5,}$", nfc):
            lines.append("")
            lines.append("* * *")
            lines.append("")
            continue
        lines.append(unicodedata.normalize("NFC", ln))
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC)
    args = parser.parse_args()
    src: Path = args.src
    if not src.is_file():
        print(f"THIẾU nguồn: {src}", file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    body = _normalize_markdown(src.read_text(encoding="utf-8"))
    master = COVER.format(date=datetime.now().strftime("%d/%m/%Y")) + body

    with tempfile.TemporaryDirectory() as td:
        md = Path(td) / "toan_thu_viet.md"
        html = Path(td) / "toan_thu_viet.html"
        css = Path(td) / "book.css"
        md.write_text(master, encoding="utf-8")
        css.write_text(CSS, encoding="utf-8")
        subprocess.run(
            [
                "pandoc",
                str(md),
                "-o",
                str(html),
                "--from",
                "markdown+hard_line_breaks+yaml_metadata_block",
                "--to",
                "html5",
                "--standalone",
                "--toc",
                "--toc-depth",
                "1",
                "--metadata",
                "lang=vi",
                "--css",
                str(css),
                "--embed-resources",
            ],
            check=True,
        )
        out_pdf = OUT / "tu-vi-dau-so-toan-thu-viet-v1.0.pdf"
        from weasyprint import HTML

        HTML(filename=str(html)).write_pdf(str(out_pdf))
        print(f"PDF OK: {out_pdf} ({out_pdf.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
