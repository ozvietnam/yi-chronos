#!/usr/bin/env python3
"""Xuất bản ấn phẩm song ngữ Hán–Việt:
`Từ Điển Lục Thư & 36 Hư Tự Cổ Thư` -> PDF A4.

Nguồn duy nhất: `engine/yi_wiki/packs/pack_tu_dien_luc_thu_hu_tu.json` (`PUBLIC-DOMAIN`:
*Thuyết Văn Giải Tự* quyển 01–14, *Kinh Truyện Thích Từ* 1798, *Khang Hi Tự Điển* 1716).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/publish_tu_dien_luc_thu_pdf.py
"""
from __future__ import annotations

import html
import json
import unicodedata
import urllib.parse
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = ROOT / "engine/yi_wiki/packs/pack_tu_dien_luc_thu_hu_tu.json"
REL_PDF = "data/published/tu-dien-luc-thu-hu-tu-song-ngu-v1.0.pdf"

LUC_THU_ORDER = [
    ("TUONG_HINH", "Tượng Hình (象形)", "Vẽ lại dáng nét sự vật cụ thể."),
    ("CHI_SU", "Chỉ Sự (指事)", "Dùng nét ký hiệu trừu tượng chỉ vị trí, trạng thái."),
    ("HOI_Y", "Hội Ý (會意)", "Ghép hai hoặc nhiều thành tố nghĩa để sinh nghĩa mới."),
    ("HINH_THANH", "Hình Thanh (形聲)", "Một phần gợi nghĩa (bộ thủ), một phần gợi âm đọc."),
    ("CHUYEN_CHU", "Chuyển Chú (轉注)", "Các chữ đồng nguyên cùng bộ soi sáng, dẫn giải lẫn nhau."),
    ("GIA_TA", "Giả Tá (假借)", "Mượn chữ đồng âm có sẵn để ghi khái niệm trừu tượng."),
]
LUC_THU_LABEL = {k: vi for k, vi, _ in LUC_THU_ORDER}
LUC_THU_SHORT = {k: vi.split(" (")[0] for k, vi, _ in LUC_THU_ORDER}
LUC_THU_DESC = {k: d for k, _, d in LUC_THU_ORDER}

OPERATOR_LABEL = {
    "UNIVERSAL_SCOPE": ("Phổ quát", "Bao trùm mọi trường hợp trong vế luật"),
    "WHEN_CONDITION": ("Điều kiện", "Mở mệnh đề giả thiết, không tự khẳng định"),
    "UNLESS_REVERSAL": ("Loại trừ / đảo chiều", "Nếu đọc sót sẽ đảo ngược kết luận cổ văn"),
    "CONCESSIVE_PIVOT": ("Nhượng bộ / chuyển mạch", "Lật trọng tâm sang vế sau"),
    "INVARIANT_OVERRIDE": ("Bất biến / giới hạn", "Thu hẹp hoặc chốt điều kiện ưu tiên"),
    "CAUSAL_INFERENCE": ("Nhân quả / suy dẫn", "Nối tiền đề với hệ quả logic"),
}

SCHOOL_LABEL = {
    "tu_vi": "Tử Vi",
    "chu_dich": "Chu Dịch",
    "dong_y_van_khi": "Đông Y Vận Khí",
    "bat_tu": "Bát Tự",
    "hoang_cuc": "Hoàng Cực",
    "phong_thuy": "Phong Thủy",
    "nhan_tuong_hoc": "Nhân Tướng",
    "ky_mon": "Kỳ Môn",
    "luc_hao": "Lục Hào",
    "thai_at": "Thái Ất",
    "dai_luc_nham": "Đại Lục Nhâm",
    "trach_nhat": "Trạch Nhật",
    "thiet_ban": "Thiết Bản",
    "mai_hoa": "Mai Hoa",
    "than_so": "Thần Số",
    "ha_lac": "Hà Lạc",
}

CSS = """
@page {
  size: A4;
  margin: 1.35cm 1.05cm 1.25cm 1.05cm;
  @top-left {
    content: "Từ Điển Lục Thư & 36 Hư Tự Cổ Thư";
    font-family: "Be Vietnam Pro", sans-serif;
    font-size: 6.8pt;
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
    content: "Song ngữ Hán–Việt · Phạm vi công cộng";
    font-family: "Be Vietnam Pro", sans-serif;
    font-size: 6.8pt;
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
    font-size: 8pt;
    color: #806000;
  }
}
@page :first {
  margin: 1.1cm;
  @top-left { content: none; border: none; }
  @top-center { content: none; border: none; }
  @top-right { content: none; border: none; }
  @bottom-center { content: none; }
}
html, body {
  margin: 0;
  padding: 0;
  width: 100%;
}
body {
  font-family: "Be Vietnam Pro", "Kaiti TC", "Kaiti SC", "SimSong", "Plangothic P1", "Plangothic P2", sans-serif;
  color: #26221c;
  font-size: 8.2pt;
  line-height: 1.38;
  text-align: left;
}
.han {
  font-family: "Kaiti TC", "Kaiti SC", "SimSong", "Plangothic P1", "Plangothic P2", serif;
  font-weight: normal;
}
.arrow-sym {
  font-family: "Arial", "Helvetica Neue", sans-serif;
  font-style: normal;
  font-weight: normal;
}

/* Cover */
.cover {
  border: 2.2pt solid #8b2500;
  padding: 0.55cm;
  height: 26.2cm;
  box-sizing: border-box;
  position: relative;
  background: linear-gradient(180deg, #fffdf7 0%, #fbf5e6 100%);
  page-break-after: always;
}
.cover-inner {
  border: 0.8pt solid #d4a348;
  padding: 1.8cm 1.4cm 1.3cm;
  height: 100%;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  text-align: center;
}
.cover-kicker {
  font-size: 8.6pt;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  color: #806000;
  font-weight: 700;
  margin-bottom: 0.55cm;
}
.cover-zh {
  font-size: 28pt;
  color: #8b2500;
  letter-spacing: 0.22em;
  margin: 0.2cm 0 0.45cm;
}
.cover-title {
  font-size: 26pt;
  line-height: 1.2;
  font-weight: 700;
  color: #2b1d11;
  margin: 0 0 0.35cm;
}
.cover-subtitle {
  font-size: 11.4pt;
  line-height: 1.45;
  color: #5b492c;
  margin: 0 auto 0.6cm;
  max-width: 14.5cm;
}
.cover-rule {
  width: 5.5cm;
  height: 2pt;
  background: #8b2500;
  margin: 0.45cm auto 0.65cm;
}
.cover-seal-row {
  display: flex;
  justify-content: center;
  gap: 0.4cm;
  flex-wrap: wrap;
  margin: 0.5cm 0;
}
.cover-pill {
  border: 0.8pt solid #c99a3e;
  background: #fff9e8;
  color: #5c4314;
  border-radius: 3pt;
  padding: 5pt 10pt;
  font-size: 8.6pt;
  font-weight: 600;
}
.cover-sources {
  border-top: 0.8pt solid #d9c89a;
  padding-top: 0.45cm;
  font-size: 8.4pt;
  color: #5a4a2a;
  line-height: 1.55;
}
.cover-foot {
  font-size: 8.3pt;
  color: #7c6a4a;
  letter-spacing: 0.04em;
}

/* Frontmatter & headings */
h1.sec-title {
  color: #8b2500;
  font-size: 14pt;
  border-bottom: 1.8pt solid #8b2500;
  padding-bottom: 3pt;
  margin: 0 0 7pt;
  break-after: avoid;
}
h1.sec-break {
  page-break-before: always;
}
h2.sub-title {
  color: #806000;
  font-size: 10.6pt;
  border-bottom: 0.9pt solid #e0bd62;
  padding-bottom: 2pt;
  margin: 10pt 0 5pt;
  break-after: avoid;
}
h2.bucket-head {
  column-span: all;
  background: #fbf3dc;
  border-left: 3pt solid #8b2500;
  color: #6f2003;
  font-size: 10.2pt;
  padding: 2.5pt 7pt;
  margin: 7pt 0 4pt;
  break-after: avoid;
}
p.lead {
  font-size: 8.4pt;
  color: #3f3629;
  line-height: 1.48;
  margin: 0 0 6pt;
}
.note-box {
  border-left: 3pt solid #d4a348;
  background: #fff9e7;
  padding: 6pt 9pt;
  margin: 6pt 0 10pt;
  font-size: 8pt;
  color: #544324;
  line-height: 1.44;
  break-inside: avoid;
}

/* TOC */
.toc-list {
  list-style: none;
  padding: 0;
  margin: 4pt 0 12pt;
}
.toc-list li {
  margin: 4pt 0;
  border-bottom: 0.5pt dotted #cfc1a0;
  padding-bottom: 2pt;
  font-size: 8.8pt;
}
.toc-list li.toc-sub {
  margin-left: 14pt;
  font-size: 8pt;
  color: #5a4a2a;
}
.toc-list a {
  text-decoration: none;
  color: inherit;
  display: flex;
  justify-content: space-between;
}
.toc-list a::after {
  content: target-counter(attr(href), page);
  font-weight: 700;
  color: #8b2500;
  margin-left: 8pt;
}

/* Tables */
table.data-tbl {
  width: 100%;
  border-collapse: collapse;
  margin: 4pt 0 6pt;
  font-size: 7.1pt;
  line-height: 1.22;
  table-layout: fixed;
}
table.data-tbl thead { display: table-header-group; }
table.data-tbl tr { break-inside: avoid; }
table.data-tbl th {
  background: #f8edd0;
  color: #6b4e00;
  border: 0.6pt solid #d6c59d;
  padding: 2.6pt 4pt;
  text-align: left;
  font-weight: 700;
}
table.data-tbl td {
  border: 0.5pt solid #ded3ba;
  padding: 1.75pt 4pt;
  vertical-align: middle;
  overflow-wrap: break-word;
}
table.data-tbl tr:nth-child(even) td {
  background: #fffdf7;
}
.han-cell {
  font-size: 10.6pt;
  color: #8b2500;
  text-align: center;
  line-height: 1.05;
}

/* Stats SVG container */
.chart-block {
  border: 0.7pt solid #dfd1b2;
  background: #fffdf8;
  border-radius: 3pt;
  padding: 7pt 9pt;
  margin: 6pt 0 10pt;
  break-inside: avoid;
}
.chart-title {
  font-size: 9pt;
  font-weight: 700;
  color: #806000;
  margin: 0 0 4pt;
}
.kpi-grid {
  display: flex;
  gap: 7pt;
  margin: 6pt 0 10pt;
}
.kpi-card {
  flex: 1;
  border: 0.7pt solid #d6c293;
  background: #fbf3df;
  border-radius: 3pt;
  padding: 5pt 7pt;
  text-align: center;
}
.kpi-val {
  font-size: 14.5pt;
  font-weight: 700;
  color: #8b2500;
  line-height: 1.15;
}
.kpi-lbl {
  font-size: 7.2pt;
  color: #5e4b26;
  margin-top: 1.5pt;
}

/* Dictionary 2-column cards */
.dict-grid {
  column-count: 2;
  column-gap: 0.36cm;
  width: 100%;
}
.entry-card {
  break-inside: avoid;
  page-break-inside: avoid;
  border: 0.5pt solid #e3d7be;
  border-left: 2.1pt solid #c89535;
  background: #fffefb;
  padding: 3.1pt 4.6pt 2.9pt;
  margin: 0 0 3.3pt;
  font-size: 6.45pt;
  line-height: 1.3;
  overflow-wrap: break-word;
}
.entry-card.tv-card {
  border-left-color: #8b2500;
  font-size: 6.75pt;
  padding: 3.7pt 5pt 3.4pt;
  margin-bottom: 4pt;
}
.entry-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 4pt;
  border-bottom: 0.4pt solid #ece2cc;
  padding-bottom: 1.3pt;
  margin-bottom: 1.6pt;
}
.entry-head-left {
  display: flex;
  align-items: baseline;
  gap: 3pt;
  min-width: 0;
  white-space: nowrap;
}
.glyph-main {
  font-size: 12.6pt;
  color: #8b2500;
  line-height: 1.02;
  white-space: nowrap;
}
.tv-card .glyph-main {
  font-size: 14pt;
}
.glyph-simp {
  font-size: 8.2pt;
  color: #6b5e47;
  white-space: nowrap;
  flex-shrink: 0;
}
.han-viet {
  font-size: 7.6pt;
  font-weight: 700;
  color: #241b12;
  text-transform: uppercase;
  letter-spacing: 0.015em;
  white-space: nowrap;
}
.badge-lt {
  font-size: 5.5pt;
  background: #f5e9cb;
  color: #6b4c05;
  border: 0.4pt solid #dec486;
  padding: 0.5pt 2.6pt;
  border-radius: 1.5pt;
  white-space: nowrap;
}
.badge-rad {
  font-size: 5.7pt;
  color: #5b4c33;
  white-space: nowrap;
}
.entry-line {
  margin: 1pt 0 0;
}
.lbl-core {
  color: #2a5d47;
  font-weight: 700;
}
.lbl-shift {
  color: #446690;
  font-weight: 700;
}
.lbl-warn {
  color: #8b2500;
  font-weight: 700;
}
.entry-meta {
  margin-top: 1.5pt;
  font-size: 5.6pt;
  color: #6e6049;
}
.colophon {
  margin-top: 12pt;
  border-top: 1pt solid #c9b583;
  padding-top: 7pt;
  font-size: 7.4pt;
  color: #5d4f37;
  line-height: 1.5;
  break-inside: avoid;
}
"""


def _blocked_url_fetcher(url: str, *args, **kwargs):
    if url.lstrip().lower().startswith("data:"):
        import weasyprint

        return weasyprint.default_url_fetcher(url, *args, **kwargs)
    raise ValueError(f"Chặn nạp tài nguyên ngoài khi kết xuất PDF: {url}")


def _clean_text(s: str) -> str:
    txt = str(s or "").replace(" <-> ", " ↔ ").replace(" -> ", " → ")
    return html.escape(txt, quote=True)


def _vn_sort_key(entry: dict) -> tuple[str, str, str]:
    hv = entry.get("hanViet", "").strip().lower()
    # Chuẩn hóa bỏ dấu thanh để gom gần nhau theo chữ cái gốc nhưng giữ đ riêng sau d
    nfd = unicodedata.normalize("NFD", hv)
    base = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    base = base.replace("đ", "dz")
    return (base, hv, entry.get("char", ""))


def _bucket_letter(hv: str) -> str:
    ch = hv.strip().lower()[:1]
    if ch == "đ":
        return "Đ"
    nfd = unicodedata.normalize("NFD", ch)
    base = "".join(c for c in nfd if unicodedata.category(c) != "Mn").upper()
    return base if base else "#"


def _is_thuyet_van(entry: dict) -> bool:
    return "說文" in urllib.parse.unquote(entry.get("sourceUrl", ""))


def _svg_bar_chart(rows: list[tuple[str, int, str]], width: int = 510, bar_color: str = "#8b2500") -> str:
    max_val = max((v for _, v, _ in rows), default=1)
    row_h = 16
    label_w = 132
    val_w = 52
    bar_max = width - label_w - val_w - 8
    height = len(rows) * row_h + 10
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="100%" viewBox="0 0 {width} {height}">'
    ]
    for idx, (label, val, note) in enumerate(rows):
        y = idx * row_h + 4
        bw = max(2, int(round((val / max_val) * bar_max)))
        parts.append(
            f'<text x="0" y="{y + 10}" font-family="Be Vietnam Pro, sans-serif" font-size="8" fill="#2e261c">{html.escape(label)}</text>'
        )
        parts.append(
            f'<rect x="{label_w}" y="{y + 2}" width="{bar_max}" height="9.5" rx="1.5" fill="#f3ebd8"/>'
        )
        parts.append(
            f'<rect x="{label_w}" y="{y + 2}" width="{bw}" height="9.5" rx="1.5" fill="{bar_color}"/>'
        )
        parts.append(
            f'<text x="{label_w + bar_max + 6}" y="{y + 10}" font-family="Be Vietnam Pro, sans-serif" font-size="7.6" font-weight="700" fill="#5e4410">{html.escape(note)}</text>'
        )
    parts.append("</svg>")
    return "".join(parts)


def _render_entry_card(entry: dict, *, is_tv: bool = False) -> str:
    ch = _clean_text(entry["char"])
    simp = str(entry.get("simplifiedChar") or "").strip()
    simp_html = (
        f'<span class="glyph-simp"><span class="arrow-sym">·</span> <span class="han">{_clean_text(simp)}</span></span>'
        if simp and simp != entry["char"]
        else ""
    )
    hv = _clean_text(entry["hanViet"])
    rad = _clean_text(entry.get("radical") or "")
    lt = entry.get("lucThu", "")
    lt_short = _clean_text(LUC_THU_SHORT.get(lt, lt))
    core = _clean_text(entry["ancientCoreSenseVi"])
    ff = _clean_text(entry["modernFalseFriendVi"])
    shifts = entry.get("eraOrSchoolShifts") or []
    shifts_html = (
        '<div class="entry-line"><span class="lbl-shift">Chuyển nghĩa:</span> '
        + " · ".join(_clean_text(x) for x in shifts)
        + "</div>"
        if shifts
        else ""
    )
    schools = ", ".join(SCHOOL_LABEL.get(s, s) for s in (entry.get("schools") or []))
    src = str(entry.get("etymologySource") or "")
    # Rút gọn nhãn nguồn trên thẻ Khang Hi (giữ nguyên số quyển với Thuyết Văn)
    if is_tv:
        src_clean = _clean_text(src)
    else:
        src_clean = _clean_text(src.replace("Khang Hi Tự Điển ", "Khang Hi "))
    cls = "entry-card tv-card" if is_tv else "entry-card"
    return (
        f'<div class="{cls}">'
        f'<div class="entry-head">'
        f'<div class="entry-head-left">'
        f'<span class="glyph-main han">{ch}</span>{simp_html}'
        f'<span class="han-viet">{hv}</span>'
        f"</div>"
        f'<div style="display:flex;gap:2.5pt;align-items:center;">'
        f'<span class="badge-rad">bộ <span class="han">{rad}</span></span>'
        f'<span class="badge-lt">{lt_short}</span>'
        f"</div>"
        f"</div>"
        f'<div class="entry-line"><span class="lbl-core">Gốc:</span> {core}</div>'
        f"{shifts_html}"
        f'<div class="entry-line"><span class="lbl-warn">Tránh nhầm:</span> {ff}</div>'
        f'<div class="entry-meta">{src_clean} · {_clean_text(schools)}</div>'
        f"</div>"
    )


def build_html(pack: dict) -> str:
    chars: list[dict] = pack["characters"]
    particles: list[dict] = pack["particles_ast"]
    pd_sources: list[dict] = pack["pd_sources"]

    tv_entries = [c for c in chars if _is_thuyet_van(c)]
    kh_entries = [c for c in chars if not _is_thuyet_van(c)]
    lt_counts = Counter(c["lucThu"] for c in chars)
    school_counts = Counter(s for c in chars for s in c["schools"])
    tv_vols = sorted({urllib.parse.unquote(c["sourceUrl"]).split("/")[-1] for c in tv_entries})

    lt_rows = [
        (LUC_THU_SHORT[k], lt_counts[k], f"{lt_counts[k]:,} ({lt_counts[k]/len(chars)*100:.1f}%)".replace(",", "."))
        for k, _, _ in sorted(LUC_THU_ORDER, key=lambda x: -lt_counts[x[0]])
    ]
    school_rows = [
        (SCHOOL_LABEL.get(k, k), v, f"{v:,}".replace(",", "."))
        for k, v in school_counts.most_common()
    ]

    # Phần I: 36 hư từ
    part_rows = []
    for p in particles:
        op_key = p.get("operator", "")
        op_vi, op_note = OPERATOR_LABEL.get(op_key, (op_key, ""))
        part_rows.append(
            "<tr>"
            f'<td class="han-cell han">{_clean_text(p["token"])}</td>'
            f'<td><strong>{_clean_text(p["hanViet"])}</strong></td>'
            f"<td><strong>{_clean_text(op_vi)}</strong> <span style='color:#6b5b3e;font-size:6.3pt'>— {_clean_text(op_note)}</span></td>"
            f'<td>{_clean_text(p["glossVi"])}</td>'
            "</tr>"
        )

    # Phần II: 248 Thuyết Văn theo 6 phép Lục Thư
    tv_sections = []
    for lt_key, lt_vi, lt_desc in LUC_THU_ORDER:
        grp = sorted([c for c in tv_entries if c["lucThu"] == lt_key], key=_vn_sort_key)
        if not grp:
            continue
        cards = "".join(_render_entry_card(c, is_tv=True) for c in grp)
        tv_sections.append(
            f'<h2 class="sub-title" id="tv-{lt_key.lower()}">{_clean_text(lt_vi)} — {len(grp)} mục</h2>'
            f'<p class="lead" style="margin-bottom:4pt;color:#5a4a2a;">{_clean_text(lt_desc)}</p>'
            f'<div class="dict-grid">{cards}</div>'
        )

    # Phần III: 2.700 Khang Hi theo A-Z âm Hán–Việt
    kh_sorted = sorted(kh_entries, key=_vn_sort_key)
    buckets: dict[str, list[dict]] = {}
    for c in kh_sorted:
        b = _bucket_letter(c["hanViet"])
        buckets.setdefault(b, []).append(c)

    bucket_order = sorted(buckets.keys(), key=lambda b: ("D~" if b == "Đ" else b))
    kh_blocks = []
    for b in bucket_order:
        items = buckets[b]
        cards = "".join(_render_entry_card(c, is_tv=False) for c in items)
        kh_blocks.append(
            f'<h2 class="bucket-head" id="kh-{html.escape(b, quote=True)}">Mục chữ {html.escape(b)} — {len(items)} chữ</h2>'
            f"{cards}"
        )

    # Nguồn colophon
    src_lines = []
    for s in pd_sources:
        u = urllib.parse.unquote(s.get("indexUrl") or s.get("url") or "")
        src_lines.append(
            f'<li><strong>{_clean_text(s["titleVi"])}</strong> (<span class="han">{_clean_text(s.get("titleZh",""))}</span>) '
            f"— {_clean_text(s.get('role',''))}. Nguồn phạm vi công cộng: {_clean_text(u)}</li>"
        )

    toc_lt = "".join(
        f'<li class="toc-sub"><a href="#tv-{k.lower()}"><span>{_clean_text(vi)} ({sum(1 for c in tv_entries if c["lucThu"]==k)} chữ)</span></a></li>'
        for k, vi, _ in LUC_THU_ORDER
        if any(c["lucThu"] == k for c in tv_entries)
    )

    n_chars_fmt = f"{len(chars):,}".replace(",", ".")
    n_tv_fmt = f"{len(tv_entries):,}".replace(",", ".")
    n_kh_fmt = f"{len(kh_entries):,}".replace(",", ".")
    vol_span = f"{tv_vols[0]}–{tv_vols[-1]}" if tv_vols else "01–14"

    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Từ Điển Lục Thư &amp; 36 Hư Tự Cổ Thư — Ấn Bản Song Ngữ Hán–Việt</title>
<style>{CSS}</style>
</head>
<body>

<section class="cover">
  <div class="cover-inner">
    <div>
      <div class="cover-kicker">Tủ Sách Tự Điển Cổ Học · Ấn Bản Song Ngữ Hán–Việt</div>
      <div class="cover-zh han">六書字典 · 經傳釋詞</div>
      <h1 class="cover-title">Từ Điển Lục Thư &amp;<br>36 Hư Tự Cổ Thư</h1>
      <div class="cover-rule"></div>
      <p class="cover-subtitle">
        Tra cứu gốc chiết tự Hán cổ theo <strong>6 phép Lục Thư</strong>, đối chiếu <strong>16 trường phái</strong> Đông phương học
        và cảnh báo <strong>bẫy dịch máy hiện đại</strong> trên toàn bộ {n_chars_fmt} mục chữ phạm vi công cộng.
      </p>
      <div class="cover-seal-row">
        <span class="cover-pill">{n_chars_fmt} chữ Hán cổ</span>
        <span class="cover-pill">{n_tv_fmt} gốc Thuyết Văn</span>
        <span class="cover-pill">{n_kh_fmt} mục Khang Hi</span>
        <span class="cover-pill">{len(particles)} hư tự cổ văn</span>
        <span class="cover-pill">16 trường phái</span>
      </div>
    </div>
    <div class="cover-sources">
      Tổng hợp từ ba bộ kinh điển thuộc <strong>phạm vi công cộng</strong>:<br>
      <em>Thuyết Văn Giải Tự</em> (<span class="han">說文解字</span> · Hứa Thận, Đông Hán) ·
      <em>Kinh Truyện Thích Từ</em> (<span class="han">經傳釋詞</span> · Vương Dẫn Chi, 1798) ·
      <em>Khang Hi Tự Điển</em> (<span class="han">康熙字典</span> · Thanh triều, 1716)
    </div>
    <div class="cover-foot">YI-Chronos · Viện Khảo Cứu &amp; Xuất Bản Cổ Học · 12/2026 · Phạm Vi Công Cộng</div>
  </div>
</section>

<h1 class="sec-title" id="sec-preface">Lời Nói Đầu &amp; Mục Lục</h1>
<p class="lead">
  Đọc cổ thư Đông phương bằng công cụ dịch máy hiện đại dễ mắc hai lỗi nghiêm trọng: <em>hiểu nghĩa chữ theo tiếng Hán–Việt thế kỷ XX</em>
  và <em>đọc lướt hư tự điều kiện</em> làm đảo chiều cả mệnh đề. Ấn bản này đóng gói trọn vẹn kho tự điển
  <strong>{n_chars_fmt} mục chữ độc lập</strong> (0 trùng lặp, 0 trường trống) cùng <strong>{len(particles)} hư tự ngữ pháp cốt lõi</strong>
  nhằm giúp người học tra nhanh gốc chữ khi khảo cứu Tử Vi, Chu Dịch, Bát Tự, Hoàng Cực, Phong Thủy, Đông Y và Nhân Tướng Học.
</p>
<div class="note-box">
  <strong>Nguyên tắc biên tập &amp; phạm vi dữ liệu:</strong> Mọi mục từ trong tập sách đều dựa trên ba nguồn <em>phạm vi công cộng</em>
  đã ghi rõ xuất xứ. Riêng phần <em>Thuyết Văn Giải Tự</em> hiện tuyển lục <strong>{n_tv_fmt} chữ gốc</strong> trải đều
  từ quyển <strong>{vol_span}</strong> (phần chính văn; quyển 15 là bài tự bạt <span class="han">敘</span> và mục lục bộ thủ),
  kết hợp với <strong>{n_kh_fmt} mục chữ</strong> đối chiếu <em>Khang Hi Tự Điển</em> (1716). Nội dung phục vụ khảo cứu học thuật và
  tôn trọng kinh nghiệm cổ nhân — không phán định số phận cứng.
</div>

<h2 class="sub-title">Mục lục tra cứu nhanh</h2>
<ul class="toc-list">
  <li><a href="#sec-stats"><span>Tổng quan định lượng: 6 phép Lục Thư &amp; 16 trường phái</span></a></li>
  <li><a href="#sec-particles"><span>Phần I · Bảng {len(particles)} Hư Tự Ngữ Pháp Cổ Văn (Kinh Truyện Thích Từ, 1798)</span></a></li>
  <li><a href="#sec-thuyet-van"><span>Phần II · {n_tv_fmt} Chữ Gốc Thuyết Văn Giải Tự (Quyển {vol_span})</span></a></li>
  {toc_lt}
  <li><a href="#sec-khang-hi"><span>Phần III · {n_kh_fmt} Chữ Đối Chiếu Khang Hi Tự Điển (A–Z theo âm Hán–Việt)</span></a></li>
  <li><a href="#sec-colophon"><span>Xuất xứ tài liệu &amp; thông tin xuất bản</span></a></li>
</ul>

<div class="note-box" style="margin-top:10pt;">
  <strong>Cách đọc mỗi thẻ chữ:</strong> Dòng đầu hiển thị <em>chữ phồn thể</em> (kèm chữ giản thể nếu khác nét), <strong>âm Hán–Việt</strong>,
  <em>bộ thủ</em> và <em>phép Lục Thư</em>. Ba dòng sau lần lượt ghi: <strong>Gốc</strong> (nghĩa sơ khai trong cổ thư),
  <strong>Chuyển nghĩa</strong> (sắc thái chuyên biệt qua từng trường phái), và <strong>Tránh nhầm</strong> (lỗi dịch máy phổ biến ở nghĩa hiện đại).
</div>

<h1 class="sec-title sec-break" id="sec-stats">Tổng Quan Định Lượng Kho Tự Điển</h1>
<div class="kpi-grid">
  <div class="kpi-card"><div class="kpi-val">{n_chars_fmt}</div><div class="kpi-lbl">Chữ Hán cổ độc lập</div></div>
  <div class="kpi-card"><div class="kpi-val">{n_tv_fmt}</div><div class="kpi-lbl">Gốc Thuyết Văn ({vol_span})</div></div>
  <div class="kpi-card"><div class="kpi-val">{n_kh_fmt}</div><div class="kpi-lbl">Mục Khang Hi (1716)</div></div>
  <div class="kpi-card"><div class="kpi-val">{len(particles)}</div><div class="kpi-lbl">Hư tự logic cổ văn</div></div>
  <div class="kpi-card"><div class="kpi-val">{len(school_counts)}</div><div class="kpi-lbl">Trường phái đối chiếu</div></div>
</div>

<div class="chart-block">
  <div class="chart-title">1. Phân bố {n_chars_fmt} chữ theo 6 phép cấu tạo Lục Thư</div>
  {_svg_bar_chart(lt_rows, bar_color="#8b2500")}
</div>

<div class="chart-block">
  <div class="chart-title">2. Số lượng mục chữ gắn nhãn theo từng trường phái (một chữ có thể thuộc nhiều phái)</div>
  {_svg_bar_chart(school_rows, bar_color="#806000")}
</div>

<h1 class="sec-title sec-break" id="sec-particles">Phần I · Bảng {len(particles)} Hư Tự Ngữ Pháp Cổ Văn</h1>
<p class="lead">
  Dựa trên <em>Kinh Truyện Thích Từ</em> (<span class="han">經傳釋詞</span>, Vương Dẫn Chi, 1798). Sáu nhóm toán tử ngữ pháp giúp nhận diện đúng
  phạm vi áp dụng, mệnh đề điều kiện, cấu trúc đảo chiều và quan hệ nhân quả trong phú cổ.
</p>
<table class="data-tbl">
  <thead>
    <tr>
      <th style="width:10%;text-align:center;">Hư tự</th>
      <th style="width:14%;">Hán–Việt</th>
      <th style="width:32%;">Nhóm toán tử ngữ pháp</th>
      <th style="width:44%;">Giải nghĩa chuẩn trong cổ văn</th>
    </tr>
  </thead>
  <tbody>
    {"".join(part_rows)}
  </tbody>
</table>

<h1 class="sec-title sec-break" id="sec-thuyet-van">Phần II · {n_tv_fmt} Chữ Gốc Thuyết Văn Giải Tự</h1>
<p class="lead">
  Tuyển lục {n_tv_fmt} chữ gốc gắn trực tiếp với các quyển {vol_span} của <em>Thuyết Văn Giải Tự</em> (Hứa Thận, Đông Hán),
  sắp xếp theo sáu phép Lục Thư và thứ tự âm Hán–Việt.
</p>
{"".join(tv_sections)}

<h1 class="sec-title sec-break" id="sec-khang-hi">Phần III · {n_kh_fmt} Chữ Đối Chiếu Khang Hi Tự Điển (A–Z)</h1>
<p class="lead">
  Trọn bộ {n_kh_fmt} mục chữ đối chiếu <em>Khang Hi Tự Điển</em> (Thanh triều, 1716), sắp xếp theo thứ tự chữ cái âm Hán–Việt
  (đã tách riêng nhóm chữ <strong>Đ</strong> ngay sau <strong>D</strong>) để tiện tra cứu nhanh không bỏ sót mục nào.
</p>
<div class="dict-grid">
  {"".join(kh_blocks)}
</div>

<div class="colophon" id="sec-colophon">
  <h2 class="sub-title" style="margin-top:0;">Bảng Tóm Tắt 6 Phép Lục Thư &amp; Xuất Xứ Tài Liệu Phạm Vi Công Cộng</h2>
  <table class="data-tbl" style="margin:4pt 0 8pt;font-size:7pt;">
    <thead>
      <tr>
        <th style="width:24%;">Phép Lục Thư</th>
        <th style="width:12%;text-align:right;">Số chữ</th>
        <th style="width:64%;">Nguyên tắc cấu tạo chữ Hán cổ</th>
      </tr>
    </thead>
    <tbody>
      {"".join(
          f"<tr><td><strong>{_clean_text(vi)}</strong></td>"
          f"<td style='text-align:right;'><strong>{lt_counts[k]:,}</strong></td>".replace(",", ".")
          + f"<td>{_clean_text(desc)}</td></tr>"
          for k, vi, desc in LUC_THU_ORDER
      )}
    </tbody>
  </table>
  <ul style="margin:3pt 0 6pt 14pt;padding:0;">
    {"".join(src_lines)}
  </ul>
  <div>
    <strong>Ấn bản PDF song ngữ Hán–Việt v1.0</strong> — Kết xuất ngoại tuyến, xác định (deterministic) bằng WeasyPrint,
    sử dụng bộ phông <em>Be Vietnam Pro</em> (tiếng Việt) kết hợp <em>Kaiti TC / Kaiti SC / SimSong / Plangothic</em> (chữ Hán cổ &amp; mở rộng).
    Bản quyền biên soạn kỹ thuật: YI-Chronos (12/2026). Mọi nguồn cổ thư gốc thuộc phạm vi công cộng.
  </div>
</div>

</body>
</html>
"""


def main() -> int:
    import weasyprint

    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    if pack.get("source_license_spdx") != "PUBLIC-DOMAIN":
        raise RuntimeError("Chỉ xuất bản PDF cho kho dữ liệu PUBLIC-DOMAIN.")

    html_text = build_html(pack)
    out_pdf = ROOT / REL_PDF
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    weasyprint.HTML(
        string=html_text,
        base_url="about:blank",
        url_fetcher=_blocked_url_fetcher,
    ).write_pdf(str(out_pdf))

    import fitz

    doc = fitz.open(str(out_pdf))
    size_bytes = out_pdf.stat().st_size
    print(f"OK {REL_PDF}: {len(doc)} pages, {size_bytes:,} B ({size_bytes/1024/1024:.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
