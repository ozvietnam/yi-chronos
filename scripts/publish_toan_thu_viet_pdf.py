#!/usr/bin/env python3
"""Xuất bản `Tử Vi Đẩu Số Toàn Thư` (La Hồng Tiên, thời Minh · nguyên văn Hán + phiên âm Hán-Việt, PUBLIC-DOMAIN) → PDF A5.

Pipeline: `data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md` (107 trang, 345.937 ký tự)
  → chuẩn hóa 6 tiêu đề Quyển–Phần kèm slug ASCII (`{#quyen-...}`) cho mục lục clickable tương thích mọi trình đọc
  → bọc các khối sơ đồ 12 cung ASCII (`-----` / `| ... |`) vào `<pre>` monospace giữ nguyên khung bảng
  → pandoc HTML5 standalone + CSS serif song ngữ Việt–Hán (`BiauKaiTC` / `Apple LiSung`)
  → WeasyPrint → `data/published/tu-vi-dau-so-toan-thu-viet-v1.0.pdf`.

Cách chạy:
    .venv/bin/python3 scripts/publish_toan_thu_viet_pdf.py
    # hoặc chỉ định tệp nguồn ngoài worktree:
    .venv/bin/python3 scripts/publish_toan_thu_viet_pdf.py --src <duong-dan-content.md> --date 30/12/2026
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SRC = ROOT / "data/restored_books/tu-vi-dau-so-toan-thu-viet/content.md"
OUT = ROOT / "data/published"

CSS = """
@page {
  size: A5;
  margin: 1.7cm 1.4cm 1.9cm 1.4cm;
  @bottom-center { content: counter(page); color: #8c6d3f; font-size: 8.5pt; font-family: Georgia, serif; }
}
@page :first { @bottom-center { content: ""; } }
body {
  font-family: Georgia, "BiauKaiTC", "Apple LiSung", "Arial Unicode MS", serif;
  color: #2b2620;
  line-height: 1.56;
  font-size: 9.5pt;
  text-align: left;
}
h1 {
  color: #9e3f08;
  font-size: 15pt;
  border-bottom: 1.5pt solid #9e3f08;
  padding-bottom: .22em;
  margin: 1.1em 0 .6em;
  page-break-before: always;
}
h1:first-of-type { page-break-before: avoid; }
p { margin: .34em 0; }
pre, code {
  font-family: "Courier New", "DejaVu Sans Mono", "BiauKaiTC", "Arial Unicode MS", monospace;
  font-size: 5.2pt;
  line-height: 1.24;
  white-space: pre;
  color: #2b2620;
}
pre {
  background: #fbf8f1;
  border: 0.6pt solid #dfd0b2;
  padding: .4em .45em;
  margin: .6em 0;
  page-break-inside: avoid;
}
pre.wide-chart {
  font-size: 3.7pt;
  line-height: 1.28;
  padding: .35em .35em;
}
pre.wide-chart code {
  font-size: 3.7pt;
}
.abstract {
  border-left: 3pt solid #c49746;
  background: #faf5e8;
  padding: .6em .9em;
  margin: 1.1em 0;
  font-size: 8.8pt;
  color: #4f422b;
}
.abstract-title { font-weight: bold; color: #705014; margin-bottom: .25em; }
#TOC { page-break-after: always; }
#TOC ul { list-style: none; padding-left: 1em; }
#TOC a { color: #705014; text-decoration: none; }
.title-block-header { text-align: center; }
"""

COVER = """---
title: "TỬ VI ĐẨU SỐ TOÀN THƯ (HÁN – HÁN-VIỆT)"
subtitle: "La Hồng Tiên (thời Minh) · Nguyên văn Hán cổ & phiên âm Hán-Việt · Dị bản đối chiếu"
author: "Phạm vi công cộng (PUBLIC-DOMAIN) · YI-Chronos — Thư viện Đông phương học thực chứng"
date: "{date}"
lang: vi
abstract-title: "Ghi chú nhận thức, chất lượng lớp chữ & bản quyền"
abstract: "Tác phẩm phục dựng nguyên trạng từ văn bản lớp chữ (107 trang nguồn, 345.937 ký tự), gồm nguyên văn chữ Hán và phiên âm Hán-Việt (không phải bản dịch nghĩa hiện đại). Đã kiểm định không có chú thích hay thông tin bản quyền hiện đại; thuộc phạm vi công cộng (PUBLIC-DOMAIN) của cổ thư thời Minh để đối chiếu dị bản với Toàn Thư Hán và Đạo Tạng (1445 CE). Bản v1.0 giữ nguyên một số lỗi đánh máy phiên âm của tệp nguồn (ví dụ: 'Đấu sổ', 'Thiên ky', 'Liêm chân', 'phân chúc'). Mọi diễn giải cổ thư là di sản văn hóa và kinh nghiệm cổ nhân mang tính xác suất tham khảo — không phải phán định số phận tuyệt đối."
---

"""

_SECTION_SLUGS = {
    "Quyển 1 - Phần 1": "quyen-1-phan-1",
    "Quyển 1 - Phần 2": "quyen-1-phan-2",
    "Quyển 2 - Phần 1": "quyen-2-phan-1",
    "Quyển 2 - Phần 2": "quyen-2-phan-2",
    "Quyển 2 - Phần 3": "quyen-2-phan-3",
    "Quyển 3": "quyen-3",
}


def _is_chart_line(s: str) -> bool:
    """Nhận diện dòng khung sơ đồ 12 cung ASCII (`-----`, `---+---`, `| ... |`)."""
    t = s.replace("\xa0", " ").strip()
    if not t:
        return False
    if t.startswith("|") or t.endswith("|"):
        return True
    if re.match(r"^[—–―\-+_=]{8,}$", t):
        return True
    if re.search(r"[—–―\-]{5,}", t) and ("+" in t or re.search(r"[—–―\-]{5,}.+[—–―\-]{5,}", t) or any(k in t for k in ("局", "宮", "宫", "命", "cục", "Cục"))):
        return True
    return False


def _normalize_markdown(raw: str) -> str:
    """Chuẩn hóa 6 tiêu đề Quyển–Phần kèm ASCII slug và bọc đồ hình ASCII trong `<pre>` monospace."""
    src_lines = [unicodedata.normalize("NFC", ln) for ln in raw.splitlines()]
    out: list[str] = []
    i = 0
    n = len(src_lines)
    while i < n:
        ln = src_lines[i]
        stripped = ln.strip()
        m = re.match(r"^\*\*Tử Vi Đẩu Số Toàn Thư\s*[-–]\s*(Quyển[^*]+)\*\*$", stripped)
        if m:
            label = m.group(1).strip()
            slug = _SECTION_SLUGS.get(label, re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-"))
            out.append("")
            out.append(f"# Tử Vi Đẩu Số Toàn Thư — {label} {{#{slug}}}")
            out.append("")
            i += 1
            continue

        if _is_chart_line(ln):
            block: list[str] = []
            # Gom cả khối sơ đồ ASCII (cho phép dòng trống đơn nằm giữa hai dòng sơ đồ)
            while i < n:
                cur = src_lines[i]
                if _is_chart_line(cur):
                    block.append(cur.replace("\xa0", " ").rstrip())
                    i += 1
                elif not cur.strip() and i + 1 < n and _is_chart_line(src_lines[i + 1]):
                    block.append("")
                    i += 1
                else:
                    break
            # Chỉ bọc code block nếu khối thực sự có khung nhiều dòng (tránh bọc nhầm gạch phân cách ngắn)
            if len(block) >= 3 or any("|" in b for b in block):
                out.append("")
                import html as _html
                def _disp_w(s: str) -> int:
                    return sum(2 if ord(ch) > 0x2E7F else 1 for ch in s)
                max_w = max((_disp_w(b) for b in block), default=0)
                cls = ' class="wide-chart"' if max_w > 70 else ""
                out.append(f"<pre{cls}><code>" + _html.escape("\n".join(block)) + "</code></pre>")
                out.append("")
            else:
                out.extend(["", "* * *", ""])
            continue

        out.append(ln)
        i += 1
    return "\n".join(out) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC)
    parser.add_argument("--date", default="30/12/2026")
    args = parser.parse_args()
    src: Path = args.src
    if not src.is_file():
        print(f"THIẾU nguồn: {src}", file=sys.stderr)
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    body = _normalize_markdown(src.read_text(encoding="utf-8"))
    master = COVER.format(date=args.date) + body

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
