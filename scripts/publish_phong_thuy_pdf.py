#!/usr/bin/env python3
"""Xuất bản Tổng Tập Nghiên Cứu Phong Thủy Thực Chứng v1.0 -> PDF (WeasyPrint, A4).

Nguồn duy nhất: 100% nghiên cứu thực chứng tự chủ của YI-Chronos tại `docs/nghien-cuu-phong-thuy/`
(kết hợp cổ thư phạm vi công cộng; tuyệt đối không chứa sách còn bản quyền hay dữ liệu cá nhân).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_phong_thuy_pdf.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "docs/nghien-cuu-phong-thuy"
OUT_PDF = ROOT / "data/published/phong-thuy-thuc-chung-tong-hop-v1.0.pdf"
BOOK_ID = "phong-thuy-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
EDITION_DATE = "12/2026"

_INTRO_MD = """## Về ấn bản Tổng tập v1.0

Ấn bản này tập hợp **trọn 3 chuyên khảo thực chứng (`PT1–PT7`)** của *Viện Nghiên Cứu Thực Chứng · YI-Chronos* về **Phong Thủy Dương Trạch, Huyền Không Phi Tinh (trọn chu kỳ Đại Tam Nguyên 180 năm `1864–2043`), Trạch Nhật (*Hiệp Kỷ Biện Phương Thư*) và Vật Lý Kiến Trúc tại 5 đô thị Việt Nam** (*Hà Nội, Huế, Đà Nẵng, TP.HCM, Cà Mau*).

> **Tôn trọng cổ nhân & kỷ luật thực chứng:** Mọi quy luật truyền thống được đối chiếu tách bạch giữa *phần toán học/vật lý đo được* (bức xạ Mặt Trời, gió mùa, góc lệch từ, cấu trúc đại số ma phương Lạc Thư và nhóm XOR 3-bit) với *quy ước văn hóa* (*Bát Trạch, Phi Tinh, Trạch Nhật*). Ấn bản không dùng ngôn từ hù dọa hay phán định số phận cứng.

## Năm trụ cột kết quả

| Trụ cột | Số đo thực chứng tiêu biểu | Ý nghĩa cho người ở nhà |
| --- | --- | --- |
| **1. Bất biến Lạc Thư & Bát Trạch** | Ma phương tổng `15` (định thức `360`); `64/64` cặp lập nhóm XOR 3-bit (`Z₂³`) | Mỗi người luôn có đúng **`4/8` (`50,00%`)** hướng hợp truyền thống. |
| **2. Phi Tinh trọn 180 năm (`1864–2043`)** | **`0/2.160`** đồ bàn tháng sạch cả `8/8` hướng (luôn `3–5/8`, TB `3,78/8 = 47,22%`) | Không có năm hay tháng nào "trọn sạch" — cờ năm chỉ nhắc giữ gọn thoáng, giảm ồn. |
| **3. Bất đối xứng phương vị** | **Càn (Tây Bắc)** chịu cờ cao nhất **`1.200/2.160 = 55,56%`**; `5` hướng khác `44,44%` | `180/180` năm đều có `1–3` lần *Nhị Ngũ giao gia* (`55,56%` có `3` lần, gồm năm Đinh Mùi `2027`). |
| **4. Vật lý kiến trúc `5` đô thị VN** | Đông Tứ hơn Tây Tứ **`+44,10 → +45,62`** điểm khí hậu (`90,0@135°` vs `5,3@258°`) | `5/9 (55,56%)` tuổi *Tây Tứ Mệnh* không nên đánh đổi chống nóng thật để xoay cửa hướng Tây. |
| **5. Độ lệch từ La Bàn `24` Sơn** | Quên trừ `δ` (`|δ| ≤ 15°`) làm đổi sơn **`|δ|/15°`** (`3,33% → 13,33%`) | Luôn hiệu chỉnh độ lệch từ địa phương khi đo thực địa, nhất là miền Bắc. |

## Cấu trúc 3 chương

| Chương | Nội dung chính | Mã thí nghiệm |
| --- | --- | --- |
| **Chương 1** | Giải phẫu toán học, vật lý kiến trúc, Dương Trạch & Trạch Nhật `2026` | `PT1–PT3` |
| **Chương 2** | Giải phẫu Đại Tam Nguyên `180` năm Phi Tinh & *Nhị Ngũ giao gia* | `PT4–PT5` |
| **Chương 3** | Vật lý kiến trúc `5` đô thị Việt Nam, La Bàn `24` Sơn & lệch pha Bát Trạch | `PT6–PT7` |
"""

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("01-GIAI-PHAU-PHONG-THUY-DUONG-TRACH-VA-TRACH-NHAT.md", "Chương 1 — Giải Phẫu Toán Học, Vật Lý Kiến Trúc, Dương Trạch & Trạch Nhật 2026"),
    ("02-GIAI-PHAU-TAM-NGUYEN-180-NAM-PHI-TINH-VA-NHI-NGU-GIAO-GIA.md", "Chương 2 — Giải Phẫu Đại Tam Nguyên 180 Năm Phi Tinh & Nhị Ngũ Giao Gia"),
    ("03-VAT-LY-KIEN-TRUC-5-DO-THI-VA-LECH-PHA-BAT-TRACH.md", "Chương 3 — Vật Lý Kiến Trúc 5 Đô Thị Việt Nam, La Bàn 24 Sơn & Lệch Pha Bát Trạch"),
)

CSS = """
@page { size: A4; margin: 1.12cm 1.05cm 1.28cm 1.05cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", sans-serif; color:#9a7b3a; font-size:8.2pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.33; font-size:7.6pt; text-align:left; }
h1 { color:#ba4d00; font-size:13.5pt; border-bottom:2px solid #ba4d00;
  padding-bottom:.14em; margin:.68em 0 .35em; page-break-before: always; break-after: avoid; }
h1:first-of-type { page-break-before: avoid; }
h2 { color:#806000; font-size:10.8pt; border-bottom:1px solid #e6b843;
  padding-bottom:.1em; margin:.72em 0 .3em; break-after: avoid; }
h3 { color:#806000; font-size:9.5pt; margin:.58em 0 .22em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3;
  padding:.38em .65em; margin:.5em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
ul, ol { margin:.3em 0 .45em 1.2em; padding:0; }
li { margin:.14em 0; }
table { border-collapse:collapse; width:100%; margin:.5em 0; font-size:7.4pt; }
thead { display: table-header-group; }
tr { break-inside: avoid; page-break-inside: avoid; }
th, td { border:1px solid #d8d0c0; padding:.17em .24em; vertical-align:top; text-align:left;
  overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; font-weight:bold; }
.wide-table { break-inside: auto; }
.wide-table table { font-size:6.4pt; table-layout:auto; width:100%; }
.wide-table th, .wide-table td { padding:.16em .18em; overflow-wrap: break-word; }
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
title: "PHONG THỦY THỰC CHỨNG — TỔNG TẬP NGHIÊN CỨU v1.0"
subtitle: "3 Chuyên Khảo Thực Chứng (PT1–PT7): Dương Trạch, Trạch Nhật, Phi Tinh Đại Tam Nguyên 180 Năm, Vật Lý Kiến Trúc 5 Đô Thị Việt Nam & La Bàn 24 Sơn"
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
        if re.match(r"^\s*>\s*\*\*Nguồn số liệu:", ln):
            cleaned_lines.append("> **Phương pháp:** Tái lập xác định từ công thức toán học, vật lý khí hậu và lịch thiên văn chuẩn (phạm vi công cộng).")
            continue
        ln = ln.replace(
            "(`core.tiet_khi`, `core.chronos._chi_thang_cua_ngay_lich`, `core.chronos._lunar_via_sxtwl`, `core.doi_gio` `ADR-0040`)",
            "(bộ tính tiết khí, lịch âm dương và quy ước đổi giờ chuẩn)",
        )
        ln = ln.replace("`engine/yi_wiki/packs/pack_bat_tu.json` (`W-STRATA-01`)", "Kho quy luật Bát Tự (tầng trích dẫn gốc)")
        ln = ln.replace("`engine/yi_wiki/packs/pack_chiem_su_tq.json` (`W-STRATA-03`)", "Kho quy luật Chiêm Sự (tầng trích dẫn gốc)")
        ln = ln.replace("đáy dịch `7°` khỏi chính Tây", "đáy dịch `7°` khỏi đỉnh nắng Tây `265°`")
        ln = ln.replace("`265°` (`5,8`)", "`265°` (`5,8`, lệch `12°` khỏi chính Tây `270°`)")
        ln = ln.replace("khi quên hiệu chỉnh độ lệch từ `δ`", "khi quên hiệu chỉnh độ lệch từ `δ` (`|δ| ≤ 15°`)")
        ln = re.sub(r"`?so-lieu-[a-z0-9_-]+\.json`?", "bộ số liệu thực nghiệm", ln)
        ln = re.sub(r"\bADR-\d+\b", "quy ước học thuật", ln)
        ln = re.sub(r"\b([a-z0-9_-]+)\.(?:py|json|sqlite3)\b", r"\1", ln)
        ln = ln.replace("engine/", "hệ thống ")
        for _src_tok, _dst_tok in (
            ("(`TIER_A_DERIVABLE`)", "(tầng suy dẫn tất yếu)"),
            ("(`TIER_A`)", "(tầng chứng minh)"),
            ("(`TIER_C`)", "(tầng quy ước truyền thống)"),
            ("(`strata12_ratchet --strict`)", "(cổng kiểm định 12 tầng)"),
            ("`source_quote_zh`, `source_rule_id`, `source_wave`, `primary_source_url`", "nguyên văn chữ Hán, mã quy luật gốc, lần đối chiếu nguồn và liên kết nguồn gốc"),
            ("`source_rule_id`", "mã quy luật gốc"),
            ("`image_schema`", "sơ đồ hình học"),
            ("tổng gói `W-STRATA-01`", "tổng gói Bát Tự"),
            ("tổng gói `W-STRATA-03`", "tổng gói Chiêm Sự"),
            ("`strata12-ratchet --strict`", "Cổng kiểm định 12 tầng"),
            ("`W-STRATA-01`", "gói Bát Tự"),
            ("`W-STRATA-03`", "gói Chiêm Sự"),
            ("`D_4`", "D₄"),
            ("`Z_2^3`", "Z₂³"),
            ("D_4", "D₄"),
            ("Z_2^3", "Z₂³"),
            ("TIER_A_DERIVABLE", "tầng suy dẫn tất yếu"),
            ("TIER_A", "tầng chứng minh"),
            ("TIER_C", "tầng quy ước truyền thống"),
            ("W-STRATA-01", "gói Bát Tự"),
            ("W-STRATA-03", "gói Chiêm Sự"),
            ("strata12_ratchet --strict", "cổng kiểm định 12 tầng"),
            ("image_schema", "sơ đồ hình học"),
            ("source_quote_zh", "nguyên văn chữ Hán"),
            ("source_rule_id", "mã quy luật gốc"),
            ("source_wave", "lần đối chiếu nguồn"),
            ("primary_source_url", "liên kết nguồn gốc"),
            ("**`rule-tsuh-09`**", "quy luật **Nhật Chủ – Nguyệt Lệnh**"),
            ("`rule-lh-02`, `rule-dich-01`, `rule-km-01`, `rule-cd-01`", "4 quy luật Lục Hào, Mai Hoa Dịch Số, Kỳ Môn và Chu Dịch"),
            ("`PUBLIC-DOMAIN`", "phạm vi công cộng"),
            ("PUBLIC-DOMAIN", "phạm vi công cộng"),
            ("+ AST + SVG", "+ cây điều kiện + SVG"),
            ("ĐẠT | packs=9 | diamond=140/140 | cards=202 | schools=12/12", "ĐẠT (9 gói dữ liệu · 140/140 mục nền · 202 thẻ · 12/12 môn phái)"),
        ):
            ln = ln.replace(_src_tok, _dst_tok)
        ln = re.sub(r"\bĐợt(?=\s+\d+)", "Chặng", ln)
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
        "của YI-Chronos (tái lập 100% từ hình học quỹ đạo Mặt Trời, gió mùa Việt Nam, phép tính xác định "
        "và cổ văn phạm vi công cộng; tuyệt đối không chứa dữ liệu cá nhân hay sách còn bản quyền).\n"
    )
    parts.append("\n# Tổng Quan 3 Chuyên Khảo Thực Chứng Phong Thủy\n")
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
        md_path = Path(td) / "phong_thuy_v1.md"
        html_path = Path(td) / "phong_thuy_v1.html"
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
    content_md = "# Phong Thủy Thực Chứng — Tổng Tập Nghiên Cứu v1.0\n\n" + content_body + "\n"
    content_bytes = content_md.encode("utf-8")
    (BOOK_DIR / "content.md").write_bytes(content_bytes)
    manifest = {
        "book_id": BOOK_ID,
        "title_vi": "Phong Thủy Thực Chứng — Tổng Tập Nghiên Cứu (v1.0)",
        "author": "Viện Nghiên Cứu Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "phong_thuy",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Đối chiếu tách bạch vật lý bức xạ Mặt Trời, gió mùa Việt Nam, độ lệch từ La Bàn 24 Sơn với Bát Trạch và 180 năm Phi Tinh — không hù dọa, không tiên tri cứng.",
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
