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
@page { size: A4; margin: 1.2cm 1.0cm 1.3cm 1.0cm;
  @bottom-center { content: counter(page); font-family: "Be Vietnam Pro", "Arial Unicode MS", sans-serif; color:#9a7b3a; font-size:8.0pt; } }
@page :first { @bottom-center { content: ""; } }
html, body { max-width: none !important; width: 100% !important; margin: 0 !important; padding: 0 !important; }
body { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif;
  color:#2b2b2b; line-height:1.36; font-size:8.2pt; text-align:left; }
h1 { color:#ba4d00; font-size:16pt; border-bottom:2px solid #ba4d00; padding-bottom:.2em; break-after: avoid; }
h2 { color:#ba4d00; font-size:12pt; border-bottom:1.5px solid #e6b843; padding-bottom:.1em;
  margin:.95em 0 .35em; page-break-before: always; break-after: avoid; }
h2.first-section { page-break-before: avoid; }
h3 { color:#806000; font-size:9.8pt; margin:.65em 0 .25em; break-after: avoid; }
blockquote { border-left:3.5px solid #d9a449; background:#fff9e3; padding:.35em .65em;
  margin:.35em 0; font-style:italic; color:#5a4a2a; break-inside: avoid; }
table { display: table !important; border-collapse:collapse; width:100% !important; margin:.24em 0;
  font-size:5.7pt; table-layout:auto; overflow: visible !important; }
thead { display: table-header-group; }
tr { break-inside: avoid; }
th,td { border:1px solid #d8d0c0; padding:.06em .16em; vertical-align:top; text-align:left; overflow-wrap: break-word; }
th { background:#fff3d6; color:#806000; }
em { color:#446690; } strong { color:#ba4d00; }
code { font-family: "Be Vietnam Pro", "PingFang SC", "Hiragino Sans GB", "Arial Unicode MS", sans-serif; background:#f4efe6; padding:.02em .14em; border-radius:2px; font-size:6.3pt; }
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


def _build_2027_empirical_part7_section() -> list[str]:
    from datetime import datetime, timedelta, timezone

    d10 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-10.json").read_text(encoding="utf-8"))
    d11 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-11.json").read_text(encoding="utf-8"))
    d12 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-12.json").read_text(encoding="utf-8"))
    pt180 = json.loads((ROOT / "docs/nghien-cuu-phong-thuy/so-lieu-phi-tinh-180y.json").read_text(encoding="utf-8"))
    pt180_y0, pt180_y1 = pt180["cycle_years"]
    pt180_charts = pt180["total_charts"]
    pt180_dirty = pt180["pt4_flag_base_rates"]["dirty_outer_palaces_per_chart"]
    pt180_clean = pt180_charts - sum(v["count"] for v in pt180_dirty.values())
    pt180_palaces = pt180["pt5_palace_asymmetry_and_2027"]["by_palace"]
    pt180_top = max(pt180_palaces.values(), key=lambda p: p["dirty_charts"])
    pt180_nn = pt180["pt4_flag_base_rates"]["nhi_ngu_events_per_year"]
    pt180_nn_years = sum(v["years"] for v in pt180_nn.values())
    pt180_nn_min, pt180_nn_max = min(int(k) for k in pt180_nn), max(int(k) for k in pt180_nn)

    lx_block = d10["lap_xuan_vs_tet_2020_2030"]
    lx27 = lx_block["year_2027"]
    lx27_vn = datetime.fromisoformat(lx27["lap_xuan_iso"]).astimezone(timezone(timedelta(hours=7)))
    lx27_str = lx27_vn.strftime("%d/%m/%Y %H:%M:%S")
    nc = d10["nhat_chu_thang_gieng_2027"]
    ts27 = d10["than_so_2027"]
    ts27_bd = ts27["hidden_master_breakdown_366"]

    t27 = d11["tn27_bat_trach_symmetry"]
    t28 = d11["tn28_phi_tinh_2027_overlap"]
    t29 = d11["tn29_36_year_warning_base_rate"]

    t30 = d12["tn30_method_divergence"]
    t31 = d12["tn31_base_rates"]
    c3 = t31["challenges_0_to_8"]["C3"]
    c3_012_pct = (c3["0"]["count"] + c3["1"]["count"] + c3["2"]["count"]) * 100.0 / d12["n_days"]

    lines = [
        "## Phần 7 — Giao Thời Lập Xuân 2027, Tỷ Lệ Nền Phi Tinh 36 Năm & Thần Số Học Năm Thế Giới",
        "",
        "### 7.1. Lập Xuân 2027 đến sớm hơn Mùng 1 Tết 2 ngày (lưu ý sinh đầu tháng 2/2027)",
        "",
        f"Trong giai đoạn {lx_block['years']}, có **{lx_block['lap_xuan_before_tet_count']}/{lx_block['n_years']} năm** "
        f"tiết *Lập Xuân* đến trước Mùng 1 Tết âm lịch. Riêng năm **2027**, *Lập Xuân* rơi vào "
        f"**{lx27_str}** (giờ Việt Nam, UTC+7), sớm hơn Mùng 1 Tết **2027-02-06** đúng "
        f"**+{lx27['tet_minus_lap_xuan_days']} ngày**. Do đó, khoảng từ sau {lx27_vn.strftime('%H:%M:%S')} ngày "
        f"04/02/2027 đến hết ngày 05/02/2027 (trước giờ Tý đêm Giao thừa — 29 Chạp; tháng Chạp năm Bính Ngọ 2026 "
        f"là tháng thiếu 29 ngày, không có đêm 30 Tết), âm lịch vẫn thuộc tháng Chạp năm 2026 "
        f"(*Bính Ngọ*) nhưng trụ năm Bát Tự đã chuyển sang **Đinh Mùi**.",
        "",
        "| Năm | Tiết Lập Xuân (giờ VN) | Mùng 1 Tết | Chênh lệch (Tết − Lập Xuân) |",
        "|---|---|---|---|",
    ]
    for r in lx_block["rows"]:
        r_vn = datetime.fromisoformat(r["lap_xuan_iso"]).astimezone(timezone(timedelta(hours=7))).strftime("%d/%m/%Y %H:%M")
        gap = r["tet_minus_lap_xuan_days"]
        gap_txt = f"+{gap} ngày (Lập Xuân trước)" if gap > 0 else f"{gap} ngày"
        lines.append(f"| {r['year']} | {r_vn} | {r['tet_date']} | {gap_txt} |")

    lines.extend([
        "",
        f"Trong 30 ngày Tháng Giêng Đinh Mùi 2027 (`2027-02-06` đến `2027-03-07`), mỗi trong 10 Thiên Can xuất hiện "
        f"đúng 3 lần ({nc['n_hoang_dao']}/30 ngày Hoàng Đạo, {nc['n_flagged_ky']}/30 ngày có cờ kỵ); "
        f"kiểm định độc lập giữa ngũ hành ngày và Hoàng Đạo cho χ² = {str(nc['element_vs_hoang_dao_chi2_df4']).replace('.', ',')}, "
        f"p = {str(nc['element_vs_hoang_dao_p_approx']).replace('.', ',')} (không có bằng chứng hành nào ưu thế hơn).",
        "",
        "### 7.2. Tỷ lệ nền Bát Trạch (5/9 Tây Tứ) & cảnh báo Phi Tinh 180 năm (47,22%)",
        "",
        f"- **Cung Phi không chia 50/50:** Trong mọi chu kỳ 9 năm đầy đủ, quy ước ánh xạ Trung Cung 5 → *Khôn* (nam) "
        f"và 5 → *Cấn* (nữ) khóa cứng **5/9 ({_vn_pct(t27['exact_9_year_cycle_2020_2028']['nam']['tay_pct'])})** "
        f"năm sinh thuộc *Tây Tứ Mệnh* và **4/9 (44,44%)** thuộc *Đông Tứ Mệnh* "
        f"(quét {t27['range']}: nam {t27['by_gender']['nam']['tay_tu_count']}/{t27['by_gender']['nam']['n_years']}, "
        f"nữ {t27['by_gender']['nữ']['tay_tu_count']}/{t27['by_gender']['nữ']['n_years']}).",
        f"- **Năm Đinh Mùi 2027 (sao {t28['year_center_star']} Cửu Tử nhập Trung Cung, Vận {t28['van']}):** "
        f"có **{t28['flagged_dirs_count_of_8']}/8** hướng mang cờ cảnh báo ({', '.join(t28['flagged_dirs'])}). "
        f"Nhóm *Đông Tứ* còn **{t28['dong_tu_clean_cat_of_16']}/16** cặp hướng hợp sạch cờ (3/4 hướng mỗi quái), "
        f"trong khi *Tây Tứ* chỉ còn **{t28['tay_tu_clean_cat_of_16']}/16** (1/4, duy nhất *Tây Bắc*). "
        f"Có đúng **{t28['nhi_ngu_giao_gia_2027_count']} lần** *Nhị Ngũ giao gia* (tháng tiết khí 3, 9, 12).",
        f"- **Vì sao không nên hoang mang khi hướng hợp dính cờ:** Qua trọn chu kỳ Đại Tam Nguyên **{pt180['total_years']} năm ({pt180_y0}–{pt180_y1}, "
        f"{_vn_int(pt180_charts)} đồ bàn tháng)** lẫn chu kỳ con {t29['cycle_len_lcm_9_12']} năm ({t29['years']}), mọi năm và tháng đều có "
        f"từ **{t29['min_flagged_of_8']}/8 đến {t29['max_flagged_of_8']}/8** hướng mang cờ cảnh báo "
        f"(trung bình **{str(round(t29['mean_flagged_of_8'], 2)).replace('.', ',')}/8 = {_vn_pct(t29['mean_flagged_pct'])}**, "
        f"**{pt180_clean}/{_vn_int(pt180_charts)}** đồ bàn sạch cả 8/8 hướng; riêng hướng **{pt180_top['phuong_vi']} ({pt180_top['quai']})** chịu cờ nhiều nhất: **{_vn_int(pt180_top['dirty_charts'])}/{_vn_int(pt180_charts)} = {_vn_pct(pt180_top['dirty_pct'])}**). "
        f"Cả **{pt180_nn_years}/{pt180['total_years']}** năm đều có {pt180_nn_min}–{pt180_nn_max} lần *Nhị Ngũ giao gia* — chỉ nên xem là gợi ý giữ gọn gàng, sạch thoáng và giảm ồn.",
        "",
        "### 7.3. Thần Số Học năm 2027 (Số Chủ 11/2) & phân bố nền 1900–2050",
        "",
        f"- **Năm thế giới 2027 (2 + 0 + 2 + 7 = 11):** Nếu giữ Số Chủ 11/22/33 ở bước cuối năm cá nhân, có "
        f"**{ts27['hidden_master_count_366']}/{ts27['n_month_day_combos']} ({_vn_pct(ts27['hidden_master_pct_366'])})** "
        f"tổ hợp ngày–tháng sinh (gồm {ts27_bd['11']} ngày 11, {ts27_bd['22']} ngày 22, {ts27_bd['33']} ngày 33) đạt Số Chủ thay vì số đơn "
        f"(trên thế kỷ 1900–1999: {_vn_int(ts27['century_1900_1999_hidden_master_count'])}/{_vn_int(ts27['century_1900_1999_n'])} = "
        f"{_vn_pct(ts27['century_1900_1999_hidden_master_pct'])}).",
        f"- **Đối sánh 3 công thức Đường Đời trên {_vn_int(d12['n_days'])} ngày ({d12['range']}):** "
        f"số đơn 1..9 **lệch {t30['diff_single_digit_mod9_count']}/{_vn_int(d12['n_days'])} (0,00%)** do đồng dư mô-đun 9; "
        f"toàn bộ **{_vn_pct(t30['diff_any_pct'])}** khác biệt giữa chuẩn *Decoz cách A* và 2 cách tính tắt đều do Số Chủ 11/22/33 "
        f"(cộng ngang đổi 6 thành 33 ở {_vn_int(t30['decoz_vs_digit_string_top_pairs']['6 vs 33'])} ngày so với "
        f"{t30['decoz_vs_digit_string_top_pairs']['33 vs 6']} ngày chiều ngược lại).",
        f"- **Chống ảo giác hiếm-giả:** *Bài học kèm* (13/14/16/19) theo *Decoz cách A* xuất hiện ở "
        f"**{_vn_pct(t30['karmic_decoz_any_pct'])}** ({_vn_int(t30['karmic_decoz_any_count'])}/{_vn_int(d12['n_days'])}) ngày sinh; "
        f"*Thử thách chính* số 1 chiếm **{_vn_pct(c3['1']['pct'])}**, nhóm 0/1/2 chiếm **{_vn_pct(c3_012_pct)}**, còn số 8 chỉ **{_vn_pct(c3['8']['pct'])}**.",
        "",
    ])
    return lines


def _build_full_year_2027_part8_section() -> list[str]:
    d13 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-13.json").read_text(encoding="utf-8"))
    t32 = d13["tn32_lunar_year_2027"]
    t33 = d13["tn33_xong_dat_3600"]
    fc = t32["flag_counts"]
    br = t33["audit_base_rates"]
    lines = [
        "## Phần 8 — Toàn Cảnh 12 Tháng Âm Lịch Đinh Mùi 2027 (354 Ngày) & Đối Xứng 12 Con Giáp",
        "",
        "### 8.1. Lịch tóm tắt trọn năm âm lịch Đinh Mùi 2027 (không tháng nhuận)",
        "",
        f"Năm âm lịch **Đinh Mùi 2027** kéo dài từ **{t32['start_date']}** đến **{t32['end_date']}** "
        f"(29 Chạp, tháng Chạp thiếu 29 ngày; Tết Mậu Thân 2028 rơi vào **{t32['next_tet_2028']}**): "
        f"đúng **{t32['n_days']} ngày**, **{t32['n_months_30']} tháng đủ (30 ngày)**, "
        f"**{t32['n_months_29']} tháng thiếu (29 ngày)** và **{t32['n_leap_months']} tháng nhuận**. "
        f"Toàn năm có **{t32['hoang_dao_total']}/{t32['n_days']} ({_vn_pct(t32['hoang_dao_pct'])})** ngày Hoàng Đạo, "
        f"**{t32['flagged_any_total']}/{t32['n_days']} ({_vn_pct(t32['flagged_any_pct'])})** ngày có cờ kỵ "
        f"(Tam Nương {fc['Tam Nương']}, Nguyệt Kỵ {fc['Nguyệt Kỵ']}, Nguyệt Phá {fc['Nguyệt Phá']}, "
        f"Dương Công Kỵ Nhật {fc['Dương Công Kỵ Nhật']}), và **{t32['clean_hoang_dao_total']}/{t32['n_days']} "
        f"({_vn_pct(t32['clean_hoang_dao_pct'])})** ngày **Hoàng Đạo sạch cờ** "
        f"({t32['clean_hoang_dao_score_pos']} ngày có điểm tổng dương):",
        "",
        "| Tháng ÂL | Loại | Ngày | Dương lịch | Hoàng Đạo | Có cờ kỵ | Hoàng Đạo sạch cờ | Ngày sạch nổi bật |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for m in t32["months"]:
        lines.append(
            f"| Tháng {m['month']} | {m['kind']} | {m['n_days']} | {m['start_date']} → {m['end_date']} | "
            f"{m['hoang_dao']} | {m['flagged_any']} | {m['clean_hoang_dao']} | "
            f"{m['best_clean_day']} ({m['best_clean_score']} điểm) |"
        )
    lines.extend([
        "",
        "> *Ghi chú thang điểm:* cột **Ngày sạch nổi bật** ở Bảng 8.1 chấm theo **thang nền ngày sạch** "
        "(tối đa **3 điểm**, chưa cộng điểm riêng theo mục đích); còn ở Phần 2–3, ngày `2027-02-24` đạt "
        "**5 điểm** vì đã cộng thêm tiêu chí phù hợp từng việc (Xuất hành / Khai trương / Mở hàng).",
    ])

    lines.extend([
        "",
        "### 8.2. Đối xứng tuyệt đối 12 con giáp trên 3.600 cặp xông đất năm 2027",
        "",
        f"Trên toàn bộ **{_vn_int(br['total_pairs'])}** cặp Hoa Giáp (chủ × khách), có "
        f"**{_vn_int(br['no_clash']['hit_count'])} ({_vn_pct(br['no_clash']['pct'])})** cặp sạch xung. "
        f"Điểm trung bình của **mọi 12/12 con giáp gia chủ đều bằng đúng "
        f"{str(t33['branch_mean_score_min']).replace('.', ',')}** — riêng tuổi **Mùi** (trùng chi năm 2027) "
        f"có **275/300 ({_vn_pct(t33['by_host_branch']['Mùi']['no_clash_pct'])})** khách sạch xung "
        f"(chỉ tránh 1 chi Sửu), trong khi 11 con giáp còn lại đều đúng **250/300 (83,33%)**:",
        "",
        "| Chi gia chủ | Sạch xung / 300 | Tỷ lệ sạch xung | Ưu tiên cao (>= 5 điểm) | Điểm trung bình |",
        "|---|---|---|---|---|",
    ])
    for chi, info in t33["by_host_branch"].items():
        lines.append(
            f"| {chi} | {info['no_clash_count']} | {_vn_pct(info['no_clash_pct'])} | "
            f"{info['score_ge5_count']} ({_vn_pct(info['score_ge5_pct'])}) | "
            f"{str(info['mean_score']).replace('.', ',')} |"
        )
    lines.append("")
    return lines


def _build_empirical_part9_section() -> list[str]:
    d14 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-14.json").read_text(encoding="utf-8"))
    d15 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-15.json").read_text(encoding="utf-8"))
    d16 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-16.json").read_text(encoding="utf-8"))
    t34 = d14["tn34_true_solar_2027"]
    t35 = d14["tn35_doi_gio_1943_1975"]
    t36 = d15["tn36_lap_xuan_51y"]
    t37 = d15["tn37_four_seasons_kepler"]
    t38 = d16["tn38_base_rates_151y"]
    t39 = d16["tn39_independence_tests"]
    cmp27 = t38["compare_2027_vs_151y"]

    def _vn_f(v: float, nd: int = 2) -> str:
        return f"{v:.{nd}f}".replace(".", ",")

    def _vn_signed(v: int) -> str:
        return f"+{v}" if v > 0 else str(v)

    lines = [
        "## Phần 9 — Giờ Mặt Trời Thật 6 Mốc Dịp Tết 2027, Đổi Giờ 1943–1975 & Nền Trạch Nhật 151 Năm",
        "",
        "### 9.1. Giờ Mặt Trời thật tại 6 mốc kinh độ Việt Nam năm 2027",
        "",
        f"Năm 2027 (**{_vn_int(t34['total_minutes'])} phút**), Phương trình thời gian dao động từ "
        f"**{_vn_f(t34['eot_repo_min'])} phút** ({t34['eot_repo_min_date']}) đến "
        f"**+{_vn_f(t34['eot_repo_max'])} phút** ({t34['eot_repo_max_date']}); riêng đúng ngày "
        f"**Lập Xuân 04/02/2027** là **{_vn_f(t34['eot_lap_xuan_2027_min'])} phút** và "
        f"**Mùng 1 Tết 06/02/2027** là **{_vn_f(t34['eot_tet_2027_min'])} phút**. "
        "Nhờ độ lệch âm đầu tháng 2, cả 6/6 mốc Việt Nam đều **giữ nguyên giờ Thìn** lúc giao Lập Xuân 2027:",
        "",
        "| Địa danh | Kinh độ (°E) | Biên độ cả năm (phút) | Đổi Chi giờ (%) | Lập Xuân 08:45:59 → Mặt Trời thật | Lệch Mùng 1 Tết |",
        "|---|---:|---:|---:|---|---:|",
    ]
    for s in t34["sites"]:
        lines.append(
            f"| {s['label']} | {_vn_f(s['longitude_e'])} | "
            f"{_vn_signed(s['total_offset_min_min'])}..{_vn_signed(s['total_offset_min_max'])} | "
            f"{_vn_pct(s['chi_hour_flip_pct'])} | {s['lap_xuan_2027_tst']} ({s['lap_xuan_2027_chi_tst']}) | "
            f"{_vn_signed(s['tet_2027_offset_min'])} phút |"
        )

    lines.extend([
        "",
        "### 9.2. Chu kỳ 51 kỳ Lập Xuân (2000–2050) & 4 mùa thiên văn Kepler",
        "",
        f"Trong **{t36['n_years']} năm (2000–2050)**, có **{t36['lap_xuan_before_tet_count']}/{t36['n_years']} "
        f"({_vn_pct(t36['lap_xuan_before_tet_pct'])})** năm Lập Xuân đến trước Tết, "
        f"**{t36['lap_xuan_same_day_tet_count']}/{t36['n_years']}** năm trùng đúng ngày Tết, và "
        f"**{t36['lap_xuan_after_tet_count']}/{t36['n_years']} ({_vn_pct(t36['lap_xuan_after_tet_pct'])})** "
        "năm đến sau Tết. Khi đổi sang Giờ Mặt Trời thật, **Điện Biên** lật Chi giờ Lập Xuân "
        f"**{next(x for x in t36['sites'] if x['key'] == 'dien_bien')['chi_flip_count']}/51 "
        f"({_vn_pct(next(x for x in t36['sites'] if x['key'] == 'dien_bien')['chi_flip_pct'])})** năm, "
        "còn **Đà Nẵng** là **0/51 (0,00%)**. Trên **50 chu kỳ mùa trọn (2000–2049)**, mùa Hạ dài "
        f"**{_vn_f(t37['seasons']['ha']['mean_days'], 4)} ngày** so với mùa Đông "
        f"**{_vn_f(t37['seasons']['dong']['mean_days'], 4)} ngày** "
        f"(chênh **+{_vn_f(t37['summer_minus_winter_days'], 4)} ngày**, tức "
        f"**+{_vn_pct(t37['summer_longer_than_winter_pct'])}**; năm nhiệt đới trung bình "
        f"**{_vn_f(t37['mean_tropical_year_days'], 4)} ngày**).",
        "",
        "### 9.3. Lưu ý đổi giờ lịch sử Việt Nam 1943–1975",
        "",
        f"Trên **{_vn_int(t35['n_days'])} ngày (1943–1975)**, đồng hồ pháp định miền Nam chạy sớm +1 hoặc +2 giờ "
        f"tới **{_vn_int(t35['nam']['affected_days'])} ngày ({_vn_pct(t35['nam']['affected_pct'])})** "
        f"(quên lùi làm lệch **{_vn_pct(t35['nam']['expected_chi_hour_flip_pct_if_ignored'])}** khung giờ), "
        f"miền Bắc **{_vn_int(t35['bac']['affected_days'])} ngày ({_vn_pct(t35['bac']['affected_pct'])})** "
        f"(lệch **{_vn_pct(t35['bac']['expected_chi_hour_flip_pct_if_ignored'])}** khung giờ). "
        f"Có **{_vn_int(t35['north_south_differ_days'])} ngày ({_vn_pct(t35['north_south_differ_pct'])})** "
        "hai miền dùng múi giờ khác nhau và "
        f"**{_vn_int(t35['nam']['tzdb_vs_book_differ_days'])} ngày ({_vn_pct(t35['nam']['tzdb_vs_book_differ_pct'])})** "
        "ở miền Nam sổ múi giờ quốc tế khác bảng sách cổ — vì vậy người sinh 1943–1975 cần chọn đúng tỉnh sinh Bắc hay Nam.",
        "",
        "### 9.4. Đối chiếu năm Đinh Mùi 2027 với nền Trạch Nhật 151 năm (55.152 ngày)",
        "",
        f"Quét trọn **1900–2050 ({_vn_int(t38['n_days'])} ngày)** cho thấy năm Đinh Mùi 2027 hoàn toàn bình thường, "
        "không hề hiếm ngày lành: Hoàng Đạo "
        f"**{_vn_pct(t38['hoang_dao_pct'])}** vs 2027 **{_vn_pct(cmp27['hoang_dao_2027_pct'])}** "
        f"(z = +{_vn_f(cmp27['hoang_dao_z'], 3)}), có cờ kỵ "
        f"**{_vn_pct(t38['flagged_any_pct'])}** vs 2027 **{_vn_pct(cmp27['flagged_2027_pct'])}** "
        f"(z = {_vn_f(cmp27['flagged_z'], 3)}), Hoàng Đạo sạch cờ "
        f"**{_vn_pct(t38['clean_hoang_dao_pct'])}** vs 2027 **{_vn_pct(cmp27['clean_hd_2027_pct'])}** "
        f"(z = {_vn_f(cmp27['clean_hd_z'], 3)}). Điểm tổng hợp trung bình 151 năm là "
        f"**{_vn_f(t38['summary_score_mean'], 4)}** và nhãn *Thuận lợi (tham khảo)* chỉ chiếm "
        f"**{_vn_pct(round(100.0 * t38['summary_label_counts']['Thuận lợi (tham khảo)'] / t38['n_days'], 2))}**. "
        "Ba vòng lịch độc lập rõ rệt: Hoàng Đạo với cờ kỵ "
        f"(χ² = {_vn_f(t39['hoang_dao_vs_flagged_ky']['chi2_df1'], 3)}, có cờ "
        f"{_vn_pct(t39['hoang_dao_vs_flagged_ky']['flagged_rate_on_hoang_dao_pct'])} vs "
        f"{_vn_pct(t39['hoang_dao_vs_flagged_ky']['flagged_rate_on_hac_dao_pct'])}), "
        f"với 28 Tú (χ² = {_vn_f(t39['hoang_dao_vs_28tu_cat']['chi2_df1'], 3)}) và "
        f"với 12 Trực (χ² = {_vn_f(t39['hoang_dao_vs_12_truc']['chi2_df11'], 2)}) — "
        "riêng hai vòng 28 Tú và 12 Trực lệch pha tuần hoàn đều so với Hoàng Đạo (mod 12 và mod 28).",
        "",
    ])
    return lines


def _build_empirical_part10_section() -> list[str]:
    d17 = json.loads((ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-17.json").read_text(encoding="utf-8"))
    p27 = d17["tn40_purposes_2027"]
    p10 = d17["tn40_purposes_10y"]
    d60 = d17["tn41_directions_60d"]
    d27 = d17["tn41_directions_2027"]

    def _vn_f(v: float, nd: int = 2) -> str:
        return f"{v:.{nd}f}".replace(".", ",")

    all_8_dirs = (
        "Chính Bắc", "Đông Bắc", "Chính Đông", "Đông Nam",
        "Chính Nam", "Tây Nam", "Chính Tây", "Tây Bắc",
    )
    hy_missing = [d for d in all_8_dirs if d not in d27["hy_than_counts"]]
    tai_missing = [d for d in all_8_dirs if d not in d27["tai_than_counts"]]
    hy_n_dirs = len(d27["hy_than_counts"])
    tai_n_dirs = len(d27["tai_than_counts"])

    lines = [
        "## Phần 10 — Tỷ Lệ Nền 3 Mục Đích Tết & Bất Đối Xứng 8 Hướng Hỷ – Tài – Hạc",
        "",
        "### 10.1. Phân tầng 3 mục đích dịp Tết (năm Đinh Mùi 2027 & nền 10 năm 2020–2029)",
        "",
        f"Đo toàn bộ **{_vn_int(p27['n_days'])} ngày âm lịch năm 2027** và **{_vn_int(p10['n_days'])} ngày dương lịch (2020–2029)** "
        "cho thấy nhãn *Nên cân nhắc / ưu tiên gọn nhẹ* giữ tỷ lệ cố định "
        f"**{_vn_pct(p27['purposes']['xuat_hanh']['tier_pcts']['can_nhac'])}** (2027) và "
        f"**{_vn_pct(p10['purposes']['xuat_hanh']['tier_pcts']['can_nhac'])}** (10 năm) do cùng dùng tập cờ kỵ nền. "
        f"Cả 3 mục đích đồng thuận cùng phân tầng ở **{_vn_int(p27['tier_agree_all3_count'])}/{_vn_int(p27['n_days'])} ngày ({_vn_pct(p27['tier_agree_all3_pct'])})** "
        f"trong năm 2027 và **{_vn_int(p10['tier_agree_all3_count'])}/{_vn_int(p10['n_days'])} ngày ({_vn_pct(p10['tier_agree_all3_pct'])})** trong 10 năm "
        f"(riêng *Khai trương* và *Mở hàng* trùng **{_vn_pct(p27['tier_agree_khai_truong_mo_hang_pct'])}** / **{_vn_pct(p10['tier_agree_khai_truong_mo_hang_pct'])}**):",
        "",
        "| Mục đích | Rất thuận 2027 | Thuận 2027 | Bình hòa 2027 | Cân nhắc 2027 | Rất thuận 10 năm | Sạch cờ & Rất thuận (2027 / 10 năm) | Điểm TB (2027 / 10 năm) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key in ("xuat_hanh", "khai_truong", "mo_hang"):
        r27 = p27["purposes"][key]
        r10 = p10["purposes"][key]
        lines.append(
            f"| {r27['label_vi']} | "
            f"{r27['tier_counts']['rat_thuan']} ({_vn_pct(r27['tier_pcts']['rat_thuan'])}) | "
            f"{r27['tier_counts']['thuan']} ({_vn_pct(r27['tier_pcts']['thuan'])}) | "
            f"{r27['tier_counts']['binh_hoa']} ({_vn_pct(r27['tier_pcts']['binh_hoa'])}) | "
            f"{r27['tier_counts']['can_nhac']} ({_vn_pct(r27['tier_pcts']['can_nhac'])}) | "
            f"{_vn_pct(r10['tier_pcts']['rat_thuan'])} | "
            f"{_vn_pct(r27['clean_hd_rat_thuan_pct'])} / {_vn_pct(r10['clean_hd_rat_thuan_pct'])} | "
            f"{_vn_f(r27['score_mean'], 4)} / {_vn_f(r10['score_mean'], 4)} |"
        )

    lines.extend([
        "",
        "### 10.2. Bất đối xứng 8 hướng & đụng độ Hạc Thần với Hỷ – Tài Thần",
        "",
        "Theo bảng 10 Thiên Can truyền thống, **8 hướng không xuất hiện đều nhau**: "
        f"*Hỷ Thần* chỉ đi qua **{hy_n_dirs}/8 hướng** (quanh năm **0,00%** ở {', '.join(hy_missing)}), "
        f"còn *Tài Thần* đi qua **{tai_n_dirs}/8 hướng** (**0,00%** ở {', '.join(tai_missing)}). "
        "Lưu ý dị bản: *Hỷ Thần* theo *Hiệp Kỷ Biện Phương Thư*; *Tài Thần* dùng dị bản *Lịch Vạn Sự* Việt Nam "
        "(theo *Ngọc Hạp Ký* Hán, *Tài Thần* chỉ đi 5/8 hướng — Giáp/Ất Đông Bắc, Bính/Đinh Tây Nam, Mậu/Kỷ Chính Bắc, "
        "Canh/Tân Chính Đông, Nhâm/Quý Chính Nam — nên hướng Đông Bắc không phải 0%). "
        f"Vì vậy gia chủ mong xuất hành đúng hướng vắng trên bảng ngày nên ưu tiên xem thêm **Bát Trạch / Kỳ Môn** hoặc chọn giờ Hoàng Đạo sạch cờ. "
        f"Trong **{_vn_int(d60['n_days'])} ngày đầu xuân (từ 06/02/2027, đúng 1 vòng 60 Hoa Giáp)** và trọn **{_vn_int(d27['n_days'])} ngày năm 2027**, "
        f"*Hạc Thần* lên trời (không cản mặt đất) lần lượt **{d60['hac_in_heaven_days']}/{d60['n_days']} ngày ({_vn_pct(d60['hac_in_heaven_pct'])})** "
        f"và **{d27['hac_in_heaven_days']}/{d27['n_days']} ngày ({_vn_pct(d27['hac_in_heaven_pct'])})**; "
        f"khi xuống mặt đất, *Hạc Thần* trùng đúng hướng *Hỷ* hoặc *Tài Thần* **{d60['overlap_any_days']}/{d60['n_days']} ngày ({_vn_pct(d60['overlap_any_pct'])})** "
        f"và **{d27['overlap_any_days']}/{d27['n_days']} ngày ({_vn_pct(d27['overlap_any_pct'])})** — "
        f"mọi ngày đụng độ đều có ghi chú nhắc riêng ({d60['overlap_note_present_days']}/{d60['overlap_any_days']} và {d27['overlap_note_present_days']}/{d27['overlap_any_days']} ngày = **100,00%**):",
        "",
        "| Hướng | Hỷ Thần (60 ngày / 2027) | Tài Thần (60 ngày / 2027) | Hạc Thần (60 ngày / 2027) |",
        "|---|---:|---:|---:|",
    ])
    for dname in all_8_dirs:
        lines.append(
            f"| {dname} | "
            f"{d60['hy_than_counts'].get(dname, 0)} / {d27['hy_than_counts'].get(dname, 0)} | "
            f"{d60['tai_than_counts'].get(dname, 0)} / {d27['tai_than_counts'].get(dname, 0)} | "
            f"{d60['hac_than_counts'].get(dname, 0)} / {d27['hac_than_counts'].get(dname, 0)} |"
        )
    lines.extend([
        f"| Tại Thiên (lên trời) | 0 / 0 | 0 / 0 | {d60['hac_in_heaven_days']} / {d27['hac_in_heaven_days']} |",
        "",
        f"> *Lưu ý thực hành:* Trong năm 2027 có **{d27['overlap_hy_days']} ngày ({_vn_pct(d27['overlap_hy_pct'])})** *Hạc* trùng *Hỷ*, "
        f"**{d27['overlap_tai_days']} ngày ({_vn_pct(d27['overlap_tai_pct'])})** *Hạc* trùng *Tài*, và "
        f"**{d27['overlap_both_same_days']} ngày** trùng cả hai cùng lúc ({d60['overlap_both_same_days']} ngày trong 60 ngày đầu xuân). "
        "Khi gặp ngày này, nên né đi đúng hướng *Hạc* nếu có lựa chọn khác, không cần hoảng sợ vì tỷ lệ xảy ra tự nhiên là gần 1/4 số ngày.",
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
    full_parts.extend(_build_2027_empirical_part7_section())
    full_parts.extend(_build_full_year_2027_part8_section())
    full_parts.extend(_build_empirical_part9_section())
    full_parts.extend(_build_empirical_part10_section())
    if appendix:
        full_parts.extend([appendix, ""])
    content = "\n".join(full_parts).strip() + "\n"
    OUT_MD.write_text(content, encoding="utf-8")
    byte_size = len(content.encode("utf-8"))

    manifest = json.loads(OUT_MANIFEST.read_text(encoding="utf-8"))
    manifest["bytes_utf8"] = byte_size
    manifest["bookflow_stage"] = (
        "6/6 (Cẩm nang 30 ngày Giêng 2027 + 60/60 tuổi xông đất + 8 Cung Phi + Phần 6 Kỳ Môn & Dạ Tý + Phần 7 Lập Xuân/Phi Tinh/Thần Số + Phần 8 Toàn cảnh 354 ngày + Phần 9 Giờ Mặt Trời thật/Đổi giờ 1943–1975/Nền 151 năm + Phần 10 Tỷ lệ nền 3 mục đích & Hỷ-Tài-Hạc + PDF v1.0 A4)"
    )
    manifest["published_pdf"] = "data/published/trach-nhat-xong-dat-tet-2027-v1.0.pdf"
    OUT_MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    _build_pdf(content)
    print(f"OK Tet 2027 content.md={byte_size} B, PDF={OUT_PDF.stat().st_size} B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
