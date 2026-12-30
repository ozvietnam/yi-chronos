#!/usr/bin/env python3
"""Xuất bản Tổng Tập Nghiên Cứu Bát Tự Thực Chứng v1.0 -> PDF A5 (WeasyPrint).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại `docs/nghien-cuu-bat-tu/`
(tuyệt đối không nhúng bản dịch tiếng Việt hiện đại có bản quyền):
- README.md
- 01-GIAI-PHAU-TOAN-HOC-KHI-HAU-VA-3-PHEP-THU-BAC-BO.md
- 02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md
- 03-PHAP-Y-VAN-BAN-THAC-THONG-TIN-VA-TONG-KET-SU-MENH-11-THI-NGHIEM.md
- 04-KIEM-MU-TIM-GIO-SINH-VA-LOI-BAT-BIEN-12-CANH.md
- 05-GIAI-PHAU-THUC-CHUNG-BAT-TU-HA-LAC-VA-QUY-DAO-384-HAO.md
- 06-KIEM-CHUNG-LUC-THONG-KE-N300-BENH-THUOC-VA-KIEM-TOAN-12-MO-DUN.md

Chạy:
    .venv/bin/python3 scripts/publish_bat_tu_thuc_chung_pdf.py
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "docs/nghien-cuu-bat-tu"
OUT_PDF = ROOT / "data/published/bat-tu-thuc-chung-tong-hop-v1.0.pdf"
EDITION_DATE = "12/2026"

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("README.md", "Tổng Quan Phương Pháp Luận"),
    ("01-GIAI-PHAU-TOAN-HOC-KHI-HAU-VA-3-PHEP-THU-BAC-BO.md", "Chương 1 — Giải Phẫu Toán Học, Khí Hậu & 3 Phép Thử Bác Bỏ"),
    ("02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md", "Chương 2 — Độ Mỏng Manh Barnum Thời Gian & Kiểm Mù Lịch Sử"),
    ("03-PHAP-Y-VAN-BAN-THAC-THONG-TIN-VA-TONG-KET-SU-MENH-11-THI-NGHIEM.md", "Chương 3 — Pháp Y Văn Bản, Thác Thông Tin & Tổng Kết 11 Thí Nghiệm"),
    ("04-KIEM-MU-TIM-GIO-SINH-VA-LOI-BAT-BIEN-12-CANH.md", "Chương 4 — Kiểm Mù Tìm Giờ Sinh & Lời Bất Biến 12 Canh"),
    ("05-GIAI-PHAU-THUC-CHUNG-BAT-TU-HA-LAC-VA-QUY-DAO-384-HAO.md", "Chương 5 — Giải Phẫu Thực Chứng Bát Tự Hà Lạc & Quỹ Đạo 384 Hào"),
    ("06-KIEM-CHUNG-LUC-THONG-KE-N300-BENH-THUOC-VA-KIEM-TOAN-12-MO-DUN.md", "Chương 6 — Kiểm Chứng Thống Kê N=300, Bệnh–Thuốc & Kiểm Toán 12 Mô-đun"),
)

CSS = """
@page { size: A5; margin: 1.7cm 1.4cm 1.9cm 1.4cm;
  @bottom-center { content: counter(page); color:#9a7b3a; font-size:8.5pt; } }
@page :first { @bottom-center { content: ""; } }
body { font-family: Georgia, "Times New Roman", "Noto Serif", serif;
  color:#2b2b2b; line-height:1.55; font-size:9.2pt; text-align:justify; }
h1 { color:#ba4d00; font-size:15.5pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.2em; margin:1.2em 0 .55em; page-break-before: always; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:11.8pt; border-bottom:1px solid #e6b843;
  padding-bottom:.12em; margin:1em 0 .4em; }
h3 { color:#806000; font-size:10.2pt; margin:.8em 0 .3em; }
h4 { color:#5a4a2a; font-size:9.4pt; margin:.7em 0 .25em; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.5em .8em; margin:.75em 0; font-style:italic; color:#5a4a2a; }
table { border-collapse:collapse; width:100%; margin:.75em 0; font-size:7.6pt; table-layout:fixed; word-wrap:break-word; }
th,td { border:1px solid #ddd; padding:.28em .38em; vertical-align:top; text-align:left; }
th { background:#fff3d6; color:#806000; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { background:#f4efe6; padding:.04em .22em; border-radius:2px; font-size:7.8pt; word-break:break-word; }
pre { background:#f4efe6; padding:.5em .7em; border-radius:3px; font-size:7.4pt; white-space:pre-wrap; word-break:break-word; }
hr { border:none; border-top:1px solid #e0d4b8; margin:1em 0; }
#TOC { page-break-after: always; }
#TOC ul { list-style:none; padding-left:1em; } #TOC a { color:#806000; text-decoration:none; }
"""

COVER = """---
title: "BÁT TỰ THỰC CHỨNG — TỔNG TẬP NGHIÊN CỨU v1.0"
subtitle: "6 Chuyên Khảo Đo Đạc Thiên Văn JPL DE440s, Tỷ Lệ Nền & Kiểm Định Bác Bỏ Monte Carlo"
author: "Viện Bát Tự Thực Chứng · YI-CHRONOS"
date: "{date}"
lang: vi
---

"""


def _demote_headings(md: str) -> str:
    """Hạ một bậc các tiêu đề #..#### ngoài khối code để nằm gọn dưới # Chương N."""
    out: list[str] = []
    in_fence = False
    for line in md.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence and re.match(r"^#{1,5}\s+", line):
            out.append("#" + line)
        else:
            out.append(line)
    return "\n".join(out)


def _strip_first_h1(md: str) -> str:
    lines = md.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            return "\n".join(lines[i + 1 :]).lstrip()
    return md


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.startswith("data:"):
        import weasyprint
        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _build_markdown() -> str:
    parts: list[str] = [COVER.format(date=EDITION_DATE)]
    parts.append(
        "> **Phạm vi bản quyền & phương pháp:** Toàn bộ nội dung trong ấn bản này là **báo cáo nghiên cứu "
        "thực chứng tự chủ** của YI-Chronos (tái lập 100% từ mã nguồn kiểm chứng & dữ liệu `so-lieu-dot-*.json`, "
        "dựa trên lịch thiên văn `JPL DE440s`/`sxtwl` và quy tắc cổ điển thuộc phạm vi công cộng; "
        "không trích dẫn hay phát hành lại bản dịch tiếng Việt hiện đại có bản quyền).\n"
    )
    for fname, ch_title in CHAPTERS:
        src = SRC_DIR / fname
        if not src.is_file():
            raise FileNotFoundError(f"Thiếu chuyên khảo: {src}")
        raw = _strip_first_h1(src.read_text(encoding="utf-8"))
        parts.append(f"\n# {ch_title}\n")
        parts.append(_demote_headings(raw))
        parts.append("")
    parts.append("\n---\n*Hoàn tất biên mục thực chứng — YI-Chronos (12/2026).*\n")
    return "\n".join(parts) + "\n"


def main() -> int:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    master_md = _build_markdown()

    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "bat_tu_thuc_chung.md"
        html_path = Path(td) / "bat_tu_thuc_chung.html"
        css_path = Path(td) / "book.css"
        md_path.write_text(master_md, encoding="utf-8")
        css_path.write_text(CSS, encoding="utf-8")

        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(html_path),
                "--from", "markdown+pipe_tables+blank_before_blockquote+yaml_metadata_block+fenced_code_blocks",
                "--to", "html5", "--standalone", "--toc", "--toc-depth", "2",
                "--metadata", "lang=vi", "--css", str(css_path),
                "--embed-resources",
            ],
            check=True,
        )
        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))
        size_kb = OUT_PDF.stat().st_size // 1024
        print(f"OK PDF: {OUT_PDF} ({size_kb} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
