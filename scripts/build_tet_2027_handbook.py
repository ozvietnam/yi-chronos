#!/usr/bin/env python3
"""Biên dịch Cẩm Nang Thực Chứng Tết Đinh Mùi 2027 (Đợt 19) lên kệ web 6/6 & xuất bản PDF v1.0 A4.

Đọc phần dẫn giải sạch sẵn có từ `data/restored_books/trach-nhat-xong-dat-tet-2027/content.md`
(làm giàu idempotent, tách riêng `Phụ lục` xuống cuối sách) rồi nối thêm 3 bảng dữ liệu thật
tính tất định từ engine lịch thiên văn + bảng cổ thư `PUBLIC-DOMAIN`:
- Phần 3: Lịch Trạch Nhật đầy đủ 30 ngày Tháng Giêng Đinh Mùi 2027 (`2027-02-06 -> 2027-03-07`).
- Phần 4: Bảng tra cứu Xông Đất đầy đủ 60/60 tuổi gia chủ (`1964–2023`).
- Phần 5: Định hướng đầu xuân 8 Cung Phi Bát Trạch, bảng tra nhanh năm sinh `1964–2023` & Phi Tinh 2027.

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

from engine.bat_tu.gieo_duyen import cung_phi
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


def _vn_pct(v: float) -> str:
    return f"{v:.2f}%".replace(".", ",")


def _vn_int(v: int) -> str:
    return f"{v:,}".replace(",", ".")


def _build_30_day_table() -> list[str]:
    lines = [
        "## Phần 3 — Lịch Trạch Nhật Đầy Đủ 30 Ngày Tháng Giêng Đinh Mùi 2027",
        "",
        "Dữ liệu tính tất định trên lịch thiên văn chuẩn (múi giờ Việt Nam, UTC+7), đối chiếu *Hiệp Kỷ Biện Phương Thư* và *Hạc Thần 60 Hoa Giáp*:",
        "",
        "| Dương lịch | Âm lịch | Can Chi | Trực | Hoàng/Hắc | Hỷ / Tài Thần | Hạc Thần | Cờ kỵ | Giờ Hoàng Đạo đầu | Điểm |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    start = date(2027, 2, 6)
    for off in range(30):
        d = start + timedelta(days=off)
        ev = evaluate_tet_day(d, purpose="xuat_hanh")
        dirs = ev["directions"]
        ht = dirs["hac_than"]
        ht_label = "Tại thiên" if ht["in_heaven"] else f"{ht['direction_vi']} ({ht['gua_vi']})"
        if dirs.get("hac_than_overlap_note_vi"):
            ht_label += "\u00a0*"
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
        f"Tỷ lệ nền toàn không gian `60 × 60 = 3.600` cặp: **{_vn_pct(br['no_clash']['pct'])}** "
        f"({_vn_int(br['no_clash']['hit_count'])}/3.600) không Lục Xung, "
        f"**{_vn_pct(br['bands']['uu_tien_cao']['pct'])}** "
        f"({_vn_int(br['bands']['uu_tien_cao']['hit_count'])}/3.600) đạt ưu tiên cao (từ 5 điểm trở lên). "
        "Bảng dưới neo đủ 60 năm liên tiếp 1964–2023 (mỗi Can–Chi lặp đúng 60 năm một lần):",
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


def _fmt_cung_cell(year: int, gender: str) -> str:
    cp = cung_phi(year, gender, trung_cung_mode="classical")
    grp_short = "Đông" if cp["menh_group"] == "dong" else "Tây"
    return f"{cp['quai']} ({grp_short})"


def _build_bat_trach_phi_tinh_table() -> list[str]:
    pt = phi_tinh_chart(2027, 1)
    lines = [
        "## Phần 5 — Định Hướng Đầu Xuân 8 Cung Phi Bát Trạch & Phi Tinh 2027",
        "",
        f"Năm **Đinh Mùi 2027** (Vận {pt['van']}): sao năm trung cung **{pt['year_center_star']}**, "
        f"Thái Tuế cung **{pt['thai_tue_palace']}**, Tuế Phá cung **{pt['tue_pha_palace']}**, "
        f"Tam Sát cung **{pt['tam_sat_palace']}**.",
        "",
        "### Bảng 1 — 4 Hướng Hợp Theo 8 Cung Phi (Bát Trạch Minh Cảnh)",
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
    lines.extend([
        "",
        "### Bảng 2 — Tra Nhanh Năm Sinh (1964–2023) & Giới Tính → Cung Phi",
        "",
        "*Cách tra 2 giây:* tìm năm sinh Can–Chi ở Bảng 2 để biết **Cung Phi** (Nam / Nữ), rồi đối chiếu đúng dòng Cung Phi đó ở **Bảng 1 ngay phía trên** để xem 4 hướng hợp (*Sinh Khí, Thiên Y, Diên Niên, Phục Vị*). "
        "Người sinh trước tiết Lập Xuân (thường từ 01/01 đến 03–05/02 dương lịch) dùng năm âm lịch liền trước.",
        "",
        "| Năm sinh (1964–1983) | Nam | Nữ | Năm sinh (1984–2003) | Nam | Nữ | Năm sinh (2004–2023) | Nam | Nữ |",
        "|---|---|---|---|---|---|---|---|---|",
    ])
    for row in range(20):
        cells: list[str] = []
        for col_start in (1964, 1984, 2004):
            y = col_start + row
            cc = jiazi_info(year_to_jiazi_index(y))["can_chi"]
            cells.extend([
                f"**{y}** {cc}",
                _fmt_cung_cell(y, "nam"),
                _fmt_cung_cell(y, "nu"),
            ])
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend([
        "",
        "> *Ghi chú phương pháp:* Công thức Bát Trạch chuẩn cổ điển tính theo đủ 4 chữ số năm Can–Chi (Nam: `11 − s`, Nữ: `s + 4`, quy về 1–9; cung 5 nhập Khôn cho Nam, Cấn cho Nữ), liên tục qua mốc năm 2000.",
        "",
    ])
    return lines


def _split_base_and_appendix() -> tuple[str, str]:
    existing = OUT_MD.read_text(encoding="utf-8")
    # Loại bỏ Phần 3–5 cũ và luôn đặt Phụ lục sau Phần 5 (idempotent)
    m3 = "## Phần 3 — Lịch Trạch Nhật Đầy Đủ 30 Ngày"
    m_app = "## Phụ lục —"
    if m_app in existing:
        before_app, after_app = existing.split(m_app, 1)
        if m3 in after_app:
            app_body, _ = after_app.split(m3, 1)
            appendix = m_app + app_body
            base = before_app
        else:
            appendix = m_app + after_app
            base = before_app.split(m3, 1)[0]
    else:
        appendix = ""
        base = existing.split(m3, 1)[0]
    base = base.rstrip()

    def _polish(txt: str) -> str:
        txt = _REL_LINK_RE.sub(r"\1", txt)
        txt = re.sub(r"Đợt\s+(?:7|9|10)\s*—\s*", "", txt)
        txt = txt.replace("Sau Đợt 7:", "Sau tối ưu chống lặp:")
        txt = txt.replace("Đợt 7 rút gọn bản rút gọn đối chiếu", "Bản biên tập rút gọn mô tả")
        txt = txt.replace("Đợt 7 rút gọn `describe_compact`", "Bản biên tập rút gọn mô tả")
        txt = txt.replace("`0` LLM trả phí", "không dùng mô hình ngôn ngữ trả phí")
        txt = txt.replace("0 LLM trả phí", "không dùng mô hình ngôn ngữ trả phí")
        txt = txt.replace("`describe_compact`", "bản rút gọn đối chiếu")
        txt = txt.replace("`string_values_only`", "tập chuỗi nội dung")
        txt = txt.replace("`warning_gt_0_65 = true`", "ngưỡng cảnh báo trùng lặp > 0,65 vẫn bật")
        txt = txt.replace("`role_matched_warning_gt_0_65 = false`", "không vượt ngưỡng cảnh báo trùng lặp 0,65")
        txt = txt.replace("`varied_names`", "nhóm 9 tên khác nhau")
        txt = txt.replace("`plain_summary`", "tóm tắt lời thường")
        txt = txt.replace("plain_summary", "tóm tắt lời thường")
        txt = txt.replace("`master_note` trên `bullets`", "ghi chú số chủ trên từng ý")
        txt = txt.replace("`cycles_hint`", "gợi ý chu kỳ")
        txt = txt.replace("`system_label_vi`", "nhãn hệ quy chiếu tiếng Việt")
        txt = txt.replace("`DUNG_SINH_THE`", "Dụng sinh Thể")
        txt = txt.replace(" (`no_clash`)", "")
        txt = txt.replace("`uu_tien_cao`, tổng `>= 5`", "tổng từ 5 điểm trở lên")
        txt = txt.replace("`kha_hoa`, tổng `1..4`", "tổng 1–4 điểm")
        txt = txt.replace("`<= 0`, không xung", "từ 0 điểm trở xuống, không xung")
        txt = txt.replace(" (`nen_tranh_xung`)", "")
        txt = txt.replace("`sxtwl`", "lịch thiên văn chuẩn")
        return txt.strip()

    return _polish(base), _polish(appendix)


CSS = """
@page { size: A4; margin: 1.3cm 1.0cm 1.4cm 1.0cm;
  @bottom-center { content: counter(page); color:#9a7b3a; font-size:8.2pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Times New Roman", "Arial Unicode MS", "Apple Symbols", serif;
  color:#2b2b2b; line-height:1.42; font-size:8.8pt; text-align:left; }
h1 { color:#ba4d00; font-size:16pt; border-bottom:2px solid #ba4d00; padding-bottom:.2em; break-after: avoid; }
h2 { color:#ba4d00; font-size:12pt; border-bottom:1.5px solid #e6b843; padding-bottom:.1em;
  margin:.95em 0 .35em; page-break-before: always; break-after: avoid; }
h2.first-section { page-break-before: avoid; }
h3 { color:#806000; font-size:9.8pt; margin:.65em 0 .25em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3; padding:.35em .65em;
  margin:.35em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
table { display: table !important; border-collapse:collapse; width:100% !important; margin:.30em 0;
  font-size:6.4pt; table-layout:auto; overflow: visible !important; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th,td { border:1px solid #d8d0c0; padding:.10em .19em; vertical-align:top; text-align:left; overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; }
em { color:#446690; } strong { color:#ba4d00; }
code { background:#f4efe6; padding:.02em .14em; border-radius:2px; font-size:6.3pt; }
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
        # Giữ Phần 1 ngay dưới blockquote mở đầu (không đẻ trang 3 trắng)
        html_text = re.sub(r'(<h2[^>]*)(>Phần 1 —)', r'\1 class="first-section"\2', html_text, count=1)
        html_path.write_text(html_text, encoding="utf-8")
        from weasyprint import HTML

        HTML(filename=str(html_path), url_fetcher=_blocked_url_fetcher).write_pdf(str(OUT_PDF))


def _build_ky_mon_da_ty_section() -> list[str]:
    d9 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-9.json").read_text(encoding="utf-8"))
    d8 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-8.json").read_text(encoding="utf-8"))
    km_rand = d9["ky_mon_divergence"]["random_2020_2029"]
    km_tet = d9["ky_mon_divergence"]["tet_2027_mung_1_10"]
    m60 = d9["tet_2027_60_age_matrix"]["xuat_hanh"]
    dt = d8["da_ty_sensitivity_23h_1950_2009"]["seed_2027"]

    lines = [
        "## Phần 6 — Đối Chiếu Hai Phái Kỳ Môn (Mùng 1–10), Giờ Dạ Tý 23h & Phiếu Thực Hành Tết 2027",
        "",
        "### 6.1. Độ đồng thuận giữa hai phái Kỳ Môn (*Sách Bổ* và *Đặt Nhuận*)",
        "",
        f"Trên {_vn_int(km_rand['n'])} mốc giờ ngẫu nhiên giai đoạn 2020–2029, hai phái khác cục ở "
        f"**{_vn_pct(km_rand['cuc_diff_pct'])}** ({km_rand['cuc_diff']}/{_vn_int(km_rand['n'])}) số bàn và "
        f"lật hướng ưu tiên số 1 ở **{_vn_pct(km_rand['top_di_xa_diff_pct'])}** (đi xa) – "
        f"**{_vn_pct(km_rand['top_khoi_nghiep_diff_pct'])}** (khởi nghiệp). "
        f"Riêng **10 ngày đầu Tết Đinh Mùi 2027** ({km_tet['n_hours_total']} canh giờ), tính chung lệch cục "
        f"**{_vn_pct(km_tet['cuc_diff_pct'])} ({km_tet['cuc_diff']}/{km_tet['n_hours_total']})** và "
        f"lật hướng số 1 **{_vn_pct(km_tet['top_di_xa_diff_pct'])} ({km_tet['top_di_xa_diff']}/{km_tet['n_hours_total']})** "
        f"— toàn bộ phần phân kỳ tập trung ở **Mùng 8–10**, trong khi **Mùng 1–7 đồng thuận 100%**:",
        "",
        "| Ngày Tết | Dương lịch | Lệch cục (trên 12 canh) | Lật hướng Đi xa | Lật hướng Khởi nghiệp |",
        "|---|---|---|---|---|",
    ]
    for day in km_tet["days"]:
        lines.append(
            f"| {day['mung']} | {day['date']} | {day['cuc_diff_count']}/{day['n_hours']} | "
            f"{day['top_di_xa_diff_count']}/{day['n_hours']} | {day['top_khoi_nghiep_diff_count']}/{day['n_hours']} |"
        )

    lines.extend([
        "",
        "### 6.2. Ma trận 60 Hoa Giáp & Lưu ý giờ Dạ Tý (23:00–23:59)",
        "",
        f"- **Phủ kín 60/60 tuổi (1960–2019) dịp Mùng 1–10:** **{m60['years_with_at_least_1_clean_hd_no_clash']}/{m60['n_years']}** "
        f"({_vn_pct(m60['years_with_at_least_1_clean_hd_no_clash_pct'])}) tuổi đều có ít nhất 1 ngày Hoàng Đạo sạch cờ kỵ và không xung tuổi. "
        f"Tổng hợp {m60['n_evals']} lượt xét: bình hòa {m60['owner_kind_counts']['binh_hoa']}, "
        f"lục xung chi {m60['owner_kind_counts']['luc_xung_chi']}, thiên khắc địa xung {m60['owner_kind_counts']['thien_khac_dia_xung']}.",
        f"- **Độ nhạy giờ Dạ Tý (23:00–23:59):** Đổi quy ước tính trụ ngày ở khung 23h làm lật trụ ngày **{_vn_pct(dt['day_pillar_changed_pct'])}**, "
        f"đổi Dụng thần **{_vn_pct(dt['dung_than_changed_pct'])}** và đổi nhãn tương hợp **{_vn_pct(dt['compat_label_flip_pct'])}** "
        f"(trên {_vn_int(dt['n_pairs'])} cặp mô phỏng). Ai sinh trong khung 23:00–23:59 nên đối chiếu song song cả hai quy ước *Tý sớm* và *Tý muộn* trước khi kết luận.",
        "",
        "### 6.3. Phiếu thực hành 5 bước cho gia đình dịp Tết Đinh Mùi 2027",
        "",
        "1. Tra **Phần 3** chọn ngày Hoàng Đạo sạch cờ kỵ phù hợp mục đích (xuất hành, khai trương, mở hàng).",
        "2. Đối chiếu **Phần 4** để chọn khách xông đất không lục xung với tuổi gia chủ.",
        "3. Đối chiếu **Phần 5** xem hướng hợp Cung Phi và vị trí Thái Tuế, Tuế Phá, Tam Sát năm 2027.",
        "4. Nếu xem kèm Kỳ Môn từ **Mùng 8–10**, ghi rõ đang dùng phái *Sách Bổ* hay *Đặt Nhuận* (Mùng 1–7 hai phái hoàn toàn thống nhất).",
        "5. Giữ tinh thần chủ động: lịch pháp truyền thống là khung tham khảo nhịp sinh hoạt và an toàn, không thay thế quyết định thực tế.",
        "",
    ])
    return lines


def main() -> int:
    base, appendix = _split_base_and_appendix()
    full_parts = [base, ""]
    full_parts.extend(_build_30_day_table())
    full_parts.extend(_build_60_hoa_giap_xong_dat_table())
    full_parts.extend(_build_bat_trach_phi_tinh_table())
    full_parts.extend(_build_ky_mon_da_ty_section())
    if appendix:
        full_parts.extend([appendix, ""])
    content = "\n".join(full_parts).strip() + "\n"
    OUT_MD.write_text(content, encoding="utf-8")
    byte_size = len(content.encode("utf-8"))

    manifest = json.loads(OUT_MANIFEST.read_text(encoding="utf-8"))
    manifest["bytes_utf8"] = byte_size
    manifest["bookflow_stage"] = (
        "6/6 (Cẩm nang 30 ngày Giêng 2027 + bảng 60/60 tuổi xông đất + 8 Cung Phi & tra nhanh 1964–2023 + Phần 6 Kỳ Môn hai phái & giờ Dạ Tý + PDF v1.0 A4)"
    )
    manifest["published_pdf"] = "data/published/trach-nhat-xong-dat-tet-2027-v1.0.pdf"
    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _build_pdf(content)
    print(f"OK Tet 2027 content.md={byte_size} B, PDF={OUT_PDF.stat().st_size} B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
