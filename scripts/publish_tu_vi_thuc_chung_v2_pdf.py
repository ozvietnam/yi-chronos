#!/usr/bin/env python3
"""Xuất bản Tổng Tập Nghiên Cứu Tử Vi Thực Chứng v2.0 -> PDF (WeasyPrint, A4 chuẩn rộng).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại `docs/nghien-cuu-tu-vi/`
(kết hợp trích dẫn chữ Hán cổ tịch thuộc phạm vi công cộng; tuyệt đối không nhúng bản dịch
tiếng Việt hiện đại có bản quyền hay dữ liệu cá nhân).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_tu_vi_thuc_chung_v2_pdf.py
"""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_pd_research_library_editions import _clean_md_for_reader  # noqa: E402

SRC_DIR = ROOT / "docs/nghien-cuu-tu-vi"
OUT_PDF = ROOT / "data/published/tu-vi-thuc-chung-tong-hop-v2.0.pdf"
EDITION_DATE = "12/2026"

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("00-TONG-MUC-LUC-30-DOT.md", "Tổng Quan Phương Pháp Luận & Mục Lục"),
    ("01-GIAI-PHAU-TOAN-HOC-VA-3-PHEP-THU-BAC-BO.md", "Chương 1 — Đại Số Phép An Tử Vi, 518.400 Lá Số & 3 Phép Thử Bác Bỏ"),
    ("02-GIAI-MA-THIEN-VAN-DAI-SO-AN-VA-DO-DAC-HIEU-NGU-NGHIA.md", "Chương 2 — Thiên Văn JPL DE440s, Đại Số An & Hiệu Ứng Ngữ Nghĩa"),
    ("03-PHAP-Y-114-LA-MAU-PHA-HE-DAO-TANG-VAN-HAN-VA-KIEM-MU-W2-07.md", "Chương 3 — Pháp Y 114 Lá Mẫu Q4, Phả Hệ Đạo Tạng & Kiểm Mù"),
    ("04-GIAI-PHAU-TO-HOP-SAO-TREN-CUNG-TRONG-LUAN-GIAI.md", "Chương 4 — Tổ Hợp Sao Trên Cung & Kinh Nghiệm Cổ Nhân"),
    ("08-LUU-NIEN-12-THANG-DON-TET-CHONG-BARNUM.md", "Chương 5 — Lưu Niên 12 Tháng & Kỷ Luật Chống Barnum"),
    ("09-SO-SANH-6-PHAI-VA-HOP-TUOI-DAU-NAM.md", "Chương 6 — Đối Sánh 6 Trường Phái Tử Vi & Hợp Tuổi Đầu Năm"),
    ("22-DOI-CHIEU-TU-HOA-26-SACH-VA-CHIA-RE-CAN-NHAM.md", "Chương 7 — Tứ Hóa Qua 26 Sách Cổ & Chia Rẽ Mậu–Canh–Nhâm"),
    ("23-CAY-PHA-HE-5-BANG-DO-SANG-VA-DOI-CHIEU-HAN-VIET.md", "Chương 8 — Cây Phả Hệ 5 Bảng Độ Sáng & Đối Chiếu Hán–Việt"),
    ("39-GIAI-PHAU-TOAN-HOC-CHIEU-DOM-KINH-18-PHI-TINH-518K.md", "Chương 9 — Chiếu Đởm Kinh & Hệ Sao Song Song (518.400 Lá)"),
    ("43-LUU-NIEN-12-THANG-TET-2027-DINH-MUI-518K.md", "Chương 10 — Lưu Niên 12 Tháng Tết Đinh Mùi 2027"),
    ("45-HOA-KY-THAN-CU-VA-BAY-TY-LE-NEN-VONG-DOI-518K.md", "Chương 11 — Hóa Kỵ, Thân Cư & Bẫy Tỷ Lệ Nền Vòng Đời"),
    ("54-NHOM-DOI-XUNG-D12-KLEIN4-VA-15-CAP-TRUC-168-O.md", "Chương 12 — Nhóm Đối Xứng D12, Klein-4 & 15 Cặp Trục 168 Ô"),
    ("58-KIEM-DINH-17-DINH-LY-DANG-SON-VA-4-DO-HINH-CO.md", "Chương 13 — Kiểm Định 17 Định Lý Đằng Sơn & 4 Đồ Hình Cổ"),
    ("60-DAI-SO-SONG-LA-DA-TY-VA-GIO-MAT-TROI-6-TINH-VN.md", "Chương 14 — Song Lá Giờ Dạ Tý & Giờ Mặt Trời 6 Tỉnh Việt Nam"),
    ("66-DAI-SO-SONG-HANH-LUU-TRU-VA-DO-PHU-DOC-TIEN-TRINH.md", "Chương 15 — Song Hành Lưu Tinh & Độ Phủ Tư Liệu"),
    ("75-KIEM-TOAN-HOA-KY-MIEU-VUONG-HAM-VA-DEEP-PDF.md", "Chương 16 — Ma Trận 3 Bảng Độ Sáng & Đồng Bộ Hóa Kỵ Toàn Thư"),
    ("76-KIEM-TOAN-CAU-SACH-CHIEU-DOM-CACH-CUC-VA-FROM-BIRTH.md", "Chương 17 — Câu Sách Thật, Chiếu Đởm 19 Sao, 134 Cách Cục & Đính Chính 56/161"),
    ("78-KIEM-TOAN-CUNG-SAU-NGU-UAN-VA-PARADIGM.md", "Chương 18 — Định Lý Chẵn–Lẻ Tam Hợp Lộc Tồn (12/60) & Hệ Khung Nền"),
    ("79-KIEM-TOAN-PHU-THE-SUBPACKAGE-56-LUAT.md", "Chương 19 — Toàn Cảnh 56 Quy Luật Phu Thê & Khép Kín Kiểm Toán"),
)

CSS = """
@page { size: A4; margin: 1.5cm 1.2cm 1.7cm 1.2cm;
  @bottom-center { content: counter(page); color:#9a7b3a; font-size:8.5pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: Georgia, "Times New Roman", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "Apple Symbols", serif;
  color:#2b2b2b; line-height:1.48; font-size:9.2pt; text-align:left; }
h1 { color:#ba4d00; font-size:14.6pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.2em; margin:1.1em 0 .5em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:11.2pt; border-bottom:1px solid #e6b843;
  padding-bottom:.12em; margin:.95em 0 .38em; break-after: avoid; }
h3 { color:#806000; font-size:9.8pt; margin:.75em 0 .28em; break-after: avoid; }
h4 { color:#5a4a2a; font-size:9.1pt; margin:.65em 0 .22em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.48em .75em; margin:.7em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.4em 0 .6em 1.25em; padding:0; }
li { margin:.18em 0; }
table { border-collapse:collapse; width:100%; margin:.7em 0; font-size:7.5pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.26em .36em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
.wide-table { break-inside: auto; }
.wide-table table { font-size:6.8pt; table-layout:auto; width:100%; }
.wide-table th, .wide-table td { padding:.22em .24em; overflow-wrap: break-word; }
.wide-table td code, .wide-table th code { font-size:6.4pt; white-space:normal; overflow-wrap: anywhere; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Menlo", "PingFang SC", "Arial Unicode MS", monospace;
  background:#f4efe6; padding:.04em .18em; border-radius:2px; font-size:7.5pt;
  overflow-wrap: anywhere; }
pre { background:#f4efe6; padding:.5em .7em; border-radius:3px; font-size:7.2pt;
  white-space:pre-wrap; overflow-wrap: anywhere; break-inside: avoid; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.9em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:14pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.42; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.8em; padding-top:.45em; border-top:1px solid #d9c89a;
  font-size:8.2pt; color:#6b5c3e; font-style:italic; }
.arrow-sym { font-family: "Apple Symbols", "Arial Unicode MS", sans-serif; font-weight: normal; }
"""

COVER = """---
title: "TỬ VI THỰC CHỨNG — TỔNG TẬP NGHIÊN CỨU v2.0"
subtitle: "Tổng Quan 79 Chuyên Khảo & 19 Chương Tuyển Chọn: Toán Học Tổ Hợp 518.400 Lá Số, Thiên Văn JPL DE440s, Văn Bản Học Cổ Tịch & Kiểm Định Bác Bỏ"
author: "Viện Tử Vi Thực Chứng · YI-CHRONOS"
date: "{date}"
lang: vi
toc-title: "Mục lục"
---

"""

_REL_LINK_RE = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)([^)]+)\)")
_TABLE_RE = re.compile(r"<table\b[^>]*>.*?</table>", re.DOTALL | re.IGNORECASE)
_DEV_INLINE_RE = re.compile(r"\b(?:PR\s*#\d+|commit\s+[0-9a-f]{7,40}|Iron\s+Rules?(?:\s+#?\d+(?:/#?\d+)*)?|ADR-\d+)\b", re.I)


def _strip_relative_links(md: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in md.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        out.append(line if in_fence else _REL_LINK_RE.sub(r"\1", line))
    return "\n".join(out)


def _strip_first_h1(md: str) -> str:
    lines = md.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            return "\n".join(lines[i + 1 :]).lstrip()
    return md


def _normalize_headings(md: str) -> str:
    lines = md.splitlines()
    in_fence = False
    has_extra_h1 = False
    for ln in lines:
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence and ln.startswith("# "):
            has_extra_h1 = True
            break
    if not has_extra_h1:
        return md
    out: list[str] = []
    in_fence = False
    for ln in lines:
        if ln.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(ln)
            continue
        if not in_fence and re.match(r"^#{1,5}\s+", ln):
            out.append("#" + ln)
        else:
            out.append(ln)
    return "\n".join(out)


def _clean_reader_extra(md: str) -> str:
    """Làm sạch thêm các nhãn vận hành/mã PR nội bộ và chuyển 2 công thức TeX ngắn sang Unicode."""
    out = md.replace(
        r"$$x = (-d) \bmod c, \qquad q = \left\lceil \frac{d}{c} \right\rceil = \frac{d + x}{c}, \qquad \text{Tử Vi}(d, c) = \bigl(1 + q + (-1)^x \cdot x\bigr) \bmod 12$$",
        "**x = (−d) mod c · q = ⌈d / c⌉ = (d + x) / c · Tử Vi(d, c) = (1 + q + (−1)ˣ · x) mod 12**",
    )
    out = out.replace(
        r"x = (-d) \bmod c, \qquad q = \left\lceil \frac{d}{c} \right\rceil = \frac{d + x}{c}, \qquad \text{Tử Vi}(d, c) = \bigl(1 + q + (-1)^x \cdot x\bigr) \bmod 12",
        "x = (−d) mod c · q = ⌈d / c⌉ = (d + x) / c · Tử Vi(d, c) = (1 + q + (−1)ˣ · x) mod 12",
    )
    out = out.replace(r"$\binom{14}{2} = 91$", "C(14, 2) = 91")
    out = out.replace(r"\binom{14}{2} = 91", "C(14, 2) = 91")
    out = _DEV_INLINE_RE.sub("tham chiếu biên tập", out)
    out = re.sub(r"\bfounder_verified(?:\s*(?:>=|<=|==|=)\s*-?\d+)?\b", "đã đối chiếu", out, flags=re.I)
    out = re.sub(r"\biron_rule(?:_warning|_disclaimer|_note)?\b", "lưu ý phương pháp", out, flags=re.I)
    out = out.replace("/Users/", "[đường dẫn nội bộ]/")
    out = out.replace("private/tmp", "[thư mục tạm]")
    return out


def _wrap_wide_tables(html: str, min_cols: int = 7) -> str:
    def _repl(match: re.Match[str]) -> str:
        tbl = match.group(0)
        head_match = re.search(r"<thead\b.*?</thead>", tbl, re.DOTALL | re.IGNORECASE)
        scope = head_match.group(0) if head_match else tbl.split("</tr>", 1)[0]
        cols = len(re.findall(r"<t[hd]\b", scope, re.IGNORECASE))
        if cols >= min_cols:
            return f'<div class="wide-table">{tbl}</div>'
        return tbl

    return _TABLE_RE.sub(_repl, html)


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.startswith("data:"):
        import weasyprint
        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _build_markdown() -> str:
    parts: list[str] = [COVER.format(date=EDITION_DATE)]
    parts.append(
        "> **Phạm vi bản quyền & phương pháp:** Toàn bộ nội dung trong ấn bản này là **báo cáo nghiên cứu "
        "thực chứng tự chủ** của YI-Chronos (tái lập 100% từ phép tính xác định, lịch thiên văn `JPL DE440s` "
        "và trích dẫn ngắn chữ Hán cổ tịch thuộc phạm vi công cộng; tuyệt đối không chứa dữ liệu cá nhân hay "
        "nội dung sách đang còn bản quyền). Mọi quy luật cổ truyền được trình bày với thái độ tôn trọng tác giả "
        "như **kinh nghiệm cổ nhân** mang tính xác suất tham chiếu — không dùng để phán định số phận cứng.\n"
    )
    for fname, ch_title in CHAPTERS:
        src = SRC_DIR / fname
        if not src.is_file():
            raise FileNotFoundError(f"Thiếu chuyên khảo: {src}")
        cleaned = _clean_md_for_reader(
            _strip_relative_links(_strip_first_h1(src.read_text(encoding="utf-8"))),
            drop_section_prefixes=("## 3. Khuyến nghị", "## 4. Tái lập"),
            flatten_headings=False,
        )
        cleaned = _clean_reader_extra(cleaned)
        parts.append(f"\n# {ch_title}\n")
        parts.append(_normalize_headings(cleaned))
        parts.append("")
    parts.append(
        f'\n<div class="colophon">Hoàn tất biên mục thực chứng — Viện Tử Vi Thực Chứng · YI-Chronos ({EDITION_DATE}).</div>\n'
    )
    return "\n".join(parts) + "\n"


def main() -> int:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    master_md = _build_markdown()

    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "tu_vi_thuc_chung_v2.md"
        html_path = Path(td) / "tu_vi_thuc_chung_v2.html"
        md_path.write_text(master_md, encoding="utf-8")

        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(html_path),
                "--from",
                "markdown+pipe_tables+blank_before_blockquote+yaml_metadata_block+fenced_code_blocks+lists_without_preceding_blankline",
                "--to", "html5", "--standalone", "--toc", "--toc-depth", "2",
                "--metadata", "lang=vi",
                "--embed-resources", "--sandbox",
            ],
            check=True,
        )
        html_text = html_path.read_text(encoding="utf-8")
        html_text = html_text.replace("</head>", f"<style>\n{CSS}\n</style>\n</head>", 1)
        html_text = html_text.replace("↔", '<span class="arrow-sym">↔</span>')
        html_text = _wrap_wide_tables(html_text, min_cols=7)
        html_path.write_text(html_text, encoding="utf-8")

        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))
        size_kb = OUT_PDF.stat().st_size // 1024
        print(f"OK PDF: {OUT_PDF} ({size_kb} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
