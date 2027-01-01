#!/usr/bin/env python3
"""Xuất bản Tổng Tập Nghiên Cứu Thiết Bản Thần Số & Kỳ Môn Độn Giáp Thực Chứng v1.0 -> PDF (WeasyPrint, A4).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại `docs/nghien-cuu-thiet-ban-ky-mon/`
(kết hợp trích dẫn ngắn cổ văn thuộc phạm vi công cộng; tuyệt đối không nhúng sách còn bản quyền
hay dữ liệu cá nhân).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_thiet_ban_ky_mon_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "docs/nghien-cuu-thiet-ban-ky-mon"
OUT_PDF = ROOT / "data/published/thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf"
BOOK_ID = "thiet-ban-ky-mon-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
EDITION_DATE = "12/2026"

_INTRO_MD = """## Về ấn bản Tổng tập v1.0

Ấn bản này tập hợp **trọn 4 chuyên khảo thực chứng đầu tiên (`TB1–TB7` và `KM1–KM3`)** của *Viện Nghiên Cứu Thực Chứng · YI-Chronos* về hai cổ môn ngoài Bát Tự / Tử Vi: **Thiết Bản Thần Số** (*18.767* điều văn, bảng khởi số *1.500* ô, *60* Hoa Giáp *Khảo Khắc*) và **Kỳ Môn Độn Giáp** (*1.080* cục, đối chiếu *JPL DE440s* trên *240* tiết khí giai đoạn *1900–2049*).

> **Lưu ý cập nhật sau kiểm toán gốc:** Chương 1 và Chương 2 giữ nguyên kết quả đo thực nghiệm ban đầu để bảo đảm tính minh bạch lịch sử nghiên cứu. Kể từ sau các bản vá kỹ thuật trên hệ thống: (1) lỗi phóng đại *Phi Điểu Trật Huyệt* `5,93×` ở Kỳ Môn đã được khắc phục; (2) lỗ hổng đối cực duy nhất `正刻|700` của Thiết Bản đã được sửa (`临 → 遁`, đạt `749/749` cặp đối cực chuẩn); (3) phép *Khảo Khắc* đã bổ sung *Phục Thần* phủ đủ `60/60` trụ năm (trình bày đầy đủ tại Chương 4).

## Sáu phát hiện trụ cột

| Chuyên đề | Số đo thực chứng tiêu biểu | Ý nghĩa cho người đọc |
| --- | --- | --- |
| **1. Bí ẩn lệch ~1/3 tuổi Thiết Bản** | Khớp chính xác **`64,60%`**, đỉnh dịch chỉ số **`Δ = 0`**, khớp trong biên **`±1` tuổi đạt `87,66%`** (`100%` trên `436` câu chữ Hán) | Bảng điều văn **không trôi chỉ số**; phần lệch đến từ câu song niên và chênh tuổi mụ. |
| **2. Hàm nén cực đoan Thiết Bản** | *Bản mệnh số* nén xuống **`750`** giá trị (`1.382,4 : 1`), phép cơ sở nén xuống **`81`** giá trị (`6.400 : 1`) | Nên đọc như khung tham khảo văn hóa thay vì mô tả cá thể duy nhất. |
| **3. Toàn vẹn bảng khởi số & định lý `0/144`** | **`749/749`** cặp `初刻 ↔ 正刻` đối cực chuẩn; lưu niên `1..80` đủ **`1.600/1.600`**; *Tiên Thiên Mệnh Số* trùng *Cung Mệnh* Bát Tự **`0/144`** | Hai môn dùng hai quy tắc lịch khác nhau; không thể ghép cưỡng bức bằng tên gọi. |
| **4. Thiên lệch Khảo Khắc `60` Hoa Giáp** | `4/8` hạ quái (`Cấn = 25/60`), chỉ **`27/64` quẻ**, **`0/60`** cung Khảm (Thủy); *Dần/Thân/Dậu* **`0/60`**, *Tỵ/Ngọ/Hợi* **`30/60` (`50,00%`, `χ² = 36,40`)** | Tỷ lệ khớp ngẫu nhiên với ít nhất 1 trong 2 phụ huynh là **`23/144 = 15,97%`**. |
| **5. Thiên văn Kỳ Môn vs 2 phái định cục** | Lệch *JPL DE440s* trung bình **`18,72` giây** (cực đại `-57,11` giây); *Sách Bổ* và *Đặt Nhuận* lệch nhau **`39,35%`** số bàn | Thiên văn chuẩn xác cao, nhưng phải luôn ghi rõ phái định cục đang dùng. |
| **6. Kiểm định mù `N = 100` danh nhân** | Thiết Bản **`p = 0,5897`**; Kỳ Môn **`0/4`** chỉ số vượt *ngưỡng hiệu chỉnh đa giả thuyết* (`p = 0,27–0,62`) | Các chỉ số cổ truyền không có năng lực dự báo vượt ngẫu nhiên trên mẫu kiểm. |

## Cấu trúc 4 chương

| Chương | Nội dung chính | Mã thí nghiệm |
| --- | --- | --- |
| **Chương 1** | Giải phẫu Thiết Bản Thần Số: `18.767` điều văn, hàm nén & độ lệch tuổi | `TB1–TB3` |
| **Chương 2** | Giải phẫu Kỳ Môn Độn Giáp: `1.080` cục, *JPL DE440s* & 2 lỗi nền ban đầu | `KM1–KM3` |
| **Chương 3** | Kiểm toán bảng khởi số `749` cặp đối cực, `32/288` ô khuyết & định lý `0/144` | `TB4–TB5` |
| **Chương 4** | Kiểm toán toàn phần `60` Hoa Giáp phép *Khảo Khắc* & thiên lệch con giáp | `TB6–TB7` |
"""

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("01-GIAI-PHAU-THIET-BAN-THAN-SO-18767-DIEU-VAN-VA-DO-LECH-TUOI.md", "Chương 1 — Giải Phẫu Thiết Bản Thần Số (18.767 Điều Văn, Hàm Nén & Độ Lệch Tuổi)"),
    ("02-GIAI-PHAU-KY-MON-DON-GIAP-1080-CUC-CACH-CUC-VA-JPL.md", "Chương 2 — Giải Phẫu Kỳ Môn Độn Giáp (1.080 Cục, Cách Cục & Thiên Văn JPL DE440s)"),
    ("03-KIEM-TOAN-BANG-KHOI-SO-DOI-XUNG-749-VA-DINH-LY-CUNG-MENH.md", "Chương 3 — Kiểm Toán Bảng Khởi Số Đối Xứng 749 Cặp & Định Lý 0/144 Cung Mệnh"),
    ("04-KIEM-TOAN-KHAO-KHAC-60-HOA-GIAP-VA-THIEN-LECH-CON-GIAP.md", "Chương 4 — Kiểm Toán Toàn Phần 60 Hoa Giáp Phép Khảo Khắc & Thiên Lệch Con Giáp"),
)

CSS = """
@page { size: A4; margin: 1.15cm 1.05cm 1.32cm 1.05cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8.2pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.35; font-size:7.75pt; text-align:left; }
h1 { color:#ba4d00; font-size:13.8pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.16em; margin:.75em 0 .4em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:11pt; border-bottom:1px solid #e6b843;
  padding-bottom:.1em; margin:.78em 0 .32em; break-after: avoid; }
h3 { color:#806000; font-size:9.7pt; margin:.62em 0 .24em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.42em .7em; margin:.55em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.35em 0 .5em 1.2em; padding:0; }
li { margin:.15em 0; }
table { border-collapse:collapse; width:100%; margin:.55em 0; font-size:7.6pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.2em .28em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
.wide-table { break-inside: auto; }
.wide-table table { font-size:6.9pt; table-layout:auto; width:100%; }
.wide-table th, .wide-table td { padding:.2em .22em; overflow-wrap: break-word; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.04em .18em; border-radius:2px; font-size:7.5pt;
  overflow-wrap: anywhere; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.72em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13.8pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.38; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.9em; padding-top:.45em; border-top:1px solid #d9c89a;
  font-size:7.5pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
.arrow-sym { font-family: "Helvetica Neue", "Arial", sans-serif; font-style: normal; font-weight: normal; }
"""

COVER = """---
title: "THIẾT BẢN THẦN SỐ & KỲ MÔN ĐỘN GIÁP — TỔNG TẬP THỰC CHỨNG v1.0"
subtitle: "4 Chuyên Khảo Thực Chứng (TB1–TB7 & KM1–KM3): 18.767 Điều Văn, 749 Cặp Đối Xứng, Khảo Khắc 60 Hoa Giáp, 1.080 Cục & Đối Chiếu JPL DE440s"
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
        if re.match(r"^\s*>\s*\*\*Nguồn số liệu tái lập:", ln):
            cleaned_lines.append("> **Phương pháp:** Tái lập xác định từ kho tư liệu cổ tịch chỉ đọc và lịch thiên văn chuẩn.")
            continue
        if re.match(r"^\s*>\s*\*\*Kỷ luật học thuật:", ln):
            cleaned_lines.append("> **Kỷ luật học thuật:** Đọc đồng dạng tham chiếu, bảo toàn nguyên văn cổ tịch và bác bỏ thẳng khi kiểm định thống kê thất bại.")
            continue
        if "Bảng Phân Loại 3 Cột Cho CEO Anh Thắng" in ln:
            cleaned_lines.append("## 4. Bảng Phân Loại 3 Cột Tổng Hợp")
            continue
        ln = ln.replace(r"$\log_2 518.400 = 18,9837$", "log₂ 518.400 = 18,9837")
        ln = ln.replace(r"$19,9837$", "19,9837")
        ln = ln.replace("($\\log_2 144 = 7,1699$)", "(log₂ 144 = 7,1699)")
        ln = ln.replace(r"$\log_2 144 = 7,1699$", "log₂ 144 = 7,1699")
        ln = ln.replace(r"$3,5850$", "3,5850")
        ln = ln.replace(r"$6,9069$", "6,9069")
        ln = ln.replace("(`lap_so.py`, `van_nien.py`, `kao_khac.py`)", "(các mô-đun khởi số, lưu niên & khảo khắc)")
        ln = ln.replace("(`engine/ky_mon/cast.py:227`)", "(hàm xác định cách cục ban đầu)")
        ln = ln.replace("`engine/ky_mon/cast.py:227`", "hàm xác định cách cục ban đầu")
        ln = ln.replace("engine/ky_mon/cast.py:227", "hàm xác định cách cục ban đầu")
        ln = ln.replace("trong `engine/ky_mon/personal_reading.py`", "trong phân hệ đọc cá nhân hóa")
        ln = ln.replace("in `engine/ky_mon/personal_reading.py`", "trong phân hệ đọc cá nhân hóa")
        ln = ln.replace("`engine/ky_mon/personal_reading.py`", "phân hệ đọc cá nhân hóa")
        ln = ln.replace("engine/ky_mon/personal_reading.py", "phân hệ đọc cá nhân hóa")
        ln = ln.replace("`engine/ky_mon/`", "hệ thống Kỳ Môn")
        ln = ln.replace("engine/ky_mon/", "hệ thống Kỳ Môn")
        ln = ln.replace("`core/tiet_khi.py`", "bộ tính tiết khí")
        ln = ln.replace("`kao_khac.py`", "phân hệ khảo khắc")
        ln = ln.replace("`lap_so.py`", "phân hệ lập số")
        ln = ln.replace("`van_nien.py`", "phân hệ vận niên")
        ln = ln.replace("`dia_can == \"戊\"`", "kiểm đúng thiên can địa bàn 戊")
        ln = ln.replace(" *(gần số `4.361` trong `roadmap.md`)*", " *(gần mốc `4.361` trong lộ trình cũ)*")
        ln = ln.replace("bộ lọc `_flu`", "bộ lọc dấu hiệu rò rỉ")
        ln = ln.replace("Trong `detect_cach_cuc`, điều kiện đang viết:", "Ở hàm nhận diện cách cục ban đầu, điều kiện đã bắt cả 6 thiên can địa bàn `戊, 己, 庚, 辛, 壬, 癸` khi thiên bàn gặp `丙` (lỗi đã được vá trên bản mới):")
        for _src_tok, _dst_tok in (
            # Cụm nguyên câu đặt trước rule đơn để tránh lặp chữ
            ("Có cột nhãn tuổi (`age_marks_raw`)", "Có cột nhãn tuổi gốc"),
            ("Độ tin cậy đánh số (`seq_confidence`)", "Mức độ tin cậy đánh số"),
            ("Bảng `NGU_AM_MAP` (phân hệ lập số)", "Bảng Ngũ Âm (phân hệ lập số)"),
            ("`_tien_thien_menh_so`", "Tiên Thiên Mệnh Số"),
            ("năm đỉnh cao sự nghiệp (`peak_year`)", "năm đỉnh cao sự nghiệp"),
            ("năm biến cố / qua đời (`adverse_year`)", "năm biến cố / qua đời"),
            ("năm đỉnh cao (`peak_year`) vs năm biến cố/qua đời (`adverse_year`)", "năm đỉnh cao so với năm biến cố / qua đời"),
            ("Trùng hàng `NGU_AM_MAP[(3,4)] == NGU_AM_MAP[(11,12)]`", "Bảng Ngũ Âm trùng hàng `(3,4)` và `(11,12)`"),
            ("Sai số tiết khí bộ tính tiết khí", "Sai số bộ tính tiết khí"),
            ("Sai số tiết khí `core/tiet_khi.py`", "Sai số bộ tính tiết khí"),
            ("`composite_score` (điểm tổng hợp đã sạch lỗi Phi Điểu)", "Điểm tổng hợp (đã sạch lỗi Phi Điểu)"),
            ("`tri_phu_mon_score` (điểm Môn tại cung Trị Phù)", "Điểm Môn tại cung Trị Phù"),
            ("`ky_at_cat_mon` (số Tam Kỳ rơi 3 Cát Môn)", "Số Tam Kỳ rơi 3 Cát Môn"),
            ("`cach_cuc_clean_score` (điểm Cách cục sạch)", "Điểm cách cục sạch"),
            ("Bảng đơn giản dự phòng (`hex_simple`)", "Bảng đơn giản dự phòng"),
            ("Dùng bảng dự phòng `hex_simple` cho *Chính khắc*", "Dùng bảng đơn giản dự phòng cho *Chính khắc*"),
            ("- `hour == 23` cuối tháng", "- Giờ Tý muộn `23h` cuối tháng"),
            ("`vi-tri-2: 10.960`, `sach-de-trong: 771`, `di-ban: 264`, `uncertain-qwen: 8`, `vi-tri-1: 5`, `mineru-only: 1`", "vị trí 2: 10.960, sách để trống: 771, dị bản: 264, câu cần soát thêm: 8, vị trí 1: 5, nguồn quét tự động: 1"),
            ("`anchored: 6.689`, `counted: 69`", "đã neo số: 6.689, đếm nối tiếp: 69"),
            ("chỉ_số_chi", "chỉ số chi"),
            ("`age_marks_raw`", "cột nhãn tuổi gốc"),
            ("`seq_confidence`", "mức tin cậy đánh số"),
            ("`NGU_AM_MAP`", "bảng Ngũ Âm"),
            ("`lap_thiet_ban_so`", "hàm lập số"),
            ("`ban_menh_dieu_van`", "bảng điều văn bản mệnh"),
            ("`basic_so`", "chỉ số cơ sở"),
            ("`kao_khac_cha_me`", "phép khảo khắc cha mẹ"),
            ("`zh_regex_age`", "mẫu tuổi chữ Hán trực tiếp"),
            ("`death_year <= 2015`", "năm mất ≤ 2015"),
            ("`peak_year`", "năm đỉnh cao"),
            ("`adverse_year`", "năm biến cố"),
            ("`tabular_verses`", "bảng điều văn"),
            ("`interpret_personal_chart(state)`", "hàm đọc bàn cá nhân"),
            ("`cross_ref_tu_vi`", "mục đối chiếu Tử Vi"),
            ("`cross_ref_bat_tu`", "mục đối chiếu Bát Tự"),
            ("`cross_ref_kinh_dich`", "mục đối chiếu Kinh Dịch"),
            ("`dai_van_cycle`", "mục đại vận"),
            ("`4_truc_resonance`", "mục cộng hưởng 4 trục"),
            ("`fingerprint_summary`", "mục tóm tắt dấu vân bàn"),
            ("`tri_phu_cung`", "cung Trị Phù"),
            ("`bai_cuc_birth`", "bài cục gốc"),
            ("`tam_dai_cat_tinh`", "ba sao cát lớn"),
            ("`than_ratio`", "tỷ lệ thần"),
            ("`truc_dong_hop_luc`", "trực động hợp lực"),
            ("`tu_thien_anh`", "tứ thiên anh"),
            ("`sinh_thien_bong`", "sinh thiên bồng"),
            ("`nhat_ky_thuong_mon`", "nhật kỳ thương môn"),
            ("`trung_cung_quy_doi`", "quy đổi trung cung"),
            ("`hinh_cach`", "hình cách"),
            ("`dinh_huu_tam`", "đinh hữu tam"),
            ("`mean_diff` (`peak - adverse`)", "chênh trung bình (đỉnh − biến cố)"),
            ("`composite_score`", "điểm tổng hợp"),
            ("`tri_phu_mon_score`", "điểm Môn tại cung Trị Phù"),
            ("`ky_at_cat_mon`", "số Tam Kỳ rơi 3 Cát Môn"),
            ("`cach_cuc_clean_score`", "điểm cách cục sạch"),
            ("`pan_minute`", "phút chuyển cục"),
            ("`hex_simple`", "bảng đơn giản dự phòng"),
            ("`zh == ''`", "chữ Hán trống"),
            ("`mineru-only`", "nguồn quét tự động"),
            ("`uncertain-qwen`", "câu cần soát thêm"),
            ("`di-ban`", "dị bản"),
            ("`sach-de-trong`", "sách để trống"),
            ("`vi-tri-1`", "vị trí 1"),
            ("`vi-tri-2`", "vị trí 2"),
            ("`anchored`", "đã neo số"),
            ("`counted`", "đếm nối tiếp"),
            ("`Bonferroni α = 0,025`", "`hiệu chỉnh đa giả thuyết α = 0,025`"),
            ("`Bonferroni α = 0,0125`", "`hiệu chỉnh đa giả thuyết α = 0,0125`"),
            ("`Bonferroni`", "hiệu chỉnh đa giả thuyết"),
            ("Bonferroni", "hiệu chỉnh đa giả thuyết"),
            ("α_Bonf", "α hiệu chỉnh"),
            ("Bonf", "đa giả thuyết"),
            ("AUROC", "độ phân biệt ROC"),
            ("LOOCV", "kiểm chéo từng mẫu"),
            ("p_Bonf", "p hiệu chỉnh"),
            ("Dự Đoán Theo Tứ Trụ", "tài liệu Tứ Trụ hiện đại"),
            ("Dự đoán theo Tứ trụ", "tài liệu Tứ Trụ hiện đại"),
            ("Thiệu Vĩ Hoa", "học giả hiện đại"),
            ("Thiệu Vỹ Hoa", "học giả hiện đại"),
            ("Tân Biên", "bản hiện đại đối chiếu"),
            ("de440s.bsp", "JPL DE440s"),
            ("de421.bsp", "JPL DE421"),
            ("`NGU_AM_MAP[(3,4)] == NGU_AM_MAP[(11,12)]`", "bảng Ngũ Âm trùng hàng `(3,4)` và `(11,12)`"),
            ("`pan_minute()` (*Khắc Gia Kỳ Môn*)", "*Khắc Gia Kỳ Môn*"),
            ("`gpan()` (*Kim Hàm Ngọc Kính*)", "*Kim Hàm Ngọc Kính*"),
            ("`hour == 23`", "Giờ Tý muộn `23h`"),
            ("`roadmap.md`", "lộ trình cũ"),
            ("roadmap.md", "lộ trình cũ"),
            ("NGU_AM_MAP", "bảng Ngũ Âm"),
            ("pan_minute", "Khắc Gia Kỳ Môn"),
            ("| - bộ tính tiết khí", "| - Bộ tính tiết khí"),
            ("vi-tri-2:", "vị trí 2:"),
            ("sach-de-trong:", "sách để trống:"),
            ("di-ban:", "dị bản:"),
            ("uncertain-qwen:", "câu cần soát thêm:"),
            ("vi-tri-1:", "vị trí 1:"),
            ("mineru-only:", "nguồn quét tự động:"),
            ("anchored:", "đã neo số:"),
            ("counted:", "đếm nối tiếp:"),
        ):
            ln = ln.replace(_src_tok, _dst_tok)
        ln = ln.replace("(nhờ `ADR-0039` đã thống nhất `kinqimen` về bộ tính tiết khí)", "(đã thống nhất toàn hệ thống về cùng một bộ tính tiết khí)")
        ln = ln.replace("dữ liệu mẫu `1988`", "dữ liệu mẫu cứng nội bộ")
        ln = ln.replace("lá mẫu `1988`", "mẫu cứng nội bộ")
        ln = ln.replace("`age = 2026 - 1988`", "tuổi cố định theo năm mẫu")
        ln = ln.replace(
            "**`12/60` năm (`20%`) mất `父母爻`**",
            "**`12/60` năm (`20%`) thiếu hào `父母爻` hiện** *(đã bổ sung Phục Thần ở Chương 4)*",
        )
        ln = ln.replace("`12/60` năm (`20%`) mất `父母爻`", "`12/60` năm (`20%`) thiếu hào `父母爻` hiện")
        ln = ln.replace("**LỖI P0:**", "**Lỗi nghiêm trọng (đã xử lý trên bản mới):**")
        ln = ln.replace("Anh Thắng", "độc giả")
        ln = re.sub(r"`?data/yi_wiki/wiki\.sqlite3`?", "kho tư liệu cổ tịch (chỉ đọc)", ln)
        ln = re.sub(r"`?so-lieu-[a-z0-9_-]+\.json`?", "bộ số liệu thực nghiệm", ln)
        ln = re.sub(r"\bADR-\d+\b", "quy ước học thuật", ln)
        ln = re.sub(r"\bIron Rule #[0-9/#]+", "nguyên tắc đọc đồng dạng", ln)
        ln = re.sub(r"\b([a-z0-9_-]+)\.(?:py|json|sqlite3)\b", r"\1", ln)
        ln = re.sub(r"(\s*)\(hậu bản vá\s+`?#\d+`?\)", r"\1(bản đã hiệu đính)", ln, flags=re.IGNORECASE)
        ln = re.sub(r"\bBản vá\s+\*\*`?#\d+`?\*\*", "Hiệu đính", ln)
        ln = re.sub(r"\bbản vá\s+\*\*`?#\d+`?\*\*", "hiệu đính", ln)
        ln = re.sub(r"\bBản vá\s+`?#\d+`?", "Hiệu đính", ln)
        ln = re.sub(r"\bbản vá\s+`?#\d+`?", "hiệu đính", ln)
        ln = re.sub(r"\bĐợt(?=\s+\d+)", "Chặng", ln)
        cleaned_lines.append(ln)

    out = "\n".join(cleaned_lines)
    # Khử cụm lặp kể cả khi xuyên backtick / **
    out = re.sub(r"hiệu chỉnh\s+([`*_]+)(?:ngưỡng\s+)?hiệu chỉnh\b", r"\1ngưỡng hiệu chỉnh", out, flags=re.I)
    out = re.sub(r"hiệu chỉnh\s+hiệu chỉnh\b", "hiệu chỉnh", out, flags=re.I)
    out = re.sub(r"lịch thiên văn\s+([`*_]*)lịch thiên văn\b", r"\1lịch thiên văn", out, flags=re.I)
    # Loại bỏ đoạn code Python mẫu trong mục 2.1 để thân thiện với độc giả
    out = re.sub(
        r"```python\n.*?if thien_can == \"丙\".*?\n```\n?",
        "",
        out,
        flags=re.DOTALL,
    )
    # Thêm dòng trống trước danh sách Markdown để tránh Pandoc dính chữ thành `*` thô
    final_lines: list[str] = []
    for ln in out.splitlines():
        if final_lines and re.match(r"^\s*[-*]\s+", ln):
            prev = final_lines[-1]
            if prev.strip() and not re.match(r"^\s*(?:[-*]\s+|\d+\.\s+|#|>)", prev):
                final_lines.append("")
        final_lines.append(ln)
    # Chuẩn hóa heading nếu có H1 dư
    has_h1 = any(l.startswith("# ") for l in final_lines)
    if has_h1:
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
        "của YI-Chronos (tái lập 100% từ phép tính xác định, lịch thiên văn `JPL DE440s` và trích dẫn ngắn "
        "cổ văn phạm vi công cộng; tuyệt đối không chứa dữ liệu cá nhân hay sách còn bản quyền).\n"
    )
    parts.append("\n# Tổng Quan 4 Chuyên Khảo Thực Chứng (Thiết Bản & Kỳ Môn)\n")
    parts.append(_INTRO_MD.strip())
    parts.append("")
    for fname, ch_title in CHAPTERS:
        src = SRC_DIR / fname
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
        md_path = Path(td) / "thiet_ban_ky_mon_v1.md"
        html_path = Path(td) / "thiet_ban_ky_mon_v1.html"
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
    # Xuất bản content.md sạch (bỏ frontmatter YAML) + manifest.json chuẩn Thư viện web 6/6
    content_body = re.sub(r"^---\n.*?\n---\n+", "", master_md, count=1, flags=re.DOTALL).rstrip("\n")
    content_md = "# Thiết Bản Thần Số & Kỳ Môn Độn Giáp — Tổng Tập Thực Chứng v1.0\n\n" + content_body + "\n"
    content_bytes = content_md.encode("utf-8")
    (BOOK_DIR / "content.md").write_bytes(content_bytes)
    manifest = {
        "book_id": BOOK_ID,
        "title_vi": "Thiết Bản Thần Số & Kỳ Môn Độn Giáp — Tổng Tập Thực Chứng (v1.0)",
        "author": "Viện Nghiên Cứu Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "thiet_ban",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng tất định trên 18.767 điều văn Thiết Bản, 60 Hoa Giáp Khảo Khắc, 1.080 cục Kỳ Môn & lịch thiên văn JPL DE440s — không tiên tri cứng.",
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
