#!/usr/bin/env python3
"""Xuất bản Tổng Tập Thực Chứng Đông Y · Sức Khỏe · Hoàng Cực v1.0 -> PDF (WeasyPrint, A4).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại
`docs/nghien-cuu-dong-y-hoang-cuc-than-so/{01,04}-*.md` (không nhúng sách còn bản quyền hay dữ liệu cá nhân).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_dong_y_hoang_cuc_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "docs/nghien-cuu-dong-y-hoang-cuc-than-so"
OUT_PDF = ROOT / "data/published/dong-y-hoang-cuc-thuc-chung-tong-hop-v1.0.pdf"
BOOK_ID = "dong-y-hoang-cuc-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
EDITION_DATE = "12/2026"

_INTRO_MD = """## Về ấn bản Tổng tập v1.0

Ấn bản này hợp nhất **2 chuyên khảo thực chứng** của *Viện Nghiên Cứu Thực Chứng · YI-Chronos* về **Đông Y · Ngũ Vận Lục Khí** (`60` Hoa Giáp × `5` hành = `300` tổ hợp), **Tạng Phủ Sức Khỏe** (`200` lá mẫu, ngưỡng thực nghiệm `30%/10%`), **Cân Bằng Âm Dương / Nhiệt Hàn** (`20.736` tổ hợp Địa Chi, thiên lệch `16,00×` và chẵn–lẻ `62,50%`), và **Hoàng Cực Kinh Thế** (`84` năm `2020–2103`), kèm đối chiếu tổng quan liên môn sang *Thần Số Học* (`10.000` ngày `1900–2036`).

> **Lưu ý cập nhật sau kiểm toán gốc:** Các chương giữ nguyên số liệu thực nghiệm ban đầu để bảo toàn tính minh bạch. Kể từ sau các bản vá kế tiếp: (1) chú thích nguồn của bộ đếm *Nhiệt/Hàn* đã được chỉnh khớp mã thật; (2) giao diện Sức khỏe Đông Y trên web đã gắn ghi chú tỷ lệ nền `16,00×` và `62,50%` minh bạch; (3) bộ chuẩn hóa chữ Việt tổ hợp (`NFD`) và `'Tị' → 'Tỵ'` đã phủ trọn *Ngũ Vận Lục Khí* và *Bát Tự*.

## Bốn phát hiện trụ cột

| Chuyên đề | Số đo thực chứng tiêu biểu | Ý nghĩa cho người đọc |
| --- | --- | --- |
| **1. Ngũ Vận Lục Khí & Tạng Phủ** | Vá bỏ trống **`240/300` (`80,0%`) → `0/300`**; thêm ngưỡng `30%/10%` giúp lọc `4` lá cân bằng (`0` cảnh báo) và `16` lá chỉ `1` cảnh báo trên `200` lá | Không gắn cứng cảnh báo sức khỏe lên `100%` lá số; chỉ dùng làm khung dưỡng–phòng tham khảo. |
| **2. Thiên lệch Nhiệt/Hàn `16,00×`** | Bỏ qua `4` Thiên Can, đếm `8/12` chi ấm/nóng vs `4/12` chi mát/lạnh → *thiên nhiệt* **`19,75%`** (`4.096/20.736`) vs *thiên hàn* **`1,23%`** (`256/20.736`) | Không nên xem nhãn *"thiên nhiệt (nóng)"* là dấu hiệu bất thường hiếm gặp. |
| **3. Chẵn–lẻ Âm/Dương `62,50%`** | Trên `60/60` Hoa Giáp, Can–Chi luôn cùng cực tính → độ lệch chỉ nhận `0, 4, 8`; ngưỡng `<= 2` gắn **`10/16 = 62,50%`** mẫu là lệch | Chỉ **`37,50%`** tổ hợp cực tính rơi vào nhãn *"cân bằng"* do cấu trúc chẵn–lẻ toán học. |
| **4. Hoàng Cực `2020–2103` & Thần Số** | Hai phép tính trùng `30/84` năm (`2044–2073`), điểm nối `2043 → 2044`; lối cộng tắt Thần Số xóa sạch *Life Path 33* và che `46,80%` nợ nghiệp | Luôn công bố rõ phương pháp tính và ranh giới không chẩn đoán y khoa hay định mệnh. |

## Cấu trúc 2 chương

| Chương | Nội dung chính | Phạm vi kiểm |
| --- | --- | --- |
| **Chương 1** | Giải phẫu Chặng 3: Đông Y · Sức Khỏe · Hoàng Cực · Thần Số | `300` tổ hợp · `200` lá · `84` năm · `10.000` ngày |
| **Chương 2** | Giải phẫu *Âm Dương Cân Bằng*: lệch `16,00×` *Nhiệt/Hàn* & `62,50%` *Âm/Dương* | `20.736` tổ hợp chi · `60` Hoa Giáp |
"""

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("01-GIAI-PHAU-DONG-Y-HOANG-CUC-THAN-SO.md", "Chương 1 — Giải Phẫu Chặng 3 (Đông Y · Sức Khỏe · Hoàng Cực · Thần Số)"),
    ("04-GIAI-PHAU-AM-DUONG-CAN-BANG-NHIET-HAN-16X.md", "Chương 2 — Thiên Lệch 16,00× Nhiệt/Hàn & Hệ Quả Chẵn–Lẻ Âm/Dương"),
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
  background:#f4efe6; padding:.04em .18em; border-radius:2px; font-size:7pt;
  overflow-wrap: anywhere; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.42; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.75em; padding-top:.4em; border-top:1px solid #d9c89a;
  font-size:7.3pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
"""

COVER = """---
title: "ĐÔNG Y · SỨC KHỎE · HOÀNG CỰC — TỔNG TẬP THỰC CHỨNG v1.0"
subtitle: "2 Chuyên Khảo Thực Chứng: 300 Tổ Hợp Ngũ Vận Lục Khí, 200 Lá Tạng Phủ, 20.736 Tổ Hợp Nhiệt/Hàn (16,00×), Chẵn–Lẻ Âm/Dương (62,50%) & Hoàng Cực 2020–2103"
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
        if re.match(r"^\s*>\s*\*\*Nguồn số liệu", ln):
            cleaned_lines.append("> **Phương pháp:** Tái lập tất định 100% từ quy tắc Ngũ Vận Lục Khí, Hoàng Cực và các bộ số liệu thực nghiệm (giữ số đo gốc trước vá ở bảng đối chiếu).")
            continue
        if re.match(r"^\s*-\s*\*\*Nguồn số liệu tái lập:", ln):
            cleaned_lines.append("- **Phương pháp:** Tái lập tất định 100% trên toàn không gian 20.736 tổ hợp Địa Chi và 60 Hoa Giáp.")
            continue
        if re.match(r"^\s*-\s*\*\*Bản nền:\*\*", ln):
            continue
        if re.match(r"^\s*-\s*\*\*Ngày đo:\*\*", ln):
            cleaned_lines.append("- **Kỳ đo thực nghiệm:** `12/2026`")
            continue
        for src_tok, dst_tok in (
            ("; khóa chặt `Iron Rule #8/#9`", ""),
            (" + `Iron Rule #8/#9`", ""),
            ("`ngu_van_luc_khi.cross_dm_element`", "Đối chiếu hành Ngũ Vận Lục Khí"),
            ("`bat_tu/suc_khoe.tang_phu_warnings`", "Cảnh báo tạng phủ Bát Tự"),
            ("`cau_noi_suc_khoe.py`", "Bộ nối sức khỏe Đông Y"),
            ("`hoang_cuc/nam_que.py` vs `khoi_so.year_que_method`", "Hai phép tính quẻ năm Hoàng Cực"),
            ("`khoi_so.year_que_method`", "phép lồng thế Hoàng Cực"),
            ("`than_so/method_audit.py`", "Bộ kiểm phương pháp Thần Số"),
            ("của hàm `engine/dong_y/am_duong_can_bang.py`", "của bộ cân bằng Âm Dương"),
            ("Hàm `evaluate_am_duong_can_bang(...)`", "Bộ cân bằng Âm Dương"),
            ("`evaluate_am_duong_can_bang(...)`", "bộ cân bằng Âm Dương"),
            ("`engine/dong_y/am_duong_can_bang.py:46`", "chú thích cũ"),
            ("`engine/dong_y/am_duong_can_bang.py:94`", "quy tắc ngưỡng cũ"),
            ("`engine/dong_y/am_duong_can_bang.py`", "bộ cân bằng Âm Dương"),
            ("Tư Thiên ↔ Tại Tuyền", "Tư Thiên đối Tại Tuyền"),
            (" (`ignores_heavenly_stems = true`)", ""),
            ("`ignores_heavenly_stems = true`", "bỏ qua 4 Thiên Can"),
            (" (`hoa_giap_same_parity_of_60 = 60`)", ""),
            ("`hoa_giap_same_parity_of_60 = 60`", "60/60 Hoa Giáp cùng cực tính"),
            ("`nhiet_han_balance`", "nhãn Nhiệt/Hàn"),
            ("`am_duong_ratio`", "tỷ lệ Âm/Dương"),
            ("`ELEMENT_NHIET_HAN`", "bảng tính chất Nhiệt/Hàn"),
            ("`# Số element nhiệt (hỏa + thổ)`", "Hỏa + Thổ"),
            ("`nhiet_c + han_c = 4`", "nóng + lạnh = 4"),
            ("`(am_count, duong_count)`", "(số âm, số dương)"),
            ("`abs(am - duong)`", "độ lệch âm–dương"),
            ("`nhiet_c`", "điểm nóng"),
            ("`han_c`", "điểm lạnh"),
            ("`am_count`", "số âm"),
            ("`duong_count`", "số dương"),
            ("`abs(nhiet_c - han_c) <= 2`", "chênh nóng–lạnh ≤ 2"),
            ("`abs(am_count - duong_count)`", "độ chênh âm–dương"),
            ("`can_bang_ngu_hanh: true`", "trạng thái cân bằng ngũ hành"),
            ("`cross_dm_element`", "phép đối chiếu hành Ngũ Vận"),
            ("`suc_khoe`", "sức khỏe Bát Tự"),
            ("`batTuMau`", "dữ liệu mẫu giao diện"),
            ("**`karmic_debt`", "**Nợ nghiệp"),
            ("`karmic_debt`", "nợ nghiệp"),
            ("`digit_string`", "cộng chuỗi chữ số"),
            ("`unit_sum`", "cộng gộp đơn vị"),
            ("`Decoz Method A`", "chuẩn Decoz"),
            ("`c60_step=0`", "bước nhảy 0"),
            ("`c60_step = 0`", "bước nhảy 0"),
            ("`c60_step=30`", "bước nhảy 30"),
            ("`c60_step=31`", "bước nhảy 31"),
            ("`_BANG_2020`", "bảng phẳng 2020"),
            ("`khoi_so`", "phép lồng thế"),
            ("hệ `flat` và `nested` (`khoi_so`)", "hai phép bảng phẳng và lồng thế"),
            ("`flat` và `nested`", "phép bảng phẳng và phép lồng thế"),
            ("`polarity` / `symptoms`", "nhãn cực tính / triệu chứng cũ"),
            ("`polarity/symptoms → kieu/loi_sach`", "tên trường cũ sang kiểu / lời sách"),
            ("`kieu` / `loi_sach`", "kiểu / lời sách"),
            ("`batTuMau.json`", "dữ liệu mẫu giao diện"),
            ("scripts/xuat_mau_giao_dien_bat_tu.py", "trình xuất mẫu giao diện"),
            ("**tỷ lệ nền** (`base rate`)", "**tỷ lệ nền**"),
            (" (`base rate`)", ""),
            ("(`base rate`)", ""),
            ("`#1012`", "bản vá trước"),
            ("`true`", "bật"),
            ("`1967-03-17T10:30:00`", "mốc mẫu trung tính 1967-03-17 10:30"),
            ("dòng `82`", "phép tính"),
            (" (dòng `87`)", ""),
            ("tại dòng `82`", "trong mã chạy"),
            ("tới `nhiet_c`", "vào nhóm ấm/nóng"),
        ):
            ln = ln.replace(src_tok, dst_tok)
        ln = re.sub(r"\b([a-z0-9_-]+)\.(?:py|json|vue|sqlite3)\b", r"\1", ln)
        ln = ln.replace("tỷ lệ nền (tỷ lệ nền)", "tỷ lệ nền")
        ln = ln.replace("sức khỏe sức khỏe", "sức khỏe")
        ln = ln.replace("chú thích chú thích", "chú thích")
        ln = ln.replace("mã chạy tại phép tính", "mã chạy thực tế")
        ln = ln.replace("chú thích mã nguồn cũ:", "chú thích cũ:")
        ln = ln.replace("Lưu ý lệch chú thích mã nguồn: chú thích cũ ghi", "Lưu ý chú thích cũ ghi")
        ln = ln.replace("bảng bảng ", "bảng ")
        ln = ln.replace("hàm bộ cân bằng", "bộ cân bằng")
        ln = ln.replace("Hàm bộ cân bằng", "Bộ cân bằng")
        ln = ln.replace("hệ phép bảng phẳng", "hai phép bảng phẳng")
        ln = ln.replace("phép lồng thế (phép lồng thế)", "phép lồng thế")
        ln = ln.replace("Hệ Quả Chẵn–Lẻ tỷ lệ Âm/Dương:", "Hệ Quả Chẵn–Lẻ Tỷ Lệ Âm/Dương:")
        ln = ln.replace("| độ lệch âm–dương |", "| Độ lệch âm–dương |")
        ln = ln.replace("↔", " đối ")
        ln = ln.replace("## 3. Khuyến Nghị Kỹ Thuật (Đợt Sau)", "## 3. Lưu Ý Học Thuật & Cách Đọc Hiểu")
        ln = ln.replace(
            "1. Cập nhật chú thích cũ cho khớp mã thật (hoặc tách riêng `mộc` và `thổ ẩm` *Sửu/Thìn* khỏi nhóm *nhiệt*).",
            "1. Ghi chú rõ khi đọc bảng tính chất: nhóm *nhiệt* gồm cả `mộc` và `thổ ẩm` *Sửu/Thìn*, nên đối chiếu từng cột trước khi kết luận.",
        )
        ln = ln.replace("ĐÃ DIỆT:", "Đã khắc phục:")
        ln = ln.replace("ĐÃ SỬA:", "Đã sửa:")
        ln = ln.replace(" :", ":")
        ln = ln.replace("  —", " —")
        ln = re.sub(r"\bADR-\d+\b", "quy ước học thuật", ln)
        ln = re.sub(r"\bIron Rule #[0-9/#]+", "nguyên tắc đọc đồng dạng", ln)
        cleaned_lines.append(ln)

    out = "\n".join(cleaned_lines)
    # Gỡ đường dẫn script cập nhật mẫu nội bộ nếu còn
    out = re.sub(r"Đồng thời dữ liệu mẫu giao diện đã được cập nhật đồng bộ qua `[^`]+`\.", "Dữ liệu mẫu giao diện cũng đã được đồng bộ theo ngưỡng này.", out)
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
        "Nội dung chỉ phục vụ học thuật và tham khảo dưỡng–phòng; tuyệt đối không thay thế tư vấn hay chẩn đoán y khoa."
        "</div>\n"
    )
    return "\n\n".join(parts)


def main() -> int:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    master_md = _build_markdown()
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "dong_y_hoang_cuc_v1.md"
        html_path = Path(td) / "dong_y_hoang_cuc_v1.html"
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
    content_md = "# Đông Y · Sức Khỏe · Hoàng Cực — Tổng Tập Thực Chứng v1.0\n\n" + content_body + "\n"
    content_bytes = content_md.encode("utf-8")
    (BOOK_DIR / "content.md").write_bytes(content_bytes)
    manifest = {
        "book_id": BOOK_ID,
        "title_vi": "Đông Y · Sức Khỏe · Hoàng Cực — Tổng Tập Thực Chứng (v1.0)",
        "author": "Viện Nghiên Cứu Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "dong_y_van_khi",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng tất định trên 300 tổ hợp Ngũ Vận Lục Khí, 200 lá tạng phủ, 20.736 tổ hợp Nhiệt/Hàn và 84 năm Hoàng Cực — không chẩn đoán y khoa, không tiên tri cứng.",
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
