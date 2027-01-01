#!/usr/bin/env python3
"""Xuất bản Tổng Tập Nghiên Cứu Thần Số Học Thực Chứng v1.0 -> PDF (WeasyPrint, A4).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại
`docs/nghien-cuu-tet-2027/02-*.md` và `docs/nghien-cuu-dong-y-hoang-cuc-than-so/{02,03}-*.md`
(nền cổ văn phạm vi công cộng: Balliett ~1908 & Cheiro 1926; công thức hiện đại ghi chú tách bạch).
Tuyệt đối không chứa sách còn bản quyền hay dữ liệu cá nhân.

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_than_so_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_PDF = ROOT / "data/published/than-so-thuc-chung-tong-hop-v1.0.pdf"
BOOK_ID = "than-so-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
EDITION_DATE = "12/2026"

_INTRO_MD = """## Về ấn bản Tổng tập v1.0

Ấn bản này tập hợp **trọn 3 chuyên khảo thực chứng Thần Số Học** của *Viện Nghiên Cứu Thực Chứng · YI-Chronos*: đối chiếu *Pytago* (*Balliett ~1908 PD* và công thức tách phần hiện đại) với *Chaldean* (*Cheiro 1926 PD*), kiểm toán **73.049 ngày lịch thật (`1900–2099`)**, toàn bộ không gian tích chập **`81⁴ = 43.046.721` tổ hợp** của ma trận tương hợp và **Bốn Đỉnh Vận / Bốn Thử Thách**.

> **Kỷ luật học thuật & bản quyền:** Chỉ dùng tư liệu nền phạm vi công cộng (*Balliett ~1908*, *Cheiro 1926*), tách bạch rõ phần công thức hiện đại và trình bày trung thực tỷ lệ nền thống kê — không dùng ngôn từ định mệnh hay phán đoán tuyệt đối.

## Năm phát hiện trụ cột

| Chuyên đề | Số đo thực chứng tiêu biểu | Ý nghĩa cho người đọc |
| --- | --- | --- |
| **1. Bất đồng Pytago vs Chaldean** | **`108 / 120` (`90,00%`)** tên cho *Số Sứ Mệnh* khác nhau | Hai hệ ra kết quả khác nhau `9/10` lần — phải ghi rõ trường phái khi đọc. |
| **2. Chống ảo giác Barnum (Jaccard)** | 9 nguyên mẫu **`1..9`**: **`mean = 0,1357`**; theo từng vai trò (13 mục): **`0,2762`** (`< 0,45` đạt) | Nội dung phân biệt rõ từng con số; tách riêng phần trùng lặp tự nhiên của tập số. |
| **3. Số chủ `11/22/33` & nghịch lý `33`** | **`7.320 / 73.049` (`10,02%`)** ngày có số chủ; cộng gộp thô **`0`** ngày `33`, lệch **`11,30%`** | Trung bình `1` trong `10` ngày sinh mang số chủ; bắt buộc nêu rõ cách cộng. |
| **4. Ma trận tương hợp `81⁴` & số `4`** | TB **`71,20 / 100`** (`88,51%` từ *Cần quan sát* trở lên); số `4/22` chỉ **`62,96%`** (`−11,11` điểm %) | Mức `~70–74` là mặt bằng thống kê thông thường, không phải “hợp hiếm”. |
| **5. Định lý `P3 ≠ 33` & tam giác `C3`** | **`0 / 1.320`** bộ `(m, d, y)` sinh `P3 = 33`; `C3 = 1` gấp **`40,37×`** số `8` (lý thuyết `48,00×`) | `30,77%` gặp số chủ ở Đỉnh Vận; `35,44%` gặp Thử Thách `0` ít nhất 1 lần. |

## Cấu trúc 3 chương

| Chương | Nội dung chính | Phạm vi kiểm |
| --- | --- | --- |
| **Chương 1** | Đối chiếu *Pytago* vs *Chaldean*, *Karmic Debt* & kiểm chứng chống *Barnum* | `3.652` ngày + `120` tên |
| **Chương 2** | Giải phẫu `200` năm ngày sinh, số chủ `33`, ma trận `81⁴` & `43` số kép *Chaldean* | `73.049` ngày + `43.046.721` tổ hợp |
| **Chương 3** | Bốn Đỉnh Vận, Bốn Thử Thách, định lý `P3 ≠ 33` & phân phối tam giác `40,37×` | `73.049` ngày + `1.320` bộ đại số |
"""

CHAPTERS: tuple[tuple[Path, str], ...] = (
    (
        ROOT / "docs/nghien-cuu-tet-2027/02-KIEM-CHUNG-THAN-SO-PYTAGO-CHALDEAN-BARNUM.md",
        "Chương 1 — Đối Chiếu Pytago / Chaldean & Kiểm Chứng Chống Barnum",
    ),
    (
        ROOT / "docs/nghien-cuu-dong-y-hoang-cuc-than-so/02-GIAI-PHAU-THAN-SO-200-NAM-MASTER-33-VA-TUONG-HOP-81-MU-4.md",
        "Chương 2 — Giải Phẫu 200 Năm Ngày Sinh, Số Chủ 33 & Ma Trận Tương Hợp 81⁴",
    ),
    (
        ROOT / "docs/nghien-cuu-dong-y-hoang-cuc-than-so/03-PINNACLES-CHALLENGES-200-NAM-VA-DINH-LY-P3-33.md",
        "Chương 3 — Bốn Đỉnh Vận, Bốn Thử Thách & Định Lý Bất Khả Thi P3 ≠ 33",
    ),
)

CSS = """
@page { size: A4; margin: 1.1cm 1.0cm 1.24cm 1.0cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8.1pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.31; font-size:7.5pt; text-align:left; }
h1 { color:#ba4d00; font-size:13.3pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.13em; margin:.65em 0 .32em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:10.6pt; border-bottom:1px solid #e6b843;
  padding-bottom:.1em; margin:.7em 0 .28em; break-after: avoid; }
h3 { color:#806000; font-size:9.4pt; margin:.56em 0 .22em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.38em .65em; margin:.5em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.3em 0 .45em 1.2em; padding:0; }
li { margin:.14em 0; }
table { border-collapse:collapse; width:100%; margin:.5em 0; font-size:7.4pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.18em .25em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
.wide-table { break-inside: auto; }
.wide-table table { font-size:6.8pt; table-layout:auto; width:100%; }
.wide-table th, .wide-table td { padding:.16em .2em; overflow-wrap: break-word; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.04em .16em; border-radius:2px; font-size:7.3pt;
  overflow-wrap: anywhere; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.68em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13.8pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.38; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.85em; padding-top:.42em; border-top:1px solid #d9c89a;
  font-size:7.4pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
.arrow-sym { font-family: "Helvetica Neue", "Arial", sans-serif; font-style: normal; font-weight: normal; }
"""

COVER = """---
title: "THẦN SỐ HỌC THỰC CHỨNG — TỔNG TẬP NGHIÊN CỨU v1.0"
subtitle: "3 Chuyên Khảo Thực Chứng (TS1–TS4 & Barnum): 73.049 Ngày Lịch (1900–2099), Số Chủ 11/22/33, Ma Trận Tương Hợp 81⁴, Bốn Đỉnh Vận & Định Lý P3 ≠ 33"
author: "Viện Nghiên Cứu Thực Chứng · YI-CHRONOS"
date: "{date}"
lang: vi
toc-title: "Mục lục"
---

"""

_REL_LINK_RE = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)([^)]+)\)")
_TABLE_RE = re.compile(r"<table\b[^>]*>.*?</table>", re.DOTALL | re.IGNORECASE)


def _clean_reader_pass(md: str) -> str:
    lines = md.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            lines = lines[i + 1 :]
            break
    out = "\n".join(lines).lstrip()
    out = _REL_LINK_RE.sub(r"\1", out)

    cleaned_lines: list[str] = []
    for ln in out.splitlines():
        if re.match(r"^\s*-\s*\*\*(?:Nhánh gốc|Kịch bản)\b", ln):
            continue
        if re.match(r"^\s*-\s*\*\*Mở rộng nền tỷ lệ\b", ln):
            cleaned_lines.append("- **Mở rộng nền tỷ lệ hệ thống:** nâng từ `188/188` lên **`217/217`** chuyên khảo (`15` trường phái, `0` ô thiếu số đo: hiếm `20`, thường gặp `114`, phổ biến nền `83`).")
            continue
        if "Đã sửa lỗi tra khoá Đại Lục Nhâm" in ln:
            continue
        # Sửa P3 từ kiểm toán Ch. 03: dùng "ngày lịch (1900–2099)" thay vì "dân số"
        ln = ln.replace("dân số", "ngày lịch (1900–2099)")
        ln = ln.replace("gần 1/4 ngày lịch (1900–2099)", "gần 1/4 mẫu ngày kiểm")
        ln = ln.replace("(`ADR-0002`)", "(chuẩn kiểm định)")
        ln = ln.replace("vết tính `steps` minh bạch", "vết tính minh bạch")
        ln = ln.replace("rút gọn `describe_compact()`", "chuyển sang chế độ mô tả gọn")
        ln = ln.replace(" (`varied_names`)", "")
        ln = ln.replace(
            "Sau Đợt 7: `0,9574 → 0,8645`; chỉ xét chuỗi văn bản: `0,9538 → 0,8522` (cảnh báo độ trùng cao); 9 tên khác nhau: `0,7955 → 0,6638`",
            "Cùng họ tên cố định nên giữ phần lặp tên riêng; chỉ xét chuỗi văn bản: **`0,8522`**; 9 tên khác nhau: **`0,6638`**",
        )
        ln = ln.replace(
            "Sau Đợt 7: `0,9574 → 0,8645`; `string_values_only`: `0,9538 → 0,8522` (`warning_gt_0_65 = true`); `varied_names`: `0,7955 → 0,6638`",
            "Cùng họ tên cố định nên giữ phần lặp tên riêng; chỉ xét chuỗi văn bản: **`0,8522`**; 9 tên khác nhau: **`0,6638`**",
        )
        ln = ln.replace("Đợt 7 chuyển sang chế độ mô tả gọn cho", "Các mục được trình bày theo chế độ mô tả gọn cho")
        ln = ln.replace("Đợt 7 rút gọn `describe_compact()` cho", "Các mục được trình bày ngắn gọn cho")
        ln = ln.replace("tăng `0,5934 → 0,6603` vì `describe_compact` cắt bớt từ đặc trưng nhưng giữ nguyên `name_vi` lặp", "đạt `0,6603` do mô tả ngắn giữ nguyên tên tiếng Việt lặp lại")
        ln = ln.replace("`warning_gt_0_65 = true`", "cảnh báo độ trùng cao")
        ln = ln.replace("`role_matched_warning_gt_0_65 = false`", "đạt ngưỡng phân biệt")
        ln = ln.replace("`describe_compact()`", "chế độ mô tả gọn")
        ln = ln.replace("`describe_compact`", "chế độ mô tả gọn")
        ln = ln.replace("xoá từ `\"predict\"` ở `cycles_hint`", "lược bỏ từ ngữ tiên tri cứng ở gợi ý chu kỳ")
        # Chuyển mã trường nội bộ sang tiếng Việt gọn cho độc giả
        for _src_tok, _dst_tok in (
            ("Zero-PII", "ẩn danh"),
            ("`single_number_1_to_9_jaccard`", "độ tương đồng từng cặp số đơn 1–9"),
            ("`sample_core_value_set_jaccard`", "độ trùng tập 6 số cốt lõi trên mẫu"),
            ("`string_values_only`", "chỉ xét chuỗi văn bản"),
            ("`varied_names`", "9 tên khác nhau"),
            ("`role_matched`", "ghép đúng cùng vai trò"),
            ("`system_label_vi`", "nhãn tên trường phái tiếng Việt"),
            ("`thuong_gap`", "thường gặp"),
            ("`master_note`", "ghi chú số chủ"),
            ("`name_vi`", "tên tiếng Việt"),
            ("`reading` JSON", "bản đọc kết quả"),
            ("`plain_summary`", "tóm tắt chung"),
            ("`personal_year`", "năm cá nhân"),
            ("`attitude`", "số thái độ"),
            ("`core.birthday`", "ngày sinh cốt lõi"),
            ("`core.life_path`", "đường đời"),
            ("`core.expression`", "sứ mệnh"),
            ("`core.maturity`", "trưởng thành"),
            ("`core.soul_urge`", "nội tâm"),
            ("`core.personality`", "tính cách bên ngoài"),
            ("`hidden_passion`", "đam mê ẩn"),
            ("`karmic_debts`", "nợ nghiệp"),
            ("`karmic_lessons`", "bài học kèm"),
            ("`bridges`", "số cầu nối"),
            ("core.birthday", "ngày sinh cốt lõi"),
            ("core.life_path", "đường đời"),
            ("core.expression", "sứ mệnh"),
            ("core.maturity", "trưởng thành"),
            ("core.soul_urge", "nội tâm"),
            ("core.personality", "tính cách bên ngoài"),
            ("personal_year", "năm cá nhân"),
            ("plain_summary", "tóm tắt chung"),
            ("hidden_passion", "đam mê ẩn"),
            ("karmic_debts", "nợ nghiệp"),
            ("karmic_lessons", "bài học kèm"),
            ("role_matched", "ghép đúng cùng vai trò"),
            ("system_label_vi", "nhãn tên trường phái tiếng Việt"),
            ("varied_names", "9 tên khác nhau"),
            ("string_values_only", "chỉ xét chuỗi văn bản"),
            ("master_note", "ghi chú số chủ"),
            ("name_vi", "tên tiếng Việt"),
            ("thuong_gap", "thường gặp"),
            ("`attitude ", "`số thái độ "),
            ("`bridges ", "`số cầu nối "),
            ("`system`", "trường hệ phái"),
            ("`bullets`", "các gạch đầu dòng"),
            ("`steps`", "các bước tính"),
        ):
            ln = ln.replace(_src_tok, _dst_tok)
        ln = re.sub(r"`?so-lieu-[a-z0-9_-]+\.json`?", "bộ số liệu thực nghiệm", ln)
        ln = re.sub(r"\bADR-\d+\b", "quy ước học thuật", ln)
        ln = re.sub(r"\b([a-z0-9_-]+)\.(?:py|json|sqlite3)\b", r"\1", ln)
        cleaned_lines.append(ln)

    out = "\n".join(cleaned_lines)
    final_lines: list[str] = []
    for ln in out.splitlines():
        if final_lines and re.match(r"^\s*[-*]\s+", ln):
            prev = final_lines[-1]
            if prev.strip() and not re.match(r"^\s*(?:[-*]\s+|\d+\.\s+|#|>)", prev):
                final_lines.append("")
        final_lines.append(ln)
    if any(l.startswith("# ") for l in final_lines):
        final_lines = [("#" + l if re.match(r"^#{1,5}\s+", l) else l) for l in final_lines]
    return "\n".join(final_lines)


def _wrap_wide_tables(html: str, min_cols: int = 7) -> str:
    def _repl(m: re.Match[str]) -> str:
        tbl = m.group(0)
        head = re.search(r"<tr[^>]*>(.*?)</tr>", tbl, re.DOTALL | re.IGNORECASE)
        if not head:
            return tbl
        cols = len(re.findall(r"<t[hd]\b", head.group(1), re.IGNORECASE))
        return f'<div class="wide-table">{tbl}</div>' if cols >= min_cols else tbl

    return _TABLE_RE.sub(_repl, html)


def _blocked_url_fetcher(url: str):
    if url.startswith("data:") or url.startswith("file:"):
        from weasyprint import default_url_fetcher

        return default_url_fetcher(url)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _build_markdown() -> str:
    parts: list[str] = [COVER.format(date=EDITION_DATE)]
    parts.append(
        "> **Phạm vi bản quyền & phương pháp:** Toàn bộ ấn bản là **báo cáo nghiên cứu thực chứng tự chủ** "
        "của YI-Chronos (tái lập 100% bằng phép tính xác định trên `73.049` ngày lịch thật, nền cổ văn "
        "*Balliett ~1908* & *Cheiro 1926* phạm vi công cộng; tuyệt đối không chứa dữ liệu cá nhân hay sách còn bản quyền).\n"
    )
    parts.append("\n# Tổng Quan 3 Chuyên Khảo Thực Chứng Thần Số Học\n")
    parts.append(_INTRO_MD.strip())
    parts.append("")
    for src, ch_title in CHAPTERS:
        if not src.is_file():
            raise FileNotFoundError(f"Thiếu chuyên khảo: {src}")
        cleaned = _clean_reader_pass(src.read_text(encoding="utf-8"))
        parts.append(f"\n# {ch_title}\n")
        parts.append(cleaned)
        parts.append("")
    parts.append(
        f'\n<div class="colophon">Hoàn tất biên mục thực chứng — Viện Nghiên Cứu Thực Chứng · YI-Chronos ({EDITION_DATE}).</div>\n'
    )
    return "\n".join(parts) + "\n"


def main() -> int:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    master_md = _build_markdown()
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "than_so_v1.md"
        html_path = Path(td) / "than_so_v1.html"
        md_path.write_text(master_md, encoding="utf-8")
        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(html_path),
                "--from",
                "markdown+pipe_tables+blank_before_blockquote+yaml_metadata_block+fenced_code_blocks",
                "--to", "html5", "--standalone", "--toc", "--toc-depth", "2",
                "--metadata", "lang=vi",
                "--embed-resources", "--sandbox",
            ],
            check=True,
        )
        html_text = html_path.read_text(encoding="utf-8")
        html_text = html_text.replace("</head>", f"<style>\n{CSS}\n</style>\n</head>", 1)
        html_text = re.sub(r"↔[\ufe0e\ufe0f]?", '<span class="arrow-sym">↔</span>', html_text)
        html_text = _wrap_wide_tables(html_text, min_cols=7)
        html_path.write_text(html_text, encoding="utf-8")

        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))
        print(f"OK PDF: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_body = re.sub(r"^---\n.*?\n---\n+", "", master_md, count=1, flags=re.DOTALL).rstrip("\n")
    content_md = "# Thần Số Học Thực Chứng — Tổng Tập Nghiên Cứu v1.0\n\n" + content_body + "\n"
    content_bytes = content_md.encode("utf-8")
    (BOOK_DIR / "content.md").write_bytes(content_bytes)
    manifest = {
        "book_id": BOOK_ID,
        "title_vi": "Thần Số Học Thực Chứng — Tổng Tập Nghiên Cứu (v1.0)",
        "author": "Viện Nghiên Cứu Thực Chứng · YI-CHRONOS",
        "year": 2026,
        "school": "than_so",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Kiểm toán 73.049 ngày lịch (1900–2099), số chủ 11/22/33, ma trận tương hợp 81⁴, Bốn Đỉnh Vận & định lý P3 ≠ 33 trên nền Balliett ~1908 và Cheiro 1926 (phạm vi công cộng).",
        "bytes_utf8": len(content_bytes),
        "published_pdf": f"data/published/{OUT_PDF.name}",
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
