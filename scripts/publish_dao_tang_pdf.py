#!/usr/bin/env python3
"""Xuất bản `Đạo Tạng Tử Vi Đẩu Số` (1445 CE, PUBLIC-DOMAIN) → PDF A5 chuẩn nhà (6/6 PDF).

Pipeline: `data/restored_books/dao-tang-tu-vi-dau-so/content.md`
  → chuẩn hóa tiêu đề Quyển (`#`) và bỏ dòng kết quyển trùng cho mục lục clickable (`6` mục)
  → pandoc HTML5 standalone + CSS serif song ngữ Việt–Hán (`BiauKaiTC` / `Apple LiSung`)
  → WeasyPrint → `data/published/dao-tang-tu-vi-dau-so-v1.0.pdf`.

Cách chạy:
    .venv/bin/python3 scripts/publish_dao_tang_pdf.py
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/restored_books/dao-tang-tu-vi-dau-so/content.md"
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
  line-height: 1.58;
  font-size: 9.8pt;
  text-align: left;
}
h1 {
  color: #9e3f08;
  font-size: 16pt;
  border-bottom: 1.5pt solid #9e3f08;
  padding-bottom: .22em;
  margin: 1.2em 0 .6em;
  page-break-before: always;
}
h1:first-of-type { page-break-before: avoid; }
h2 {
  color: #705014;
  font-size: 12pt;
  border-bottom: 0.75pt solid #d8c08d;
  padding-bottom: .12em;
  margin: 1em 0 .4em;
}
p { margin: .38em 0; }
.abstract {
  border-left: 3pt solid #c49746;
  background: #faf5e8;
  padding: .6em .9em;
  margin: 1.1em 0;
  font-size: 9pt;
  color: #4f422b;
}
.abstract-title { font-weight: bold; color: #705014; margin-bottom: .25em; }
#TOC { page-break-after: always; }
#TOC ul { list-style: none; padding-left: 1em; }
#TOC a { color: #705014; text-decoration: none; }
.title-block-header { text-align: center; }
"""

COVER = """---
title: "ĐẠO TẠNG TỬ VI ĐẨU SỐ"
subtitle: "Bản song ngữ Hán cổ & Hán-Việt · Cổ thư Minh Chính Thống Đạo Tạng (1445 CE)"
author: "Phạm vi công cộng (PUBLIC-DOMAIN) · YI-Chronos — Thư viện Đông phương học thực chứng"
date: "{date}"
lang: vi
abstract-title: "Ghi chú nhận thức & bản quyền"
abstract: "Tác phẩm thuộc phạm vi công cộng (PUBLIC-DOMAIN), phục dựng nguyên trạng từ văn bản Đạo Tạng Tử Vi Đẩu Số (49 trang nguồn, 163.423 ký tự Hán – Hán-Việt). Mọi diễn giải cổ thư được giữ như di sản văn hóa và kinh nghiệm cổ nhân mang tính xác suất tham khảo — không phải phán định số phận tuyệt đối."
---

"""


def _normalize_markdown(raw: str) -> str:
    """Chuyển tiêu đề Quyển thành `# ` và chỉ gắn `## ` cho dòng đầu mỗi Quyển (bỏ dòng kết quyển trùng)."""
    lines: list[str] = []
    seen_vol_zh: set[str] = set()
    for ln in raw.splitlines():
        s = ln.strip()
        m = re.match(r"^\*\*Đạo Tạng Tử Vi Đẩu Số\s*[-–]\s*(Quy[^*]+)\*\*$", s)
        if m:
            lines.append("")
            lines.append(f"# Đạo Tạng Tử Vi Đẩu Số — {m.group(1).strip()}")
            lines.append("")
            continue
        if re.match(r"^紫微斗數卷之[一二三四五六七八九十]+$", s):
            if s not in seen_vol_zh:
                seen_vol_zh.add(s)
                lines.append(f"## {s}")
            else:
                lines.append(f"**{s}**")
            lines.append("")
            continue
        lines.append(ln)
    return "\n".join(lines) + "\n"


def main() -> int:
    if not SRC.is_file():
        print(f"THIẾU nguồn: {SRC}", file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    body = _normalize_markdown(SRC.read_text(encoding="utf-8"))
    master = COVER.format(date=datetime.now().strftime("%d/%m/%Y")) + body

    with tempfile.TemporaryDirectory() as td:
        md = Path(td) / "dao_tang.md"
        html = Path(td) / "dao_tang.html"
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
                "2",
                "--metadata",
                "lang=vi",
                "--css",
                str(css),
                "--embed-resources",
            ],
            check=True,
        )
        out_pdf = OUT / "dao-tang-tu-vi-dau-so-v1.0.pdf"
        from weasyprint import HTML

        HTML(filename=str(html)).write_pdf(str(out_pdf))
        size_kb = out_pdf.stat().st_size // 1024
        print(f"PDF OK: {out_pdf} ({size_kb} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
