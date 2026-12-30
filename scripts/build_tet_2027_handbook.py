#!/usr/bin/env python3
"""Biên dịch Cẩm Nang Thực Chứng Tết Đinh Mùi 2027 (Đợt 19) lên kệ web 6/6 & xuất bản PDF v1.0 A4.

Tự động tổng hợp hoàn toàn từ engine lịch thiên văn `sxtwl` + bảng cổ thư `PUBLIC-DOMAIN`:
1. Bản dẫn giải thực chứng sạch từ `docs/nghien-cuu-tet-2027/{01,04,02}*.md`.
2. Bảng ĐẦY ĐỦ 30 ngày Tháng Giêng Đinh Mùi 2027 (`2027-02-06 -> 2027-03-07`):
   Can–Chi ngày, Trực, Hoàng/Hắc đạo, Cờ kỵ, Hỷ–Tài Thần, Hạc Thần 60 Hoa Giáp & khung giờ đẹp.
3. Bảng Tra Cứu Xông Đất ĐẦY ĐỦ 60/60 tuổi gia chủ (`1964–2023`):
   Top 5 tuổi khách hợp nhất (không Lục Xung) & tuổi cần tránh Lục Xung năm Đinh Mùi 2027.
4. Bảng Định Hướng Đầu Xuân 8 Cung Phi Bát Trạch & Cửu Cung Phi Tinh 2027.

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/build_tet_2027_handbook.py
"""
from __future__ import annotations

import json
import re
import subprocess
import tempfile
from datetime import date, timedelta
from pathlib import Path

from engine.phong_thuy.bat_trach import BITS_TO_QUAI, du_nien_star
from engine.phong_thuy.lac_thu_phi_tinh import phi_tinh_chart
from engine.phong_thuy.tet_xuat_hanh import evaluate_tet_day
from engine.phong_thuy.xong_dat import (
    audit_xong_dat_base_rates,
    evaluate_xong_dat_pair,
    jiazi_info,
    year_to_jiazi_index,
)

ROOT = Path(__file__).resolve().parents[1]
BOOK_DIR = ROOT / "data/restored_books/trach-nhat-xong-dat-tet-2027"
OUT_MD = BOOK_DIR / "content.md"
OUT_MANIFEST = BOOK_DIR / "manifest.json"
OUT_PDF = ROOT / "data/published/trach-nhat-xong-dat-tet-2027-v1.0.pdf"
EDITION_DATE = "12/2026"

_REL_LINK_RE = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)([^)]+)\)")


def _build_30_day_table() -> list[str]:
    lines = [
        "## Phần 3 — Lịch Trạch Nhật Đầy Đủ 30 Ngày Tháng Giêng Đinh Mùi 2027",
        "",
        "Dữ liệu tính tất định trên lịch thiên văn `sxtwl` (giờ Việt Nam `UTC+7`), đối chiếu *Hiệp Kỷ Biện Phương Thư* và *Hạc Thần 60 Hoa Giáp*:",
        "",
        "| Dương lịch | Âm lịch | Can Chi | Trực | Hoàng/Hắc | Hỷ / Tài Thần | Hạc Thần | Cờ kỵ | Giờ Hoàng Đạo đầu | Điểm |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    start = date(2027, 2, 6)  # Mùng 1 Tết Đinh Mùi 2027
    for off in range(30):
        d = start + timedelta(days=off)
        ev = evaluate_tet_day(d, purpose="xuat_hanh")
        dirs = ev["directions"]
        ht = dirs["hac_than"]
        ht_label = "Tại thiên" if ht["in_heaven"] else f"{ht['direction_vi']} ({ht['gua_vi']})"
        if dirs.get("hac_than_overlap_note_vi"):
            ht_label += " *"
        flags = ", ".join(ev["flags_ky"]) if ev["flags_ky"] else "Sạch"
        good_h = (
            f"{ev['auspicious_hours'][0]['branch']} ({ev['auspicious_hours'][0]['time_range']})"
            if ev["auspicious_hours"]
            else "—"
        )
        hh = "Hoàng đạo" if ev["hoang_hac"]["is_hoang_dao"] else "Hắc đạo"
        lines.append(
            f"| {ev['date']} | {ev['lunar']['label']} | {ev['can_chi']['day']} | {ev['truc']['ten']} "
            f"| {hh} ({ev['hoang_hac']['ten']}) | {dirs['hy_than']} / {dirs['tai_than']} "
            f"| {ht_label} | {flags} | {good_h} | {ev['score']} |"
        )
    lines.extend([
        "",
        "> *Ghi chú dấu `*`:* Ngày có Hạc Thần đóng trùng phương Hỷ Thần hoặc Tài Thần — trình bày song song để người đọc tự cân nhắc.",
        "",
    ])
    return lines


def _build_60_hoa_giap_xong_dat_table() -> list[str]:
    br = audit_xong_dat_base_rates(2027)
    lines = [
        "## Phần 4 — Bảng Tra Cứu Xông Đất Đầy Đủ 60/60 Tuổi Gia Chủ (Năm Đinh Mùi 2027)",
        "",
        f"Tỷ lệ nền toàn không gian `60 × 60 = 3.600` cặp: **{br['no_clash']['pct']:.2f}%** ({br['no_clash']['hit_count']}/3.600) không Lục Xung, "
        f"**{br['bands']['uu_tien_cao']['pct']:.2f}%** ({br['bands']['uu_tien_cao']['hit_count']}/3.600) đạt ưu tiên cao (điểm `>= 5`). "
        "Bảng dưới neo đủ 60 năm liên tiếp `1964–2023` (mỗi Can–Chi lặp đúng 60 năm một lần):",
        "",
        "| Năm mẫu | Tuổi gia chủ | Nạp Âm | Top 5 tuổi khách hợp nhất (không Lục Xung) | Tuổi cần tránh Lục Xung |",
        "|---|---|---|---|---|",
    ]
    for hy in range(1964, 2024):
        host = jiazi_info(year_to_jiazi_index(hy))
        all_pairs = [evaluate_xong_dat_pair(hy, gy, target_year=2027) for gy in range(1964, 2024)]
        clean = sorted(
            (p for p in all_pairs if not p["has_clash"]),
            key=lambda c: (-c["total_score"], -c["score_host"], -c["score_year"], c["guest_year"]),
        )
        top5 = "; ".join(f"{p['guest']['can_chi']} ({p['total_score']}đ)" for p in clean[:5])
        clash_branches = sorted({p["guest"]["branch"] for p in all_pairs if p["has_clash"]})
        lines.append(
            f"| {hy} (+60/-60) | {host['can_chi']} | {host['nap_am']} | {top5} | {', '.join(clash_branches)} |"
        )
    lines.extend([
        "",
        "> *Lưu ý:* Tuổi tránh Lục Xung luôn gồm `Sửu` (xung năm Đinh Mùi 2027) và chi đối xung trực tiếp với tuổi gia chủ. "
        "Đây là quy ước văn hóa đầu xuân để chọn người vui vẻ, hòa hợp — không phải phán định cát hung tuyệt đối.",
        "",
    ])
    return lines


def _build_bat_trach_phi_tinh_table() -> list[str]:
    pt = phi_tinh_chart(2027, 1)
    lines = [
        "## Phần 5 — Định Hướng Đầu Xuân 8 Cung Phi Bát Trạch & Phi Tinh 2027",
        "",
        f"Năm **Đinh Mùi 2027** (Vận `{pt['van']}`): sao năm trung cung **`{pt['year_center_star']}`**, "
        f"Thái Tuế **`{pt['thai_tue_palace']}`**, Tuế Phá **`{pt['tue_pha_palace']}`**, Tam Sát **`{pt['tam_sat_palace']}`**.",
        "",
        "| Cung Phi | Nhóm | Sinh Khí | Thiên Y | Diên Niên | Phục Vị |",
        "|---|---|---|---|---|---|",
    ]
    dong = {"Khảm", "Ly", "Chấn", "Tốn"}
    for quai in ("Khảm", "Ly", "Chấn", "Tốn", "Càn", "Khôn", "Cấn", "Đoài"):
        by_star: dict[str, str] = {}
        for dq in BITS_TO_QUAI.values():
            dn = du_nien_star(quai, dq)
            if dn["ten"] in ("Sinh Khí", "Thiên Y", "Diên Niên", "Phục Vị"):
                by_star[dn["ten"]] = dn["phuong_vi"]
        grp = "Đông Tứ Mệnh" if quai in dong else "Tây Tứ Mệnh"
        lines.append(
            f"| {quai} | {grp} | {by_star.get('Sinh Khí', '—')} | {by_star.get('Thiên Y', '—')} "
            f"| {by_star.get('Diên Niên', '—')} | {by_star.get('Phục Vị', '—')} |"
        )
    lines.append("")
    return lines


def _load_clean_base_md() -> str:
    # Giữ lại phần dẫn giải sạch đã qua kiểm toán vòng 3 ở bản hiện hữu (trước khi nối Phần 3, 4, 5)
    existing = OUT_MD.read_text(encoding="utf-8")
    # Loại bỏ nếu chạy lại nhiều lần (idempotent)
    marker = "## Phần 3 — Lịch Trạch Nhật Đầy Đủ 30 Ngày"
    if marker in existing:
        existing = existing.split(marker, 1)[0].rstrip()
    return _REL_LINK_RE.sub(r"\1", existing).strip()


CSS = """
@page { size: A4; margin: 1.4cm 1.1cm 1.6cm 1.1cm;
  @bottom-center { content: counter(page); color:#9a7b3a; font-size:8.5pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: Georgia, "Times New Roman", "Arial Unicode MS", "Apple Symbols", serif;
  color:#2b2b2b; line-height:1.45; font-size:8.9pt; text-align:left; }
h1 { color:#ba4d00; font-size:16pt; border-bottom:2px solid #ba4d00; padding-bottom:.2em; break-after: avoid; }
h2 { color:#ba4d00; font-size:12.5pt; border-bottom:1.5px solid #e6b843; padding-bottom:.12em;
  margin:1.1em 0 .45em; page-break-before: always; break-after: avoid; }
h3 { color:#806000; font-size:10.2pt; margin:.8em 0 .3em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3; padding:.45em .75em;
  margin:.6em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
table { border-collapse:collapse; width:100%; margin:.65em 0; font-size:7.1pt; table-layout:auto; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th,td { border:1px solid #d8d0c0; padding:.24em .28em; vertical-align:top; text-align:left; overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; }
em { color:#446690; } strong { color:#ba4d00; }
code { background:#f4efe6; padding:.03em .18em; border-radius:2px; font-size:7pt; }
#TOC { page-break-before: always; page-break-after: always; }
#TOC h2 { page-break-before: avoid; }
#TOC ul { list-style:none; padding-left:1em; } #TOC > ul { padding-left:0; }
#TOC a { color:#5a4a2a; text-decoration:none; }
"""


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.startswith("data:"):
        import weasyprint
        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _build_pdf(content_md: str) -> None:
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    cover = (
        "---\n"
        'title: "CẨM NANG TRẠCH NHẬT, XUẤT HÀNH & XÔNG ĐẤT TẾT ĐINH MÙI 2027"\n'
        'subtitle: "Lịch 30 Ngày Tháng Giêng · Bảng 60/60 Tuổi Gia Chủ · Hạc Thần · 8 Cung Phi Bát Trạch"\n'
        'author: "Viện Bát Tự Thực Chứng · YI-CHRONOS"\n'
        f'date: "{EDITION_DATE}"\n'
        "lang: vi\n"
        'toc-title: "Mục lục"\n'
        "---\n\n"
    )
    lines = content_md.splitlines()
    body_md = "\n".join(lines[1:]).lstrip() if lines and lines[0].startswith("# ") else content_md
    with tempfile.TemporaryDirectory() as td:
        md_path = Path(td) / "tet2027.md"
        html_path = Path(td) / "tet2027.html"
        md_path.write_text(cover + body_md, encoding="utf-8")
        subprocess.run(
            [
                "pandoc", str(md_path), "-o", str(html_path),
                "--from", "markdown+pipe_tables+blank_before_blockquote+yaml_metadata_block+lists_without_preceding_blankline",
                "--to", "html5", "--standalone", "--toc", "--toc-depth", "2",
                "--metadata", "lang=vi", "--embed-resources", "--sandbox",
            ],
            check=True,
        )
        html_text = html_path.read_text(encoding="utf-8")
        html_text = html_text.replace("</head>", f"<style>\n{CSS}\n</style>\n</head>", 1)
        html_path.write_text(html_text, encoding="utf-8")
        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))


def main() -> int:
    base = _load_clean_base_md()
    full_parts = [base, ""]
    full_parts.extend(_build_30_day_table())
    full_parts.extend(_build_60_hoa_giap_xong_dat_table())
    full_parts.extend(_build_bat_trach_phi_tinh_table())
    content = "\n".join(full_parts).strip() + "\n"
    OUT_MD.write_text(content, encoding="utf-8")
    byte_size = len(content.encode("utf-8"))

    manifest = json.loads(OUT_MANIFEST.read_text(encoding="utf-8"))
    manifest["bytes_utf8"] = byte_size
    manifest["bookflow_stage"] = (
        "6/6 (Cẩm nang đầy đủ 30 ngày Giêng 2027 + bảng 60/60 tuổi xông đất + 8 Cung Phi + PDF v1.0 A4)"
    )
    manifest["published_pdf"] = "data/published/trach-nhat-xong-dat-tet-2027-v1.0.pdf"
    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _build_pdf(content)
    print(f"OK Tet 2027 content.md={byte_size} B, PDF={OUT_PDF.stat().st_size} B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
