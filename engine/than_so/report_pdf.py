"""Báo cáo PDF lá số Thần Số Học Pythagoras.

PDF = artifact chính thức.
Ưu tiên WeasyPrint (HTML layout); fallback fpdf2 + DejaVu nếu WeasyPrint lỗi.
"""
from __future__ import annotations

import re
from datetime import datetime
from io import BytesIO
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from .cast import cast_than_so
from .public_clean import sanitize_than_so_text

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
FONT_REG = FONT_DIR / "DejaVuSans.ttf"
FONT_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"


class ThanSoPDF(FPDF):
    def footer(self):  # noqa: N802
        self.set_y(-12)
        self.set_font("DejaVu", size=8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, f"Thần Số Pythagoras · {self.page_no()}/{{nb}}", align="C")


def _safe(text: str) -> str:
    return sanitize_than_so_text((text or "").replace("\u00a0", " ")).strip()


def _p(pdf: ThanSoPDF, text: str, size: int = 10, bold: bool = False, align: str = "L") -> None:
    pdf.set_x(pdf.l_margin)
    pdf.set_font("DejaVu", "B" if bold else "", size)
    pdf.multi_cell(
        pdf.epw,
        size * 0.55,
        _safe(text),
        align=align,
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )


def generate_than_so_pdf(
    name: str,
    birth_date: str,
    current_name: str | None = None,
    name_order: str = "vn",
    target_year: int | None = None,
) -> bytes:
    """Trả PDF bytes — ưu tiên WeasyPrint, fallback fpdf2."""
    chart = cast_than_so(
        name=name,
        birth_date=birth_date,
        current_name=current_name,
        name_order=name_order,
        target_year=target_year or datetime.now().year,
        include_chaldean=True,
        include_dong_phuong=False,
    )
    try:
        from .report_html import chart_to_html, render_html_pdf

        return render_html_pdf(chart_to_html(chart))
    except Exception:
        return _generate_than_so_pdf_fpdf(chart)


def generate_compatibility_pdf(report: dict) -> bytes:
    """PDF báo cáo tương hợp — WeasyPrint ưu tiên, fpdf2 fallback."""
    try:
        from .report_html import compatibility_to_html, render_html_pdf

        return render_html_pdf(compatibility_to_html(report))
    except Exception:
        return _generate_compatibility_pdf_fpdf(report)


def _generate_compatibility_pdf_fpdf(report: dict) -> bytes:
    from .report_html import build_compat_sections

    s = build_compat_sections(report)
    pdf = ThanSoPDF(format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_font("DejaVu", "", str(FONT_REG))
    pdf.add_font("DejaVu", "B", str(FONT_BOLD))
    pdf.set_margins(18, 16, 18)
    pdf.add_page()
    _p(pdf, f"Tương hợp: {s['na']} × {s['nb']}", size=15, bold=True, align="C")
    _p(pdf, f"{s['bda']} · {s['bdb']} · loại: {s['rel_vi']}", size=9, align="C")
    pdf.ln(2)
    _p(pdf, s["paradigm_note"], size=8)
    _p(pdf, s["disclaimer"], size=8)
    _p(pdf, f"{s['percent']}/100 — {s['label_vi']}", size=12, bold=True)
    _p(pdf, s["overall_read"], size=9)
    if s["base_rate_note"]:
        _p(pdf, s["base_rate_note"], size=8)
    _p(pdf, f"Chỗ lệch: {s['overall_gap']}", size=8)
    _p(pdf, f"Việc nhỏ: {s['overall_improve']}", size=8)

    pdf.ln(2)
    _p(pdf, f"I. Đối chiếu song song {s['na']} và {s['nb']}", size=11, bold=True)
    for lbl, va, vb, df, st in s["compare_rows"]:
        _p(pdf, f"{lbl}: {va} | {vb} (lệch {df}) — {st}", size=8)

    pdf.ln(2)
    _p(pdf, "II. Bốn lớp chính", size=11, bold=True)
    for c in s["aspect_cards"]:
        pdf.ln(1)
        _p(pdf, c["title"], size=9, bold=True)
        _p(pdf, f"Đọc: {c['read']}", size=8)
        _p(pdf, f"Chỗ lệch: {c['gap']}", size=8)
        _p(pdf, f"Việc nhỏ: {c['improve']}", size=8)

    pdf.ln(2)
    _p(pdf, "III. Tương tác chéo giữa hai hồ sơ", size=11, bold=True)
    for c in s["cross_cards"]:
        _p(pdf, c["title"], size=9, bold=True)
        _p(pdf, c["read"], size=8)
        _p(pdf, f"Việc nhỏ: {c['improve']}", size=8)

    pdf.ln(2)
    _p(pdf, f"IV. {s['comp_title']}", size=11, bold=True)
    _p(pdf, s["comp_read"], size=8)
    if s["comp_gap"]:
        _p(pdf, f"Chỗ lệch: {s['comp_gap']}", size=8)
    if s["comp_practice"]:
        _p(pdf, f"Việc nhỏ: {s['comp_practice']}", size=8)

    pdf.ln(2)
    _p(pdf, f"V. Nhịp năm {s['yr']}", size=11, bold=True)
    _p(pdf, s["py_read"], size=8)
    for ln in s["py_lines"]:
        _p(pdf, f"• {ln}", size=8)
    _p(pdf, f"Việc nhỏ: {s['py_improve']}", size=8)

    pdf.ln(2)
    _p(pdf, f"VI. Rà nhịp hàng tuần ({s['rel_vi']})", size=11, bold=True)
    for ln in s["checkins"]:
        _p(pdf, f"• {ln}", size=8)

    buf = BytesIO()
    pdf.output(buf)
    return buf.getvalue()


def _generate_than_so_pdf_fpdf(chart: dict) -> bytes:
    """Fallback fpdf2 — đồng bộ dữ liệu cá nhân hóa với bản HTML/WeasyPrint."""
    from .report_html import build_chart_sections

    s = build_chart_sections(chart)
    pdf = ThanSoPDF(format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=16)
    pdf.add_font("DejaVu", "", str(FONT_REG))
    pdf.add_font("DejaVu", "B", str(FONT_BOLD))
    pdf.set_margins(18, 16, 18)
    pdf.add_page()

    _p(pdf, f"Lá số Thần Số Học — {s['name_raw']}", size=16, bold=True, align="C")
    _p(pdf, f"Sinh {s['birth_date']} · Chuẩn hoá {s['name_norm']} · Mốc năm {s['target_year']}", size=9, align="C")
    pdf.ln(2)
    _p(pdf, s["sig_line"], size=9)
    _p(pdf, s["disclaimer"], size=8)

    pdf.ln(3)
    _p(pdf, "I. Bảng số gốc & công thức", size=12, bold=True)
    for lbl, val, fm, arch in s["core_rows"]:
        _p(pdf, f"{lbl}: {val} ({fm}) — {arch}", size=9)

    pdf.ln(2)
    _p(pdf, "II. Tên khai sinh, tần suất & cầu nối", size=12, bold=True)
    for ln in s["name_part_lines"]:
        _p(pdf, f"• {ln}", size=8)
    _p(pdf, "Dấu * là nguyên âm tính cho Linh Hồn; chữ còn lại là phụ âm tính cho Nhân Cách.", size=7)
    _p(pdf, s["letter_markers"], size=8)
    _p(pdf, s["ext_summary"], size=9)
    _p(pdf, " · ".join(f"{lbl}:{cnt}({tag})" for lbl, cnt, tag in s["freq_cells"]), size=8)
    _p(pdf, s["inc_note"], size=8)
    _p(pdf, s["plane_line"], size=8)
    for ln in s["bridge_lines"]:
        _p(pdf, f"• {ln}", size=8)

    pdf.add_page()
    _p(pdf, "III. Đối chiếu 6 trục cốt lõi", size=12, bold=True)
    for b in s["core_blocks"]:
        pdf.ln(1)
        _p(pdf, b["title"], size=10, bold=True)
        _p(pdf, f"Đọc: {b['read']}", size=8)
        _p(pdf, f"Chỗ lệch: {b['gap']}", size=8)
        _p(pdf, f"Việc nhỏ: {b['improve']}", size=8)

    pdf.ln(2)
    _p(pdf, "IV. Lớp đọc phụ trợ", size=11, bold=True)
    for ln in s["layers_lines"]:
        _p(pdf, f"• {ln}", size=8)

    pdf.ln(2)
    _p(pdf, f"V. Nhịp năm {s['target_year']}, đỉnh vận & thử thách", size=11, bold=True)
    _p(pdf, s["now_line"], size=8)
    for ln in s["pin_lines"]:
        _p(pdf, f"• {ln}", size=8)
    for ln in s["ch_lines"]:
        _p(pdf, f"• {ln}", size=8)
    for ag, ph, mn, sp, es in s["transit_rows"]:
        _p(pdf, f"Tuổi {ag}: Thân {ph} · Trí {mn} · Tâm {sp} → {es}", size=8)
    _p(pdf, "9 năm tới: " + " | ".join(s["year_items"]), size=8)
    _p(pdf, "21 ngày tới: " + " | ".join(s["day_items"]), size=8)

    pdf.ln(2)
    _p(pdf, "VI. Đối soát phép tính", size=11, bold=True)
    _p(pdf, s["lp_audit"], size=8)
    if s["ex_audit_line"]:
        _p(pdf, s["ex_audit_line"], size=8)

    pdf.ln(3)
    pdf.set_text_color(100, 100, 100)
    _p(pdf, f"{s['name_raw']} · {s['birth_date']} · xuất {datetime.now().strftime('%Y-%m-%d')}", size=8)

    buf = BytesIO()
    pdf.output(buf)
    return buf.getvalue()


def safe_filename(name: str, birth_date: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", name.strip())[:40].strip("_") or "chart"
    return f"ThanSo_{slug}_{birth_date}.pdf"


def safe_compat_filename(name_a: str, name_b: str) -> str:
    a = re.sub(r"[^A-Za-z0-9]+", "_", name_a.strip())[:20].strip("_") or "A"
    b = re.sub(r"[^A-Za-z0-9]+", "_", name_b.strip())[:20].strip("_") or "B"
    return f"ThanSo_Compat_{a}_x_{b}.pdf"
