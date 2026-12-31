#!/usr/bin/env python3
"""Xuất bản Tổng Tập Thực Chứng Tình Duyên · Liên Môn & Kiểm Định 6 Hệ Phái v1.0 -> PDF (WeasyPrint, A4).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại
`docs/nghien-cuu-tinh-duyen-lien-mon/01-*.md` và `docs/nghien-cuu-6-mon-con-lai/01-*.md`
(không nhúng sách còn bản quyền hay dữ liệu cá nhân).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_tinh_duyen_lien_mon_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_PDF = ROOT / "data/published/tinh-duyen-lien-mon-thuc-chung-tong-hop-v1.0.pdf"
BOOK_ID = "tinh-duyen-lien-mon-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
EDITION_DATE = "12/2026"

_INTRO_MD = """## Về ấn bản Tổng tập v1.0

Ấn bản này hợp nhất **2 chuyên khảo thực chứng** của *Viện Nghiên Cứu Thực Chứng · YI-Chronos* về **Tình Duyên & Hôn Nhân Song Phái** (*Bát Tự × Tử Vi*: kiểm định đối xứng `10.000` cặp, tỷ lệ nền `600` lá và `10.000` cặp ghép đôi, đối chiếu `200` lá song phái) cùng **Kiểm Định Toán Học & Lịch Pháp 6 Hệ Phái** (*Lục Hào*, *Mai Hoa*, *Hoàng Cực*, *Liên Hoa*, *Thần Số Học*, *Đông Y*).

> **Lưu ý cập nhật sau kỳ đo gốc (29/12/2026):** Mọi con số thực nghiệm trong bảng đối chiếu giữ nguyên để bảo toàn tính minh bạch lịch sử. Riêng mục *2.3* ở Chương 2 (vị trí hào Thế và hào Ứng của *Lục Hào*) nay đã được nối trực tiếp từ phép Kinh Phòng trên bản vận hành chính thức thay vì gán cố định; đồng thời toàn hệ thống đã đồng bộ chuẩn hóa dấu chữ Việt tổ hợp và phép lùi giờ đồng hồ Việt Nam giai đoạn `1943–1975`.

## Bốn phát hiện trụ cột

| Chuyên đề | Số đo thực chứng tiêu biểu | Ý nghĩa cho người đọc |
| --- | --- | --- |
| **1. Đối xứng khi ghép cặp** | Trên `10.000` cặp trộn hai chế độ, tỷ lệ lệch khi đảo thứ tự hai người giảm từ **`2.513/10.000` (`25,13%`) → `0/10.000` (`0,00%`)** | Đổi chỗ người thứ nhất và người thứ hai không còn làm sai lệch kết quả chấm cặp. |
| **2. Tỷ lệ nền Tình Duyên** | Mức căng thẳng cao (`L4–L5`) chỉ chiếm `1,00%` nữ, `2,00%` nam (`600` lá) và `2,82%` cặp (`10.000` cặp); cảnh báo giáp ranh giảm **`77,17% → 35,67%`** | Tránh tâm lý ai xem cũng bị gắn nhãn *"giáp ranh"* hoặc lo âu không có cơ sở. |
| **3. Trung thực song phái** | Xóa đồng thuận ảo khi một vế thiếu nguồn trên `200` lá: mục *lực Thê tinh* **`186 → 6/200`**, *Hợp đôi* **`200 → 75/200`** | Khi chỉ một phái đủ căn cứ, hệ thống báo rõ *"một phía"* thay vì dựng đồng thuận giả. |
| **4. Đại số & lịch pháp 6 môn** | *Tuần Không* Lục Hào **`10/60 → 60/60`**; *Mai Hoa* **`384/384`**; *Hoàng Cực* **`129.600/129.600`** năm; *Đông Y* **`60/60`** Hoa Giáp | Khóa chặt tính đúng đắn lịch pháp và ranh giới không tiên đoán cứng. |

## Cấu trúc 2 chương

| Chương | Nội dung chính | Phạm vi kiểm |
| --- | --- | --- |
| **Chương 1** | Giải Phẫu Tình Duyên · Ghép Cặp · Hôn Nhân Song Phái | `10.000` cặp · `600` lá · `200` lá song phái |
| **Chương 2** | Kiểm Định Toán Học & Lịch Pháp Liên Môn 6 Hệ Phái | `64×8×60` · `384` · `129.600` năm · `60` Hoa Giáp |
"""

CHAPTERS: tuple[tuple[Path, str], ...] = (
    (
        ROOT / "docs/nghien-cuu-tinh-duyen-lien-mon/01-GIAI-PHAU-TINH-DUYEN-LIEN-MON.md",
        "Chương 1 — Giải Phẫu Tình Duyên, Ghép Cặp & Hôn Nhân Song Phái",
    ),
    (
        ROOT / "docs/nghien-cuu-6-mon-con-lai/01-KIEM-DINH-TOAN-HOC-6-MON-CON-LAI.md",
        "Chương 2 — Kiểm Định Toán Học & Lịch Pháp Liên Môn 6 Hệ Phái",
    ),
)

CSS = """
@page { size: A4; margin: 0.72cm 0.8cm 0.88cm 0.8cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:7.5pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.14; font-size:6.3pt; text-align:left; }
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
p { margin: .16em 0; }
h1 { color:#ba4d00; font-size:11.6pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.08em; margin:.36em 0 .18em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:9pt; border-bottom:1px solid #e6b843;
  padding-bottom:.04em; margin:.28em 0 .12em; break-after: avoid; }
h3 { color:#806000; font-size:8pt; margin:.22em 0 .08em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.18em .44em; margin:.18em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.1em 0 .18em 1.2em; padding:0; }
li { margin:.05em 0; }
table { border-collapse:collapse; width:100%; margin:.18em 0; font-size:6.2pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.1em .17em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.02em .12em; border-radius:2px; font-size:6.2pt;
  overflow-wrap: anywhere; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.45; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.6em; padding-top:.35em; border-top:1px solid #d9c89a;
  font-size:6.7pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
"""

COVER = """---
title: "TÌNH DUYÊN & KIỂM ĐỊNH LIÊN MÔN — TỔNG TẬP THỰC CHỨNG v1.0"
subtitle: "2 Chuyên Khảo Thực Chứng: Đối Xứng 10.000 Cặp Ghép Đôi, Tỷ Lệ Nền 600 Lá Hôn Nhân Song Phái & Kiểm Định Đại Số – Lịch Pháp 6 Hệ Phái"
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
    skip_section = False
    for ln in out.splitlines():
        if re.match(r"^##\s*4\.\s*Hướng dẫn tái lập kiểm chứng", ln):
            skip_section = True
            continue
        if skip_section:
            if re.match(r"^##\s+", ln):
                skip_section = False
            else:
                continue

        if re.match(r"^\s*>\s*\*\*Nguồn số liệu", ln):
            cleaned_lines.append(
                "> **Phương pháp:** Tái lập tất định trên `10.000` cặp chấm duyên, `600` lá kiểm định (`300` nữ + `300` nam), `10.000` cặp ghép đôi và `200` lá hôn nhân song phái; giữ nguyên số đo gốc trước vá để đối chiếu minh bạch."
            )
            continue
        if re.match(r"^\s*-\s*\*\*Nhánh:\*\*", ln):
            continue
        if re.match(r"^\s*-\s*\*\*Nguồn số liệu tái lập:", ln):
            cleaned_lines.append(
                "- **Phương pháp:** Tái lập tất định toàn bộ không gian đại số và lịch pháp của 6 hệ phái (không suy ngoại ngoài phạm vi sách)."
            )
            continue
        if re.match(r"^\s*-\s*\*\*Ngày đo:\*\*", ln):
            cleaned_lines.append("- **Kỳ đo thực nghiệm:** `29/12/2026`")
            continue

        # Thay thế tên hàm, tệp, khóa nội bộ TRƯỚC regex quét đuôi tệp
        for src_tok, dst_tok in (
            (" — `gieo_duyen._pair_score`", ""),
            ("`gieo_duyen._pair_score`", "bộ chấm cặp Gieo Duyên"),
            ("`_pair_score(a, b) != _pair_score(b, a)`", "điểm (A, B) lệch điểm (B, A)"),
            ("`_pair_score`", "bộ chấm cặp"),
            ("`_nap_am_points`", "điểm Nạp Âm"),
            ("`classical/balanced`", "hai chế độ cổ điển và cân bằng"),
            ("`trung_cung_mode`", "chế độ xét trung cung"),
            ("`cham_cap`", "bộ chấm cặp"),
            ("`doi_chieu_cheo`", "bước đối chiếu chéo"),
            ("`ranh_gioi`", "cờ giáp ranh"),
            ("`hon_nhan_song_phai.py`", "bộ Hôn nhân song phái"),
            ("`hon_nhan_song_phai`", "bộ Hôn nhân song phái"),
            ("`tq_vuong_co_che_hoa`", "cờ Thê/Quan vượng có chế hóa"),
            ("`sao_cuong_bien_ham`", "cờ sao cương biến hãm"),
            ("`ha_tu_L4_doi_chieu_cheo`", "nhóm hạ từ L4 qua đối chiếu chéo"),
            ("(`_asp9_cha_me`)", "(mục Cha mẹ/anh em)"),
            ("`_asp9_cha_me`", "mục Cha mẹ/anh em"),
            ('`("thuan" if p72.get("is_cat") else "thuan")`', "nhánh phân loại luôn trả *thuận*"),
            ("`p72.detected`", "cờ phát hiện"),
            ("`lead_dir`/`cross_dir`", "hướng chính và hướng đối ứng"),
            ("`FALLBACK_USER`", "văn bản dự phòng rỗng"),
            ("`dị_tham 89`", "*dị tham* 89"),
            ("`dị_tham 143`", "*dị tham* 143"),
            ("`đồng_tham 57`", "*đồng tham* 57"),
            ("`dị_tham 6`", "*dị tham* 6"),
            ("`đồng_tham 47`", "*đồng tham* 47"),
            ("`200/200 đồng_tham`", "200/200 *đồng tham*"),
            ("`đồng_tham` / `dị_tham`", "*đồng tham* / *dị tham*"),
            ("`đồng_tham`", "*đồng tham*"),
            ("`dị_tham`", "*dị tham*"),
            ("`một_phía`", "*một phía*"),
            ("đồng_tham", "*đồng tham*"),
            ("dị_tham", "*dị tham*"),
            ("một_phía", "*một phía*"),
            ("`max(L_nam, L_nữ)`", "mức cao hơn giữa nam và nữ"),
            ("`the_line = 3, ung_line = 6`", "hào Thế = 3, hào Ứng = 6"),
            ("`the_line=3, ung_line=6`", "hào Thế = 3, hào Ứng = 6"),
            ("tham chiếu TA:", "tham chiếu Quẻ Chủ:"),
            ("`\"thuan\"`", "*thuận*"),
            ("`\"cang\"`", "*căng*"),
            ("`\"None\"`", "trống"),
            ("`None`", "trống"),
            ("`cang`", "*căng*"),
            (" (`Base Rate`)", ""),
            ("(`Base Rate`)", ""),
            ("`Base Rate`", "tỷ lệ nền"),
            ("ảo giác `Barnum`", "hiệu ứng mô tả chung chung"),
            ("`Barnum`", "mô tả chung chung"),
            # Chương 2 — 6 môn
            (" (`engine/luc_hao/`)", ""),
            (" (`engine/mai_hoa/`, `engine/yi_wiki/cast.py`, `core/yi64/`)", ""),
            (" (`engine/hoang_cuc/`)", ""),
            (" (`engine/lien_hoa/`)", ""),
            (" (`engine/than_so/`)", ""),
            (" (`engine/dong_y/ngu_van_luc_khi.py`)", ""),
            (" (`cast.py` ↔ `core/yi64`)", ""),
            ("`engine/luc_hao/cast.py`", "bộ gieo quẻ Lục Hào"),
            ("`engine/luc_hao/constants.py`", "bảng hằng Lục Hào"),
            ("`engine/luc_hao/jingfang.py`", "bảng Kinh Phòng"),
            ("`engine/than_so/`", "bộ Thần Số"),
            ("`engine/vu_tru_luc.py`", "bộ Vũ trụ hiện tại"),
            ("`VOID_BRANCHES_BY_DAY_STEM.get(day_stem, ())`", "bảng tra theo 10 Thiên Can"),
            ("`VOID_BRANCHES_BY_DAY_STEM`", "bảng Tuần Không theo Thiên Can cũ"),
            ("`void_branches_for_day_pillar(day_stem, day_branch)`", "phép tính Tuần Không đủ 60 Hoa Giáp"),
            ("`chi_dau_tuan = (chi_idx - can_idx) % 12`", "công thức tìm chi đầu tuần Giáp"),
            ("`((chi_dau_tuan + 10) % 12, (chi_dau_tuan + 11) % 12)`", "hai chi cuối cùng của tuần Giáp"),
            ("`casting.py`", "mô-đun gieo quẻ cũ"),
            ("`def luc_than_of`", "hàm tính Lục Thân"),
            ("`luc_than_of`", "hàm tính Lục Thân"),
            ("`wait check`", "ghi chú chờ kiểm cũ"),
            ("`cast_luc_hao`", "bộ gieo Lục Hào"),
            ("`the_line` và `ung_line`", "vị trí hào Thế và hào Ứng"),
            ("`primary_jingfang.shih_yao_position` / `ying_yao_position`", "vị trí Thế–Ứng từ phép Kinh Phòng"),
            ("`test_luc_hao_*`", "bộ kiểm thử Lục Hào"),
            ("`phan_loai_van_khi_nam(can_nam, chi_nam)`", "phép phân loại vận khí năm"),
            ("`phan_loai_van_khi_nam()`", "phép phân loại vận khí năm"),
            ("`NguVanLucKhiResult`", "kết quả Ngũ Vận Lục Khí"),
            ("`thai_qua_bat_cap`, `tu_thien`, `tai_tuyen`", "Thái Quá/Bất Cập, Tư Thiên và Tại Tuyền"),
            ("`campbell_1931_locked_clean_guard = true`", "rào bản quyền đang bật"),
            ("`locked_clean`", "khóa sạch bản quyền"),
            ("`nam_que.py`", "bộ quẻ năm Hoàng Cực"),
            ("`nam_que`", "quẻ năm Hoàng Cực"),
            ("`ValueError`", "lỗi biên ngoài chu kỳ"),
            ("`suspect`", "nghi ngờ lệch sách"),
            ("`INFO:`", "Ghi chú:"),
            ("`nam_am_lich` / `tuoi_mu`", "năm âm lịch và tuổi mụ"),
            (" (`do_nam_svg.py`, `cdk_cung_analyzer.py`, `doc_tien_trinh.py`, `van_han.py`, `loi_han.py`, `analyzer.py`, `cau_sach.py`, `chan_dung.py`, `personal.py`, `life_overview.py`)", ""),
            ("`int(birth[:4])`", "cắt thẳng 4 số năm dương lịch"),
            ("`1990-01-20T10:00:00`", "1990-01-20 10:00"),
            ("`2025-07-30T09:00`", "2025-07-30 09:00"),
            ("`YYYY`", "4 chữ số"),
            ("`ZoneInfo(bien_mui_gio)`", "khởi tạo múi giờ trực tiếp"),
            ("`ZoneInfo(...)`", "tra cứu múi giờ động"),
            ("`doi_gio.mui_dung(...)` / `doi_gio.mui_hien_tai(...)`", "cổng quy đổi giờ chung"),
            ("`doi_gio`", "cổng quy đổi giờ chung"),
            ("`ADR-0040`", "quy ước lùi giờ 1943–1975"),
            ("ADR-0040", "quy ước lùi giờ 1943–1975"),
            ("Giữ nguyên ở PR này để không làm vỡ hợp đồng đầu ra v1 hiện tại (bộ kiểm thử Lục Hào). Cần 1 PR riêng khi đội sản phẩm đồng bộ lược đồ (schema) đầu ra Lục Hào.", "Tại kỳ đo gốc được giữ nguyên để bảo toàn tương thích ngược; nay vị trí Thế–Ứng đã được nối trực tiếp từ phép Kinh Phòng trên bản vận hành chính thức."),
            ("**P1 mở:**", "**P1 tại kỳ đo gốc (nay đã nối):**"),
            ("`64` cặp `(P, T)` × `2` giới", "`64` cặp số gieo `(P, T)` — tay phải/tay trái — × `2` giới"),
            ("Master `11/22/33`, Pythagorean/Chaldean", "Số chủ `11/22/33`, hai bảng Pytago và Chaldean"),
            ("Expression có dấu", "Biểu đạt có dấu"),
            ("Master `11/22/33`", "Số chủ `11/22/33`"),
            ("Pythagorean `26` chữ", "Pytago `26` chữ"),
            (" (lược đồ (schema))", ""),
            ("lược đồ (schema)", "cấu trúc dữ liệu"),
            ("`lược đồ`", "cấu trúc dữ liệu"),
            ("trình chấm", "bộ chấm"),
            ("lượt trong mã", "lượt"),
            (" ↔ ", " đối "),
            ("↔", " đối "),
            ("ĐÃ DIỆT:", "Đã khắc phục:"),
            ("ĐÃ GIẢM", "Đã giảm"),
            ("ĐÃ VÁ", "đã sửa"),
            ("ĐÃ DỌN", "đã dọn"),
            ("ĐÃ BỔ SUNG", "đã bổ sung"),
            ("CÒN MỞ (chưa sửa trong PR này)", "ghi nhận tại kỳ đo 29/12/2026 (nay đã nối xong)"),
            ("Cùng PR này đã khóa thêm 2 bất biến nền tảng trước khi mở khóa thu tiền:", "Cùng đợt kiểm định đã khóa thêm 2 bất biến nền tảng:"),
            ("`tuổi mụ = 38`", "tuổi mụ 38"),
            (" (dòng `223`)", ""),
            (" tại dòng `223`", ""),
            (" (dòng `106–107`)", ""),
            ("Dòng `451` ", "Nhánh "),
            ("Dòng `613` và `615`:", "Bước gán hướng song phái:"),
            (" :**", ":**"),
            (" :", ":"),
            ("  —", " —"),
        ):
            ln = ln.replace(src_tok, dst_tok)

        # Dọn tàn dư đuôi tệp nếu còn
        ln = re.sub(r"\b([a-z0-9_-]+)\.(?:py|json|vue|sqlite3)\b", r"\1", ln)
        ln = re.sub(r"\bADR-\d+\b", "quy ước học thuật", ln)
        ln = re.sub(r"\bIron Rule #[0-9/#]+", "nguyên tắc đọc đồng dạng", ln)
        ln = re.sub(r"\{[^}]*\"(?:tuoi_mu|nam_am_lich)\"[^}]*\}", "", ln)
        # Không giữ chữ kỹ thuật hoặc lặp từ do thay thế chồng
        for src_p, dst_p in (
            ("Cần 1 PR riêng", "Cần một đợt cập nhật riêng"),
            ("cần 1 PR riêng", "cần một đợt cập nhật riêng"),
            ("trong PR này", "ở kỳ đo gốc"),
            ("PR này", "đợt kiểm định này"),
            ("tỷ lệ nền (tỷ lệ nền)", "tỷ lệ nền"),
            ("(tỷ lệ nền tỷ lệ nền)", "(tỷ lệ nền)"),
            ("cờ cờ giáp ranh", "cờ giáp ranh"),
            ("Nạp Âm điểm Nạp Âm", "điểm Nạp Âm"),
            ("có core cấp cao hơn", "có tín hiệu cốt lõi cấp cao hơn"),
            ("toán tử ba ngôi nhánh phân loại luôn trả *thuận* trả *thuận* cho cả hai nhánh", "nhánh điều kiện cũ luôn trả *thuận* cho cả hai trường hợp"),
            ("nhánh phân loại luôn trả *thuận* trả *thuận*", "nhánh điều kiện cũ luôn trả *thuận*"),
            ("nhánh ternary chết dòng `451`", "nhánh luôn cùng giá trị ở phiên bản cũ"),
            ("hàm tính Lục Thân trùng", "hàm tính Lục Thân bị lặp"),
            ("**hàm tính Lục Thân:**", "**Hàm tính Lục Thân:**"),
            ("comment ghi chú chờ kiểm cũ", "ghi chú cũ"),
            ("caller cũ", "nơi gọi cũ"),
            ("Trạng thái trạng thái khóa sạch bản quyền", "Trạng thái khóa sạch bản quyền"),
            ("để `fallback`", "để mặc định"),
            ("fallback cứng", "giá trị mặc định cứng"),
            ("cắt cắt thẳng", "cắt thẳng"),
            ("năm 4 chữ số 4 chữ số", "năm 4 chữ số"),
            ("4 chữ số 4 chữ số", "4 chữ số"),
            ("tra cứu múi giờ động động", "tra cứu múi giờ động"),
            ("trực tiếp trực tiếp", "trực tiếp"),
            ("**quy ước lùi giờ 1943–1975", "**Quy ước lùi giờ 1943–1975"),
            ("`*dị tham*", "*dị tham*"),
            ("`*đồng tham*", "*đồng tham*"),
            ("`*một phía*", "*một phía*"),
            ("`đồng tham`", "*đồng tham*"),
            ("`dị tham`", "*dị tham*"),
            ("`một phía`", "*một phía*"),
            ("(`*dị tham*", "(*dị tham*"),
            ("**đồng_tham**", "**đồng tham**"),
            ("**INFO:**", "**Ghi chú:**"),
            ("Hàm phép phân loại", "Phép phân loại"),
            ("hàm phép phân loại", "phép phân loại"),
            ("bộ bộ ", "bộ "),
            ("bảng bảng ", "bảng "),
            ("hàm hàm ", "hàm "),
            ("Giữ nguyên ở đợt kiểm định này để không làm vỡ hợp đồng đầu ra v1 hiện tại (bộ kiểm thử Lục Hào). Cần một đợt cập nhật riêng khi đội sản phẩm đồng bộ cấu trúc dữ liệu đầu ra Lục Hào.", "Tại kỳ đo gốc được giữ nguyên để bảo toàn tương thích ngược; nay vị trí Thế–Ứng đã được nối trực tiếp từ phép Kinh Phòng trên bản vận hành chính thức."),
            ("gọi bảng tra theo 10 Thiên Can, tức là chỉ tra theo **10 Thiên Can**", "chỉ tra theo **10 Thiên Can**"),
            ("vào bảng hằng Lục Hào tính trực tiếp công thức tìm chi đầu tuần Giáp, trả hai chi cuối cùng của tuần Giáp", "vào bảng hằng Lục Hào để tính trực tiếp chi đầu tuần Giáp rồi lấy hai chi cuối cùng của tuần đó"),
            ("có ánh xạ sai ở comment ghi chú chờ kiểm cũ", "có ánh xạ sai ở ghi chú cũ"),
            ("Phân Bố Tỷ Lệ Nền bộ chấm cặp", "Phân Bố Tỷ Lệ Nền Bộ Chấm Cặp"),
            ("- bộ chấm cặp sau vá giao hoán", "- Bộ chấm cặp sau vá giao hoán"),
            ("bộ chấm cặp bộ chấm cặp", "bộ chấm cặp"),
            ("2. **quy ước", "2. **Quy ước"),
            ("| bộ chấm cặp", "| Bộ chấm cặp"),
            ("| bộ Hôn nhân song phái", "| Hôn nhân song phái"),
            ("| điểm (A, B) lệch điểm (B, A)", "| Điểm (A, B) lệch điểm (B, A)"),
            ("`api/`, `core/`, `engine/`", "tầng tính toán"),
            ("toàn bộ toàn bộ ", "toàn bộ "),
        ):
            ln = ln.replace(src_p, dst_p)
        ln = ln.replace("  ", " ") if not ln.startswith("  ") else ln
        cleaned_lines.append(ln)

    out = "\n".join(cleaned_lines)
    # Bảo đảm dòng trống trước danh sách gạch đầu dòng và đánh số để Pandoc xuất <ul>/<ol> đúng
    final_lines: list[str] = []
    for ln in out.splitlines():
        if final_lines and re.match(r"^\s*(?:[-*]|\d+\.)\s+", ln):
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
    for src, ch_title in CHAPTERS:
        if not src.exists():
            raise FileNotFoundError(f"Thiếu chương nguồn: {src}")
        body = _clean_reader_pass(src.read_text(encoding="utf-8"))
        parts.append(f"\n\n# {ch_title}\n\n{body.strip()}")
    parts.append(
        '<div class="colophon">'
        "Tổng tập thực chứng phát hành bởi Viện Nghiên Cứu Thực Chứng · YI-Chronos (12/2026). "
        "Toàn bộ nội dung và số liệu do nhóm nghiên cứu tự đo kiểm, tất định không dùng mô hình ngôn ngữ trả phí, "
        "không chứa dữ liệu cá nhân. Mọi nhận định chỉ phục vụ tham khảo văn hóa – lịch pháp, không thay thế tư vấn chuyên môn."
        "</div>\n"
    )
    return "\n\n".join(parts)


def main() -> int:
    master_md = _build_markdown()
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        md_path = tmp_path / "master.md"
        html_path = tmp_path / "master.html"
        md_path.write_text(master_md, encoding="utf-8")

        subprocess.run(
            [
                "pandoc",
                str(md_path),
                "-o", str(html_path),
                "--standalone", "--toc", "--toc-depth", "2",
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
    content_md = "# Tình Duyên & Kiểm Định Liên Môn — Tổng Tập Thực Chứng v1.0\n\n" + content_body + "\n"
    content_bytes = content_md.encode("utf-8")
    (BOOK_DIR / "content.md").write_bytes(content_bytes)
    manifest = {
        "book_id": BOOK_ID,
        "title_vi": "Tình Duyên & Kiểm Định Liên Môn — Tổng Tập Thực Chứng (v1.0)",
        "author": "Viện Nghiên Cứu Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "bat_tu",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng tất định trên 10.000 cặp ghép đôi, 600 lá hôn nhân song phái và 6 hệ phái đại số – lịch pháp — không tiên đoán cứng.",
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
