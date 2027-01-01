#!/usr/bin/env python3
"""Xuất bản Tổng Tập Thực Chứng Lục Hào · Mai Hoa · Liên Hoa v1.0 -> PDF (WeasyPrint, A4).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại
`docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa/` (không nhúng sách còn bản quyền hay dữ liệu cá nhân).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_luc_hao_mai_hoa_lien_hoa_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa"
OUT_PDF = ROOT / "data/published/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop-v1.0.pdf"
BOOK_ID = "luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
EDITION_DATE = "12/2026"

_INTRO_MD = """## Về ấn bản Tổng tập v1.0

Ấn bản này hợp nhất **trọn 4 chuyên khảo thực chứng đầu tiên** của *Viện Nghiên Cứu Thực Chứng · YI-Chronos* về ba môn dịch lý cổ điển: **Lục Hào Kinh Phòng** (`64` quẻ × `60` Nhật Thần = `3.840` bàn, `4.096` cặp biến quẻ), **Mai Hoa Dịch Số** (`384` cấu hình *Thể–Dụng–Hỗ–Biến*, định lý hút *Hỗ Quái* `64 → 16 → 4`, vá `7/16` quẻ *Du/Quy Hồn*), và **Liên Hoa Độn Pháp** (`192` trạng thái gieo tay, `384` bộ toán học, `1.728` không–thời sự).

> **Lưu ý cập nhật sau kiểm toán gốc:** Các chương giữ nguyên số liệu đo thực nghiệm ban đầu để bảo toàn tính minh bạch lịch sử. Kể từ sau các bản vá kế tiếp trên hệ thống: (1) hàm nhận diện quẻ ngang nhau ở Mai Hoa (nêu ở cuối Chương 3) đã được vá từ `6/14` lên trọn `14/14` (`0` bỏ sót, `0` dương tính giả); (2) bộ chuẩn hóa chữ Việt tổ hợp (`NFD`) và biến thể `'Tị' → 'Tỵ'` đã phủ trọn *Tuần Không* `60` Hoa Giáp, *Thế/Ứng* và *Liên Hoa*; (3) giao diện web đã gắn ghi chú tỷ lệ nền minh bạch cho *Tuần Không* và *Hổ Quái* Liên Hoa.

## Sáu phát hiện trụ cột

| Chuyên đề | Số đo thực chứng tiêu biểu | Ý nghĩa cho người đọc |
| --- | --- | --- |
| **1. Vá lỗi nghiêm trọng gieo 3 đồng xu Lục Hào** | Trước vá: `0,0%` hào động, chỉ `2/64` quẻ; sau vá `SHA-256`: `12,51% : 37,52% : 37,45% : 12,52%` (`82,83%` động, `64/64` quẻ) | Khôi phục trọn động lực biến hào và khớp `500/500` Kinh Phòng Nạp Giáp. |
| **2. Đồng đều chi vs lệch Lục Thân** | `12/12` Địa Chi đều tuyệt đối (`32/384`, `χ² = 0,0000`); nhưng *Huynh Đệ* `92` gấp **`1,59×`** *Tử Tôn* `58` | *Thế/Ứng* chuẩn không trùng (`0/64`), nhưng cần đọc kèm *Phục Thần* (`44/64 = 68,75%` quẻ thiếu ít nhất `1` Lục Thân). |
| **3. Tỷ lệ nền Tuần Không (`3.840` bàn)** | Ít nhất `1` hào gặp Không **`79,69%`** (`3.060/3.840`); *Thế* hoặc *Ứng* gặp Không **`16,67%`** mỗi loại; cả hai **`2,08%`** | Gặp *Tuần Không* là nền cấu trúc bình thường, không phải dấu hiệu hiếm hay đặc biệt xấu. |
| **4. Định lý hút Hỗ Quái & `7/16` Du/Quy Hồn** | `64 → 16 → 4` (`2` điểm bất động *Khôn/Kiền* + `1` chu trình *Ký Tế ↔ Vị Tế*); vá `7/16` quẻ *Du/Quy Hồn* sai | Mai Hoa có độ nghiêng tích cực nền **`60,94%`** (`234/384`), gấp `3,00×` nhãn *HUNG* (`20,31%`). |
| **5. Định lý chẵn–lẻ Liên Hoa (`192/384`)** | Đúng `192/384` (`50,00%`) bộ đạt được khi gieo tay; `192/192` hoàn thành chuỗi (`64` mỗi loại `1/2/3` đợt) | Phát hiện nhánh mã chết *Độc thân / tu hành* (`0/192` & `0/384`). |
| **6. Thiên lệch Hổ Quái Liên Hoa** | `T + Q = 124/192` (`64,58%`) gấp **`6,20×`** `P + C = 20/192` (`10,42%`); *Hôn nhân* nhãn *"Bất thành / bất thường"* **`52,60%`** | Nhiều nhãn bi quan chỉ là tỷ lệ nền hình học của phép trích *Hổ Quái*, không phải phán quyết định mệnh. |

## Cấu trúc 4 chương

| Chương | Nội dung chính | Phạm vi kiểm |
| --- | --- | --- |
| **Chương 1** | Giải phẫu Chặng 1: Lục Hào · Mai Hoa · Liên Hoa (khắc phục bộ sinh số cũ → `SHA-256`) | `25.000` mẫu gieo · `500` bàn thật |
| **Chương 2** | `64` quẻ Kinh Phòng × `60` Nhật Thần (`3.840` bàn) & `4.096` cặp biến quẻ | `384` hào · `3.840` bàn · `4.096` cặp |
| **Chương 3** | `384` cấu hình Mai Hoa, định lý hút *Hỗ Quái* & vá `7/16` *Du/Quy Hồn* | `64 × 6 = 384` cấu hình |
| **Chương 4** | Liên Hoa Độn Pháp: `192` trạng thái gieo tay, `384` bộ toán học & tỷ lệ nền | `576` cặp gieo · `1.728` sự kiện |
"""

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("01-GIAI-PHAU-LUC-HAO-MAI-HOA-LIEN-HOA.md", "Chương 1 — Giải Phẫu Thực Chứng Chặng 1 (Lục Hào · Mai Hoa · Liên Hoa)"),
    ("02-GIAI-PHAU-64-QUE-KINH-PHONG-3840-BAN-VA-TUAN-KHONG.md", "Chương 2 — 64 Quẻ Kinh Phòng × 60 Nhật Thần (3.840 Bàn) & Tuần Không"),
    ("03-GIAI-PHAU-MAI-HOA-384-HO-QUAI-VA-DU-QUY-HON.md", "Chương 3 — 384 Cấu Hình Mai Hoa, Định Lý Hút Hỗ Quái & Vá 7/16 Du/Quy Hồn"),
    ("04-GIAI-PHAU-LIEN-HOA-DON-PHAP-192-VA-384-CHUOI-KTS.md", "Chương 4 — Liên Hoa Độn Pháp (192 Gieo Tay, 384 Bộ Toán Học & Tỷ Lệ Nền)"),
)

CSS = """
@page { size: A4; margin: 1.0cm 1.0cm 1.15cm 1.0cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.22; font-size:7.15pt; text-align:left; }
p { margin: .26em 0; }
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
h1 { color:#ba4d00; font-size:13.8pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.16em; margin:.75em 0 .4em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:10.6pt; border-bottom:1px solid #e6b843;
  padding-bottom:.08em; margin:.5em 0 .2em; break-after: avoid; }
h3 { color:#806000; font-size:9.3pt; margin:.42em 0 .18em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.3em .58em; margin:.35em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.22em 0 .34em 1.2em; padding:0; }
li { margin:.1em 0; }
table { border-collapse:collapse; width:100%; margin:.32em 0; font-size:7.15pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.15em .24em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
.wide-table { break-inside: auto; }
.wide-table table { font-size:7.0pt; table-layout:auto; width:100%; }
.wide-table th, .wide-table td { padding:.2em .22em; overflow-wrap: break-word; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.04em .18em; border-radius:2px; font-size:7.55pt;
  overflow-wrap: anywhere; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.72em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13.8pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.4; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.9em; padding-top:.45em; border-top:1px solid #d9c89a;
  font-size:7.5pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
.arrow-sym { font-family: "Helvetica Neue", "Arial", sans-serif; font-style: normal; font-weight: normal; }
"""

COVER = """---
title: "LỤC HÀO · MAI HOA · LIÊN HOA — TỔNG TẬP THỰC CHỨNG v1.0"
subtitle: "4 Chuyên Khảo Thực Chứng: 3.840 Bàn Kinh Phòng, 4.096 Cặp Biến Quẻ, Định Lý Hút Hỗ Quái 64→16→4, 7/16 Quẻ Du/Quy Hồn & 192 Trạng Thái Liên Hoa"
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
        if re.match(r"^\s*>\s*\*\*Nguồn số liệu", ln):
            cleaned_lines.append("> **Phương pháp:** Tái lập tất định 100% từ quy tắc Kinh Phòng, Mai Hoa, Liên Hoa và các bộ số liệu thực nghiệm nội bộ.")
            continue
        if re.match(r"^\s*-\s*\*\*Nguồn số liệu tái lập:", ln):
            cleaned_lines.append("- **Phương pháp:** Tái lập tất định 100% từ lưới số gieo tay và các bộ số liệu thực nghiệm.")
            continue
        if re.match(r"^\s*-\s*\*\*Bản nền:\*\*", ln):
            continue
        if re.match(r"^\s*-\s*\*\*Ngày đo:\*\*", ln):
            cleaned_lines.append("- **Kỳ đo thực nghiệm:** `12/2026`")
            continue
        for src_tok, dst_tok in (
            ("$1/262.144$", "`1/262.144`"),
            ("(`engine/luc_hao/mai_hoa_env.py` & `engine/mai_hoa/the_dung_van_phuong.py`)", "(bộ lịch Mai Hoa và bảng Thể–Dụng)"),
            ("(`engine/lien_hoa/cast.py`)", "(bộ lập chuỗi Liên Hoa)"),
            ("`engine/luc_hao/casting.py:43`", "bộ gieo 3 đồng xu cũ"),
            ("`engine/lien_hoa/luan_su.py:103`", "nhánh luận sự hôn nhân"),
            ("`engine/lien_hoa/khong_thoi.py:124-135`", "quy tắc gán nhãn không–thời sự"),
            ("`engine/lien_hoa/`", "bộ tính Liên Hoa"),
            ("`data/seeds/thieu_vi_hoa_paradigm.json`", "bảng tra *Du/Quy Hồn* gốc"),
            ("`core.hexagram.get_hexagram_by_binary(b).name_vi`", "tên quẻ ngắn chuẩn"),
            ("`primary_jingfang.shih_yao_position` / `ying_yao_position`", "vị trí *Thế / Ứng* Kinh Phòng"),
            ("`core.tiet_khi.nam_lap_xuan`", "mốc Lập Xuân"),
            ("`core.chronos._lunar_via_sxtwl`", "lịch âm thiên văn thống nhất"),
            ("`doi_gio.gio_chuan` theo `ADR-0040`", "quy tắc đổi giờ lịch sử"),
            ("giao diện web (`LienHoaPanel.vue`)", "giao diện Liên Hoa trên web"),
            ("(`LienHoaPanel.vue`)", "(giao diện Liên Hoa trên web)"),
            ("`luan_su.py` / `luan_su_deeper.py`", "bộ câu luận sự Liên Hoa"),
            ("`jingfang.py`", "quy tắc Bát Cung Kinh Phòng"),
            ("ứng kỳ `timing.py`", "bộ ứng kỳ"),
            ("`timing.py`", "bộ ứng kỳ"),
            ("`cast_luc_hao()`", "bộ gieo Lục Hào"),
            ("`cast_lien_hoa(...)`", "bộ gieo Liên Hoa"),
            ("`la_que_ngang_nhau()`", "phép nhận diện quẻ ngang nhau"),
            ("`QUE_NGANG_NHAU`", "bảng quẻ ngang nhau"),
            (" (`ls.marriage`)", ""),
            (" (`ls.wealth`)", ""),
            (" (`ls.health`)", ""),
            (" (`ls.travel`)", ""),
            (" (`lsd.children`)", ""),
            (" (`lsd.study`)", ""),
            (" (`lsd.career`)", ""),
            (" (`lsd.lawsuit`)", ""),
            ("`ls.marriage`", "mục Hôn nhân"),
            ("`ls.wealth`", "mục Tài lộc"),
            ("`ls.health`", "mục Sức khỏe"),
            ("`ls.travel`", "mục Xuất hành"),
            ("`lsd.children`", "mục Con cái"),
            ("`lsd.study`", "mục Học vấn"),
            ("`lsd.career`", "mục Sự nghiệp"),
            ("`lsd.lawsuit`", "mục Kiện tụng"),
            ("`both_ta`", "điều kiện cả hai cùng mang nhãn chủ"),
            ("`PUBLIC-DOMAIN`", "phạm vi công cộng"),
            ("`0-LLM`", "không dùng mô hình sinh chữ"),
            ("**tỷ lệ nền** (`base rate`)", "**tỷ lệ nền**"),
            ("(`base rate`)", "(tỷ lệ nền)"),
            ("`ADR-0040`", "quy ước đổi giờ lịch sử"),
            ("`LCG % 2`", "bộ sinh số giả ngẫu nhiên cũ"),
            ("`LCG mod 2^32`", "bộ sinh số cũ theo mô-đun 2³²"),
            ("`next_seed % 2`", "phép lấy bit chẵn–lẻ thấp nhất"),
            ("`day_branch`", "chi ngày"),
            ("`lines[]`", "danh sách 6 hào"),
            ("`stem`, `branch`, `element`, `luc_than`", "thiên can, địa chi, ngũ hành và lục thân"),
            ("`dot_count = {1: 64, 2: 64, 3: 64}`", "số đợt: 1 đợt (64), 2 đợt (64), 3 đợt (64)"),
            ("`khong_thoi_count = {5: 64, 9: 64, 13: 64}`", "số không–thời sự: 5 (64), 9 (64), 13 (64)"),
            ("`pos = 6`", "vị trí 6"),
            ("`pos = 7`", "vị trí 7"),
            ("`(number_right_hand, number_left_hand)`", "(số tay phải, số tay trái)"),
            ("`completed = true`", "hoàn thành trọn chuỗi"),
            ("(`128` đợt `1`, `128` đợt `2`, `128` đợt `3`)", "(`128` loại 1 lượt gieo, `128` loại 2 lượt gieo, `128` loại 3 lượt gieo)"),
            ("(Đợt Sau)", "(Bản Kế Tiếp)"),
            ("`if menh_lt == \"TA\" and truoc_menh == \"TA\":`", "nếu cả cung Mệnh lẫn cung trước Mệnh đều mang nhãn chủ:"),
            ("`truoc_menh`", "cung trước Mệnh"),
            ("`menh_lt`", "cung Mệnh"),
            ("cùng phía `ta_side`", "cùng phía chủ"),
            ("`ta_side`", "phía chủ"),
            ("`luan_su_deeper`", "nhóm mở rộng"),
            ("`luan_su`", "nhóm cơ bản"),
            ("(P + T) ≡ initial_hao (mod 2)", "(P + T) cùng chẵn–lẻ với hào khởi đầu"),
            ("(upper_num + lower_num) % 2 == hao % 2", "(Thượng + Hạ) cùng chẵn–lẻ với hào động"),
            ("**chu kỳ đúng `2`**", "**chu kỳ đúng 2**"),
            ("`mai_hoa_env.py`", "bộ lịch Mai Hoa"),
            ("mai_hoa_env.py", "bộ lịch Mai Hoa"),
            ("`mai_hoa_env`", "bộ lịch Mai Hoa"),
            ("mai_hoa_env", "bộ lịch Mai Hoa"),
            ("day_branch", "chi ngày"),
            ("`lcm(8, 6) = 24`", "bội chung nhỏ nhất của 8 và 6 là 24"),
            ("`b₅b₄b₃b₂b₁b₀`", "b₅b₄b₃b₂b₁b₀"),
        ):
            ln = ln.replace(src_tok, dst_tok)
        ln = re.sub(r"\b([a-z0-9_-]+)\.(?:py|json|vue)\b", r"\1", ln)
        ln = ln.replace("bảng nền bảng tra", "bảng tra nền")
        ln = ln.replace("tỷ lệ nền (tỷ lệ nền)", "tỷ lệ nền")
        ln = ln.replace("cùng phía phía chủ", "cùng phía chủ")
        ln = ln.replace("ứng kỳ bộ ứng kỳ", "bộ ứng kỳ")
        ln = ln.replace("bộ sinh bộ sinh", "bộ sinh")
        ln = re.sub(r"\bADR-\d+\b", "quy ước học thuật", ln)
        ln = ln.replace("**LỖI P0:**", "**Lỗi nghiêm trọng (đã xử lý):**")
        ln = ln.replace("**ĐÃ DIỆT P0:**", "**Đã khắc phục (nghiêm trọng):**")
        ln = ln.replace("**ĐÃ DIỆT P1:**", "**Đã khắc phục (quan trọng):**")
        ln = ln.replace("`P0` nghiêm trọng", "nghiêm trọng")
        cleaned_lines.append(ln)

    out = "\n".join(cleaned_lines)
    # Bảo đảm có dòng trống trước danh sách Markdown để Pandoc không dính `*`/`-`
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


def _wrap_wide_tables(html: str, min_cols: int = 6) -> str:
    def _repl(m: re.Match[str]) -> str:
        tbl = m.group(0)
        head = re.search(r"<tr[^>]*>(.*?)</tr>", tbl, re.DOTALL | re.IGNORECASE)
        if not head:
            return tbl
        cols = len(re.findall(r"<t[hd]\b", head.group(1), re.IGNORECASE))
        return f'<div class="wide-table">{tbl}</div>' if cols >= min_cols else tbl

    return _TABLE_RE.sub(_repl, html)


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
        "Các dẫn chứng cổ văn thuộc phạm vi công cộng; nội dung phục vụ học thuật và tự quan sát."
        "</div>\n"
    )
    return "\n\n".join(parts)


def main() -> int:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    master_md = _build_markdown()
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "luc_hao_mai_hoa_lien_hoa_v1.md"
        html_path = Path(td) / "luc_hao_mai_hoa_lien_hoa_v1.html"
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
        html_text = _wrap_wide_tables(html_text, min_cols=6)
        html_path.write_text(html_text, encoding="utf-8")

        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))
        print(f"OK PDF: {OUT_PDF} ({OUT_PDF.stat().st_size:,} bytes)")

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_body = re.sub(r"^---\n.*?\n---\n+", "", master_md, count=1, flags=re.DOTALL).rstrip("\n")
    content_md = "# Lục Hào · Mai Hoa · Liên Hoa — Tổng Tập Thực Chứng v1.0\n\n" + content_body + "\n"
    content_bytes = content_md.encode("utf-8")
    (BOOK_DIR / "content.md").write_bytes(content_bytes)
    manifest = {
        "book_id": BOOK_ID,
        "title_vi": "Lục Hào · Mai Hoa · Liên Hoa — Tổng Tập Thực Chứng (v1.0)",
        "author": "Viện Nghiên Cứu Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "luc_hao",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng tất định trên 3.840 bàn Lục Hào Kinh Phòng, 4.096 cặp biến quẻ, 384 cấu hình Mai Hoa và 192 trạng thái Liên Hoa — không tiên tri cứng.",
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
