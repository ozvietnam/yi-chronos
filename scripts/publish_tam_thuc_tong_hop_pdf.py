#!/usr/bin/env python3
"""Xuất bản Tổng Tập Thực Chứng Tam Thức (Đại Lục Nhâm · Thái Ất) v1.0 -> PDF (WeasyPrint, A4).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại `docs/nghien-cuu-tam-thuc/`
(kết hợp trích dẫn cổ thư thuộc phạm vi công cộng; không nhúng sách còn bản quyền hay dữ liệu cá nhân).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_tam_thuc_tong_hop_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "docs/nghien-cuu-tam-thuc"
OUT_PDF = ROOT / "data/published/tam-thuc-thuc-chung-tong-hop-v1.0.pdf"
BOOK_ID = "tam-thuc-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
EDITION_DATE = "12/2026"

_INTRO_MD = """## Về ấn bản Tổng tập v1.0

Ấn bản này hợp nhất **2 chuyên khảo thực chứng** của *Viện Nghiên Cứu Thực Chứng · YI-Chronos* về hai cổ môn lịch số trong **Tam Thức**: **Đại Lục Nhâm** (*720* khóa, toàn không gian *8.640* bàn, *10* nhánh của *9 Tông Môn*) và **Thái Ất Thần Số** (*72* cục, trọn kỷ nguyên *360* năm *1864–2223* kèm ảnh chụp năm *2026 Bính Ngọ* và *2027 Đinh Mùi*), đồng thời nối mạch tổng quan sang *Thiết Bản Thần Số* (*18.767* điều văn, *60/60* trụ năm *Khảo Khắc*).

> **Lưu ý cập nhật sau kiểm toán gốc:** Sau các bản vá chuẩn hóa chữ Việt tổ hợp (`NFD`) và biến thể `'Tị' → 'Tỵ'` trên toàn bộ động cơ Tam Thức, phép lập bàn Đại Lục Nhâm đã nhận sạch mọi biến thể nhập tay mà không bỏ sót Địa Chi *Tỵ*; giao diện web cũng đã hiển thị minh bạch tỷ lệ nền `720 → 623` và `360 = 5×72`.

## Bốn phát hiện trụ cột

| Chuyên đề | Số đo thực chứng tiêu biểu | Ý nghĩa cho người đọc |
| --- | --- | --- |
| **1. Không gian Đại Lục Nhâm (`720` → `623`)** | `623` chữ ký *(Tứ Khóa, Tam Truyền)* phân biệt (`526` duy nhất, `97` cặp trùng = `194/720` tức **`26,94%`** khóa); `4.320 / 4.320` chiều xoay *Quý Nhân* | Dù có `720` nhãn khóa, hơn một phần tư số khóa chia sẻ cùng một cấu trúc *Tứ Khóa–Tam Truyền*. |
| **2. Bất biến Nguyệt Tướng & lệch `3,40×`** | *Sơ Truyền* giữ nguyên trên `12/12` *Nguyệt Tướng*; *Sơ* `1,83×` (`Tỵ 84` vs `Mùi 46`), *Trung* **`3,40×`** (`Hợi 102` vs `Thìn 30`), *Mạt* **`2,50×`** (`Dần 95` vs `Dậu 38`) | Không nên xem sự lặp lại của *Hợi* ở *Trung Truyền* hay *Dần* ở *Mạt Truyền* là tín hiệu bất thường. |
| **3. Chu kỳ Thái Ất `360` năm (`5 × 72`)** | `8` cung ngoại vi đều đúng `45` năm/cung (`Trung Cung 5 = 0`); *Chủ > Khách* **`50,00%`** (`180/360`), *Khách > Chủ* **`43,06%`** (`155/360`), hòa **`6,94%`** (`25/360`) | Mốc khởi *Cục 1* (`Giáp Tý Nguyên`) gần nhất là năm **`2044`**; *2027 Đinh Mùi* là **Cục 56/72**, cung **3** (*Cấn*). |
| **4. Giới hạn chỉ số rút gọn** | *Chủ/Khách/Định Toán* năm `2026` (`12/11/23`) và `2027` (`13/9/22`) chưa áp trọng số cổ điển *Vô Thiên / Vô Địa / Vô Nhân* | Đọc như chỉ số đại số cấu trúc để tham khảo lịch pháp, không dùng làm lời tiên tri quốc gia hay cá nhân. |

## Cấu trúc 2 chương

| Chương | Nội dung chính | Phạm vi kiểm |
| --- | --- | --- |
| **Chương 1** | Giải phẫu đại số Tam Thức (*Đại Lục Nhâm* · *Thái Ất*) & *Thiết Bản Thần Số* | `720` khóa · `8.640` bàn · `360` năm · `18.767` điều văn |
| **Chương 2** | Va chạm `720` khóa Đại Lục Nhâm (`3,40×` *Trung Truyền*) & ảnh chụp Thái Ất *2027* | `12 × 720` · `360 = 5 × 72` cục |
"""

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("01-GIAI-PHAU-DAI-LUC-NHAM-720-THAI-AT-VA-THIET-BAN.md", "Chương 1 — Giải Phẫu Đại Số Tam Thức & Thiết Bản Thần Số"),
    ("02-GIAI-PHAU-THAI-AT-360-NAM-VA-DAI-LUC-NHAM-720-SO-TRUYEN.md", "Chương 2 — Va Chạm 720 Khóa Đại Lục Nhâm & Thái Ất 360 Năm (2027)"),
)

CSS = """
@page { size: A4; margin: 0.95cm 0.98cm 1.1cm 0.98cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.21; font-size:7.05pt; text-align:left; }
header#title-block-header {
  margin: 6.5cm auto 0; width: 82%; padding: 3em 2.2em;
  border: 2px solid #d9a449; outline: 1px solid #e6cfa0; outline-offset: 6px;
  background: #fffaf0; text-align: center; page-break-after: always;
}
header#title-block-header h1.title {
  border: none; margin: 0 0 .55em; padding: 0; font-size: 20pt;
  line-height: 1.28; color: #ba4d00; letter-spacing: .02em; page-break-before: avoid;
}
header#title-block-header p.subtitle {
  margin: 0 0 1.4em; font-size: 10.2pt; line-height: 1.45; color: #5a4a2a; font-style: italic;
}
header#title-block-header p.author {
  margin: .3em 0; font-size: 9.5pt; font-weight: bold; color: #806000; letter-spacing: .06em;
}
header#title-block-header p.date { margin: .25em 0 0; font-size: 9pt; color: #9a7b3a; }
p { margin: .22em 0; }
h1 { color:#ba4d00; font-size:13pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.12em; margin:.5em 0 .25em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:10.1pt; border-bottom:1px solid #e6b843;
  padding-bottom:.06em; margin:.42em 0 .18em; break-after: avoid; }
h3 { color:#806000; font-size:9pt; margin:.36em 0 .14em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.26em .52em; margin:.28em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.18em 0 .28em 1.2em; padding:0; }
li { margin:.08em 0; }
table { border-collapse:collapse; width:100%; margin:.28em 0; font-size:7pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.14em .22em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.04em .18em; border-radius:2px; font-size:7.4pt;
  overflow-wrap: anywhere; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13.6pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.42; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.9em; padding-top:.45em; border-top:1px solid #d9c89a;
  font-size:7.5pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
"""

COVER = """---
title: "TAM THỨC THỰC CHỨNG v1.0 — ĐẠI LỤC NHÂM & THÁI ẤT"
subtitle: "2 Chuyên Khảo Đại Số & Lịch Pháp: 720 / 8.640 Bàn Đại Lục Nhâm, Thiên Lệch Trung Truyền 3,40×, Chu Kỳ Thái Ất 360 Năm (1864–2223) & Mốc Đinh Mùi 2027"
author: "Viện Nghiên Cứu Thực Chứng · YI-CHRONOS"
date: "{date}"
lang: vi
toc-title: "Mục lục"
---

"""

_REL_LINK_RE = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)([^)]+)\)")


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
        if re.match(r"^\s*-\s*\*\*Nguồn số liệu tái lập:", ln):
            cleaned_lines.append("- **Phương pháp:** Tái lập tất định 100% từ phép chia vòng dư lịch pháp và các bộ số liệu thực nghiệm.")
            continue
        if re.match(r"^\s*-\s*\*\*Bản nền:\*\*", ln):
            continue
        if re.match(r"^\s*-\s*\*\*Ngày đo:\*\*", ln):
            cleaned_lines.append("- **Kỳ đo thực nghiệm:** `12/2026`")
            continue
        if re.match(r"^\s*-\s*\*\*Bản quyền nguồn:\*\*", ln):
            cleaned_lines.append("- **Nguồn cổ thư (phạm vi công cộng):** *Lục Nhâm Đại Toàn* (`六壬大全`), *Thái Ất Kim Kính Thức Kinh* (`太乙金鏡式經`), *Thiết Bản Thần Số* & *Đồ Giải* (*Tứ Khố Toàn Thư*).")
            continue
        if "strata12_ratchet" in ln or "W-STRATA-" in ln or "pack_tu_vi" in ln or "pack_menh_so_chu_ky" in ln:
            continue
        if re.match(r"^##\s+4\.\s+Phủ 12 Tầng", ln):
            continue
        if "Tất cả SVG" in ln and "image_schema" in ln:
            continue
        for src_tok, dst_tok in (
            (" (`ADR-0002`)", ""),
            ("(`ADR-0002`)", ""),
            (" (`engine/tam_thuc/dai_luc_nham.py`)", ""),
            ("(`engine/tam_thuc/dai_luc_nham.py`)", ""),
            (" (`engine/tam_thuc/thai_at.py`)", ""),
            ("(`engine/tam_thuc/thai_at.py`)", ""),
            ("(`ThietBanPanel.vue` + `api/thiet_ban_tam_thuc_routes.py`)", "(giao diện Thiết Bản trên web)"),
            ("`engine/tam_thuc/`", "bộ tính Tam Thức"),
            ("`wiki.sqlite3` (chỉ-đọc `?mode=ro`)", "kho tư liệu cổ tịch (chỉ đọc)"),
            ("(`so_truyen_invariant_all_12_nguyet_tuong = true`)", "(đúng cho mọi *Nguyệt Tướng*)"),
            ("`so_truyen_invariant_all_12_nguyet_tuong = true`", "đúng cho mọi *Nguyệt Tướng*"),
            ("`period_72_exact = true`", "lặp đúng sau 72 năm"),
            ("`period_24_exact = true`", "lặp đúng theo chu kỳ 24 năm"),
            ("`period_360_sync_with_60_hoa_giap = true`", "đồng bộ trọn 360 năm với 60 Hoa Giáp"),
            ("**`exact_5x_72 = true`:**", "**Bội số chính xác `5 × 72`:**"),
            ("`exact_5x_72 = true`", "lặp chính xác gấp 5 lần chu kỳ 72 cục"),
            ("chiều xét `_thiep_hai_depth` cho `thuong_khac_ha`", "chiều xét *thượng khắc hạ* trong *Thiệp Hại*"),
            ("`_thiep_hai_depth` cho `thuong_khac_ha`", "chiều xét *thượng khắc hạ* trong *Thiệp Hại*"),
            (" (`ghi_chu_phap`)", ""),
            ("(`ghi_chu_phap`)", ""),
            ("`lcm(72, 60) = 360`", "bội chung nhỏ nhất của 72 và 60 là 360"),
            ("`cuc_72 = 37`", "cục 37"),
            ("`cuc_72 = 1`", "cục 1"),
            ("**`thiet-ban-than-so-tujie`:**", "**Bản Đồ Giải:**"),
            ("`thiet-ban-than-so-tujie`", "bản Đồ Giải"),
            ("**`thiet-ban-than-so`:**", "**Thiết Bản Thần Số (bản chính):**"),
            ("`thiet-ban-than-so`", "Thiết Bản Thần Số (bản chính)"),
            ("`PUBLIC-DOMAIN`", "phạm vi công cộng"),
            ("**tỷ lệ nền** (`base rate`)", "**tỷ lệ nền**"),
            ("(`base rate`)", "(tỷ lệ nền)"),
            ("`EXIT=0`", "chạy sạch"),
        ):
            ln = ln.replace(src_tok, dst_tok)
        ln = re.sub(r"\b([a-z0-9_-]+)\.(?:py|json|vue|sqlite3)\b", r"\1", ln)
        ln = ln.replace("tỷ lệ nền (tỷ lệ nền)", "tỷ lệ nền")
        ln = ln.replace("chiều xét chiều xét", "chiều xét")
        ln = ln.replace(" :", ":")
        ln = ln.replace("  —", " —")
        ln = re.sub(r"\bADR-\d+\b", "quy ước học thuật", ln)
        cleaned_lines.append(ln)

    out = "\n".join(cleaned_lines)
    # Bỏ dấu --- treo ở cuối chương 1 khi mục 4 nội bộ được lược bỏ
    out = re.sub(r"(?:\n---\s*)+$", "", out.rstrip())
    final_lines: list[str] = []
    for ln in out.splitlines():
        if final_lines and re.match(r"^\s*[-*]\s+", ln):
            prev = final_lines[-1]
            if prev.strip() and not re.match(r"^\s*(?:[-*]\s+|\d+\.\s+|#|>)", prev):
                final_lines.append("")
        final_lines.append(ln)
    if any(ln.startswith("# ") for ln in final_lines):
        final_lines = [("#" + ln if re.match(r"^#{1,5}\s+", ln) else ln) for ln in final_lines]
    return "\n".join(final_lines)


def _blocked_url_fetcher(url: str, timeout: int = 10, ssl_context=None):  # noqa: ARG001
    raise ValueError(f"Blocked external resource fetch: {url}")


def _build_markdown() -> str:
    parts = [COVER.format(date=EDITION_DATE), _INTRO_MD.strip()]
    for fname, ch_title in CHAPTERS:
        src = SRC_DIR / fname
        if not src.exists():
            raise FileNotFoundError(f"Thiếu chương nguồn: {src}")
        body = _clean_reader_pass(src.read_text(encoding="utf-8"))
        parts.append(f"\n\n# {ch_title}\n\n{body.strip()}")
    parts.append(
        '<div class="colophon">'
        "Ấn bản nghiên cứu thực chứng độc lập · Viện Nghiên Cứu Thực Chứng · YI-Chronos · "
        "Số liệu tất định 100%, không dùng mô hình ngôn ngữ trả phí, không chứa dữ liệu cá nhân. "
        "Các dẫn chứng cổ văn thuộc phạm vi công cộng; nội dung phục vụ học thuật và nghiên cứu lịch pháp."
        "</div>\n"
    )
    return "\n\n".join(parts)


def main() -> int:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    master_md = _build_markdown()
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "tam_thuc_v1.md"
        html_path = Path(td) / "tam_thuc_v1.html"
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
        html_path.write_text(html_text, encoding="utf-8")

        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))
        print(f"OK PDF: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_body = re.sub(r"^---\n.*?\n---\n+", "", master_md, count=1, flags=re.DOTALL).rstrip("\n")
    content_md = "# Tam Thức Thực Chứng v1.0 — Đại Lục Nhâm & Thái Ất\n\n" + content_body + "\n"
    content_bytes = content_md.encode("utf-8")
    (BOOK_DIR / "content.md").write_bytes(content_bytes)
    manifest = {
        "book_id": BOOK_ID,
        "title_vi": "Tam Thức Thực Chứng — Đại Lục Nhâm & Thái Ất (v1.0)",
        "author": "Viện Nghiên Cứu Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "dai_luc_nham",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng tất định trên 720/8.640 bàn Đại Lục Nhâm và chu kỳ 360 năm Thái Ất (1864–2223) — không tiên tri cứng.",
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
