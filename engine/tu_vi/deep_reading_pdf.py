"""Xuất tệp PDF Sổ Tay Vận Hành Lá Số (99 xu) bằng WeasyPrint.

Tuân thủ Iron Rules #7/#9:
- Thoát toàn bộ HTML (`html.escape`) chống chèn mã độc XSS.
- Trình bày sạch theo phong cách sách YI-Chronos: trang bìa mang tên khách, mục lục các phần,
  trích dẫn câu sách cổ đóng khung rõ nguồn, lời nhắc soi tâm ở cuối sách.
"""
from __future__ import annotations

import html
import re
from datetime import datetime
from zoneinfo import ZoneInfo

_LABELS = {
    "khai_de": "Mở bài",
    "menh_than": "Con người: Mệnh và Thân",
    "canh_bao": "Chỗ dễ vướng",
    "ket_tam_an": "Khép lại",
    "dan_nhap": "Dẫn nhập",
    "tong_quan": "Tổng quan",
    "menh_cuc": "Mệnh cục",
    "tinh_cach": "Tính cách",
    "ban_menh": "Bản mệnh",
    "su_nghiep": "Sự nghiệp",
    "quan_loc": "Quan lộc",
    "tai_loc": "Tài lộc",
    "tai_bach": "Tài bạch",
    "tinh_duyen": "Tình duyên",
    "phu_the": "Phu thê",
    "gia_dao": "Gia đạo",
    "tu_tuc": "Tử tức",
    "suc_khoe": "Sức khỏe",
    "tat_ach": "Tật ách",
    "phuc_duc": "Phúc đức",
    "dai_van": "Mười năm đang đi",
    "luu_nien": "Lưu niên",
    "loi_khuyen": "Gợi ý tự soi",
    "ket": "Lời kết",
    "ket_luan": "Lời kết",
}

_CAU_RE = re.compile(r"^📜 «([\s\S]+)»(?: \(([^)]*)\))?\n— (.+)$")


def _esc(val) -> str:
    return html.escape("" if val is None else str(val), quote=True)


def _humanize(key: str) -> str:
    return _LABELS.get(key) or str(key).replace("_", " ").capitalize()


def _as_text(val) -> str:
    if val is None:
        return ""
    if isinstance(val, str):
        return val
    if isinstance(val, list):
        return "\n".join(x for x in (_as_text(i) for i in val) if x)
    if isinstance(val, dict):
        return "\n".join(x for x in (_as_text(i) for i in val.values()) if x)
    return str(val)


def _bold_safe(text: str) -> str:
    parts = text.split("**")
    out = []
    for i, part in enumerate(parts):
        esc = _esc(part)
        out.append(f"<strong>{esc}</strong>" if i % 2 == 1 and len(parts) > 1 else esc)
    return "".join(out)


def _render_section_body(raw_text: str) -> str:
    blocks = [b.strip() for b in re.split(r"\n{2,}", raw_text or "") if b.strip()]
    html_parts: list[str] = []
    for block in blocks:
        m = _CAU_RE.match(block)
        if m:
            cau, han, nguon = m.group(1), m.group(2) or "", m.group(3)
            han_html = f'<div class="han">{_esc(han)}</div>' if han else ""
            html_parts.append(
                f'<blockquote class="cau-sach">'
                f'<div class="loi">«{_esc(cau)}»</div>'
                f'{han_html}'
                f'<cite>{_esc(nguon)}</cite>'
                f'</blockquote>'
            )
        else:
            rendered = _bold_safe(block).replace("\n", "<br>")
            html_parts.append(f"<p>{rendered}</p>")
    return "\n".join(html_parts)


def tach_cac_phan(phe_menh) -> list[tuple[str, str]]:
    if not phe_menh:
        return []
    if isinstance(phe_menh, str):
        t = phe_menh.strip()
        return [("Phê mệnh", t)] if t else []
    if isinstance(phe_menh, dict):
        out: list[tuple[str, str]] = []
        for k, v in phe_menh.items():
            t = _as_text(v).strip()
            if t:
                out.append((_humanize(k), t))
        return out
    return []


def render_deep_reading_html(
    *,
    person_name: str,
    birth_info: str = "",
    phe_menh,
) -> str:
    sections = tach_cac_phan(phe_menh)
    ngay_xuat = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%d/%m/%Y")
    toc_items = "".join(
        f'<li><a href="#sec-{i}">{_esc(title)}</a></li>'
        for i, (title, _) in enumerate(sections, start=1)
    )
    body_html = "".join(
        f'<section class="chapter" id="sec-{i}">'
        f'<h2>{i}. {_esc(title)}</h2>'
        f'{_render_section_body(content)}'
        f'</section>'
        for i, (title, content) in enumerate(sections, start=1)
    )
    return f"""<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <title>Sổ Tay Vận Hành Lá Số — {_esc(person_name)}</title>
  <style>
    @page {{
      size: A4;
      margin: 22mm 18mm 20mm 18mm;
      @bottom-center {{
        content: "YI-Chronos · kinhdich.online — Trang " counter(page) " / " counter(pages);
        font-size: 8.5pt;
        color: #6b7280;
      }}
    }}
    body {{
      font-family: "DejaVu Serif", "Noto Serif", Georgia, serif;
      color: #1f2937;
      line-height: 1.65;
      font-size: 10.5pt;
    }}
    .cover {{
      border: 2px solid #92400e;
      padding: 46mm 18mm;
      text-align: center;
      page-break-after: always;
      background: #fdfbf7;
    }}
    .cover .brand {{
      letter-spacing: 0.2em;
      text-transform: uppercase;
      font-size: 9.5pt;
      color: #92400e;
      margin-bottom: 14mm;
    }}
    .cover h1 {{
      font-size: 24pt;
      color: #1c1917;
      margin: 0 0 8mm;
      line-height: 1.3;
    }}
    .cover .person {{
      font-size: 16pt;
      font-weight: bold;
      color: #92400e;
      margin: 4mm 0;
    }}
    .cover .meta {{
      font-size: 10pt;
      color: #4b5563;
      margin-top: 3mm;
    }}
    .toc {{
      page-break-after: always;
    }}
    .toc h2 {{
      color: #92400e;
      border-bottom: 1px solid #d6d3d1;
      padding-bottom: 4px;
    }}
    .toc ol {{
      padding-left: 18px;
      line-height: 2;
    }}
    .toc a {{
      color: #1f2937;
      text-decoration: none;
    }}
    .chapter {{
      margin-bottom: 10mm;
    }}
    .chapter h2 {{
      color: #78350f;
      font-size: 13.5pt;
      border-bottom: 1px solid #e7e5e4;
      padding-bottom: 3px;
      margin: 8mm 0 4mm;
    }}
    .chapter p {{
      margin: 0 0 3.5mm;
      text-align: justify;
    }}
    .cau-sach {{
      margin: 3.5mm 0 4.5mm;
      padding: 3.5mm 5mm;
      border-left: 3px solid #92400e;
      background: #faf6ef;
    }}
    .cau-sach .han {{
      color: #57534e;
      font-size: 9.5pt;
      margin-top: 1.5mm;
    }}
    .cau-sach cite {{
      display: block;
      margin-top: 1.5mm;
      font-style: normal;
      font-size: 8.5pt;
      color: #6b7280;
    }}
    .disclaimer {{
      margin-top: 12mm;
      padding: 4mm 5mm;
      border-top: 1px solid #d6d3d1;
      font-size: 8.8pt;
      color: #4b5563;
      font-style: italic;
    }}
  </style>
</head>
<body>
  <div class="cover">
    <div class="brand">YI-CHRONOS · KINHDICH.ONLINE</div>
    <h1>Sổ Tay Vận Hành Lá Số</h1>
    <div class="person">{_esc(person_name)}</div>
    {f'<div class="meta">{_esc(birth_info)}</div>' if birth_info else ''}
    <div class="meta">Ngày xuất bản: {_esc(ngay_xuat)}</div>
    <div class="meta" style="margin-top: 22mm;">Đọc đồng dạng theo sách cổ · Mệnh là cách vận hành cái tính</div>
  </div>
  <div class="toc">
    <h2>Mục lục</h2>
    <ol>{toc_items}</ol>
  </div>
  {body_html}
  <div class="disclaimer">
    Lưu ý: Tử Vi mượn khung chẩn, nhân, dứt, đạo để soi tâm — không phải giáo lý Phật giáo chính thống;
    lá số giúp bạn tự quan sát cách vận hành điểm mạnh của mình, không thay tu học hay y tế và không đoán định mệnh cố định.
  </div>
</body>
</html>"""


def render_deep_reading_pdf_bytes(*, person_name: str, birth_info: str = "", phe_menh) -> bytes:
    """Trả về bytes tệp PDF chuẩn A4 qua WeasyPrint."""
    from weasyprint import HTML

    doc_html = render_deep_reading_html(
        person_name=person_name,
        birth_info=birth_info,
        phe_menh=phe_menh,
    )
    return HTML(string=doc_html).write_pdf()
