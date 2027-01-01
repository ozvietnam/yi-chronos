#!/usr/bin/env python3
"""Xuất bản Hồ sơ Phương pháp & Thực chứng chống Barnum cho gói
*Florence Campbell (1931) — Your Days Are Numbered* sau mốc mở khóa
phạm vi công cộng Hoa Kỳ `2027-01-01T00:00:00Z`.

Nguyên tắc trung thực học thuật:
- Chỉ chạy sau khi `scripts/check_campbell_1931_gate.py` trả `status == "allowed"`
  (tuyệt đối KHÔNG truyền `--as-of` giả lập).
- Vì kho chưa lưu bản quét gốc ấn bản in `1931`, tài liệu `v1.0` này là
  **hồ sơ phương pháp + thực chứng tỷ lệ nền tiếng Việt** (Chuyên khảo 81–83 & 85),
  **KHÔNG** bịa trích dẫn nguyên văn từ sách gốc năm `1931`.

Chạy:
    PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. .venv/bin/python3 scripts/publish_campbell_1931_dossier_pdf.py
"""
from __future__ import annotations

import html
from pathlib import Path

from scripts.check_campbell_1931_gate import evaluate_campbell_gate
from scripts.tu_vi_lab import (
    kiem_dinh_bang_tan_suat_1_9 as m81,
    kiem_dinh_ho_viet_nam_1_9 as m82,
    kiem_dinh_ten_dem_viet_nam_1_9 as m83,
    kiem_dinh_ten_viet_day_du_1_9 as m85,
)

ROOT = Path(__file__).resolve().parents[1]

REL_PDF = "data/published/campbell-1931-inclusion-tham-chieu-viet-v1.0.pdf"

CSS = """
@page {
  size: A4;
  margin: 1.35cm 1.15cm 1.3cm 1.15cm;
  @top-left {
    content: "Hồ Sơ Phương Pháp Bảng Bao Hàm (Campbell 1931)";
    font-family: "Be Vietnam Pro", sans-serif;
    font-size: 6.9pt;
    color: #9a7b3a;
    white-space: nowrap;
    vertical-align: bottom;
    border-bottom: 0.5pt solid #e5d8bc;
    padding-bottom: 3pt;
    margin-bottom: 6pt;
  }
  @top-center {
    content: "";
    border-bottom: 0.5pt solid #e5d8bc;
    padding-bottom: 3pt;
    margin-bottom: 6pt;
  }
  @top-right {
    content: "Mở khóa PD 01/01/2027 · Chống Barnum · Zero-PII";
    font-family: "Be Vietnam Pro", sans-serif;
    font-size: 6.9pt;
    color: #8a7e67;
    white-space: nowrap;
    vertical-align: bottom;
    border-bottom: 0.5pt solid #e5d8bc;
    padding-bottom: 3pt;
    margin-bottom: 6pt;
  }
  @bottom-center {
    content: counter(page);
    font-family: "Be Vietnam Pro", sans-serif;
    font-size: 8.2pt;
    color: #806000;
  }
}
@page :first {
  margin: 1.15cm;
  @top-left { content: none; border: none; }
  @top-center { content: none; border: none; }
  @top-right { content: none; border: none; }
  @bottom-center { content: none; }
}
*, *::before, *::after { box-sizing: border-box; }
html, body { margin: 0; padding: 0; width: 100%; }
body {
  font-family: "Be Vietnam Pro", "Arial", sans-serif;
  color: #26221c;
  font-size: 8.6pt;
  line-height: 1.46;
  text-align: left;
}
code {
  font-family: "Be Vietnam Pro", "Arial", sans-serif;
  background: #f4efe6;
  padding: 0.5pt 2.6pt;
  border-radius: 2pt;
  font-size: 7.8pt;
  color: #4a391e;
}
.arrow-sym { font-family: "Arial", sans-serif; font-style: normal; }
.cover {
  border: 2.2pt solid #8b2500;
  padding: 0.55cm;
  height: 26.2cm;
  box-sizing: border-box;
  background: linear-gradient(180deg, #fffdf7 0%, #fbf5e6 100%);
  page-break-after: always;
}
.cover-inner {
  border: 0.8pt solid #d4a348;
  padding: 1.9cm 1.4cm 1.4cm;
  height: 100%;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  text-align: center;
}
.cover-kicker { font-size: 8.4pt; letter-spacing: 0.14em; text-transform: uppercase; color: #806000; font-weight: 700; }
.cover-badge {
  display: inline-block;
  border: 0.9pt solid #2a6f5b;
  background: #edf7f2;
  color: #1f5444;
  padding: 4pt 11pt;
  border-radius: 3pt;
  font-size: 8.3pt;
  font-weight: 700;
  margin: 0.5cm auto 0.2cm;
}
.cover-title { font-size: 22.5pt; line-height: 1.24; font-weight: 700; color: #2b1d11; margin: 0.3cm 0; }
.cover-rule { width: 5.5cm; height: 2pt; background: #8b2500; margin: 0.4cm auto 0.55cm; }
.cover-sub { font-size: 10.6pt; line-height: 1.5; color: #5b492c; margin: 0 auto 0.6cm; max-width: 14.5cm; }
.cover-pills { display: flex; justify-content: center; gap: 0.35cm; flex-wrap: wrap; margin: 0.4cm 0; }
.cover-pill { border: 0.8pt solid #c99a3e; background: #fff9e8; color: #5c4314; border-radius: 3pt; padding: 5pt 10pt; font-size: 8.2pt; font-weight: 600; }
.cover-warn {
  border-top: 0.8pt solid #d9c89a;
  padding-top: 0.5cm;
  font-size: 8.1pt;
  color: #5a4a2a;
  line-height: 1.55;
  text-align: left;
}
.cover-foot { font-size: 8.1pt; color: #7c6a4a; }
h1.sec { color: #8b2500; font-size: 13.8pt; border-bottom: 1.8pt solid #8b2500; padding-bottom: 3pt; margin: 0 0 8pt; break-after: avoid; }
h1.brk { page-break-before: always; }
h2.sub { color: #806000; font-size: 10.4pt; border-bottom: 0.9pt solid #e0bd62; padding-bottom: 2pt; margin: 11pt 0 5pt; break-after: avoid; }
p { margin: 0 0 6pt; }
ul, ol { margin: 3pt 0 7pt 16pt; padding: 0; }
li { margin: 2.5pt 0; }
.note-box {
  border-left: 3pt solid #d4a348;
  background: #fff9e7;
  padding: 6.5pt 10pt;
  margin: 6pt 0 9pt;
  font-size: 8pt;
  color: #544324;
  break-inside: avoid;
}
.ok-box {
  border-left: 3pt solid #2a6f5b;
  background: #f1f8f4;
  padding: 6.5pt 10pt;
  margin: 6pt 0 9pt;
  font-size: 8pt;
  color: #214e3f;
  break-inside: avoid;
}
table.tbl { width: 100%; border-collapse: collapse; margin: 5pt 0 9pt; font-size: 6.95pt; table-layout: fixed; }
table.tbl thead { display: table-header-group; }
table.tbl tr { break-inside: avoid; }
table.tbl th { background: #f8edd0; color: #6b4e00; border: 0.6pt solid #d6c59d; padding: 2.8pt 3pt; text-align: left; font-weight: 700; overflow-wrap: break-word; }
table.tbl td { border: 0.5pt solid #ded3ba; padding: 2.5pt 3pt; vertical-align: top; overflow-wrap: break-word; }
table.tbl td.num, table.tbl th.num { text-align: right; }
table.tbl tr:nth-child(even) td { background: #fffdf7; }
.chart-box {
  border: 0.7pt solid #dfd1b2;
  background: #fffdf8;
  border-radius: 3pt;
  padding: 7pt 9pt;
  margin: 7pt 0 10pt;
  break-inside: avoid;
}
.chart-title { font-size: 8.8pt; font-weight: 700; color: #806000; margin: 0 0 4pt; }
.legend { display: flex; gap: 12pt; font-size: 7.1pt; color: #4f4331; margin-top: 4pt; flex-wrap: wrap; align-items: center; }
.legend span { display: inline-flex; align-items: center; gap: 3.5pt; white-space: nowrap; }
.swatch { display: inline-block; width: 7.5pt; height: 7.5pt; border-radius: 1.5pt; flex-shrink: 0; }
.swatch-dash { display: inline-block; width: 12pt; height: 0; border-top: 1.4pt dashed #2a6f5b; flex-shrink: 0; }
.kpi-row { display: flex; gap: 7pt; margin: 6pt 0 9pt; }
.kpi { flex: 1; border: 0.7pt solid #d6c293; background: #fbf3df; border-radius: 3pt; padding: 5pt 6pt; text-align: center; }
.kpi-v { font-size: 13.8pt; font-weight: 700; color: #8b2500; }
.kpi-l { font-size: 6.9pt; color: #5e4b26; margin-top: 1pt; }
.colophon { margin-top: 12pt; border-top: 1pt solid #c9b583; padding-top: 7pt; font-size: 7.6pt; color: #5d4f37; break-inside: avoid; }
"""


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.lstrip().lower().startswith("data:"):
        import weasyprint

        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _fmt_pct(val: float, decimals: int = 2) -> str:
    return f"{val:.{decimals}f}".replace(".", ",") + "%"


def _svg_grouped_bars(
    series: list[tuple[str, str, list[float]]],
    *,
    max_pct: float = 40.0,
    ref_line: float | None = None,
    width: int = 516,
    height: int = 160,
) -> str:
    pad_l, pad_r, pad_t, pad_b = 34, 10, 14, 24
    pw = width - pad_l - pad_r
    ph = height - pad_t - pad_b
    n_groups = 9
    n_series = len(series)
    group_w = pw / n_groups
    bar_w = (group_w * 0.78) / n_series
    gap_l = group_w * 0.11

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {width} {height}">']
    for step in range(5):
        v = max_pct * step / 4.0
        y = pad_t + ph - (v / max_pct) * ph
        out.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{width - pad_r}" y2="{y:.1f}" stroke="#e7dcc4" stroke-width="0.6"/>')
        out.append(f'<text x="{pad_l - 4}" y="{y + 3:.1f}" text-anchor="end" font-family="Be Vietnam Pro, sans-serif" font-size="6.8" fill="#6b5d44">{v:.0f}%</text>')
    if ref_line is not None:
        yr = pad_t + ph - (ref_line / max_pct) * ph
        out.append(f'<line x1="{pad_l}" y1="{yr:.1f}" x2="{width - pad_r}" y2="{yr:.1f}" stroke="#2a6f5b" stroke-width="1.1" stroke-dasharray="4 3"/>')

    for g in range(n_groups):
        gx = pad_l + g * group_w + gap_l
        for s_idx, (_, color, vals) in enumerate(series):
            val = vals[g]
            bh = min(ph, max(0.8, (val / max_pct) * ph))
            bx = gx + s_idx * bar_w
            by = pad_t + ph - bh
            out.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w - 1.2:.1f}" height="{bh:.1f}" rx="1" fill="{color}"/>')
        cx = pad_l + g * group_w + group_w / 2.0
        out.append(f'<text x="{cx:.1f}" y="{height - 7}" text-anchor="middle" font-family="Be Vietnam Pro, sans-serif" font-size="8" font-weight="700" fill="#2e261c">{g + 1}</text>')

    out.append("</svg>")
    legend_parts = [
        f'<span><i class="swatch" style="background:{color};"></i>{html.escape(label)}</span>'
        for label, color, _ in series
    ]
    if ref_line is not None:
        legend_parts.append(
            f'<span><i class="swatch-dash"></i>Mốc đều 1/9 ({ref_line:.2f}%'.replace(".", ",") + ")</span>"
        )
    return "".join(out) + f'<div class="legend">{"".join(legend_parts)}</div>'


def _prob_row(label: str, probs: dict[str, float], extra: str = "") -> str:
    cells = "".join(f'<td class="num">{_fmt_pct(probs[str(d)] * 100.0)}</td>' for d in range(1, 10))
    return f"<tr><td><strong>{html.escape(label)}</strong></td>{cells}<td class='num'>{html.escape(extra)}</td></tr>"


def build_html(gate: dict) -> str:
    r81 = m81.build_baseline_report()
    r82 = m82.build_surname_report()
    r83 = m83.build_middle_name_report()
    r85 = m85.build_report()

    p_en = r81["profiles"]["english_lewand_2000"]["digit_probs"]
    p_vi = r81["profiles"]["vietnamese_repo_corpus"]["digit_probs"]
    p_az = r81["profiles"]["uniform_az_26"]["digit_probs"]
    p_ho_n = r82["surname_only"]["north"]["digit_probs"]
    p_van = r83["extremes"]["male_van_100"]["digit_probs"]
    p_thi = r83["extremes"]["female_thi_100"]["digit_probs"]

    c_van = r85["cohorts"]["nam_co_van"]
    c_thi = r85["cohorts"]["nu_co_thi"]
    c_nm = r85["cohorts"]["nam_khong_dem"]
    c_nu = r85["cohorts"]["nu_khong_dem"]

    svg_lang = _svg_grouped_bars(
        [
            ("Tiếng Anh (Lewand 2000)", "#446690", [p_en[str(d)] * 100 for d in range(1, 10)]),
            (f"Văn xuôi Việt ({r81['vi_corpus']['files_count']} tệp)", "#8b2500", [p_vi[str(d)] * 100 for d in range(1, 10)]),
            ("A–Z đều (26 chữ)", "#c89535", [p_az[str(d)] * 100 for d in range(1, 10)]),
        ],
        max_pct=25.0,
        ref_line=100.0 / 9.0,
    )
    svg_name = _svg_grouped_bars(
        [
            ("14 họ Bắc (riêng phần họ)", "#8b2500", [p_ho_n[str(d)] * 100 for d in range(1, 10)]),
            ("Cấu trúc họ + Văn (100%)", "#446690", [p_van[str(d)] * 100 for d in range(1, 10)]),
            ("Cấu trúc họ + Thị (100%)", "#c89535", [p_thi[str(d)] * 100 for d in range(1, 10)]),
        ],
        max_pct=40.0,
        ref_line=100.0 / 9.0,
    )
    svg_miss = _svg_grouped_bars(
        [
            ("Họ + Văn + Tên nam", "#8b2500", [c_van["p_missing_pct"][str(d)] for d in range(1, 10)]),
            ("Họ + Thị + Tên nữ", "#446690", [c_thi["p_missing_pct"][str(d)] for d in range(1, 10)]),
            ("Họ + Tên nam (0 đệm)", "#b58d3d", [c_nm["p_missing_pct"][str(d)] for d in range(1, 10)]),
        ],
        max_pct=80.0,
        ref_line=None,
    )

    n_files = r81["vi_corpus"]["files_count"]
    n_letters_fmt = f"{r81['vi_corpus']['measured_letters']:,}".replace(",", ".")
    as_of_str = html.escape(str(gate.get("as_of", "2027-01-01T00:00:00Z")))

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Hồ Sơ Phương Pháp Bảng Bao Hàm (Campbell 1931) &amp; Kiểm Định Tỷ Lệ Nền Tiếng Việt</title>
<style>{CSS}</style>
</head>
<body>

<section class="cover">
  <div class="cover-inner">
    <div>
      <div class="cover-kicker">Tủ Sách Tượng Số Đối Chiếu · Ấn Bản Mở Khóa Năm 2027</div>
      <div class="cover-badge">ĐÃ MỞ KHÓA PHẠM VI CÔNG CỘNG HOA KỲ · 01/01/2027 (UTC)</div>
      <h1 class="cover-title">Hồ Sơ Phương Pháp Bảng Bao Hàm<br>(Florence Campbell, 1931) &amp;<br>Kiểm Định Tỷ Lệ Nền Tiếng Việt</h1>
      <div class="cover-rule"></div>
      <p class="cover-sub">
        Tổng hợp khung phương pháp <em>Inclusion Table</em>, <em>Karmic Lessons</em> và <em>Hidden Passion</em>
        cùng bốn bộ đo lường toán học độc lập chống hiệu ứng tự gán đúng (<em>Barnum</em>) trên chữ cái tiếng Việt,
        14 họ phổ biến, tên đệm <em>Văn / Thị</em> và 1.120 tổ hợp họ tên mô phỏng.
      </p>
      <div class="cover-pills">
        <span class="cover-pill">Cổng UTC: allowed</span>
        <span class="cover-pill">{n_files} tệp · {n_letters_fmt} chữ Việt</span>
        <span class="cover-pill">14 họ phổ biến (89,1%)</span>
        <span class="cover-pill">1.120 tổ hợp tên mô phỏng</span>
      </div>
    </div>
    <div class="cover-warn">
      <strong>Cam kết trung thực nguồn tư liệu:</strong> Theo luật bản quyền Hoa Kỳ (95 năm kể từ 1931),
      <em>ấn bản gốc năm 1931</em> của <em>Your Days Are Numbered</em> bước vào phạm vi công cộng đúng
      <strong>2027-01-01T00:00:00Z</strong>. Vì kho lưu trữ hiện <strong>chưa chứa bản quét gốc năm 1931</strong>,
      ấn bản <strong>v1.0</strong> này chỉ trình bày <em>phương pháp công khai</em> và <em>kết quả thực chứng toán học</em>
      tự đo — tuyệt đối <strong>không</strong> tái tạo hay bịa đặt trích dẫn nguyên văn từ sách in chưa xác thực.
    </div>
    <div class="cover-foot">YI-Chronos · Viện Khảo Cứu Cổ Học &amp; Thực Chứng · 01/01/2027 · Zero-PII</div>
  </div>
</section>

<h1 class="sec">1. Hồ Sơ Chuyển Trạng Thái Bản Quyền (01/01/2027 UTC)</h1>
<div class="ok-box">
  <strong>Bằng chứng cổng kiểm tự động:</strong> Xác minh trực tiếp theo giờ UTC thật (không giả lập ngày) trả về
  trạng thái <strong>{html.escape(str(gate['status']))}</strong> · <code>unlocked = {gate['unlocked']}</code> ·
  <code>violations = {len(gate['violations'])}</code> tại thời điểm <strong>{as_of_str}</strong>
  (mốc mở khóa: <strong>2027-01-01T00:00:00Z</strong>, tức 07:00:00 giờ Việt Nam).
</div>
<h2 class="sub">1.1. Phạm vi pháp lý chính xác</h2>
<ul>
  <li><strong>Chỉ áp dụng cho ấn bản gốc năm 1931</strong> tại Hoa Kỳ (<em>Your Days Are Numbered: A Manual of Numerology for Everybody</em>, Florence Campbell, Ph.D.).</li>
  <li><strong>Không áp dụng</strong> cho mọi lời tựa mới, phụ lục, biên tập hoặc bản tái bản phát sinh sau năm 1931 còn hạn bảo hộ.</li>
  <li><strong>Tư liệu trong kho hiện tại:</strong> Chỉ có tóm tắt phương pháp và bốn bộ kiểm định toán học độc lập. Mọi trích dẫn nguyên văn tiếng Anh/bản dịch trọn quyển sẽ được nâng lên <strong>v2.0</strong> chỉ sau khi có bản quét gốc in năm 1931 để đối chiếu từng trang bản quyền.</li>
</ul>
<h2 class="sub">1.2. Quy tắc trình bày học thuật &amp; chống hiệu ứng Barnum</h2>
<p>
  Thần số học phương Tây được xếp trên kệ <strong>lịch sử tượng số đối chiếu</strong> (cùng <em>Balliett 1908</em>,
  <em>Westcott 1911</em> và <em>Cheiro 1897</em>). Khi hiển thị cho người đọc Việt Nam, mọi nhận xét từ Bảng Bao Hàm
  bắt buộc nêu kèm <strong>tỷ lệ nền ngôn ngữ</strong> (mục 3 và 4 dưới đây) để người đọc phân biệt rõ đâu là
  đặc điểm chính tả phổ quát của họ tên tiếng Việt, đâu là vùng có thể tự soi và rèn luyện thói quen cá nhân.
</p>

<h1 class="sec">2. Khung Phương Pháp Bảng Bao Hàm (Inclusion Table)</h1>
<p>
  Khác với các chỉ số rút gọn về một chữ số duy nhất, Bảng Bao Hàm giữ nguyên <strong>phân bố tần suất</strong> của cả chín
  chữ số <strong>1–9</strong> sau khi quy đổi chữ cái (không dấu, <code>Đ/đ</code> <span class="arrow-sym">→</span> <code>D</code>)
  theo bảng Pythagoras: <code>1=(A,J,S)</code>, <code>2=(B,K,T)</code>, <code>3=(C,L,U)</code>, <code>4=(D,M,V)</code>,
  <code>5=(E,N,W)</code>, <code>6=(F,O,X)</code>, <code>7=(G,P,Y)</code>, <code>8=(H,Q,Z)</code>, <code>9=(I,R)</code>.
</p>
<table class="tbl">
  <thead>
    <tr>
      <th style="width:23%;">Khái niệm phương pháp</th>
      <th style="width:24%;">Định nghĩa toán học</th>
      <th style="width:28%;">Cách đọc tôn trọng, xây dựng</th>
      <th style="width:25%;">Lưu ý sai lệch thường gặp</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Bảng Bao Hàm</strong><br><em>(Inclusion Table)</em></td>
      <td>Đếm số lần xuất hiện của từng chữ số <code>1..9</code> trên tổng số <code>L</code> chữ cái.</td>
      <td>Biểu đồ tự soi điểm mạnh sẵn có và thói quen cần rèn thêm.</td>
      <td>Không phải điểm số tốt/xấu hay phán định số phận.</td>
    </tr>
    <tr>
      <td><strong>Số thiếu</strong><br><em>(Karmic Lessons)</em></td>
      <td>Tập các chữ số <code>d</code> có tần suất bằng <code>0</code> trong tên.</td>
      <td>Kỹ năng ít gặp trong cấu trúc tên, gợi ý chủ động thực hành.</td>
      <td>Khác hoàn toàn <em>Karmic Debt</em> (13/14/16/19); 97,5%–100% tên Việt thiếu ≥ 1 số.</td>
    </tr>
    <tr>
      <td><strong>Số nổi trội</strong><br><em>(Hidden Passion)</em></td>
      <td>Chữ số đạt tần suất cực đại (chấp nhận hòa đỉnh nhiều số).</td>
      <td>Chủ đề năng lượng nổi bật lặp lại trong cách diễn đạt.</td>
      <td>Họ <em>Nguyễn</em> và đệm <em>Văn</em> đẩy số <code>5</code> áp đảo do chính tả.</td>
    </tr>
    <tr>
      <td><strong>Tự ngã tiềm thức</strong><br><em>(Subconscious Self)</em></td>
      <td><code>9 − |số thiếu|</code> (số lượng chữ số hiện diện khác nhau).</td>
      <td>Phạm vi đa dạng biểu đạt; tên ngắn vốn có ít mẫu chữ hơn.</td>
      <td>Không được đánh đồng tên ngắn với “nội lực mỏng”.</td>
    </tr>
  </tbody>
</table>

<div class="note-box">
  <strong>Phân biệt rõ với Karmic Debt (13 / 14 / 16 / 19):</strong> <em>Karmic Lessons</em> đếm chữ số <code>1–9</code>
  <strong>vắng mặt</strong> trong tên đầy đủ; còn <em>Karmic Debt</em> xuất phát từ tổng trung gian rút gọn
  (ngày sinh hoặc tổng chữ). Hai khái niệm độc lập về công thức lẫn ý nghĩa — không được gộp chung và không dùng giọng đe dọa.
</div>

<h1 class="sec brk">3. Thiên Lệch Ngôn Ngữ, Họ &amp; Tên Đệm (Chuyên Khảo 81–83)</h1>
<p>
  Chữ cái trong ngôn ngữ tự nhiên <strong>không phân bố đều</strong>. Ngay cả khi chọn ngẫu nhiên một bảng chữ cái
  26 ký tự đều (<code>uniform_az_26</code>), chữ số <code>9</code> chỉ có 2 chữ cái (<code>I, R = 7,69%</code>)
  trong khi các số <code>1–8</code> đều có 3 chữ cái (<code>11,54%</code>). Khi đo trên văn bản thực tế và họ tên Việt Nam,
  mức lệch tăng lên gấp nhiều lần.
</p>

<div class="chart-box">
  <div class="chart-title">Biểu đồ 1 · Phân bố chữ số 1–9: Tiếng Anh (Lewand 2000) vs Văn xuôi Việt ({n_files} tệp · {n_letters_fmt} chữ) vs A–Z đều</div>
  {svg_lang}
</div>

<div class="chart-box">
  <div class="chart-title">Biểu đồ 2 · Thiên lệch do 14 họ Bắc (89,1% dân số) và tên đệm truyền thống Văn / Thị</div>
  {svg_name}
</div>

<table class="tbl">
  <thead>
    <tr>
      <th style="width:21%;">Phân phối tham chiếu</th>
      <th class="num" style="width:6.8%;">1</th><th class="num" style="width:6.8%;">2</th><th class="num" style="width:6.8%;">3</th>
      <th class="num" style="width:6.8%;">4</th><th class="num" style="width:6.8%;">5</th><th class="num" style="width:6.8%;">6</th>
      <th class="num" style="width:6.8%;">7</th><th class="num" style="width:6.8%;">8</th><th class="num" style="width:6.8%;">9</th>
      <th class="num" style="width:17.8%;">TVD / N bác bỏ 1/9</th>
    </tr>
  </thead>
  <tbody>
    {_prob_row("A–Z đều (26 chữ)", p_az, f"{r81['profiles']['uniform_az_26']['tvd_vs_uniform_1_9']:.4f} / {r81['profiles']['uniform_az_26']['min_n_reject_uniform_1_9_alpha_05']}")}
    {_prob_row("Tiếng Anh (Lewand)", p_en, f"{r81['profiles']['english_lewand_2000']['tvd_vs_uniform_1_9']:.4f} / {r81['profiles']['english_lewand_2000']['min_n_reject_uniform_1_9_alpha_05']}")}
    {_prob_row("Văn xuôi Việt", p_vi, f"{r81['profiles']['vietnamese_repo_corpus']['tvd_vs_uniform_1_9']:.4f} / {r81['profiles']['vietnamese_repo_corpus']['min_n_reject_uniform_1_9_alpha_05']}")}
    {_prob_row("14 họ Bắc (chỉ họ)", p_ho_n, f"{r82['surname_only']['north']['tvd_vs_uniform_1_9']:.4f} / {r82['surname_only']['north']['min_n_reject_uniform_1_9_alpha_05']}")}
    {_prob_row("Họ + Văn (100%)", p_van, f"{r83['extremes']['male_van_100']['tvd_vs_uniform_1_9']:.4f} / {r83['extremes']['male_van_100']['min_n_reject_uniform_1_9_alpha_05']}")}
    {_prob_row("Họ + Thị (100%)", p_thi, f"{r83['extremes']['female_thi_100']['tvd_vs_uniform_1_9']:.4f} / {r83['extremes']['female_thi_100']['min_n_reject_uniform_1_9_alpha_05']}")}
  </tbody>
</table>

<ul>
  <li><strong>Chữ số 5 trong họ Nguyễn:</strong> Quy đổi <code>N-G-U-Y-E-N = [5, 7, 3, 7, 5, 5]</code> gồm đúng <strong>3 lần số 5</strong> và <strong>2 lần số 7</strong>. Vì riêng họ <em>Nguyễn</em> chiếm khoảng 38,4% dân số, chỉ cần xét phần họ đã đẩy <code>5</code> lên <strong>{_fmt_pct(p_ho_n['5']*100)}</strong> và <code>7</code> lên <strong>{_fmt_pct(p_ho_n['7']*100)}</strong>.</li>
  <li><strong>Đảo cực rời nhau giữa VĂN và THỊ:</strong> <code>VĂN = [4, 1, 5]</code> hoàn toàn rời với <code>THỊ = [2, 8, 9]</code> (giao bằng rỗng), tạo khoảng cách phân phối <strong>TVD = {r83['extremes']['van_vs_thi']['tvd']:.4f}</strong> (chỉ cần <strong>N = {r83['extremes']['van_vs_thi']['min_n_van_vs_thi_alpha_05']}</strong> chữ cái là phân biệt rõ ở mức ý nghĩa 5%).</li>
  <li><strong>Phương ngữ Bắc / Nam:</strong> <em>Hoàng</em> và <em>Huỳnh</em> cùng chứa đúng một chữ số <code>7</code>; còn <em>Vũ</em> (<code>[4,3]</code>) và <em>Võ</em> (<code>[4,6]</code>) chỉ hoán đổi nhẹ giữa chữ số <code>3</code> và <code>6</code>.</li>
</ul>

<h1 class="sec brk">4. Thực Chứng 1.120 Tổ Hợp Họ Tên Việt Mô Phỏng (Chuyên Khảo 85)</h1>
<p>
  Chạy trực tiếp bộ hàm <code>inclusion_table()</code> trên <strong>1.120 tổ hợp mô phỏng Zero-PII</strong>
  (14 họ Bắc chuẩn hóa × 3 kiểu đệm <em>Văn / Thị / không đệm</em> × 20 tên gọi khái niệm cho mỗi giới).
  Kết quả chứng minh thiếu chữ số là <strong>quy luật thống kê áp đảo</strong> của tên Việt, không phải ngoại lệ hiếm:
</p>

<div class="kpi-row">
  <div class="kpi"><div class="kpi-v">{_fmt_pct(c_van['pct_missing_ge_1'])}</div><div class="kpi-l">Nam có Văn thiếu ≥ 1 số</div></div>
  <div class="kpi"><div class="kpi-v">{_fmt_pct(c_thi['pct_missing_ge_1'])}</div><div class="kpi-l">Nữ có Thị thiếu ≥ 1 số</div></div>
  <div class="kpi"><div class="kpi-v">{_fmt_pct(c_nm['pct_missing_ge_1'])}</div><div class="kpi-l">Nam 0 đệm thiếu ≥ 1 số</div></div>
  <div class="kpi"><div class="kpi-v">{_fmt_pct(c_nu['pct_missing_ge_1'])}</div><div class="kpi-l">Nữ 0 đệm thiếu ≥ 1 số</div></div>
</div>

<div class="chart-box">
  <div class="chart-title">Biểu đồ 3 · Xác suất vắng mặt từng chữ số 1–9 (P[count = 0]) trên tổ hợp họ tên Việt mô phỏng (%)</div>
  {svg_miss}
</div>

<table class="tbl">
  <thead>
    <tr>
      <th style="width:24%;">Nhóm tổ hợp (280 tên/nhóm)</th>
      <th class="num" style="width:10%;">Độ dài TB</th>
      <th class="num" style="width:11%;">Mốc L/9</th>
      <th class="num" style="width:11%;">Thiếu TB</th>
      <th class="num" style="width:14%;">Thiếu số 6</th>
      <th class="num" style="width:15%;">Số 5 nổi trội</th>
      <th class="num" style="width:15%;">Số 5 &gt; L/9</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Họ + Văn + Tên nam</strong></td>
      <td class="num">{f"{c_van['mean_letters']:.2f}".replace(".", ",")}</td>
      <td class="num">{f"{c_van['uniform_avg_L_div_9']:.3f}".replace(".", ",")}</td>
      <td class="num">{f"{c_van['mean_missing_digits']:.2f}".replace(".", ",")}</td>
      <td class="num">{_fmt_pct(c_van['p_missing_pct']['6'])}</td>
      <td class="num"><strong>{_fmt_pct(c_van['p_dominant_pct']['5'])}</strong></td>
      <td class="num">{_fmt_pct(c_van['p_above_avg_pct']['5'])}</td>
    </tr>
    <tr>
      <td><strong>Họ + Thị + Tên nữ</strong></td>
      <td class="num">{f"{c_thi['mean_letters']:.2f}".replace(".", ",")}</td>
      <td class="num">{f"{c_thi['uniform_avg_L_div_9']:.3f}".replace(".", ",")}</td>
      <td class="num">{f"{c_thi['mean_missing_digits']:.2f}".replace(".", ",")}</td>
      <td class="num">{_fmt_pct(c_thi['p_missing_pct']['6'])}</td>
      <td class="num"><strong>{_fmt_pct(c_thi['p_dominant_pct']['5'])}</strong></td>
      <td class="num">{_fmt_pct(c_thi['p_above_avg_pct']['5'])}</td>
    </tr>
    <tr>
      <td><strong>Họ + Tên nam (0 đệm)</strong></td>
      <td class="num">{f"{c_nm['mean_letters']:.2f}".replace(".", ",")}</td>
      <td class="num">{f"{c_nm['uniform_avg_L_div_9']:.3f}".replace(".", ",")}</td>
      <td class="num">{f"{c_nm['mean_missing_digits']:.2f}".replace(".", ",")}</td>
      <td class="num">{_fmt_pct(c_nm['p_missing_pct']['6'])}</td>
      <td class="num"><strong>{_fmt_pct(c_nm['p_dominant_pct']['5'])}</strong></td>
      <td class="num">{_fmt_pct(c_nm['p_above_avg_pct']['5'])}</td>
    </tr>
    <tr>
      <td><strong>Họ + Tên nữ (0 đệm)</strong></td>
      <td class="num">{f"{c_nu['mean_letters']:.2f}".replace(".", ",")}</td>
      <td class="num">{f"{c_nu['uniform_avg_L_div_9']:.3f}".replace(".", ",")}</td>
      <td class="num">{f"{c_nu['mean_missing_digits']:.2f}".replace(".", ",")}</td>
      <td class="num">{_fmt_pct(c_nu['p_missing_pct']['6'])}</td>
      <td class="num"><strong>{_fmt_pct(c_nu['p_dominant_pct']['5'])}</strong></td>
      <td class="num">{_fmt_pct(c_nu['p_above_avg_pct']['5'])}</td>
    </tr>
  </tbody>
</table>

<p>
  <strong>Giới hạn diễn giải:</strong> 40 tên gọi dùng trong phép đo là danh mục khái niệm cân bằng để tách hiệu ứng chính tả
  (không gán trọng số tần suất tên cá nhân chưa kiểm chứng). Dù vậy, sự ổn định gần như tuyệt đối của cột <em>thiếu số 6</em>
  (<strong>66,50%</strong> ở cả 4 nhóm) và vị trí áp đảo của số <em>5</em> cho thấy mọi diễn giải Bảng Bao Hàm đều cần đặt
  <strong>tỷ lệ nền ngôn ngữ</strong> ngay cạnh kết quả.
</p>

<h1 class="sec brk">5. Đối Chiếu Đông–Tây &amp; Quy Trình Tiếp Nhận Bản Quét 1931 (v2.0)</h1>
<table class="tbl">
  <thead>
    <tr>
      <th style="width:24%;">Hệ thống / Tác phẩm</th>
      <th style="width:14%;">Niên đại</th>
      <th style="width:32%;">Cấu trúc số học cốt lõi</th>
      <th style="width:30%;">Trạng thái bản quyền &amp; đối chiếu</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Westcott · Huyền Vi Con Số</strong></td>
      <td>1911</td>
      <td>Pythagoras 1–10, Kabalah, bảy ma phương và mối liên hệ âm giai / Dịch Lý.</td>
      <td>Phạm vi công cộng; đã xuất bản PDF A4 (11 trang).</td>
    </tr>
    <tr>
      <td><strong>Balliett · Triết Lý Con Số</strong></td>
      <td>~1908</td>
      <td>Bảng A=1…I=9, âm sắc, số 11/22 và chu kỳ sinh nhật tinh thần.</td>
      <td>Phạm vi công cộng; đã xuất bản PDF v2.0.</td>
    </tr>
    <tr>
      <td><strong>Cheiro · Sách Về Con Số</strong></td>
      <td>1897 / 1926</td>
      <td>Bảng Chaldea 1–8 (loại 9 khỏi gán chữ cái), chú trọng số ghép.</td>
      <td>Phạm vi công cộng; đọc song song khác công thức.</td>
    </tr>
    <tr>
      <td><strong>Campbell · Bảng Bao Hàm</strong></td>
      <td>1931</td>
      <td>Phổ tần suất 1–9 trong tên đầy đủ (số trội, số thiếu, độ phủ 9−thiếu).</td>
      <td>Mở khóa PD Hoa Kỳ <strong>01/01/2027 UTC</strong>; chờ bản quét gốc 1931 cho v2.0.</td>
    </tr>
    <tr>
      <td><strong>Lạc Thư &amp; Hệ Từ Đại Diễn</strong></td>
      <td>Cổ đại</td>
      <td>Cửu cung 1–9 tổng hàng 15; phép Đại Diễn 50 dùng 49.</td>
      <td>Phạm vi công cộng; khác gốc ngôn ngữ nên không quy đồng cứng.</td>
    </tr>
  </tbody>
</table>

<h2 class="sub">5.1. Danh mục 6 bước khi tiếp nhận bản quét gốc in năm 1931 (nâng cấp v2.0)</h2>
<ol>
  <li><strong>Xác minh trang bản quyền in năm 1931:</strong> Kiểm tra năm xuất bản lần đầu, nhà xuất bản, và loại trừ mọi phụ lục hiệu đính sau 1931.</li>
  <li><strong>Quét OCR &amp; đối soát nguyên bản:</strong> Giữ nguyên cấu trúc chương gốc, lập bảng đối chiếu thuật ngữ Anh–Việt thống nhất.</li>
  <li><strong>Phân loại trung thực:</strong> Tách riêng phần <em>dịch nguyên tác 1931</em> khỏi phần <em>bình chú kiểm định xác suất tiếng Việt</em>.</li>
  <li><strong>Cập nhật lại tỷ lệ nền Barnum:</strong> Gắn trực tiếp bảng mục 3–4 của ấn bản này làm phụ lục bắt buộc đầu sách.</li>
  <li><strong>Kiểm tra an toàn &amp; Zero-PII:</strong> Tuyệt đối không đưa họ tên hoặc ngày sinh người thật vào ví dụ minh họa.</li>
  <li><strong>Kiểm toán độc lập &amp; phát hành:</strong> Duyệt kiểm toán chéo và chạy đủ cổng kiểm tự động trước khi thay thế <code>v1.0</code>.</li>
</ol>

<div class="colophon">
  <strong>Hồ sơ phương pháp Campbell 1931 &amp; kiểm định tỷ lệ nền tiếng Việt — v1.0</strong><br>
  Mốc mở khóa phạm vi công cộng Hoa Kỳ: <code>2027-01-01T00:00:00Z</code> · Xác minh bởi cổng tự động: <strong>{html.escape(str(gate['status']))}</strong> ({as_of_str}).<br>
  Phông chữ: <em>Be Vietnam Pro</em> + <em>Arial</em> (mũi tên). Kết xuất ngoại tuyến, xác định bằng WeasyPrint, chặn toàn bộ tài nguyên ngoài <code>data:</code>.
  YI-Chronos · 01/01/2027.
</div>

</body>
</html>
"""


def main() -> int:
    import fitz
    import weasyprint

    gate = evaluate_campbell_gate(ROOT)
    if gate.get("status") != "allowed" or not gate.get("unlocked"):
        raise RuntimeError(
            f"Từ chối xuất bản: cổng Campbell 1931 chưa mở khóa ({gate.get('status')}, as_of={gate.get('as_of')})."
        )

    html_text = build_html(gate)
    out_pdf = ROOT / REL_PDF
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    weasyprint.HTML(
        string=html_text,
        base_url="about:blank",
        url_fetcher=_blocked_url_fetcher,
    ).write_pdf(str(out_pdf))

    doc = fitz.open(str(out_pdf))
    pages = len(doc)
    doc.close()
    size = out_pdf.stat().st_size
    print(f"OK {REL_PDF}: {pages} pages, {size:,} B (gate={gate['status']} @ {gate['as_of']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
