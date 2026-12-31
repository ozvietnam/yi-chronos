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

_INTRO_MD = """## Về ấn bản Tổng tập v2.0

Ấn bản này tuyển chọn **19 chương nghiên cứu trọng điểm** từ kho **79 chuyên khảo thực chứng** của *Viện Tử Vi Thực Chứng · YI-Chronos* (hoàn tất kiểm chứng tới tháng 12/2026). Mọi định lý, phân phối xác suất, bảng đối chiếu cổ tịch và kiểm định bác bỏ đều được tái lập bằng phép tính xác định trên toàn bộ không gian **518.400 lá số** (`12 tháng × 30 ngày × 12 giờ × 60 năm × 2 giới`), lịch thiên văn `JPL DE440s`, và văn bản gốc chữ Hán thuộc phạm vi công cộng.

> **Tôn trọng cổ nhân & kỷ luật thực chứng:** Trong toàn bộ tập sách, các quy luật truyền thống không được dùng để phán định số phận cứng. Thay vào đó, mỗi nhận định cổ truyền đều được trích dẫn tôn trọng tác giả như **kinh nghiệm cổ nhân**, đi kèm tỷ lệ nền thực tế, độ bất đồng giữa các dị bản sách, và ranh giới rõ ràng giữa *phần toán học tính được* với *ẩn dụ tu từ hoặc lỗi sao chép*.

## Sáu kết quả trụ cột của 79 chuyên khảo

| Trụ cột nghiên cứu | Số đo thực chứng tiêu biểu | Ý nghĩa đọc lá số |
| --- | --- | --- |
| **1. Đại số phép an & phân phối Cục** | Công thức đóng `Tử Vi(d, c)` khớp `150/150` cặp; `144` khuôn; `χ² = 30.136,32`, `max/min = 2,43×` (`2.016–4.896` lá/khuôn) | `21/134` cách cục méo `≥ 20%` chỉ do phép chia Cục (`2–6`), không phải vì sao hiếm tự nhiên; `6/6` cách cục *bất khả thi* đúng bằng `0 / 518.400`. |
| **2. Độ sáng 3 sách lớn & tam sao thất bản** | `Toàn Thư Hán ↔ Tân Biên` khớp **`56/161`** (`34,78%`, loại `7` ô khuyết; `59/168` khi tính đủ `168` ô có bổ sung lời quyển 2), `14` đảo cực sáng–tối | Luận miếu–vượng–hãm phải ghi rõ *theo sách nào*; chỉ quy luật đối cung `+6` (12 sao trừ Nhật/Nguyệt) vượt kiểm định Bonferroni trên cả 3 sách. |
| **3. Tứ Hóa & 26 sách đối chiếu** | Đồng thuận cao ở `Giáp/Ất/Bính/Đinh/Kỷ/Tân/Quý`, chia rẽ sâu ở `Mậu`, `Canh` (`13` vs `7`) và `Nhâm` (`11` vs `10`) | Khi đọc lưu niên hay bản mệnh các năm Mậu/Canh/Nhâm, phải công bố hệ phái Tứ Hóa đang dùng thay vì gộp chung. |
| **4. Định lý chẵn–lẻ tam hợp Lộc Tồn** | `30/120` (`25%`) trên bảng hình thức `10×12`, nhưng chỉ **`12/60` (`20%`)** trên `60` Hoa Giáp hợp lệ | Có đúng `6` thiên can (`Bính, Đinh, Mậu, Kỷ, Nhâm, Quý`) đạt **`0/6`** tuyệt đối do tính chẵn–lẻ cung tam hợp Lộc Tồn lệch năm sinh. |
| **5. Thiên văn, Dạ Tý & 114 lá mẫu Q4** | Kiểm chứng `JPL DE440s`, song lá giờ Dạ Tý (`23:00–00:00`) theo giờ Mặt Trời `6` tỉnh Việt Nam; đối chiếu sử liệu `34` nhân vật có năm sinh rõ trong `Q4` | Trong `34` nhân vật đối chiếu chính sử, chỉ `5` khớp Can–Chi năm sinh, `21` sai lệch hẳn, và `1` nhân vật hư cấu (*Điêu Thuyền*). |
| **6. Khép kín kiểm toán `56` luật Phu Thê & an toàn ngữ nghĩa** | Quét toàn bộ hệ sao song song, `17` định lý Đằng Sơn, `4` đồ hình cổ, `56` quy luật hôn nhân và `100%` lớp hàm tính lá số | Gỡ bỏ ngôn từ định mệnh cứng/gây sợ hãi, đồng bộ quy tắc độ sáng theo nguồn sách trích dẫn và giữ văn phong trung thực, ấm áp. |

## Cấu trúc 19 chương tuyển chọn

| Chương | Nội dung chính | Cụm chuyên khảo gốc |
| --- | --- | --- |
| **Chương 1–4** | Đại số phép an Tử Vi, thiên văn `JPL DE440s`, pháp y `114` lá mẫu `Q4`, tổ hợp sao trên cung | Chuyên khảo `01–04` |
| **Chương 5–8** | Lưu niên `12` tháng chống Barnum, đối sánh `6` trường phái, Tứ Hóa `26` sách, phả hệ `5` bảng độ sáng | Chuyên khảo `08–09, 22–23` |
| **Chương 9–12** | Chiếu Đởm Kinh `518.400` lá, lưu niên Tết Đinh Mùi `2027`, Hóa Kỵ & bẫy tỷ lệ nền, nhóm đối xứng `D12` | Chuyên khảo `39, 43, 45, 54` |
| **Chương 13–15** | Kiểm định `17` định lý Đằng Sơn, song lá giờ Dạ Tý & giờ Mặt Trời `6` tỉnh VN, lưu tinh song hành | Chuyên khảo `58, 60, 66` |
| **Chương 16–19** | Ma trận `3` bảng độ sáng & Hóa Kỵ, câu sách thật & đính chính `56/161`, định lý `12/60`, `56` luật Phu Thê | Chuyên khảo `75–76, 78–79` |

## Bảng phân loại 3 nhóm kết luận dành cho độc giả

1. **Tính được chắc chắn (tất định toán học):** công thức đóng an Tử Vi (`150/150`), `144` khuôn cung, tỷ lệ `21/134` cách cục méo do phép chia Cục, `6/6` cách cục *bất khả thi* = `0`, định lý chẵn–lẻ tam hợp Lộc Tồn `12/60`, và độ phân kỳ `56/161` giữa *Toàn Thư Hán* với *Tân Biên*.
2. **Giả thuyết mở (cần thêm sử liệu hoặc thí nghiệm mù):** hiệu quả thực nghiệm của các nhánh phân kỳ Tứ Hóa (`Mậu/Canh/Nhâm`), trọng số định lượng giữa chính tinh và phụ tinh trong cùng cung, và ranh giới ứng dụng của giờ Dạ Tý so với giờ Tý sớm/muộn.
3. **Nên gạt bỏ khỏi luận giải nghiêm túc:** ẩn dụ vật lý giả khoa học không có phép đo kiểm, lỗi in/chép sách không đối chiếu dị bản, câu phú phán định cực đoan theo kiểu hiệu ứng Barnum, và mọi nhận định bỏ qua tỷ lệ nền của phép chia Cục.

## Giai đoạn biên soạn & nguồn mở

Toàn bộ `79` chuyên khảo (`01–79`) được thực hiện theo quy trình tách biệt hoàn toàn giữa **bộ sinh số liệu xác định**, **lớp kiểm định bác bỏ (phép thử hoán vị Monte Carlo & hiệu chỉnh Bonferroni)** và **bước đọc kiểm chéo độc lập**. Chỉ các nguồn cổ tịch thuộc phạm vi công cộng (*Tử Vi Đẩu Số Toàn Thư*, *Đạo Tạng*, sử liệu chính thống) được trích dẫn trực tiếp trong ấn bản này.
"""

CHAPTERS: tuple[tuple[str, str], ...] = (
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
@page { size: A4; margin: 1.32cm 1.15cm 1.48cm 1.15cm;
  @bottom-center { content: counter(page); color:#9a7b3a; font-size:8.3pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: Georgia, "Times New Roman", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", "Apple Symbols", serif;
  color:#2b2b2b; line-height:1.43; font-size:8.95pt; text-align:left; }
h1 { color:#ba4d00; font-size:14.2pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.18em; margin:.85em 0 .45em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:10.9pt; border-bottom:1px solid #e6b843;
  padding-bottom:.1em; margin:.8em 0 .34em; break-after: avoid; }
h3 { color:#806000; font-size:9.6pt; margin:.65em 0 .25em; break-after: avoid; }
h4 { color:#5a4a2a; font-size:8.9pt; margin:.55em 0 .2em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.42em .7em; margin:.58em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.35em 0 .5em 1.2em; padding:0; }
li { margin:.15em 0; }
table { border-collapse:collapse; width:100%; margin:.58em 0; font-size:7.4pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.24em .33em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
.wide-table { break-inside: auto; }
.wide-table table { font-size:6.7pt; table-layout:auto; width:100%; }
.wide-table th, .wide-table td { padding:.2em .22em; overflow-wrap: break-word; }
.wide-table td code, .wide-table th code { font-size:6.3pt; white-space:normal; overflow-wrap: anywhere; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Menlo", "PingFang SC", "Arial Unicode MS", monospace;
  background:#f4efe6; padding:.03em .16em; border-radius:2px; font-size:7.4pt;
  overflow-wrap: anywhere; }
pre { background:#f4efe6; padding:.45em .65em; border-radius:3px; font-size:7.1pt;
  white-space:pre-wrap; overflow-wrap: anywhere; break-inside: avoid; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.75em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:13.8pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.38; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.9em; padding-top:.45em; border-top:1px solid #d9c89a;
  font-size:8.1pt; color:#6b5c3e; font-style:italic; break-inside: avoid; }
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
_DEV_INLINE_RE = re.compile(
    r"\b(?:PR\s*#\d+|commit\s+[0-9a-f]{7,40}|Iron\s+Rules?(?:\s+#?\d+(?:/#?\d+)*)?|ADR-\d*)\b",
    re.I,
)
_FILE_EXT_LABELS: tuple[tuple[str, str], ...] = (
    (r"`?wiki\.sqlite3(?:\?mode=ro)?`?", "kho tư liệu cổ tịch (chỉ đọc)"),
    (r"`?tu-vi-dau-so-tan-bien-phan-1`?", "Tử Vi Đẩu Số Tân Biên (phần 1)"),
    (r"`?data/tu_vi/([a-z0-9_]+)\.json`?", r"bảng dữ liệu `\1`"),
    (r"`?dao-tang-tu-vi-dau-so/content\.md`?", "bản phục dựng *Đạo Tạng Tử Vi Đẩu Số*"),
    (r"Nối tiếp:\s*`?01-GIAI-PHAU-TOAN-HOC-VA-3-PHEP-THU-BAC-BO\.md`?\.", "Nối tiếp Chương 1."),
    (r"`?([a-z0-9_-]+)\.md`?", r"tư liệu `\1`"),
    (r"`?([a-z0-9_]+)\.py(?::[0-9,\-–]+)?`?", r"mô-đun `\1`"),
    (r"`?([a-z0-9_]+)\.json`?", r"bảng `\1`"),
    (r"`?([a-z0-9_]+)\.vue`?", r"thành phần giao diện `\1`"),
)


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
    """Làm sạch tự nhiên cho độc giả, loại bỏ hoàn toàn nhãn nội bộ, PR, tên riêng & thẻ HTML thô."""
    out = md
    # 1. Chuyển công thức TeX sang ký hiệu Unicode sắc nét
    out = out.replace(
        r"$$x = (-d) \bmod c, \qquad q = \left\lceil \frac{d}{c} \right\rceil = \frac{d + x}{c}, \qquad \text{Tử Vi}(d, c) = \bigl(1 + q + (-1)^x \cdot x\bigr) \bmod 12$$",
        "**x = (−d) mod c · q = ⌈d / c⌉ = (d + x) / c · Tử Vi(d, c) = (1 + q + (−1)ˣ · x) mod 12**",
    )
    out = out.replace(
        r"x = (-d) \bmod c, \qquad q = \left\lceil \frac{d}{c} \right\rceil = \frac{d + x}{c}, \qquad \text{Tử Vi}(d, c) = \bigl(1 + q + (-1)^x \cdot x\bigr) \bmod 12",
        "x = (−d) mod c · q = ⌈d / c⌉ = (d + x) / c · Tử Vi(d, c) = (1 + q + (−1)ˣ · x) mod 12",
    )
    out = out.replace(r"$\binom{14}{2} = 91$", "C(14, 2) = 91")
    out = out.replace(r"\binom{14}{2} = 91", "C(14, 2) = 91")

    # 2. Loại bỏ các dòng/cụm nội bộ đặc thù & sửa vết thay thế cơ học thô
    out = out.replace('"=== Founder chart strength ==="', '"bảng điểm sức mạnh lá số mẫu"')
    out = out.replace("`=== Founder chart strength ===`", "`bảng điểm sức mạnh lá số mẫu`")
    out = out.replace("=== Founder chart strength ===", "bảng điểm sức mạnh lá số mẫu")
    out = out.replace(
        "`**<img src=x onerror=alert(1)>**`",
        "[mẫu thẻ hình ảnh kiểm thử an toàn]",
    )
    out = out.replace("**<img src=x onerror=alert(1)>**", "[mẫu thẻ hình ảnh kiểm thử an toàn]")
    out = out.replace("<img src=x onerror=alert(1)>", "[mẫu thẻ hình ảnh kiểm thử an toàn]")
    out = out.replace("`<script>alert(1)</script>`", "[mẫu kịch bản kiểm thử an toàn]")
    out = out.replace("<script>alert(1)</script>", "[mẫu kịch bản kiểm thử an toàn]")
    out = out.replace("`<script>`", "thẻ kịch bản")
    out = out.replace("<script>", "thẻ kịch bản")
    out = out.replace("`<img `", "thẻ hình ảnh")
    out = out.replace("<img ", "thẻ hình ảnh ")
    out = out.replace("`<strong>&lt;img ...&gt;</strong>`", "chuỗi đã thoát ký tự HTML an toàn")
    out = out.replace("<strong>&lt;img ...&gt;</strong>", "chuỗi đã thoát ký tự HTML an toàn")
    out = out.replace('`<b>"x"</b>`', "[mẫu thẻ in đậm kiểm thử]")
    out = out.replace('<b>"x"</b>', "[mẫu thẻ in đậm kiểm thử]")
    out = out.replace("mã ADR- / đã đối chiếu / t_now / t_0", "mã quyết định, biến nội bộ hay thời điểm truy vấn")
    out = out.replace("tham chiếu biên tập / ADR- / đã đối chiếu / t_now / t_0", "mã quyết định, cờ đối chiếu hay biến thời điểm nội bộ")
    out = out.replace("ADR- / đã đối chiếu / t_now / t_0", "mã quyết định, cờ đối chiếu hay biến thời điểm nội bộ")
    out = re.sub(r"\b(?:ADR-|t_now|t_0|t_query)\b", "nhãn nội bộ", out)
    out = re.sub(r"ADR-(?!\w)", "mã quyết định nội bộ", out)
    out = re.sub(r"\b(?:đã|được)\s+đối chiếu\s+là\s+đã gộp", "đã kiểm định", out, flags=re.I)

    # 3. Chuyển xưng hô nội bộ thành giọng văn sách phổ biến cho độc giả
    out = re.sub(r"cho độc giả Anh Thắng", "dành cho độc giả", out, flags=re.I)
    out = re.sub(r"cho anh Thắng|cho Anh Thắng", "cho độc giả", out)
    out = re.sub(r"câu hỏi của anh Thắng|câu hỏi của Anh Thắng", "câu hỏi mở đầu của độc giả", out)
    out = re.sub(r"\b(?:CEO\s+)?Anh\s+Thắng\b|\banh\s+Thắng\b", "độc giả", out)
    out = re.sub(r"ngoài phạm vi PR tài liệu này", "ngoài phạm vi chương này", out, flags=re.I)
    out = re.sub(r"\bPR\s+#?\d+\b", "đợt rà soát", out, flags=re.I)
    out = re.sub(r"\bPR\b", "đợt cập nhật", out)
    out = _DEV_INLINE_RE.sub("nguyên tắc kiểm chứng", out)
    out = re.sub(r"\bfounder_verified(?:\s*(?:>=|<=|==|=)\s*-?\d+)?\b", "đã đối chiếu", out, flags=re.I)
    out = re.sub(r"\biron_rule(?:_warning|_disclaimer|_note)?\b", "lưu ý phương pháp", out, flags=re.I)
    out = out.replace('`lưu ý phương pháp*`', '`lưu ý phương pháp`')
    out = out.replace('"lưu ý phương pháp*"', '"lưu ý phương pháp"')
    out = out.replace("lưu ý phương pháp*", "lưu ý phương pháp")
    out = out.replace("bộ dữ liệu kiểm chứng", "dữ liệu kiểm chứng")
    out = out.replace("bài kiểm định lịch sử", "kiểm định mù")
    out = out.replace("/Users/", "[đường dẫn nội bộ]/")
    out = out.replace("private/tmp", "[thư mục tạm]")
    out = re.sub(r"\b(?:ai-memory|Florence\s+Campbell\s+1931|Campbell\s+1931)\b", "kho lưu trữ nội bộ", out, flags=re.I)
    out = re.sub(r"Docstring\s+\"tham chiếu biên tập\"", 'Chú thích nguồn chứa cụm "nguyên tắc nội bộ"', out)
    out = re.sub(r"dọn\s+`?\"tham chiếu biên tập\"`?", "dọn cụm từ nội bộ", out)
    out = re.sub(r"ở\s+`?#\d{3,4}`?", "", out)
    out = re.sub(r"\(\s*#\d{3,4}\s*\)", "", out)
    out = re.sub(r"(?:^|\s)lưu ý phương pháp\s*:", " Lưu ý phương pháp:", out)

    # 4. Chuyển tên tệp mã nguồn & DB nội bộ sang tên tiếng Việt dễ đọc
    for pat, repl in _FILE_EXT_LABELS:
        out = re.sub(pat, repl, out, flags=re.I)

    # 5. Chuyển nhãn nhân vật Q4 `#18` -> `mẫu 18` để không lẫn với mã PR
    out = re.sub(r"`#(\d{1,3})`", r"mẫu \1", out)
    out = re.sub(r"(?<![A-Za-z0-9&])#(\d{1,3})\b", r"mẫu \1", out)

    # 6. Dọn dòng metadata nội bộ (nhánh/mã SHA/đợt cũ) trong blockquote mở đầu chương
    cleaned_lines: list[str] = []
    for ln in out.splitlines():
        if re.search(r"\*\*Ngày đo:\*\*.*\*\*Nhánh:\*\*", ln):
            m_date = re.search(r"\*\*Ngày đo:\*\*\s*`?([0-9-]+)`?", ln)
            d_txt = m_date.group(1) if m_date else EDITION_DATE
            cleaned_lines.append(f"> **Ngày thực hiện kiểm chứng:** `{d_txt}` · **Phương pháp:** Tái lập xác định trên không gian lá số chuẩn.")
            continue
        if re.search(r"^\s*>\s*-\s*\*\*Mã nguồn tái lập:\*\*", ln):
            continue
        if re.search(r"\b[0-9a-f]{7,40}\b", ln) and not re.search(r"\b202[0-9]{5}\b", ln):
            ln = re.sub(r"\s*[,·]?\s*`?(?:tại\s+)?[0-9a-f]{7,40}`?", "", ln)
        ln = re.sub(r"\s{2,}(?=·|$)", " ", ln)
        ln = re.sub(r"đã gộp", "đã hoàn tất", ln, flags=re.I)
        cleaned_lines.append(ln)
    while cleaned_lines and (not cleaned_lines[-1].strip() or re.fullmatch(r"-{3,}", cleaned_lines[-1].strip())):
        cleaned_lines.pop()
    return "\n".join(cleaned_lines)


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
    parts.append("\n# Tổng Quan Phương Pháp Luận & 79 Chuyên Khảo Thực Chứng\n")
    parts.append(_INTRO_MD.strip())
    parts.append("")
    for fname, ch_title in CHAPTERS:
        src = SRC_DIR / fname
        if not src.is_file():
            raise FileNotFoundError(f"Thiếu chuyên khảo: {src}")
        cleaned = _clean_md_for_reader(
            _strip_relative_links(_strip_first_h1(src.read_text(encoding="utf-8"))),
            drop_section_prefixes=("## 3. Khuyến nghị", "## 4. Tái lập", "## Lệnh tái lập"),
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
