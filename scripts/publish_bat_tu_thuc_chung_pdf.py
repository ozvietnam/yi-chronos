#!/usr/bin/env python3
"""Xuất bản Tổng Tập Nghiên Cứu Bát Tự Thực Chứng v15.0 -> PDF (WeasyPrint, A4 chuẩn rộng).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại `docs/nghien-cuu-bat-tu/`
(tuyệt đối không nhúng bản dịch tiếng Việt hiện đại có bản quyền).

Chạy:
    .venv/bin/python3 scripts/publish_bat_tu_thuc_chung_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_pd_research_library_editions import _clean_md_for_reader  # noqa: E402
SRC_DIR = ROOT / "docs/nghien-cuu-bat-tu"
OUT_PDF = ROOT / "data/published/bat-tu-thuc-chung-tong-hop-v15.0.pdf"
BOOK_ID = "bat-tu-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
EDITION_DATE = "12/2026"

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("README.md", "Tổng Quan Phương Pháp Luận"),
    ("01-GIAI-PHAU-TOAN-HOC-KHI-HAU-VA-3-PHEP-THU-BAC-BO.md", "Chương 1 — Giải Phẫu Toán Học, Khí Hậu & 3 Phép Thử Bác Bỏ"),
    ("02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md", "Chương 2 — Độ Mỏng Manh Barnum Thời Gian & Kiểm Mù Lịch Sử"),
    ("03-PHAP-Y-VAN-BAN-THAC-THONG-TIN-VA-TONG-KET-SU-MENH-11-THI-NGHIEM.md", "Chương 3 — Pháp Y Văn Bản, Thác Thông Tin & Tổng Kết 11 Thí Nghiệm"),
    ("04-KIEM-MU-TIM-GIO-SINH-VA-LOI-BAT-BIEN-12-CANH.md", "Chương 4 — Kiểm Mù Tìm Giờ Sinh & Lời Bất Biến 12 Canh"),
    ("05-GIAI-PHAU-THUC-CHUNG-BAT-TU-HA-LAC-VA-QUY-DAO-384-HAO.md", "Chương 5 — Giải Phẫu Thực Chứng Bát Tự Hà Lạc & Quỹ Đạo 384 Hào"),
    ("06-KIEM-CHUNG-LUC-THONG-KE-N300-BENH-THUOC-VA-KIEM-TOAN-12-MO-DUN.md", "Chương 6 — Kiểm Chứng Thống Kê N=300, Bệnh–Thuốc & Kiểm Toán 12 Mô-đun"),
    ("07-DO-NEN-TUONG-HOP-BAT-TU-THAN-SO-VA-TET-2027.md", "Chương 7 — Phân Bố Nền Tương Hợp Bát Tự, Thần Số & Tết 2027"),
    ("08-DO-NHAY-DA-TY-VA-THANG-GIENG-2027.md", "Chương 8 — Độ Nhạy Giờ Dạ Tý 23h & Tháng Giêng Đinh Mùi 2027"),
    ("09-KY-MON-HAI-PHAI-VA-MA-TRAN-60-TUOI-TET-2027.md", "Chương 9 — Kỳ Môn Hai Phái & Ma Trận 60 Hoa Giáp Tết 2027"),
    ("10-NAM-2027-THAN-SO-11-LAP-XUAN-VA-10-NHAT-CHU.md", "Chương 10 — Năm 2027: Thần Số 11/2, Lập Xuân vs Tết & 10 Nhật Chủ"),
    ("11-BAT-TRACH-PHI-TINH-2027-VA-TY-LE-NEN-8-HUONG.md", "Chương 11 — Bát Trạch Cung Phi, Phi Tinh 2027 & Tỷ Lệ Nền 8 Hướng"),
    ("12-THAN-SO-3-CONG-THUC-VA-TY-LE-NEN-1900-2050.md", "Chương 12 — Thần Số Học 1900–2050: 3 Công Thức & Phân Bố Nền"),
    ("13-TOAN-CANH-NAM-DINH-MUI-2027-354-NGAY-VA-3600-CAP-XONG-DAT.md", "Chương 13 — Toàn Cảnh 354 Ngày Đinh Mùi 2027 & 3.600 Cặp Xông Đất"),
    ("14-GIO-MAT-TROI-THAT-6-MOC-VA-LICH-SU-DOI-GIO-1943-1975.md", "Chương 14 — Giờ Mặt Trời Thật 2027 & Lịch Sử Đổi Giờ 1943–1975"),
    ("15-LAP-XUAN-51-NAM-2000-2050-VA-4-MUA-KEPLER.md", "Chương 15 — 51 Kỳ Lập Xuân (2000–2050) & 4 Mùa Kepler"),
    ("16-TY-LE-NEN-TRACH-NHAT-151-NAM-VA-3-KIEM-DINH-DOC-LAP.md", "Chương 16 — Trạch Nhật Hiệp Kỷ 151 Năm (55.152 Ngày) & 3 Kiểm Định Độc Lập"),
    ("17-TY-LE-NEN-3-MUC-DICH-TET-VA-BAT-DOI-XUNG-8-HUONG-HY-TAI-HAC.md", "Chương 17 — 3 Mục Đích Tết (10 Năm) & Bất Đối Xứng Hỷ–Tài–Hạc Thần"),
    ("18-KEPLER-12-TIET-TUOI-KHOI-VAN-VA-KIEM-DINH-MCNEMAR-55-LA.md", "Chương 18 — 12 Tiết Kepler, Tuổi Khởi Đại Vận & Kiểm Định McNemar 55 Lá"),
    ("19-LA-BAN-24-SON-360-DO-VA-XAC-SUAT-NHAY-SON-DO-TU-THIEN.md", "Chương 19 — La Bàn 24 Sơn 360° & Xác Suất Nhảy Sơn Do Từ Thiên"),
    ("20-VAT-LY-KIEN-TRUC-360-DO-VA-CHENH-LECH-DONG-TU-TAY-TU.md", "Chương 20 — Vật Lý Kiến Trúc 360° & Chênh Lệch Đông Tứ vs Tây Tứ"),
    ("21-VONG-TRUONG-SINH-12-CUNG-TUONG-QUAN-TANG-CAN-VA-MAU-THUAN-THO.md", "Chương 21 — Vòng Trường Sinh 12 Cung, Tàng Can 30° & Đảo Pha Thổ"),
    ("22-PHAN-BO-THAP-THAN-VA-KHUYET-NGU-HANH-518400-BO.md", "Chương 22 — Phân Bố Thập Thần & Khuyết Ngũ Hành Trên 518.400 Bộ"),
    ("23-KHUYET-NGU-HANH-TANG-CAN-VA-TUAN-KHONG-VONG-518400-BO.md", "Chương 23 — Khuyết Ngũ Hành (Tàng Can 30°) & Tuần Không Vong"),
    ("24-TY-LE-NEN-XUNG-HOP-HAI-TAM-HOP-TU-HINH-VA-NGU-HOP-518400-BO.md", "Chương 24 — Tỷ Lệ Nền Xung–Hợp–Hại, Tam Hợp, Tự Hình & Ngũ Hợp"),
    ("25-KIEM-DINH-KHONG-VONG-TAM-HOP-XUNG-VA-TRUONG-SINH-386-LOI-BINH.md", "Chương 25 — Kiểm Định Không Vong, Tam Hợp, Lục Xung & Trường Sinh"),
    ("26-GIAI-PHAU-CO-CHE-LUC-XUNG-DAI-VAN-VA-LOOCV-353-DONG.md", "Chương 26 — Giải Phẫu Cơ Chế Lục Xung Đại Vận & Kiểm Chứng Ngoài Mẫu"),
    ("27-KIEM-DINH-THIEN-KHAC-DIA-XUNG-PHUC-NGAM-VA-THAI-TUE-2027.md", "Chương 27 — Kiểm Định TKĐX, Phục Ngâm & Nền Thái Tuế Đinh Mùi 2027"),
    ("28-KIEM-DINH-8-SAO-THAN-SAT-VA-THONG-CAN-518400-BO.md", "Chương 28 — Kiểm Định 8 Sao Thần Sát & Thông Căn Trên 518.400 Bộ"),
    ("29-KIEM-TOAN-249-LUAT-SO-DOI-SONG-VA-BO-NGAY-29-31.md", "Chương 29 — Kiểm Toán 249 Luật Sổ Đời Sống & Lỗi Bỏ Ngày 29–31"),
    ("30-KIEM-DINH-36-SAO-THAN-SAT-VA-NAP-AM-518400-BO.md", "Chương 30 — Khép Kín 36/36 Sao Thần Sát & Kiểm Định Nạp Âm"),
    ("31-KIEM-DINH-CUM-LA-NAP-AM-NAM-DAI-VAN-VA-LUC-XUNG.md", "Chương 31 — Kiểm Định Cụm Lá Nạp Âm Năm–Đại Vận vs Lục Xung"),
    ("32-THIEN-LECH-DO-DAI-GHI-CHEP-VA-THU-TU-LOI-BINH-386-DONG.md", "Chương 32 — Thiên Lệch Độ Dài Ghi Chép & Thứ Tự Lời Bình"),
    ("33-DAU-TRUONG-4-QUY-TAC-SACH-CUM-VA-THU-TU-TIEU-SU.md", "Chương 33 — Đấu Trường 4 Quy Tắc Sạch Cụm & Thứ Tự Tiểu Sử"),
    ("34-GIAI-MA-NGHICH-LY-DIEU-HAU-VA-DINH-LY-XUNG-NGUYET-LENH.md", "Chương 34 — Giải Mã Nghịch Lý Điều Hầu & Va Chạm Nguyệt Lệnh"),
    ("35-DOI-SANH-CUNG-THONG-BAO-GIAM-VA-DINH-LY-518400-BO.md", "Chương 35 — Đối Sánh Cùng Thông Bảo Giám & Định Lý 518.400 Bộ"),
    ("36-KIEM-TOAN-3-MO-DUN-SONG-VA-61-LA-THIEU-VI-HOA.md", "Chương 36 — Kiểm Toán 3 Mô-đun Sống & 61 Lá Mẫu Đối Chiếu"),
    ("37-KIEM-TOAN-PHU-UC-ROUTE-VA-NGUYEN-LUU-TRACE.md", "Chương 37 — Kiểm Toán Lộ Trình Phù Ức & Nguyên Lưu"),
    ("38-KIEM-DINH-CAI-DAU-TIET-CUOC-TQGQ-QSHT-VA-SUC-DUNG-THAN.md", "Chương 38 — Kiểm Định Cái Đầu/Tiết Cước, TQGQ/QSHT & Độ Có Lực Dụng Thần"),
    ("39-KIEM-TOAN-CACH-CUC-LAY-CUNG-VA-DOI-CHIEU-TONG-CACH.md", "Chương 39 — Kiểm Toán Cách Cục, Thai Nguyên · Cung Mệnh & Đối Chiếu Tòng Cách"),
    ("40-KIEM-TOAN-BENH-THUOC-VA-GIAI-TICH-HOP-HON.md", "Chương 40 — Kiểm Toán Bệnh–Thuốc (518.400 Bộ) & Giải Tích Điểm Nền Hợp Hôn"),
)

CSS = """
@page { size: A4; margin: 1.5cm 1.2cm 1.7cm 1.2cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", "Arial Unicode MS", sans-serif; color:#9a7b3a; font-size:8.5pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.48; font-size:9.3pt; text-align:left; }
h1 { color:#ba4d00; font-size:15pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.2em; margin:1.1em 0 .5em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:11.4pt; border-bottom:1px solid #e6b843;
  padding-bottom:.12em; margin:.95em 0 .38em; break-after: avoid; }
h3 { color:#806000; font-size:10pt; margin:.75em 0 .28em; break-after: avoid; }
h4 { color:#5a4a2a; font-size:9.2pt; margin:.65em 0 .22em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.48em .75em; margin:.7em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.4em 0 .6em 1.25em; padding:0; }
li { margin:.18em 0; }
table { border-collapse:collapse; width:100%; margin:.7em 0; font-size:7.6pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th,td { border:1px solid #d8d0c0; padding:.28em .38em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
.wide-table { break-inside: auto; }
.wide-table table { font-size:6.9pt; table-layout:auto; width:100%; }
.wide-table th, .wide-table td { padding:.24em .26em; overflow-wrap: break-word; }
.wide-table td code, .wide-table th code { font-size:6.5pt; white-space:normal; overflow-wrap: anywhere; }
em { color:#446690; font-style:italic; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.04em .2em; border-radius:2px; font-size:7.3pt;
  overflow-wrap: anywhere; }
pre { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  background:#f4efe6; padding:.5em .7em; border-radius:3px; font-size:7.3pt;
  white-space:pre-wrap; overflow-wrap: anywhere; break-inside: avoid; }
hr { border:none; border-top:1px solid #e0d4b8; margin:.9em 0; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { color:#ba4d00; font-size:14pt; border-bottom:2px solid #ba4d00; }
#TOC ul { list-style:none; padding-left:1em; line-height:1.45; }
#TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
.colophon { margin-top:.8em; padding-top:.45em; border-top:1px solid #d9c89a;
  font-size:8.2pt; color:#6b5c3e; font-style:italic; }
.arrow-sym { font-family: "Helvetica Neue", "Arial", "Arial Unicode MS", sans-serif; font-weight: normal; font-style: normal; }
"""

COVER = """---
title: "BÁT TỰ THỰC CHỨNG — TỔNG TẬP NGHIÊN CỨU v15.0"
subtitle: "40 Chuyên Khảo Đo Đạc JPL DE440s, Tỷ Lệ Nền 518.400 Bộ, Kiểm Định Trích Thiên Tủy, 36 Sao Thần Sát, Nạp Âm, Nghịch Lý Điều Hầu, Cách Cục, Bệnh–Thuốc & Giải Tích Hợp Hôn"
author: "Viện Bát Tự Thực Chứng · YI-CHRONOS"
date: "{date}"
lang: vi
toc-title: "Mục lục"
---

"""

_REL_LINK_RE = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)([^)]+)\)")
_TABLE_RE = re.compile(r"<table\b[^>]*>.*?</table>", re.DOTALL | re.IGNORECASE)


def _strip_relative_links(md: str) -> str:
    """Chuyển liên kết tệp tương đối sang chữ thường để không rò file:///tmp/... vào PDF."""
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
    """Giữ nguyên ## -> h2 để mục lục --toc-depth 2 hiển thị trọn các mục con; chỉ hạ nếu còn # thừa."""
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


def _wrap_wide_tables(html: str, min_cols: int = 7) -> str:
    """Gom bảng >= 7 cột (cỡ chữ gọn 6.9pt) để nằm trọn bề ngang A4 (~527 pt), 0 tràn lề."""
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
        "thực chứng tự chủ** của YI-Chronos (tái lập 100% từ mã nguồn kiểm chứng và bộ số liệu thực chứng, "
        "dựa trên lịch thiên văn `JPL DE440s`/`sxtwl` và quy tắc cổ điển thuộc phạm vi công cộng; "
        "không trích dẫn hay phát hành lại bản dịch tiếng Việt hiện đại có bản quyền).\n"
    )
    for fname, ch_title in CHAPTERS:
        src = SRC_DIR / fname
        if not src.is_file():
            raise FileNotFoundError(f"Thiếu chuyên khảo: {src}")
        cleaned = _clean_md_for_reader(
            _strip_relative_links(_strip_first_h1(src.read_text(encoding="utf-8"))),
            drop_section_prefixes=("## 4. Tái lập",),
            flatten_headings=False,
        )
        parts.append(f"\n# {ch_title}\n")
        parts.append(_normalize_headings(cleaned))
        parts.append("")
    parts.append(
        f'\n<div class="colophon">Hoàn tất biên mục thực chứng — Viện Bát Tự Thực Chứng · YI-Chronos ({EDITION_DATE}).</div>\n'
    )
    return "\n".join(parts) + "\n"


def main() -> int:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    master_md = _build_markdown()

    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "bat_tu_thuc_chung.md"
        html_path = Path(td) / "bat_tu_thuc_chung.html"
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
        print(f"OK PDF: {OUT_PDF} ({OUT_PDF.stat().st_size // 1024} KB)")

    # Đồng bộ content.md + manifest.json từ chính master_md đã làm sạch
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_body = re.sub(r"^---\n.*?\n---\n+", "", master_md, count=1, flags=re.DOTALL).rstrip("\n")
    content_body = re.sub(r'<div class="colophon">(.*?)</div>', r"\n*\1*\n", content_body, flags=re.DOTALL)
    content_md = "# Bát Tự Thực Chứng — Tổng Tập 40 Chuyên Khảo (v15.0)\n\n" + content_body.strip() + "\n"
    content_bytes = content_md.encode("utf-8")
    (BOOK_DIR / "content.md").write_bytes(content_bytes)
    manifest = {
        "book_id": BOOK_ID,
        "title_vi": "Bát Tự Thực Chứng — Tổng Tập 40 Chuyên Khảo (v15.0)",
        "author": "Viện Bát Tự Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "bat_tu",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng thiên văn JPL DE440s, tỷ lệ nền Wilson 95% & kiểm định bác bỏ — không tiên tri cứng.",
        "bytes_utf8": len(content_bytes),
        "published_pdf": f"data/published/{OUT_PDF.name}",
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK MD: {BOOK_DIR / 'content.md'} ({len(content_bytes):,} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
