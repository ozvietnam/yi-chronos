"""Báo Mệnh PDF — compose tổng hợp tất cả luận giải Bát Tự + Hà Lạc vào 1 PDF.

Bookflow v2.0 paradigm: PDF là **artifact xuất bản chính thức** (không phải sandbox web).
Tất cả nội dung cá nhân hóa đều 100% tất định (0-LLM, Zero-PII) từ cấu trúc lá số thật.

Pipeline:
1. Cast Bát Tự + Hà Lạc
2. Run all luận giải engines (luan_giai, luu_nien, hon_nhan, su_nghiep, tai_van, suc_khoe, ha_lac_luan)
3. Enrich HTML with per-chart factual tables (4 trụ + Nạp Âm, Ngũ Hành 5 cột, Tàng Can,
   Thập Thần, Trường Sinh, Xung/Hợp/Hình/Hại, Điều hầu, Thần Sát, chặng 10 năm,
   tương tác Lưu niên theo từng trụ kể cả 2027 Đinh Mùi, và từng năm Hà Lạc)
4. Render HTML → PDF via WeasyPrint

Output: data/user_publications/Bao_Menh_<sanitized_birth>.pdf
"""

from __future__ import annotations

import html as html_lib
import math
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any


# ─── HTML template với CSS in ấn sạch (tông giấy gió / mực nâu, không tím AI) ──

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Báo Mệnh Bát Tự — {{TITLE}}</title>
<style>
@page {
  size: A4;
  margin: 20mm 18mm 20mm 18mm;
  @bottom-center {
    content: counter(page) " / " counter(pages);
    font-size: 8.5pt;
    color: #777;
  }
  @top-right {
    content: "YI-CHRONOS · Báo Mệnh Bát Tự";
    font-size: 7.5pt;
    color: #999;
  }
}
@page :first {
  @top-right { content: ""; }
}
body {
  font-family: "Georgia", "Noto Serif", "DejaVu Serif", serif;
  font-size: 10pt;
  line-height: 1.5;
  color: #1f1f1f;
}
h1 {
  font-size: 21pt;
  color: #6b3410;
  border-bottom: 3px double #a87635;
  padding-bottom: 6px;
  margin-top: 0;
}
h2 {
  font-size: 14.5pt;
  color: #6b3410;
  margin-top: 18px;
  margin-bottom: 6px;
  border-bottom: 1.5px solid #d4b08a;
  padding-bottom: 3px;
  page-break-after: avoid;
}
h3 {
  font-size: 11.5pt;
  color: #7c3f14;
  margin-top: 12px;
  margin-bottom: 4px;
  page-break-after: avoid;
}
h4 {
  font-size: 10pt;
  color: #6b3410;
  margin-top: 8px;
  margin-bottom: 3px;
}
p { margin: 5px 0; }
.cover {
  text-align: center;
  padding: 36mm 0 24mm 0;
  page-break-after: always;
}
.cover h1 {
  font-size: 30pt;
  border-bottom: none;
}
.cover .subtitle {
  font-size: 13pt;
  color: #6b3410;
  margin-top: 8px;
  font-style: italic;
}
.cover .meta {
  margin-top: 42mm;
  font-size: 10.5pt;
  color: #444;
  line-height: 1.75;
}
.cover .meta b { color: #1f1f1f; }
.cover .paradigm-quote {
  margin-top: 28mm;
  font-size: 9.5pt;
  color: #555;
  font-style: italic;
  padding: 0 24mm;
  line-height: 1.6;
}
.paradigm-note {
  background: #f5ebd9;
  border-left: 3.5px solid #a87635;
  padding: 7px 11px;
  margin: 8px 0;
  font-style: italic;
  font-size: 9.2pt;
  color: #4a3f32;
}
.section-block {
  margin: 8px 0;
  padding: 7px 10px;
  background: #fdfaf5;
  border-left: 3px solid #c89c5f;
  border-radius: 0 3px 3px 0;
  font-size: 9.5pt;
}
.fact-strip {
  margin: 7px 0 9px 0;
  padding: 7px 10px;
  background: #f8f2e7;
  border: 1px solid #dfd0b8;
  border-radius: 3px;
  font-size: 9.3pt;
}
.warning {
  background: #fdf0eb;
  border-left: 3px solid #c45c47;
}
.favorable {
  background: #f0f6e8;
  border-left: 3px solid #4e8c63;
}
.tag {
  display: inline-block;
  padding: 1px 7px;
  border-radius: 3px;
  background: #e0ccaa;
  font-size: 8.5pt;
  font-weight: bold;
  color: #5b2c0d;
  margin-right: 4px;
}
.tag-active {
  background: #6b3410;
  color: #fff;
}
table {
  border-collapse: collapse;
  width: 100%;
  margin: 7px 0;
  font-size: 9pt;
}
th, td {
  border: 1px solid #d4b08a;
  padding: 3.5px 6px;
  text-align: left;
  vertical-align: top;
}
th { background: #f3e8d4; color: #5b2c0d; font-weight: bold; }
.compact-table { font-size: 8.4pt; }
.compact-table th, .compact-table td { padding: 3px 5px; }
.row-current { background: #f8eed9; font-weight: bold; }
.el-bar-track {
  display: inline-block;
  width: 110px;
  height: 8px;
  background: #ebe2d3;
  border-radius: 2px;
  vertical-align: middle;
  overflow: hidden;
}
.el-bar-fill {
  display: block;
  height: 8px;
  border-radius: 2px;
}
ul, ol { margin: 5px 0 5px 20px; }
li { margin: 2px 0; }
.pillar-grid {
  display: table;
  width: 100%;
  margin: 8px 0;
}
.pillar-cell {
  display: table-cell;
  width: 25%;
  text-align: center;
  padding: 8px 6px;
  background: #fdfaf5;
  border: 1px solid #d4b08a;
  font-size: 9.5pt;
}
.pillar-cell .position {
  font-size: 8.5pt;
  color: #555;
  text-transform: uppercase;
  letter-spacing: 0.4px;
}
.pillar-cell .ganzhi {
  font-size: 17pt;
  color: #6b3410;
  font-weight: bold;
  margin: 4px 0 2px 0;
}
.pillar-cell .nap-am {
  font-size: 8pt;
  color: #6e5941;
  font-style: italic;
}
.closing {
  margin-top: 10px;
  padding: 7px 11px;
  background: #faf3e6;
  border-left: 3px solid #c89c5f;
  font-style: italic;
  font-size: 9.2pt;
  color: #4a3f32;
}
.footer-citation {
  margin-top: 20px;
  padding-top: 6px;
  border-top: 1px solid #d4b08a;
  font-size: 8.5pt;
  color: #777;
}
.d069-card {
  margin: 10px 0 12px 0;
  padding: 9px 11px;
  background: #fdfaf5;
  border: 1px solid #d4b08a;
  border-radius: 3px;
}
.d069-eyebrow {
  margin: 0 0 2px 0;
  font-size: 7.8pt;
  font-weight: bold;
  letter-spacing: 0.4px;
  text-transform: uppercase;
  color: #a87635;
}
.d069-heading {
  margin: 0 0 6px 0;
  font-size: 11.2pt;
  color: #6b3410;
  page-break-after: avoid;
}
.d069-metaphor {
  margin: 5px 0 8px 0;
  padding: 6px 10px;
  background: #f5ebd9;
  border-left: 3px solid #a87635;
  font-size: 9.3pt;
  color: #4a3f32;
  page-break-inside: avoid;
}
.d069-label {
  display: block;
  font-size: 7.8pt;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 0.3px;
  color: #7c3f14;
  margin-bottom: 2px;
}
.d069-chain {
  margin: 6px 0 8px 0;
  padding-left: 0;
  list-style: none;
}
.d069-step {
  margin: 4px 0;
  padding: 5px 8px;
  background: #faf3e6;
  border-left: 2.5px solid #c89c5f;
  font-size: 9.2pt;
  page-break-inside: avoid;
}
.d069-step-head {
  font-weight: bold;
  color: #6b3410;
  margin-bottom: 1px;
}
.d069-year-box {
  margin: 7px 0 6px 0;
  padding: 6px 9px;
  background: #f8f2e7;
  border: 1px solid #dfd0b8;
  border-radius: 3px;
  font-size: 9.1pt;
  page-break-inside: avoid;
}
.d069-year-title {
  margin: 0 0 4px 0;
  font-size: 9.6pt;
  font-weight: bold;
  color: #6b3410;
}
.d069-pills {
  margin: 0 0 4px 0;
}
.d069-turn {
  margin: 4px 0 0 0;
  padding-top: 4px;
  border-top: 1px dashed #d4b08a;
  color: #4a3f32;
}
.d069-sources {
  margin: 6px 0 0 0;
  padding-top: 5px;
  border-top: 1px solid #dfd0b8;
  font-size: 8.5pt;
  color: #555;
  page-break-inside: avoid;
}
.d069-sources ul {
  margin: 3px 0 0 16px;
}
.d069-sources li {
  margin: 2px 0;
}
</style>
</head>
<body>
{{BODY}}
</body>
</html>
"""

# ─── Hằng số & bảng điều tiết theo mùa sinh (tất định, không tím AI) ────────

_PILLAR_ORDER = ("year", "month", "day", "hour")
_PILLAR_LABELS = {"year": "Năm", "month": "Tháng", "day": "Ngày", "hour": "Giờ"}

_EL_COLORS = {
    "mộc": "#4e7c59",
    "hỏa": "#b8523d",
    "thổ": "#a87635",
    "kim": "#6d7478",
    "thủy": "#3d6a87",
}

_EL_LABEL = {"kim": "Kim", "mộc": "Mộc", "thủy": "Thủy", "hỏa": "Hỏa", "thổ": "Thổ"}

_CAN_XUNG: set[frozenset[str]] = {
    frozenset(("Giáp", "Canh")),
    frozenset(("Ất", "Tân")),
    frozenset(("Bính", "Nhâm")),
    frozenset(("Đinh", "Quý")),
}

_SEASON_BY_BRANCH: dict[str, tuple[str, str, str]] = {
    "Dần": ("đầu xuân", "mộc khởi sinh, còn hơi se lạnh", "sớm nắng ấm, đi bộ ngoài trời buổi sáng"),
    "Mão": ("giữa xuân", "mộc vượng đều, tiết khí ôn hòa", "giữ nhịp ngủ dậy đều, dành chỗ thoáng khí"),
    "Thìn": ("cuối xuân", "thổ ẩm giao mùa sang hạ", "dọn gọn ẩm mốc, ăn uống thanh nhẹ"),
    "Tỵ": ("đầu hạ", "hỏa khí tăng nhanh, nắng rõ", "nghỉ trưa ngắn, bổ sung nước mát"),
    "Ngọ": ("giữa hạ", "hỏa vượng cực điểm, dễ bức nhiệt", "tránh gắng sức giữa trưa, dịu ánh sáng phòng"),
    "Mùi": ("cuối hạ", "thổ khô nóng, giao mùa thu", "duy trì giờ uống nước, tránh thức khuya"),
    "Thân": ("đầu thu", "kim khí mở lối, đêm mát dần", "sắp xếp việc theo danh sách rõ ràng"),
    "Dậu": ("giữa thu", "kim vượng sắc gọn, khí hanh khô", "giữ ẩm không gian sống, thở chậm buổi tối"),
    "Tuất": ("cuối thu", "thổ ráo lạnh dần sang đông", "giữ ấm vùng cổ vai, hoàn tất đầu việc tồn"),
    "Hợi": ("đầu đông", "thủy khí tụ lại, ngày ngắn đêm dài", "tăng ánh đèn ấm, ngủ sớm hơn mùa hè"),
    "Tý": ("giữa đông", "thủy lạnh cực điểm, khí âm sâu", "giữ ấm bàn chân, ưu tiên bữa nóng chín"),
    "Sửu": ("cuối đông", "thổ ướt hàn, tích lực chờ xuân", "dưỡng sức bền, lên khung kế hoạch quý mới"),
}

_EL_PRACTICAL_CUE: dict[str, tuple[str, str, str]] = {
    "mộc": ("cây xanh, gỗ sáng, giấy tự nhiên", "Đông / Đông Nam", "khởi đầu việc nhỏ đều tay mỗi sáng"),
    "hỏa": ("ánh sáng ấm, góc làm việc thông thoáng", "Nam", "giữ nhịp trao đổi trực tiếp, gọn gàng"),
    "thổ": ("gốm mộc, tông vàng đất/be, mặt bàn vững", "Trung tâm / Tây Nam / Đông Bắc", "cố định lịch nền và ghi chép rõ mốc"),
    "kim": ("kim loại mờ, tông trắng/xám sáng, ít bày biện", "Tây / Tây Bắc", "chốt tiêu chí kiểm tra trước khi bắt tay"),
    "thủy": ("bình nước sạch, tông xanh lam đậm/đen nhám", "Bắc", "giữ lịch linh hoạt và nghỉ mắt xen kẽ"),
}

_BOILERPLATE_SENTENCE_RES = tuple(
    re.compile(pat, re.IGNORECASE)
    for pat in (
        r"Chương mở đầu của sách nêu mục đích:[^.]+?\.",
        r"Câu trong ngoặc «» là lời sách[^.]*\.",
        r"Lá số không thay cho thầy thuốc hay lời khuyên chuyên môn\.",
        r"Sách có hai lối:[^.]*?máy trùng[^.]*\.",
        r"Đem \d+ lá sách tự luận[^.]*\.",
        r"Lấy hai cách đọc cùng hành đầu[^.]*\.",
        r"Không cách nào hơn hẳn:[^.]*\.",
        r"Tác giả nói không rõ bảng lấy từ sách nào\.",
        r"Tháng tính theo tiết lệnh, tháng giêng là tháng Dần\.",
        r"Phần nhập môn dặn về vai trò của điều hầu:[^.]*\.",
        r"Sách định nghĩa: «những can chi có thể sinh trợ[^.]*\.",
        r"Sách lấy mốc 40%: từ 40% trở lên là vượng, dưới 40% là nhược\.",
        r"Bảng bên dưới chỉ ghi mỗi đại vận mang hành gì;[^.]*\.",
        r"Cũng cuốn sách ấy, cho can nặng 70%[^.]*\.",
        r"Trang theo vì ở đó tác giả nói đã kiểm nghiệm nhiều lần\.",
        r"Bài này đọc cấu trúc của lá theo hệ quy chiếu Tứ Trụ:[^.]*\.",
        r"Tài trong lá số là một thế cân bằng giữa mình và của:[^.]*\.",
        r"Làm ra và giữ được bao nhiêu còn do việc mình làm\.",
        r"Máy tính tài đứng ở đâu trong lá,[^.]*\.",
        r"Chọn nghề còn tuỳ sức học, hoàn cảnh và điều mình muốn\.",
        r"Sách coi bệnh là chỗ ngũ hành mất cân;[^.]*\.",
        r"Đây là cách nhìn của sách Tứ Trụ, không phải chẩn đoán y khoa\.",
        r"Có triệu chứng thì đi khám bác sĩ chuyên khoa;[^.]*\.",
        r"Sách dặn: «Năm ứng hạn thường tự mình giải lấy[^.]*\.",
        r"Sách kê mười lăm dấu hiệu «năm hạn»[^.]*\.",
        r"Các câu trên là dấu hiệu sách ghi lại, mỗi câu chỉ nhìn một góc của lá;[^.]*\.",
        r"Sách viết:\s*«Đại vận lưu niên hành đến vận dụng thần[^»]*»\.?",
        r"Về vận,\s*sách viết:\s*«Đại vận lưu niên hành đến vận dụng thần[^»]*»\.?",
        r"Bảng bên dưới chỉ ghi mỗi đại vận mang hành gì\.?",
        r"Sách lấy chi ngày làm cung phối hôn[^.]*\.",
        r"Đây là phép đếm,\s*không phải lời kết luận về hôn nhân\.?",
        r"Sách nói một hành «quá vượng hay quá suy»[^.]*?(?:mốc đều 20%\)|quy ước[^.]*)\.",
        r"Sách dặn về tạng phủ ứng với hành ấy[^.]*\.",
        r"Tách việc theo thứ tự ưu tiên từng quý thay vì ép xử lý đồng thời mọi mặt\.",
    )
)

_BOILERPLATE_CLEAN_RE = re.compile(r"\s{2,}")


# ─── Helpers ────────────────────────────────────────────────────────────────


def _safe_text(s: Any) -> str:
    if s is None:
        return ""
    return html_lib.escape(str(s), quote=True)


def _safe_clean(s: Any) -> str:
    """Làm sạch tên sách/tác giả/số trang hiện đại rồi thoát HTML."""
    from .public_sanitize import clean_bat_tu_public_text

    if s is None:
        return ""
    cleaned = clean_bat_tu_public_text(str(s)).strip()
    return _safe_text(cleaned)


def _strip_boilerplate(text: Any) -> str:
    """Gọt các câu diễn giải mẫu lặp giữa mọi PDF, giữ nguyên số liệu của lá số."""
    if not text:
        return ""
    out = str(text)
    for rx in _BOILERPLATE_SENTENCE_RES:
        out = rx.sub("", out)
    out = re.sub(r"\(\s*\)", "", out)
    out = _BOILERPLATE_CLEAN_RE.sub(" ", out).strip()
    out = re.sub(r"\s+([,.;:])", r"\1", out)
    return out


def _render_md_bold(s: str) -> str:
    """Convert **bold** to <b> (escaped first)."""
    if not s:
        return ""
    escaped = _safe_text(s)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", escaped)


def _now_in_tz(timezone: str) -> datetime:
    """Lấy thời điểm hiện tại theo đúng múi giờ người xem (tránh lệch ngày/năm UTC)."""
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from core import doi_gio

    try:
        return datetime.now(ZoneInfo(doi_gio.mui_hien_tai(timezone or "Asia/Ho_Chi_Minh")))
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        return datetime.now(ZoneInfo("UTC"))


def _pillar_gz(pillars: dict, key: str) -> str:
    p = pillars.get(key) if isinstance(pillars.get(key), dict) else {}
    return f"{p.get('stem', '')} {p.get('branch', '')}".strip()


def _chart_anchor(state: dict | None) -> dict[str, str]:
    """Rút khóa định danh ngắn của từng lá số để neo câu dẫn không trùng lặp."""
    st = state if isinstance(state, dict) else {}
    tt = st.get("tu_tru") if isinstance(st.get("tu_tru"), dict) else {}
    pillars = tt.get("pillars") if isinstance(tt.get("pillars"), dict) else {}
    dm = tt.get("day_master") if isinstance(tt.get("day_master"), dict) else {}
    dt = st.get("dung_than") if isinstance(st.get("dung_than"), dict) else {}
    month_p = pillars.get("month") if isinstance(pillars.get("month"), dict) else {}
    day_p = pillars.get("day") if isinstance(pillars.get("day"), dict) else {}
    y_gz = _pillar_gz(pillars, "year")
    m_gz = _pillar_gz(pillars, "month")
    d_gz = _pillar_gz(pillars, "day")
    h_gz = _pillar_gz(pillars, "hour")
    chain = " / ".join(x for x in (y_gz, m_gz, d_gz, h_gz) if x)
    return {
        "y_gz": y_gz,
        "m_gz": m_gz,
        "d_gz": d_gz,
        "h_gz": h_gz,
        "chain": chain,
        "dm_stem": str(dm.get("stem") or ""),
        "dm_el": str(dm.get("element") or ""),
        "month_branch": str(month_p.get("branch") or ""),
        "day_branch": str(day_p.get("branch") or ""),
        "dung": str(dt.get("dung_than_element") or ""),
        "hy": str(dt.get("hy_than_element") or ""),
        "ky": str(dt.get("ky_than_element") or ""),
    }


def _stem_relation_label(stem_a: str, stem_b: str) -> str:
    """Quan hệ tất định giữa 2 Thiên Can (dùng bảng chuẩn của engine)."""
    from .cach_cuc import NGU_HOP_HOA
    from .constants import ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT

    if not (stem_a in STEM_ELEMENT and stem_b in STEM_ELEMENT):
        return "—"
    if stem_a == stem_b:
        return f"đồng can ({stem_a})"
    pair = frozenset((stem_a, stem_b))
    notes: list[str] = []
    if pair in NGU_HOP_HOA:
        notes.append(f"ngũ hợp hóa {NGU_HOP_HOA[pair]}")
    if pair in _CAN_XUNG:
        notes.append("tương xung")
    ea, eb = STEM_ELEMENT[stem_a], STEM_ELEMENT[stem_b]
    if ea == eb:
        notes.append(f"tỷ hòa ({ea})")
    elif ELEMENT_GENERATES.get(ea) == eb:
        notes.append(f"{ea} sinh {eb}")
    elif ELEMENT_GENERATES.get(eb) == ea:
        notes.append(f"{eb} sinh {ea}")
    elif ELEMENT_CONTROLS.get(ea) == eb:
        notes.append(f"{ea} khắc {eb}")
    elif ELEMENT_CONTROLS.get(eb) == ea:
        notes.append(f"{eb} khắc {ea}")
    return ", ".join(notes) if notes else "trung hòa"


def _branch_relations_list(br_a: str, br_b: str) -> list[str]:
    """Tất cả quan hệ tất định giữa 2 Địa Chi (Lục Hợp/Xung/Hại/Hình/Bán Tam Hợp)."""
    from .luu_nien import LUC_HAI, LUC_HOP, LUC_XUNG, TAM_HINH_GROUPS, TAM_HOP, TU_HINH, TUONG_HINH

    if not (br_a and br_b):
        return []
    rels: list[str] = []
    pair = frozenset((br_a, br_b))
    if br_a == br_b:
        rels.append(f"tự hình ({br_a})" if br_a in TU_HINH else f"đồng chi ({br_a})")
        return rels
    if pair in LUC_HOP:
        rels.append(f"lục hợp hóa {LUC_HOP[pair]}")
    if pair in LUC_XUNG:
        rels.append("lục xung")
    if pair in LUC_HAI:
        rels.append("lục hại")
    if pair in TUONG_HINH:
        rels.append("tương hình")
    elif any(pair.issubset(g) for g in TAM_HINH_GROUPS):
        rels.append("bán tam hình")
    for el, trio in TAM_HOP.items():
        if pair.issubset(trio):
            rels.append(f"bán tam hợp {el}")
    return rels


def _element_role_tag(el: str, dung: str, hy: str, ky: str) -> str:
    if not el:
        return "trung hòa"
    if el == dung:
        return "bổ trợ chính (dụng)"
    if el == hy:
        return "hỗ trợ phụ (hỉ)"
    if el == ky:
        return "cần tiết chế (kỵ)"
    return "trung hòa"


def _format_kv_note(state: dict) -> str:
    kv = state.get("khong_vong") if isinstance(state.get("khong_vong"), dict) else {}
    chis = kv.get("chi") if isinstance(kv.get("chi"), list) else []
    return ", ".join(str(x) for x in chis if x)


# ─── Cover & Plain Dual Block ───────────────────────────────────────────────


def _resolve_birth_location(
    birth_province: str | None = None,
    birth_longitude: float | None = None,
) -> tuple[str | None, float | None, str | None, str]:
    """Chuẩn hóa nơi sinh & kinh độ theo fail-closed cho giờ mặt trời thật.

    Trả về `(prov_clean, resolved_lon, mien, source)`:
    `source` ∈ {"none", "explicit", "province", "unmatched_province"}.
    """
    from core.true_solar_time import province_mien, resolve_longitude

    prov_clean: str | None = None
    if birth_province is not None:
        if not isinstance(birth_province, str):
            raise ValueError("birth_province phải là chuỗi ký tự.")
        prov_clean = birth_province.strip() or None
        if prov_clean is not None and len(prov_clean) > 80:
            raise ValueError("birth_province vượt quá độ dài cho phép.")

    explicit_lon: float | None = None
    if birth_longitude is not None:
        if isinstance(birth_longitude, bool):
            raise ValueError("birth_longitude không nhận giá trị boolean.")
        try:
            num = float(birth_longitude)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("birth_longitude phải là số hữu hạn trong [-180, 180].") from exc
        if not math.isfinite(num) or num < -180.0 or num > 180.0:
            raise ValueError("birth_longitude phải là số hữu hạn trong [-180, 180].")
        explicit_lon = num

    resolved_lon = resolve_longitude(birth_longitude=explicit_lon, birth_province=prov_clean)
    mien = province_mien(prov_clean)
    if explicit_lon is not None:
        source = "explicit"
    elif resolved_lon is not None:
        source = "province"
    elif prov_clean is not None:
        source = "unmatched_province"
    else:
        source = "none"
    return prov_clean, resolved_lon, mien, source


def _format_longitude_vi(lon: float) -> str:
    hemisphere = "Đ" if lon >= 0 else "T"
    return f"{abs(lon):.2f}°{hemisphere}"


def _format_birth_location_note(
    prov_clean: str | None,
    resolved_lon: float | None,
    source: str,
) -> str:
    if source == "none":
        return ""
    if source == "explicit" and resolved_lon is not None:
        lon_txt = _format_longitude_vi(resolved_lon)
        place_part = f"{_safe_text(prov_clean)} · " if prov_clean else ""
        return (
            f"<b>Nơi sinh &amp; giờ mặt trời thật</b>: {place_part}kinh độ {lon_txt} "
            f"(Tứ Trụ áp giờ mặt trời thật; Hà Lạc hiện tính theo giờ đồng hồ múi giờ đã chọn)<br>"
        )
    if source == "province" and prov_clean and resolved_lon is not None:
        lon_txt = _format_longitude_vi(resolved_lon)
        return (
            f"<b>Nơi sinh &amp; giờ mặt trời thật</b>: {_safe_text(prov_clean)} ({lon_txt}) "
            f"(Tứ Trụ áp giờ mặt trời thật; Hà Lạc hiện tính theo giờ đồng hồ múi giờ đã chọn)<br>"
        )
    if source == "unmatched_province" and prov_clean:
        return (
            f"<b>Nơi sinh</b>: {_safe_text(prov_clean)} "
            f"(chưa khớp bảng kinh độ tỉnh — Tứ Trụ và Hà Lạc tính theo giờ đồng hồ múi giờ đã chọn)<br>"
        )
    return ""


def _compose_cover(
    birth: str,
    gender: str,
    tu_tru: dict,
    issued_at: datetime | None = None,
    *,
    state: dict | None = None,
    birth_location_note: str = "",
) -> str:
    from .compatibility import NAP_AM_NAMES

    p = tu_tru["pillars"]
    ts = issued_at if issued_at is not None else _now_in_tz("Asia/Ho_Chi_Minh")
    lunar = tu_tru.get("lunar") if isinstance(tu_tru.get("lunar"), dict) else {}
    solar_term = tu_tru.get("solar_term") if isinstance(tu_tru.get("solar_term"), dict) else {}
    st_info = _chart_anchor(state)

    cells: list[str] = []
    for key, label in (("year", "Trụ Năm"), ("month", "Trụ Tháng"), ("day", "Trụ Ngày"), ("hour", "Trụ Giờ")):
        pp = p.get(key) if isinstance(p.get(key), dict) else {}
        stem = str(pp.get("stem") or "")
        branch = str(pp.get("branch") or "")
        na = NAP_AM_NAMES.get((stem, branch)) or ""
        gz_style = ' style="color:#a87635"' if key == "day" else ""
        na_html = f'<div class="nap-am">{_safe_text(na)}</div>' if na else ""
        cells.append(
            f'<div class="pillar-cell">'
            f'<div class="position">{label}</div>'
            f'<div class="ganzhi"{gz_style}>{_safe_text(stem)}<br>{_safe_text(branch)}</div>'
            f'{na_html}</div>'
        )

    extra_lines: list[str] = []
    if lunar.get("date_str"):
        leap = " (tháng nhuận)" if lunar.get("is_leap_month") else ""
        wd = f" · {lunar['weekday_vi']}" if lunar.get("weekday_vi") else ""
        extra_lines.append(f'<b>Âm lịch</b>: {_safe_text(lunar["date_str"])}{leap}{_safe_text(wd)}<br>')
    if solar_term.get("name_vi"):
        extra_lines.append(f'<b>Tiết khí</b>: {_safe_text(solar_term["name_vi"])}<br>')
    if st_info["dung"] or st_info["ky"]:
        extra_lines.append(
            f'<b>Cân bằng hành</b>: dụng {_safe_text(st_info["dung"])} · '
            f'hỉ {_safe_text(st_info["hy"])} · kỵ {_safe_text(st_info["ky"])}<br>'
        )
    if birth_location_note:
        extra_lines.append(birth_location_note)

    return f"""
<div class="cover">
  <h1>📜 Báo Mệnh Bát Tự</h1>
  <div class="subtitle">Hồ sơ cấu trúc { _safe_text(st_info['chain'] or 'Tứ Trụ') } · Hà Lạc · YI-CHRONOS</div>
  <div class="pillar-grid" style="margin-top:34mm">
    {''.join(cells)}
  </div>
  <div class="meta">
    <b>Sinh thần</b>: {_safe_text(birth)} ({_safe_text(gender)})<br>
    <b>Nhật Chủ</b>: {_safe_text(tu_tru['day_master']['stem'])} ({_safe_text(tu_tru['day_master']['element'])})<br>
    {''.join(extra_lines)}<b>Ngày phát hành</b>: {ts.strftime('%d/%m/%Y %H:%M')}
  </div>
  <div class="paradigm-quote">
    Hồ sơ này đọc cấu trúc của lá số theo hệ quy chiếu cổ truyền: không đoán trước việc gì sẽ xảy ra,
    và không thay cho lời khuyên của thầy thuốc hay người có chuyên môn.
  </div>
</div>
"""


def _compose_plain_dual_block(state: dict) -> str:
    """Trang đọc nhanh đời thường 2027 (Tầng 1, thuần tất định, 0 LLM, thoát HTML an toàn)."""
    from .compatibility import NAP_AM_NAMES
    from .dung_than_plain import dung_than_method_plain_pair, dung_than_role_plain_pair
    from .nap_am_plain import nap_am_plain_pair
    from .ngu_hanh_plain import ngu_hanh_plain_pair
    from .thap_than_plain import thien_can_plain_pair

    tu_tru = state.get("tu_tru") if isinstance(state.get("tu_tru"), dict) else {}
    pillars = tu_tru.get("pillars") if isinstance(tu_tru.get("pillars"), dict) else {}
    dm = tu_tru.get("day_master") if isinstance(tu_tru.get("day_master"), dict) else {}
    yr = pillars.get("year") if isinstance(pillars.get("year"), dict) else {}
    dt = state.get("dung_than") if isinstance(state.get("dung_than"), dict) else {}

    items: list[str] = []
    dm_pair = thien_can_plain_pair(dm.get("stem"))
    if dm_pair:
        items.append(
            f'<div class="section-block"><b>Nhật Chủ · {_safe_text(dm_pair["plain_label"])} '
            f'({_safe_text(dm_pair["canonical_name"])})</b><br>'
            f'{_safe_text(dm_pair["tuong_thien_nhien"])} · Đời sống 2027: '
            f'{_safe_text(str(dm_pair["tuong_doi_song_hien_dai"]).rstrip("."))}. '
            f'{_safe_text(dm_pair["dieu_tiet"])}</div>'
        )

    na_name = NAP_AM_NAMES.get((yr.get("stem"), yr.get("branch")))
    na_pair = nap_am_plain_pair(na_name)
    if na_pair:
        items.append(
            f'<div class="section-block"><b>Nạp Âm năm sinh · {_safe_text(na_pair["plain_label"])} '
            f'({_safe_text(na_pair["canonical_name"])})</b><br>'
            f'{_safe_text(na_pair["tuong_thien_nhien"])} · Đời sống 2027: '
            f'{_safe_text(str(na_pair["tuong_doi_song_hien_dai"]).rstrip("."))}. '
            f'{_safe_text(na_pair["dieu_tiet"])}</div>'
        )

    for code, field in (
        ("dung", "dung_than_element"),
        ("hy", "hy_than_element"),
        ("ky", "ky_than_element"),
    ):
        role = dung_than_role_plain_pair(code)
        el = ngu_hanh_plain_pair(dt.get(field))
        if role and el:
            items.append(
                f'<div class="section-block"><b>{_safe_text(role["plain_label"])} '
                f'({_safe_text(el["label_vi"])})</b><br>'
                f'{_safe_text(role["tuong_thien_nhien"])} · Đời sống 2027: '
                f'{_safe_text(str(role["tuong_doi_song_hien_dai"]).rstrip("."))}. '
                f'{_safe_text(role["dieu_tiet"])}</div>'
            )

    raw_pp = dt.get("phuong_phap") if isinstance(dt, dict) else None
    mcode = (
        {"cách đặc biệt": "chuyen_vuong_tong", "cách phổ thông": "phu_uc"}.get(raw_pp)
        if isinstance(raw_pp, str)
        else None
    )
    mp = dung_than_method_plain_pair(mcode) if mcode else None
    if mp:
        items.append(
            f'<div class="section-block"><b>Phép cân bằng chính · {_safe_text(mp["plain_label"])} '
            f'({_safe_text(mp["classical_name"])})</b><br>'
            f'{_safe_text(mp["tuong_thien_nhien"])} · Đời sống 2027: '
            f'{_safe_text(str(mp["tuong_doi_song_hien_dai"]).rstrip("."))}. '
            f'{_safe_text(mp["dieu_tiet"])}</div>'
        )

    month = pillars.get("month") if isinstance(pillars.get("month"), dict) else {}
    if dm.get("stem") and month.get("branch"):
        from .seasonal_bridges import get_seasonal_bridge

        try:
            br = get_seasonal_bridge(str(dm["stem"]), str(month["branch"]))
        except (ValueError, KeyError, TypeError):
            br = None
        if isinstance(br, dict):
            bt_img = br.get("bat_tu_imagery") if isinstance(br.get("bat_tu_imagery"), dict) else {}
            cd = br.get("chu_dich") if isinstance(br.get("chu_dich"), dict) else {}
            dy = br.get("dong_y_nhip_song") if isinstance(br.get("dong_y_nhip_song"), dict) else {}
            if bt_img.get("title_vi"):
                items.append(
                    f'<div class="section-block"><b>Khí hậu mùa sinh (10×12) · '
                    f'{_safe_text(bt_img["title_vi"])}</b><br>'
                    f'Đời sống 2027: {_safe_text(str(bt_img.get("tuong_doi_song_hien_dai") or "").rstrip("."))}. '
                    f'{_safe_text(str(bt_img.get("co_che_can_bang_vi") or "").rstrip("."))}.</div>'
                )
            if cd.get("full_name_vi") or dy.get("routine_vi"):
                cd_line = (
                    f'Chu Dịch — {_safe_text(cd["full_name_vi"])}: '
                    f'{_safe_text(str(cd.get("lesson_vi") or "").rstrip("."))}. '
                    if cd.get("full_name_vi")
                    else ""
                )
                dy_line = (
                    f'Nhịp sinh hoạt Đông Y: {_safe_text(str(dy["routine_vi"]).rstrip("."))}. '
                    f'{_safe_text(dy.get("medical_guard_vi") or "")}'
                    if dy.get("routine_vi")
                    else ""
                )
                items.append(
                    f'<div class="section-block"><b>Liên thông Chu Dịch × Đông Y</b><br>'
                    f'{cd_line}{dy_line}</div>'
                )

    dv = state.get("dai_van") if isinstance(state.get("dai_van"), dict) else {}
    cur_dv = dv.get("current_dai_van") if isinstance(dv.get("current_dai_van"), dict) else None
    if cur_dv:
        sp = cur_dv.get("stem_plain") if isinstance(cur_dv.get("stem_plain"), dict) else {}
        np_ = cur_dv.get("nap_am_plain") if isinstance(cur_dv.get("nap_am_plain"), dict) else {}
        labels = [str(x) for x in (sp.get("plain_label"), np_.get("plain_label")) if x]
        if labels:
            sa = cur_dv.get("start_age")
            ea = cur_dv.get("end_age")
            has_range = sa not in (None, "") and ea not in (None, "")
            age_span = f" ({_safe_text(sa)}–{_safe_text(ea)} tuổi)" if has_range else ""
            modern = str(
                np_.get("tuong_doi_song_hien_dai")
                or sp.get("tuong_doi_song_hien_dai")
                or ""
            ).strip().rstrip(".")
            detail = f" — {_safe_text(modern)}." if modern else ""
            items.append(
                f'<div class="section-block"><b>Chặng Đại Vận hiện tại{age_span}</b><br>'
                f'{_safe_text(" · ".join(labels))}{detail}</div>'
            )

    if isinstance(pillars, dict) and all(isinstance(pillars.get(k), dict) for k in _PILLAR_ORDER):
        try:
            from .holistic_verifier import verify_holistic_bat_tu

            hv = verify_holistic_bat_tu(pillars, include_imagery=False)
            headline = str((hv.get("tier1_plain_vi") or {}).get("headline") or "").strip().rstrip(".")
            combos = hv.get("combo_checks") if isinstance(hv.get("combo_checks"), dict) else {}
            summary = str(combos.get("summary_vi") or "").strip().rstrip(".")
            extras: list[str] = []
            tkdx = combos.get("thien_khac_dia_xung") or []
            if tkdx:
                lbls = ", ".join(str(x.get("label") or "") for x in tkdx if isinstance(x, dict) and x.get("label"))
                if lbls:
                    extras.append(f"Cặp trụ ngược cả can chi: {lbls} (đối chiếu trọn 4 trụ)")
            thvx = combos.get("tham_hop_vong_xung") or []
            if thvx:
                lbls = ", ".join(
                    f"{x.get('position')} ({x.get('branch')})"
                    for x in thvx
                    if isinstance(x, dict) and x.get("position") and x.get("branch")
                )
                if lbls:
                    extras.append(f"Lực hợp làm dịu xung tại: {lbls}")
            body_lines = [s for s in (headline, summary, *extras) if s]
            if body_lines:
                rendered = "<br>".join(f"{_safe_text(ln)}." for ln in body_lines)
                items.append(
                    '<div class="section-block"><b>Tổng quan tổ hợp toàn cục (chống Đoạn kiến)</b><br>'
                    f'{rendered}</div>'
                )
        except (ValueError, KeyError, TypeError):
            pass

    if not items:
        return ""
    return (
        '<h2>0. Đọc nhanh bằng ngôn ngữ đời thường 2027</h2>'
        '<div class="paradigm-note">Các hình tượng dưới đây giúp đọc cấu trúc lá số dễ hiểu — '
        'không đoán cứng số phận, không phải bùa chú hay chẩn đoán y khoa.</div>'
        + "\n".join(items)
    )


# ─── Khối dữ liệu thực cá nhân hóa cho từng lá số (0-LLM, tất định) ─────────


def _build_pillar_matrix_html(state: dict) -> str:
    """Bảng 4 trụ chi tiết: Can Chi, Nạp Âm, Tàng Can, Thập Thần, Trường Sinh, Không Vong."""
    from .compatibility import NAP_AM_NAMES

    tt = state.get("tu_tru") if isinstance(state.get("tu_tru"), dict) else {}
    pillars = tt.get("pillars") if isinstance(tt.get("pillars"), dict) else {}
    if not all(isinstance(pillars.get(k), dict) for k in _PILLAR_ORDER):
        return ""
    ts_map = (
        state.get("truong_sinh", {}).get("pillars", {})
        if isinstance(state.get("truong_sinh"), dict)
        else {}
    )
    kv_chis = set(
        (state.get("khong_vong") or {}).get("chi") or []
        if isinstance(state.get("khong_vong"), dict)
        else []
    )
    lc = state.get("lay_cung") if isinstance(state.get("lay_cung"), dict) else {}
    na_map = lc.get("nap_am") if isinstance(lc.get("nap_am"), dict) else {}

    rows = [
        '<h3>Bản đồ chi tiết 4 trụ, Nạp Âm, Tàng Can & Trường Sinh</h3>',
        '<table class="compact-table"><tr>'
        '<th>Trụ</th><th>Can Chi & hành</th><th>Nạp Âm</th>'
        '<th>Thập Thần lộ</th><th>Tàng Can chi tiết</th><th>Trường Sinh</th></tr>',
    ]
    for pos in _PILLAR_ORDER:
        p = pillars[pos]
        stem, branch = str(p.get("stem") or ""), str(p.get("branch") or "")
        s_el, b_el = str(p.get("stem_element") or ""), str(p.get("branch_element") or "")
        s_pol, b_pol = str(p.get("stem_polarity") or ""), str(p.get("branch_polarity") or "")
        s_do = p.get("stem_do")
        do_txt = f" · {s_do:.0f}đ" if isinstance(s_do, (int, float)) else ""
        na_obj = na_map.get(pos) if isinstance(na_map.get(pos), dict) else {}
        na_ten = str(na_obj.get("ten") or NAP_AM_NAMES.get((stem, branch)) or "—")
        na_hanh = f" ({na_obj['hanh']})" if na_obj.get("hanh") else ""
        tang_items = p.get("hidden_stems_with_thap_than") or []
        tang_txt = ", ".join(
            f"{it['stem']} ({it['thap_than']})"
            for it in tang_items
            if isinstance(it, dict) and it.get("stem") and it.get("thap_than")
        ) or ", ".join(str(x) for x in (p.get("hidden_stems") or [])) or "—"
        ts_p = ts_map.get(pos) if isinstance(ts_map.get(pos), dict) else {}
        ts_txt = (
            f"{ts_p.get('phase', '—')} ({ts_p.get('strength_score', 0):+d})"
            if ts_p.get("phase")
            else "—"
        )
        kv_badge = ' <span class="tag">Không vong</span>' if branch in kv_chis else ""
        visible_tt = str(p.get("stem_thap_than") or "Bản mệnh")
        if visible_tt == "Bản thân":
            visible_tt = "Bản mệnh (can ngày)"
        rows.append(
            f'<tr><td><b>{_PILLAR_LABELS[pos]}</b></td>'
            f'<td><b>{_safe_text(stem)} {_safe_text(branch)}</b>{kv_badge}<br>'
            f'{_safe_text(s_el)}/{_safe_text(b_el)} ({_safe_text(s_pol)}/{_safe_text(b_pol)}){_safe_text(do_txt)}</td>'
            f'<td>{_safe_text(na_ten)}{_safe_text(na_hanh)}</td>'
            f'<td>{_safe_text(visible_tt)}</td>'
            f'<td>{_safe_text(tang_txt)}</td>'
            f'<td>{_safe_text(ts_txt)}</td></tr>'
        )
    rows.append("</table>")

    extras: list[str] = []
    tn = lc.get("thai_nguyen") if isinstance(lc.get("thai_nguyen"), dict) else {}
    if tn.get("can") and tn.get("chi"):
        extras.append(f'<b>Thai nguyên</b>: {_safe_text(tn["can"])} {_safe_text(tn["chi"])} ({_safe_text(tn.get("ten") or "")}, {_safe_text(tn.get("hanh") or "")})')
    cm = lc.get("cung_menh") if isinstance(lc.get("cung_menh"), dict) else {}
    if cm.get("can") and cm.get("chi"):
        extras.append(f'<b>Cung mệnh</b>: {_safe_text(cm["can"])} {_safe_text(cm["chi"])} ({_safe_text(cm.get("ten") or "")}, {_safe_text(cm.get("hanh") or "")})')
    if kv_chis:
        extras.append(f'<b>Chi không vong</b>: {_safe_text(", ".join(sorted(kv_chis)))}')
    ts_total = (state.get("truong_sinh") or {}).get("total_strength_score") if isinstance(state.get("truong_sinh"), dict) else None
    ts_start = (state.get("truong_sinh") or {}).get("truong_sinh_start_branch") if isinstance(state.get("truong_sinh"), dict) else None
    if ts_start is not None:
        extras.append(f'<b>Khởi Trường Sinh tại</b>: {_safe_text(ts_start)} (tổng điểm {ts_total:+d})' if isinstance(ts_total, int) else f'<b>Khởi Trường Sinh tại</b>: {_safe_text(ts_start)}')
    if extras:
        rows.append(f'<div class="fact-strip">{" · ".join(extras)}</div>')
    return "\n".join(rows)


def _build_element_breakdown_html(state: dict) -> str:
    """Biểu đồ ngang tỷ lệ 5 hành + dòng sinh khắc theo cấu hình thật của lá số."""
    from .constants import ELEMENT_CONTROLS, ELEMENT_GENERATES, FIVE_ELEMENTS

    nh = state.get("ngu_hanh") if isinstance(state.get("ngu_hanh"), dict) else {}
    counts = nh.get("counts") if isinstance(nh.get("counts"), dict) else {}
    if not counts:
        return ""
    total = sum(float(counts.get(e, 0.0) or 0.0) for e in FIVE_ELEMENTS)
    if total <= 0:
        return ""
    anchor = _chart_anchor(state)
    ordered = sorted(FIVE_ELEMENTS, key=lambda e: float(counts.get(e, 0.0) or 0.0), reverse=True)
    max_val = max(float(counts.get(ordered[0], 0.0) or 0.0), 0.1)

    rows = [
        '<h3>Tỷ lệ Ngũ Hành 5 cột của lá số</h3>',
        '<table class="compact-table"><tr><th>Hành</th><th>Trọng số</th><th>Tỷ lệ</th><th>Biểu đồ</th><th>Vai trò trong lá</th></tr>',
    ]
    for el in ordered:
        val = float(counts.get(el, 0.0) or 0.0)
        pct = (val / total) * 100.0
        width = max(2, int(round((val / max_val) * 100)))
        role = _element_role_tag(el, anchor["dung"], anchor["hy"], anchor["ky"])
        color = _EL_COLORS.get(el, "#8b6d4b")
        rows.append(
            f'<tr><td><b>{_EL_LABEL[el]}</b></td>'
            f'<td>{val:.1f}</td>'
            f'<td>{pct:.1f}%</td>'
            f'<td><span class="el-bar-track"><span class="el-bar-fill" style="width:{width}%;background:{color}"></span></span></td>'
            f'<td>{_safe_text(role)}</td></tr>'
        )
    rows.append("</table>")

    top_el, low_el = ordered[0], ordered[-1]
    rel_note = ""
    if ELEMENT_GENERATES.get(top_el) == low_el:
        rel_note = f"{_EL_LABEL[top_el]} sinh {_EL_LABEL[low_el]}, mạch trội dễ dẫn khí bù vào hành yếu."
    elif ELEMENT_CONTROLS.get(top_el) == low_el:
        rel_note = f"{_EL_LABEL[top_el]} khắc {_EL_LABEL[low_el]}, chênh lệch hai cực cần hành điều tiết trung gian."
    elif top_el != low_el:
        rel_note = f"Hành nổi nhất là {_EL_LABEL[top_el]} ({float(counts.get(top_el,0))/total*100:.1f}%), mỏng nhất là {_EL_LABEL[low_el]} ({float(counts.get(low_el,0))/total*100:.1f}%)."
    if rel_note:
        rows.append(f'<p>{_safe_text(rel_note)}</p>')
    return "\n".join(rows)


def _build_thap_than_inventory_html(state: dict) -> str:
    """So sánh Thập Thần lộ, ẩn trong tàng can, và vắng mặt trên 10 thần."""
    from .constants import THAP_THAN_NAMES

    dist = state.get("thap_than_distribution") if isinstance(state.get("thap_than_distribution"), dict) else {}
    tt = state.get("tu_tru") if isinstance(state.get("tu_tru"), dict) else {}
    pillars = tt.get("pillars") if isinstance(tt.get("pillars"), dict) else {}
    vis = dist.get("visible") if isinstance(dist.get("visible"), dict) else {}
    hid = dist.get("hidden") if isinstance(dist.get("hidden"), dict) else {}
    if not (vis or hid):
        return ""

    vis_places: dict[str, list[str]] = {}
    hid_places: dict[str, list[str]] = {}
    for pos in _PILLAR_ORDER:
        p = pillars.get(pos) if isinstance(pillars.get(pos), dict) else {}
        stt = p.get("stem_thap_than")
        if stt and stt != "Bản thân":
            vis_places.setdefault(str(stt), []).append(f"{_PILLAR_LABELS[pos]} ({p.get('stem','')})")
        for h in p.get("hidden_stems_with_thap_than") or []:
            if isinstance(h, dict) and h.get("thap_than"):
                hid_places.setdefault(str(h["thap_than"]), []).append(f"{p.get('branch','')}→{h.get('stem','')}")

    absent = [name for name in THAP_THAN_NAMES if not vis.get(name) and not hid.get(name)]
    dominant = sorted(
        ((n, int(vis.get(n, 0)) * 2 + int(hid.get(n, 0))) for n in THAP_THAN_NAMES if vis.get(n) or hid.get(n)),
        key=lambda x: x[1],
        reverse=True,
    )
    top_names = ", ".join(f"{n} (lộ {vis.get(n,0)} / ẩn {hid.get(n,0)})" for n, _ in dominant[:4])

    parts = [
        '<h3>Kiểm kê 10 Thập Thần: nổi bật, ẩn tàng và vắng mặt</h3>',
        f'<div class="fact-strip"><b>Nhóm hiện rõ nhất</b>: {_safe_text(top_names or "—")}'
        + (f' · <b>Chưa xuất hiện trong 4 trụ</b>: {_safe_text(", ".join(absent))}' if absent else ' · <b>Đủ cả 10 nhóm</b>')
        + '</div>',
        '<table class="compact-table"><tr><th>Thập Thần</th><th>Lộ trên can</th><th>Ẩn trong chi</th></tr>',
    ]
    for name in THAP_THAN_NAMES:
        if not vis.get(name) and not hid.get(name):
            continue
        v_txt = f"{vis.get(name, 0)} — {', '.join(vis_places.get(name, []))}" if vis.get(name) else "—"
        h_txt = f"{hid.get(name, 0)} — {', '.join(hid_places.get(name, []))}" if hid.get(name) else "—"
        parts.append(f'<tr><td><b>{_safe_text(name)}</b></td><td>{_safe_text(v_txt)}</td><td>{_safe_text(h_txt)}</td></tr>')
    parts.append("</table>")
    return "\n".join(parts)


def _build_natal_interactions_html(state: dict) -> str:
    """Mạng lưới xung, hợp, hình, hại, tam hợp, tam hội thật giữa 4 trụ gốc."""
    from .luu_nien import TAM_HOI, TAM_HOP

    tt = state.get("tu_tru") if isinstance(state.get("tu_tru"), dict) else {}
    pillars = tt.get("pillars") if isinstance(tt.get("pillars"), dict) else {}
    if not all(isinstance(pillars.get(k), dict) for k in _PILLAR_ORDER):
        return ""

    hits: list[str] = []
    branches = {pos: str(pillars[pos].get("branch") or "") for pos in _PILLAR_ORDER}
    stems = {pos: str(pillars[pos].get("stem") or "") for pos in _PILLAR_ORDER}
    br_set = set(branches.values())

    for el, trio in TAM_HOP.items():
        if trio.issubset(br_set):
            pos_list = ", ".join(
                f"{_PILLAR_LABELS[k]}({_safe_text(branches[k])})"
                for k in _PILLAR_ORDER if branches[k] in trio
            )
            hits.append(f"<b>Tam hợp cục {_safe_text(_EL_LABEL[el])}</b>: {pos_list}.")
    for trio, (el, direction, season) in TAM_HOI.items():
        if trio.issubset(br_set):
            pos_list = ", ".join(
                f"{_PILLAR_LABELS[k]}({_safe_text(branches[k])})"
                for k in _PILLAR_ORDER if branches[k] in trio
            )
            hits.append(
                f"<b>Tam hội mùa {_safe_text(season)} ({_safe_text(_EL_LABEL[el])}, phương {_safe_text(direction)})</b>: {pos_list}."
            )

    for i in range(len(_PILLAR_ORDER)):
        for j in range(i + 1, len(_PILLAR_ORDER)):
            pa, pb = _PILLAR_ORDER[i], _PILLAR_ORDER[j]
            sa, sb = stems[pa], stems[pb]
            ba, bb = branches[pa], branches[pb]
            sr = _stem_relation_label(sa, sb)
            br_rels = _branch_relations_list(ba, bb)
            interesting_stem = any(k in sr for k in ("ngũ hợp", "tương xung", "đồng can"))
            if interesting_stem or br_rels:
                desc_bits: list[str] = []
                if interesting_stem:
                    desc_bits.append(f"can {_safe_text(sa)}–{_safe_text(sb)}: {_safe_text(sr)}")
                if br_rels:
                    desc_bits.append(
                        f"chi {_safe_text(ba)}–{_safe_text(bb)}: {_safe_text(', '.join(br_rels))}"
                    )
                hits.append(
                    f"Trụ {_PILLAR_LABELS[pa]} ({_safe_text(sa)} {_safe_text(ba)}) ↔ "
                    f"Trụ {_PILLAR_LABELS[pb]} ({_safe_text(sb)} {_safe_text(bb)}): "
                    + "; ".join(desc_bits) + "."
                )

    kv_txt = _format_kv_note(state)
    parts = ['<h3>Mạng lưới xung, hợp, hình, hại giữa 4 trụ gốc</h3>']
    if hits:
        parts.append("<ul>" + "".join(f"<li>{h}</li>" for h in hits) + "</ul>")
    else:
        parts.append(
            f'<p>Bốn địa chi {_safe_text("–".join(branches[k] for k in _PILLAR_ORDER))} '
            f'không tạo cặp hợp, xung, hình hay hại trực tiếp.</p>'
        )
    if kv_txt:
        in_kv = [f"{_PILLAR_LABELS[k]} ({branches[k]})" for k in _PILLAR_ORDER if branches[k] in kv_txt]
        kv_pos = f" Chạm trực tiếp tại: {', '.join(in_kv)}." if in_kv else " Không trụ nào trùng chi không vong."
        parts.append(
            f'<p>Chi không vong tính từ trụ ngày {_safe_text(stems["day"])} {_safe_text(branches["day"])}: '
            f'<b>{_safe_text(kv_txt)}</b>.{_safe_text(kv_pos)}</p>'
        )
    return "\n".join(parts)


def _build_four_pillar_story_html(state: dict) -> str:
    """Diễn giải mạch 4 trụ theo đời sống thực (gắn đúng từng trụ, Nạp Âm, Tàng Can, Trường Sinh)."""
    from .compatibility import NAP_AM_NAMES

    tt = state.get("tu_tru") if isinstance(state.get("tu_tru"), dict) else {}
    pillars = tt.get("pillars") if isinstance(tt.get("pillars"), dict) else {}
    if not all(isinstance(pillars.get(k), dict) for k in _PILLAR_ORDER):
        return ""
    ts_map = (state.get("truong_sinh") or {}).get("pillars") if isinstance(state.get("truong_sinh"), dict) else {}
    na_map = (state.get("lay_cung") or {}).get("nap_am") if isinstance(state.get("lay_cung"), dict) else {}
    role_hints = {
        "year": "nền gia đình và gốc lớn lên",
        "month": "môi trường rèn nghề và tiết khí mùa sinh",
        "day": "trục tự thân và cách giữ cam kết",
        "hour": "cách chốt việc về sau và khoảng riêng tư",
    }
    lines = ["<h3>Đọc liền mạch 4 chặng gốc của lá số</h3>", "<ul>"]
    for pos in _PILLAR_ORDER:
        p = pillars[pos]
        stem, branch = str(p.get("stem") or ""), str(p.get("branch") or "")
        s_el, b_el = str(p.get("stem_element") or ""), str(p.get("branch_element") or "")
        na_obj = na_map.get(pos) if isinstance(na_map.get(pos), dict) else {}
        na_ten = str(na_obj.get("ten") or NAP_AM_NAMES.get((stem, branch)) or "—")
        phase = str((ts_map.get(pos) or {}).get("phase") or "—") if isinstance(ts_map, dict) else "—"
        hid_txt = ", ".join(
            f"{it['stem']} ({it['thap_than']})"
            for it in (p.get("hidden_stems_with_thap_than") or [])
            if isinstance(it, dict) and it.get("stem") and it.get("thap_than")
        ) or "—"
        lines.append(
            f"<li><b>Trụ {_PILLAR_LABELS[pos]} {_safe_text(stem)} {_safe_text(branch)}</b> "
            f"({_safe_text(na_ten)}, {_safe_text(s_el)}–{_safe_text(b_el)}, Trường Sinh <i>{_safe_text(phase)}</i>): "
            f"đại diện cho {role_hints[pos]}; lực ẩn bên trong gồm {_safe_text(hid_txt)}.</li>"
        )
    lines.append("</ul>")
    return "\n".join(lines)


def _build_dieu_hau_card_html(state: dict) -> str:
    """Điều hầu cụ thể theo mùa sinh + gợi ý cân bằng Dụng/Hỷ/Kỵ thần đời thường."""
    dt = state.get("dung_than") if isinstance(state.get("dung_than"), dict) else {}
    dh = dt.get("dieu_hau") if isinstance(dt.get("dieu_hau"), dict) else {}
    anchor = _chart_anchor(state)
    dung, hy, ky = anchor["dung"], anchor["hy"], anchor["ky"]
    if not (dung or dh):
        return ""
    m_br = anchor["month_branch"]
    season_name, climate_desc, rhythm_tip = _SEASON_BY_BRANCH.get(
        m_br, ("theo tiết khí", "nhịp giao mùa", "duy trì giờ nghỉ đều đặn")
    )
    dung_cue = _EL_PRACTICAL_CUE.get(dung, ("môi trường thoáng", "hướng thuận sáng", "chia nhỏ việc"))
    ky_cue = _EL_PRACTICAL_CUE.get(ky, ("", "", ""))
    can_dh = ", ".join(str(x) for x in (dh.get("cac_can") or []) if x)
    hanh_dh = ", ".join(str(x) for x in (dh.get("cac_hanh") or []) if x)
    agree_note = ""
    if dh.get("hanh_dau"):
        agree_note = (
            f"Hành điều hầu đứng đầu là <b>{_safe_text(dh['hanh_dau'])}</b> "
            f"({'trùng' if dh.get('trung_cach_mot') else 'khác'} hành cân bằng chính <b>{_safe_text(dung)}</b>)."
        )
    lines = [
        f'<div class="fact-strip">'
        f'<b>Điều hầu mùa sinh</b>: bản mệnh (can ngày) <b>{_safe_text(anchor["dm_stem"])}</b> sinh tháng '
        f'<b>{_safe_text(m_br)}</b> ({_safe_text(season_name)}, {_safe_text(climate_desc)}).'
    ]
    if can_dh:
        lines.append(f' Nhóm can điều hòa ưu tiên: <b>{_safe_text(can_dh)}</b> ({_safe_text(hanh_dh)}).')
    if agree_note:
        lines.append(f' {agree_note}')
    lines.append(
        f'<br><b>Gợi ý nhịp sống thực tế</b>: ưu tiên { _safe_text(rhythm_tip) }; '
        f'không gian mang nét {_safe_text(dung_cue[0])} ({_safe_text(dung_cue[1])}) để bồi hành {_safe_text(dung)}; '
        f'{_safe_text(dung_cue[2])}.'
    )
    if ky and ky_cue[1]:
        lines.append(f' Khi gặp dồn việc thuộc hành {_safe_text(ky)}, giảm bớt yếu tố quá mạnh thay vì kiêng cực đoan.')
    lines.append("</div>")
    return "".join(lines)


def _build_than_sat_html(state: dict) -> str:
    """Bảng Thần Sát hiện diện trong lá số (sạch nguồn/trang)."""
    ts_list = state.get("than_sat") if isinstance(state.get("than_sat"), list) else []
    if not ts_list:
        return ""
    rows = [
        '<h3>Thần Sát hiện diện trong 4 trụ</h3>',
        '<table class="compact-table"><tr><th>Tên sao</th><th>Vị trí</th><th>Can/Chi gặp</th><th>Cách tra ngắn</th></tr>',
    ]
    seen: set[tuple[str, str, str]] = set()
    for item in ts_list[:14]:
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        pos = _PILLAR_LABELS.get(str(item.get("found_at_pillar") or ""), str(item.get("found_at_pillar") or "—"))
        val = str(item.get("branch_or_stem") or "—")
        key = (name, pos, val)
        if not name or key in seen:
            continue
        seen.add(key)
        pol = str(item.get("polarity") or "")
        badge = f" ({pol})" if pol else ""
        tra = str(item.get("tra_tu") or "—")
        rows.append(
            f'<tr><td><b>{_safe_clean(name)}</b>{_safe_text(badge)}</td>'
            f'<td>{_safe_text(pos)}</td>'
            f'<td>{_safe_text(val)}</td>'
            f'<td>Tra từ {_safe_clean(tra)}</td></tr>'
        )
    rows.append("</table>")
    return "\n".join(rows) if len(rows) > 3 else ""


def _build_dai_van_table_html(state: dict) -> str:
    """Bảng các chặng 10 năm đầy đủ từ khởi vận, trung lập không hù dọa."""
    from .constants import BRANCH_ELEMENT, STEM_ELEMENT

    dv = state.get("dai_van") if isinstance(state.get("dai_van"), dict) else {}
    cycles = dv.get("cycles") if isinstance(dv.get("cycles"), list) else []
    if not cycles:
        return ""
    anchor = _chart_anchor(state)
    dung, hy, ky = anchor["dung"], anchor["hy"], anchor["ky"]
    cur_dv = dv.get("current_dai_van") if isinstance(dv.get("current_dai_van"), dict) else {}
    cur_idx = cur_dv.get("cycle_index")
    kv = dv.get("khoi_van_chinh_xac") if isinstance(dv.get("khoi_van_chinh_xac"), dict) else {}

    intro_bits: list[str] = []
    if dv.get("direction_label"):
        intro_bits.append(f"Chiều đi: <b>{_safe_text(dv['direction_label'])}</b>")
    if kv.get("tuoi") is not None:
        intro_bits.append(
            f"khởi vận sau {_safe_text(kv['tuoi'])} tuổi {_safe_text(kv.get('thang', 0))} tháng {_safe_text(kv.get('ngay', 0))} ngày"
        )
    elif dv.get("starting_age") is not None:
        intro_bits.append(f"khởi vận tuổi {_safe_text(dv['starting_age'])}")
    if dv.get("reference_tiet_khi_name"):
        intro_bits.append(f"mốc tiết khí {_safe_text(dv['reference_tiet_khi_name'])}")
    if kv.get("bat_dau_tu"):
        intro_bits.append(f"bắt đầu {_safe_text(kv['bat_dau_tu'])}")

    rows = [
        '<h3>Lộ trình các chặng 10 năm</h3>',
        f'<div class="fact-strip">{" · ".join(intro_bits)}.</div>' if intro_bits else "",
        '<table class="compact-table"><tr><th>Tuổi</th><th>Can Chi</th><th>Hành Can/Chi</th>'
        '<th>Hình tượng Nạp Âm</th><th>Quan hệ cân bằng</th></tr>',
    ]
    for cyc in cycles[:9]:
        if not isinstance(cyc, dict):
            continue
        stem = str(cyc.get("stem") or "")
        branch = str(cyc.get("branch") or "")
        s_el = STEM_ELEMENT.get(stem, "")
        b_el = BRANCH_ELEMENT.get(branch, "")
        sa, ea = cyc.get("start_age", "—"), cyc.get("end_age", "—")
        is_cur = (cyc.get("cycle_index") == cur_idx) or (
            cur_idx is None and cur_dv.get("stem") == stem and cur_dv.get("branch") == branch and cur_dv.get("start_age") == sa
        )
        np_plain = cyc.get("nap_am_plain") if isinstance(cyc.get("nap_am_plain"), dict) else {}
        sp_plain = cyc.get("stem_plain") if isinstance(cyc.get("stem_plain"), dict) else {}
        img_label = str(np_plain.get("plain_label") or sp_plain.get("plain_label") or "—")
        r_s = _element_role_tag(s_el, dung, hy, ky)
        r_b = _element_role_tag(b_el, dung, hy, ky)
        if "bổ trợ chính" in (r_s, r_b):
            balance = "thuận mạch bổ trợ"
        elif r_s.startswith("hỗ trợ") or r_b.startswith("hỗ trợ"):
            balance = "nghiêng hỗ trợ nhẹ"
        elif r_s.startswith("cần tiết chế") and r_b.startswith("cần tiết chế"):
            balance = "cần tiết chế nhịp độ"
        elif r_s.startswith("cần tiết chế") or r_b.startswith("cần tiết chế"):
            balance = "đan xen, giữ cân đối"
        else:
            balance = "trung hòa chuyển tiếp"
        marker = '<span class="tag tag-active">★</span> ' if is_cur else ""
        cls = ' class="row-current"' if is_cur else ""
        rows.append(
            f'<tr{cls}><td>{marker}{_safe_text(sa)}–{_safe_text(ea)}</td>'
            f'<td><b>{_safe_text(stem)} {_safe_text(branch)}</b></td>'
            f'<td>{_safe_text(s_el)} / {_safe_text(b_el)}</td>'
            f'<td>{_safe_text(img_label)}</td>'
            f'<td>{_safe_text(balance)}</td></tr>'
        )
    rows.append("</table>")
    return "\n".join(rows)


def _build_year_vs_pillars_table(
    title: str,
    year_stem: str,
    year_branch: str,
    state: dict,
    note_line: str = "",
) -> str:
    """Tính tất định tương tác 1 năm Can Chi với cả 4 trụ gốc + chặng 10 năm hiện tại."""
    from .constants import HEAVENLY_STEMS
    from .thap_than import thap_than_of

    tt = state.get("tu_tru") if isinstance(state.get("tu_tru"), dict) else {}
    pillars = tt.get("pillars") if isinstance(tt.get("pillars"), dict) else {}
    if not all(isinstance(pillars.get(k), dict) for k in _PILLAR_ORDER):
        return ""
    dm_stem = str((tt.get("day_master") or {}).get("stem") or "")
    thap_txt = thap_than_of(dm_stem, year_stem) if dm_stem in HEAVENLY_STEMS else "—"

    parts = [f"<h3>{_safe_text(title)}</h3>"]
    if note_line:
        parts.append(f'<div class="fact-strip">{_safe_clean(note_line)} · Thập Thần can năm so với bản mệnh { _safe_text(dm_stem) }: <b>{_safe_text(thap_txt)}</b>.</div>')
    parts.append(
        '<table class="compact-table"><tr><th>Trụ đối chiếu</th><th>Can Chi gốc</th>'
        '<th>Quan hệ Thiên Can</th><th>Quan hệ Địa Chi</th></tr>'
    )
    for pos in _PILLAR_ORDER:
        p = pillars[pos]
        ns, nb = str(p.get("stem") or ""), str(p.get("branch") or "")
        s_rel = _stem_relation_label(ns, year_stem)
        b_rels = _branch_relations_list(nb, year_branch)
        b_txt = ", ".join(b_rels) if b_rels else "bình hòa"
        parts.append(
            f'<tr><td><b>{_PILLAR_LABELS[pos]}</b></td>'
            f'<td>{_safe_text(ns)} {_safe_text(nb)}</td>'
            f'<td>{_safe_text(year_stem)}–{_safe_text(ns)}: {_safe_text(s_rel)}</td>'
            f'<td>{_safe_text(year_branch)}–{_safe_text(nb)}: {_safe_text(b_txt)}</td></tr>'
        )
    dv = state.get("dai_van") if isinstance(state.get("dai_van"), dict) else {}
    cur = dv.get("current_dai_van") if isinstance(dv.get("current_dai_van"), dict) else None
    if cur and cur.get("stem") and cur.get("branch"):
        cs, cb = str(cur["stem"]), str(cur["branch"])
        s_rel = _stem_relation_label(cs, year_stem)
        b_rels = _branch_relations_list(cb, year_branch)
        b_txt = ", ".join(b_rels) if b_rels else "bình hòa"
        parts.append(
            f'<tr class="row-current"><td>Chặng 10 năm</td>'
            f'<td>{_safe_text(cs)} {_safe_text(cb)}</td>'
            f'<td>{_safe_text(year_stem)}–{_safe_text(cs)}: {_safe_text(s_rel)}</td>'
            f'<td>{_safe_text(year_branch)}–{_safe_text(cb)}: {_safe_text(b_txt)}</td></tr>'
        )
    parts.append("</table>")
    return "\n".join(parts)


_PUBLIC_DOMAIN_RE = re.compile(r"PUBLIC[-_\s]+DOMAIN", re.IGNORECASE)
_MARKDOWN_BOLD_0069_RE = re.compile(r"\*{2,}")
_CJK_0069_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
_INTERNAL_ID_0069_RE = re.compile(
    r"(?:\bSP_[A-Z0-9_]+\b|urn:yi:[^\s<>\"',;)\]]*|\b0069-v\d+\b)",
    re.IGNORECASE,
)
_SAFE_BOOK_ID_RE = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?")
_MAX_BOOK_ID_LEN = 160
_DEFAULT_STEP_LABELS_0069 = {
    1: "Gốc khí",
    2: "Phản xạ hành xử",
    3: "Điểm vấp & chuyển hóa",
}


def _clean_0069_raw(raw: Any) -> str:
    """Làm sạch chuỗi khối luan_sau_0069 (che PUBLIC-DOMAIN, bỏ chữ Hán & mã nội bộ)."""
    if raw is None:
        return ""
    s = str(raw)
    if not s:
        return ""
    s = _PUBLIC_DOMAIN_RE.sub("cổ thư phạm vi công cộng", s)
    s = _MARKDOWN_BOLD_0069_RE.sub("", s)
    s = _CJK_0069_RE.sub("", s)
    s = _INTERNAL_ID_0069_RE.sub("", s)
    s = re.sub(r"\(\s*\)", "", s)
    s = _BOILERPLATE_CLEAN_RE.sub(" ", s)
    s = re.sub(r"\s+([,.;:])", r"\1", s)
    return s.strip()


def _safe_clean_0069(raw: Any) -> str:
    """Làm sạch chuẩn 0069 + chuẩn công khai Bát Tự + thoát HTML chống XSS."""
    return _safe_clean(_clean_0069_raw(raw))


def _is_valid_book_id_0069(raw: Any) -> bool:
    if not isinstance(raw, str):
        return False
    if not raw or len(raw) > _MAX_BOOK_ID_LEN:
        return False
    return bool(_SAFE_BOOK_ID_RE.fullmatch(raw))


def _build_luan_sau_0069_html(raw: Any) -> str:
    """Dựng khối HTML in A4 cho `luan_sau_0069` (không render khung rỗng, ẩn version)."""
    if not isinstance(raw, dict) or not raw:
        return ""

    blocks: list[str] = []

    metaphor = _safe_clean_0069(raw.get("hinh_tuong_doi_song"))
    if metaphor:
        blocks.append(
            '<div class="d069-metaphor">'
            '<span class="d069-label">Hình tượng đời sống</span>'
            f'{metaphor}'
            '</div>'
        )

    raw_chain = raw.get("mach_nhan_qua")
    if isinstance(raw_chain, list):
        steps: list[str] = []
        for idx, item in enumerate(raw_chain):
            if not isinstance(item, dict):
                continue
            noi_dung = _safe_clean_0069(item.get("noi_dung"))
            if not noi_dung:
                continue
            raw_buoc = item.get("buoc")
            if isinstance(raw_buoc, int) and not isinstance(raw_buoc, bool) and raw_buoc > 0:
                buoc = raw_buoc
            else:
                buoc = idx + 1
            nhan = _safe_clean_0069(item.get("nhan")) or _safe_text(
                _DEFAULT_STEP_LABELS_0069.get(buoc, f"Mắt xích {buoc}")
            )
            steps.append(
                '<li class="d069-step">'
                f'<div class="d069-step-head">{buoc}. {nhan}</div>'
                f'<div>{noi_dung}</div>'
                '</li>'
            )
        if steps:
            blocks.append(f'<ol class="d069-chain">{"".join(steps)}</ol>')

    raw_year = raw.get("diem_roi_2027")
    if isinstance(raw_year, dict):
        can_chi_nam = _safe_clean_0069(raw_year.get("can_chi_nam"))
        dv_raw = _clean_0069_raw(raw_year.get("dai_van_label"))
        dv_escaped = _safe_clean(dv_raw)
        tuong_tac = _safe_clean_0069(raw_year.get("tuong_tac"))
        huong_chuyen_hoa = _safe_clean_0069(raw_year.get("huong_chuyen_hoa"))
        if can_chi_nam or dv_escaped or tuong_tac or huong_chuyen_hoa:
            raw_ref = raw_year.get("reference_year")
            if (
                isinstance(raw_ref, int)
                and not isinstance(raw_ref, bool)
                and 1 <= raw_ref <= 9999
            ):
                ref_year: int | None = raw_ref
            else:
                ref_year = None
            pills: list[str] = []
            if can_chi_nam:
                ln_label = (
                    f"Lưu niên: {can_chi_nam} · {ref_year}"
                    if ref_year is not None
                    else f"Lưu niên: {can_chi_nam}"
                )
                pills.append(f'<span class="tag">{ln_label}</span>')
            if dv_escaped:
                if unicodedata.normalize("NFC", dv_raw).lower().startswith(("chưa", "đã qua")):
                    pills.append(f'<span class="tag">{dv_escaped}</span>')
                else:
                    pills.append(f'<span class="tag">Đại vận: {dv_escaped}</span>')
            year_title = (
                f"Điểm rơi Lưu niên × Đại vận · {ref_year}"
                if ref_year is not None
                else "Điểm rơi Lưu niên × Đại vận"
            )
            year_parts = [f'<div class="d069-year-title">{year_title}</div>']
            if pills:
                year_parts.append(f'<div class="d069-pills">{" ".join(pills)}</div>')
            if tuong_tac:
                year_parts.append(f'<p>{tuong_tac}</p>')
            if huong_chuyen_hoa:
                year_parts.append(
                    f'<p class="d069-turn"><b>Hướng chuyển hóa:</b> {huong_chuyen_hoa}</p>'
                )
            blocks.append(f'<div class="d069-year-box">{"".join(year_parts)}</div>')

    raw_sources = raw.get("trich_dan_goc")
    if isinstance(raw_sources, list):
        src_items: list[str] = []
        for item in raw_sources:
            if not isinstance(item, dict) or not _is_valid_book_id_0069(item.get("book_id")):
                continue
            title_vi = _safe_clean_0069(item.get("title_vi")) or _safe_text("Cổ thư tham chiếu")
            ly_do = _safe_clean_0069(item.get("ly_do_lien_ket"))
            if ly_do:
                src_items.append(f'<li><b>{title_vi}</b> — {ly_do}</li>')
            else:
                src_items.append(f'<li><b>{title_vi}</b></li>')
        if src_items:
            blocks.append(
                '<div class="d069-sources">'
                f'<span class="d069-label">Nguồn cổ thư phạm vi công cộng ({len(src_items)})</span>'
                f'<ul>{"".join(src_items)}</ul>'
                '</div>'
            )

    if not blocks:
        return ""

    return (
        '<div class="d069-card">'
        '<div class="d069-eyebrow">Đọc sâu nhân quả</div>'
        '<h3 class="d069-heading">Mạch nhân quả ba mắt xích</h3>'
        + "\n".join(blocks)
        + '</div>'
    )


# ─── Sections I – VII ───────────────────────────────────────────────────────


def _compose_luan_giai_section(luan: dict, *, state: dict | None = None) -> str:
    """Compose luận giải tổng hợp section (cá nhân hóa từ state thật, gọt boilerplate)."""
    anchor = _chart_anchor(state)
    parts = ["<h2>I. Bài luận cấu trúc Tứ Trụ</h2>"]
    guard_line = (
        f"Đọc cấu trúc tổ hợp {anchor['chain']} (bản mệnh {anchor['dm_stem']} hành {anchor['dm_el']}) "
        f"để nhận diện chỗ trội và chỗ cần bù; không dùng để đoán trước việc chưa xảy ra."
        if anchor["chain"]
        else _strip_boilerplate(luan.get("paradigm_guard", ""))
    )
    parts.append(f'<div class="paradigm-note">{_safe_clean(guard_line)}</div>')

    overview = _strip_boilerplate(luan.get("overview", ""))
    if overview:
        parts.append(f'<p>{_render_md_bold(overview)}</p>')

    causal_html = _build_luan_sau_0069_html(luan.get("luan_sau_0069"))
    if causal_html:
        parts.append(causal_html)

    if state:
        matrix = _build_pillar_matrix_html(state)
        if matrix:
            parts.append(matrix)
        story = _build_four_pillar_story_html(state)
        if story:
            parts.append(story)
        el_bars = _build_element_breakdown_html(state)
        if el_bars:
            parts.append(el_bars)

    # Cường độ
    c = luan.get("cuong_do_nhat_chu") or {}
    if c:
        parts.append('<h3>Độ vượng của bản mệnh (can ngày)</h3>')
        parts.append(
            f'<p><span class="tag">{_safe_text(str(c.get("label", "")).upper())}</span> '
            f'Phe mình {c.get("ty_le_phe_minh", "—")}% · mốc đối chiếu 40%</p>'
        )
        c_nar = _strip_boilerplate(c.get("narrative", ""))
        if c_nar:
            parts.append(f'<p>{_render_md_bold(c_nar)}</p>')

    # Ngũ hành
    n = luan.get("ngu_hanh_balance") or {}
    if n.get("narrative"):
        parts.append('<h3>Số độ Ngũ Hành</h3>')
        parts.append(f'<p>{_render_md_bold(_strip_boilerplate(n["narrative"]))}</p>')

    if state:
        nat_int = _build_natal_interactions_html(state)
        if nat_int:
            parts.append(nat_int)
        tt_inv = _build_thap_than_inventory_html(state)
        if tt_inv:
            parts.append(tt_inv)

    # Cách Cục
    cc = luan.get("cach_cuc_luan") or {}
    if cc.get("present") and cc.get("narrative"):
        parts.append('<h3>Cách Cục</h3>')
        parts.append(f'<p>{_render_md_bold(_strip_boilerplate(cc["narrative"]))}</p>')

    # Extreme pattern (nếu có)
    ext = luan.get("extreme_pattern_luan")
    if ext:
        parts.append(f'<h3>{_safe_text(ext.get("type_label", ""))}</h3>')
        parts.append(
            f'<div class="section-block warning">'
            f'<p>{_render_md_bold(_strip_boilerplate(ext.get("narrative", "")))}</p></div>'
        )

    # Dụng Thần + Điều hầu
    dt = luan.get("dung_than_luan") or {}
    parts.append('<h3>Dụng thần, hỉ thần, kỵ thần & điều hầu mùa sinh</h3>')
    if state:
        dh_card = _build_dieu_hau_card_html(state)
        if dh_card:
            parts.append(dh_card)
    dt_nar = _strip_boilerplate(dt.get("narrative", ""))
    if dt_nar:
        parts.append(f'<p>{_render_md_bold(dt_nar)}</p>')

    # Thập Thần dominant
    tt_pat = luan.get("thap_than_pattern") or {}
    if tt_pat.get("profiles"):
        parts.append('<h3>Thập Thần lộ trên thiên can</h3>')
        for p in tt_pat["profiles"]:
            parts.append(f'<h4>{_safe_text(p["name"])} ({_safe_text(", ".join(p["positions"]))})</h4>')
            parts.append(f'<p>{_render_md_bold(_strip_boilerplate(p["narrative"]))}</p>')

    # Favorable + warnings
    if luan.get("favorable_combinations"):
        parts.append('<h3>Tổ hợp Thập Thần thuận mạch</h3>')
        for fc in luan["favorable_combinations"]:
            parts.append(
                f'<div class="section-block favorable">'
                f'<b>✦ {_safe_text(fc["name"])}</b><br>{_safe_clean(fc["narrative"])}</div>'
            )
    if luan.get("warnings"):
        parts.append('<h3>Tổ hợp Thập Thần cần tiết chế</h3>')
        for w in luan["warnings"]:
            parts.append(
                f'<div class="section-block warning">'
                f'<b>⚠ {_safe_text(w["name"])}</b><br>{_safe_clean(w["narrative"])}</div>'
            )

    if state:
        ts_html = _build_than_sat_html(state)
        if ts_html:
            parts.append(ts_html)

    # Chặng 10 năm (đầy đủ)
    if state:
        dv_tbl = _build_dai_van_table_html(state)
        if dv_tbl:
            parts.append(dv_tbl)
    dv = luan.get("dai_van_current") or {}
    if dv.get("narrative"):
        parts.append('<h3>Trọng tâm chặng 10 năm đang đi</h3>')
        parts.append(f'<p>{_render_md_bold(_strip_boilerplate(dv["narrative"]))}</p>')

    # Bổ Hướng
    bh = luan.get("bo_huong") or {}
    parts.append('<h3>Gợi ý bổ trợ theo hành cân bằng</h3>')
    if bh.get("recommend"):
        parts.append('<table class="compact-table"><tr><th>Vai trò</th><th>Hành</th><th>Nhóm nghề tham khảo</th><th>Màu sắc</th><th>Phương vị</th></tr>')
        for key, rec in bh["recommend"].items():
            parts.append(
                f'<tr><td>{"★ Dụng thần" if key == "dung" else "Hỉ thần"}</td>'
                f'<td>{_safe_text(rec["element"])}</td>'
                f'<td>{_safe_text(", ".join(rec["nghe_nghiep"]))}</td>'
                f'<td>{_safe_text(", ".join(rec["mau_sac"]))}</td>'
                f'<td>{_safe_text(", ".join(rec["phuong_vi"]))}</td></tr>'
            )
        parts.append('</table>')

    for khoa, tieu_de in (("muoi_than_tru", "Mười thần ở từng trụ"), ("tinh_cach", "Nét tính cách đối chiếu")):
        cau = (luan.get(khoa) or {}).get("loi_sach") or []
        if cau:
            parts.append(f"<h3>{tieu_de}</h3>")
            parts += [
                f'<div class="section-block"><b>{_safe_text(item["name"])}</b><br>{_safe_clean(item["narrative"])}</div>'
                for item in cau
            ]

    close_line = (
        f"Khép lại phần cấu trúc: lá số {anchor['chain']} giữ trục cân bằng bằng hành {anchor['dung']} "
        f"(hỗ trợ bởi {anchor['hy']}, điều tiết khi gặp nhiều {anchor['ky']}). "
        f"Nhịp sống và lựa chọn hằng ngày luôn quyết định kết quả thực tế."
        if anchor["chain"]
        else _strip_boilerplate(luan.get("closing", ""))
    )
    parts.append(f'<div class="closing">{_safe_text(close_line)}</div>')
    return "\n".join(parts)


def _compose_luu_nien_section(luu_nien: dict, *, state: dict | None = None) -> str:
    anchor = _chart_anchor(state)
    ln = luu_nien["luu_nien"]
    parts = [f'<h2>II. Lưu niên {luu_nien["target_year"]}</h2>']
    ln_guard = (
        f"So chiếu năm {ln['stem']} {ln['branch']} với tổ hợp {anchor['chain']} để thấy chỗ hợp, xung, "
        f"và hành bổ trợ; không đoán trước thắng thua hay biến cố."
        if anchor["chain"]
        else _strip_boilerplate(luu_nien.get("paradigm_guard", ""))
    )
    parts.append(f'<div class="paradigm-note">{_safe_text(ln_guard)}</div>')

    parts.append(
        f'<p><b>Năm theo tiết khí hiện tại ({ln["year_solar"]}): {_safe_text(ln["stem"])} {_safe_text(ln["branch"])}</b> '
        f'(can {_safe_text(ln["stem_element"])}, chi {_safe_text(ln["branch_element"])}) · '
        f'Thập Thần với bản mệnh {_safe_text(anchor["dm_stem"] or "")}: <b>{_safe_text(ln["thap_than_vs_dm"])}</b>.</p>'
    )

    ov = luu_nien["overall_verdict"]
    polarity_class = "favorable" if "thuận" in ov["verdict"] else ("warning" if "thử thách" in ov["verdict"] else "")
    parts.append(
        f'<div class="section-block {polarity_class}">'
        f'<p><span class="tag">{_safe_text(ov.get("nhan", ""))}</span></p>'
        f'<p>{_render_md_bold(_strip_boilerplate(ov["narrative"]))}</p></div>'
    )

    if state:
        try:
            yr_solar = int(ln.get("year_solar")) if ln.get("year_solar") is not None else 0
        except (TypeError, ValueError):
            yr_solar = 0
        parts.append(
            _build_year_vs_pillars_table(
                f"Tương tác năm tiết khí {yr_solar or ''} {ln['stem']} {ln['branch']} với 4 trụ gốc".replace("  ", " "),
                str(ln["stem"]),
                str(ln["branch"]),
                state,
                note_line=f"Dụng/Hỷ/Kỵ của lá số: {anchor['dung']} / {anchor['hy']} / {anchor['ky']}",
            )
        )
        # Chỉ kèm bảng xem trước 2027 Đinh Mùi khi năm tiết khí còn ở Bính Ngọ (2026 hoặc trước Lập Xuân 04/02/2027)
        if yr_solar in (2026, 2027) and (ln.get("stem"), ln.get("branch")) == ("Bính", "Ngọ"):
            preview_note = (
                f"Can chi năm 2026 là {ln['stem']} {ln['branch']}; từ Lập Xuân 04/02/2027 chuyển sang Đinh Mùi (Hỏa–Thổ)"
                if yr_solar == 2026
                else f"Trước Lập Xuân can chi năm còn ở {ln['stem']} {ln['branch']}; từ 04/02/2027 chuyển sang Đinh Mùi (Hỏa–Thổ)"
            )
            parts.append(
                _build_year_vs_pillars_table(
                    "Lưu niên 2027 Đinh Mùi (tính từ Lập Xuân 04/02/2027) với từng trụ",
                    "Đinh",
                    "Mùi",
                    state,
                    note_line=preview_note,
                )
            )
            pillars_dm = ((state.get("tu_tru") or {}).get("pillars") or {}) if isinstance(state, dict) else {}
            touch_dm = []
            for pos in _PILLAR_ORDER:
                nb = str((pillars_dm.get(pos) or {}).get("branch") or "")
                ns = str((pillars_dm.get(pos) or {}).get("stem") or "")
                brs = _branch_relations_list(nb, "Mùi")
                sr = _stem_relation_label(ns, "Đinh")
                if brs or "ngũ hợp" in sr or "tương xung" in sr:
                    touch_dm.append(
                        f"{_PILLAR_LABELS[pos]} {ns} {nb} ({', '.join(brs) if brs else sr})"
                    )
            dm_summary = (
                f"Điểm chạm chính của năm Đinh Mùi 2027 trên lá {anchor['chain']}: "
                + ("; ".join(touch_dm) if touch_dm else "không xung hợp trực tiếp với 4 trụ gốc")
                + f". Hành bổ trợ cần ưu tiên trong năm: {anchor['dung']} (và phụ trợ {anchor['hy']})."
            )
            parts.append(f'<div class="fact-strip">{_safe_text(dm_summary)}</div>')

    vs_dv = luu_nien.get("vs_dai_van") if isinstance(luu_nien.get("vs_dai_van"), dict) else {}
    for dv_key, dv_title in (
        ("tue_van_plain", "Nhịp giao thoa Tuế–Vận đời thường 2027"),
        ("tinh_lam_plain", "Lưu ý Tuế vận tịnh lâm"),
    ):
        dv_note = _plain_dual_note(vs_dv.get(dv_key), dv_title)
        if dv_note:
            parts.append(dv_note)

    parts.append('<h3>Dấu hiệu «năm hạn» sách kê</h3>')
    nam_han = luu_nien.get("nam_han") or []
    parts.append(
        f'<p>Đối chiếu {len(nam_han)} dấu hiệu tính được theo can chi của năm {_safe_text(ln["stem"])} {_safe_text(ln["branch"])} '
        f'trên lá {_safe_text(anchor["chain"] or "Tứ Trụ")}.</p>'
    )
    for h in nam_han:
        tr_label = "Dấu hiệu lưu niên theo Tứ Trụ"
        parts.append(
            f'<div class="section-block"><b>{tr_label}</b><br>«{_safe_clean(h["cau"])}»<br>'
            f'{_safe_clean(h["vi_sao"])}</div>'
        )

    if luu_nien.get("luu_nguyet"):
        pillars = ((state or {}).get("tu_tru") or {}).get("pillars") if isinstance(state, dict) else None
        day_br = str((pillars or {}).get("day", {}).get("branch") or "") if isinstance(pillars, dict) else ""
        yr_br = str((pillars or {}).get("year", {}).get("branch") or "") if isinstance(pillars, dict) else ""
        parts.append('<h3>Mười hai tháng theo tiết khí & chạm trụ gốc</h3>')
        parts.append(
            '<table class="compact-table"><tr><th>Tháng</th><th>Tiết</th><th>Can Chi</th>'
            '<th>Thập Thần</th><th>Chạm chi năm / ngày</th><th>So với dụng thần</th></tr>'
        )
        for m in luu_nien["luu_nguyet"]:
            mb = str(m.get("branch") or "")
            touch_bits: list[str] = []
            if yr_br:
                yr_r = _branch_relations_list(yr_br, mb)
                if yr_r:
                    touch_bits.append(f"Năm({yr_br}): {', '.join(yr_r)}")
            if day_br:
                dy_r = _branch_relations_list(day_br, mb)
                if dy_r:
                    touch_bits.append(f"Ngày({day_br}): {', '.join(dy_r)}")
            touch_txt = "; ".join(touch_bits) if touch_bits else "bình hòa"
            parts.append(
                f'<tr><td>{m["month_index"]}</td>'
                f'<td>{_safe_text(m["tiet_khi"])}</td>'
                f'<td>{_safe_text(m["stem"])} {_safe_text(mb)}</td>'
                f'<td>{_safe_text(m["thap_than"])}</td>'
                f'<td>{_safe_text(touch_txt)}</td>'
                f'<td>{_safe_text(m.get("nhan", ""))}</td></tr>'
            )
        parts.append('</table>')

    bo_nam = _strip_boilerplate((luu_nien.get("bo_huong_nam") or {}).get("narrative", ""))
    if bo_nam:
        parts.append(f'<p>{_render_md_bold(bo_nam)}</p>')
    return "\n".join(parts)


def _plain_dual_note(pd: object, prefix: str = "Đời thường 2027") -> str:
    """Định dạng an toàn 1 khối Cặp Hình Tượng Kép (`_safe_text`, không tạo `'..'`)."""
    if not isinstance(pd, dict):
        return ""
    label = str(pd.get("plain_label") or pd.get("plain_role") or "").strip()
    modern = str(pd.get("tuong_doi_song_hien_dai") or pd.get("modern_analogy") or "").strip().rstrip(".")
    if not (label and modern):
        return ""
    dieu_tiet = str(pd.get("dieu_tiet") or "").strip().rstrip(".")
    extra = f" {_safe_text(dieu_tiet)}." if dieu_tiet else ""
    return (
        f'<div class="section-block"><b>{_safe_text(prefix)} ({_safe_text(label)})</b>: '
        f'{_safe_text(modern)}.{extra}</div>'
    )


def _domain_anchor_guard_and_closing(domain_key: str, data: dict, state: dict | None) -> tuple[str, str, str]:
    """Tạo ghi chú ranh giới, thẻ dữ kiện độc bản & câu khép riêng từng lá cho 4 miền đời sống."""
    anchor = _chart_anchor(state)
    tt = (state or {}).get("tu_tru") if isinstance(state, dict) else {}
    pillars = tt.get("pillars") if isinstance(tt, dict) else {}
    if not isinstance(pillars, dict):
        pillars = {}
    day_p = pillars.get("day") if isinstance(pillars.get("day"), dict) else {}
    month_p = pillars.get("month") if isinstance(pillars.get("month"), dict) else {}
    day_br = str(day_p.get("branch") or "")
    day_hidden = ", ".join(
        f"{x.get('stem')} ({x.get('thap_than')})"
        for x in (day_p.get("hidden_stems_with_thap_than") or [])
        if isinstance(x, dict) and x.get("stem")
    )

    if domain_key == "hon_nhan":
        ps = data.get("partner_star") if isinstance(data.get("partner_star"), dict) else {}
        vis = ", ".join(str(x) for x in (ps.get("visible_positions") or [])) or "chưa lộ trên can"
        guard = f"Đọc cung phối hôn chi {day_br} của bản mệnh {anchor['dm_stem']} ({anchor['d_gz']}); không đoán kết hôn với ai hay vào năm nào."
        strip = (
            f"<b>Dữ kiện gốc</b>: cung phối hôn <b>{_safe_text(day_br)}</b> (ẩn: {_safe_text(day_hidden or '—')}) · "
            f"sao chính: {_safe_text(ps.get('main_star') or '—')} ({_safe_text(vis)})."
        )
        closing = f"Quan hệ bền vững ở lá {anchor['d_gz']} dựa vào cách hai người trao đổi và điều tiết hằng ngày."
        return guard, strip, closing

    if domain_key == "su_nghiep":
        m_st = f"{month_p.get('stem', '')} {month_p.get('branch', '')}".strip()
        vis_tt = list(((state or {}).get("thap_than_distribution") or {}).get("visible", {}).keys()) if isinstance(state, dict) else []
        guard = f"Đối chiếu trụ tháng {m_st} và hành cân bằng {anchor['dung']}/{anchor['hy']}; không khẳng định chức danh hay năm thăng tiến."
        strip = (
            f"<b>Dữ kiện gốc</b>: trụ tháng <b>{_safe_text(m_st)}</b> · "
            f"Thập Thần lộ: {_safe_text(', '.join(vis_tt) or 'không có')} · "
            f"hành thuận tay: {_safe_text(anchor['dung'])}, {_safe_text(anchor['hy'])}."
        )
        closing = f"Chọn hướng nghề cho tổ hợp {anchor['m_gz']} / {anchor['d_gz']} còn tùy năng lực rèn luyện và hoàn cảnh thực tế."
        return guard, strip, closing

    if domain_key == "tai_van":
        bal = data.get("dm_tai_balance") if isinstance(data.get("dm_tai_balance"), dict) else {}
        tm = data.get("tai_map") if isinstance(data.get("tai_map"), dict) else {}
        guard = f"Xem tương quan bản mệnh {anchor['dm_stem']} ({anchor['dm_el']}) với hành tài {tm.get('hanh_tai', '—')}; không dự báo giàu nghèo."
        strip = (
            f"<b>Dữ kiện gốc</b>: hành tài <b>{_safe_text(tm.get('hanh_tai') or '—')}</b> · "
            f"điểm phe mình {_safe_text(bal.get('ty_le_phe_minh', '—'))}% · "
            f"tài {_safe_text(bal.get('do_tai', '—'))}đ / tỷ kiếp {_safe_text(bal.get('do_ti_kiep', '—'))}đ / ấn {_safe_text(bal.get('do_an', '—'))}đ."
        )
        closing = f"Khả năng tích lũy của lá {anchor['chain']} gắn chặt với kỷ luật thu chi và cách quản trị rủi ro."
        return guard, strip, closing

    if domain_key == "suc_khoe":
        imb = data.get("imbalance") if isinstance(data.get("imbalance"), dict) else {}
        ex = ", ".join(str(x) for x in (imb.get("excess") or [])) or "chưa vượt ngưỡng"
        df = ", ".join(str(x) for x in (imb.get("deficient") or [])) or "chưa dưới ngưỡng"
        guard = f"Chỉ đối chiếu độ lệch ngũ hành trên lá {anchor['chain']} để giữ nhịp sinh hoạt; không chẩn đoán hay tiên lượng bệnh."
        strip = (
            f"<b>Dữ kiện gốc</b>: hành trội <b>{_safe_text(ex)}</b> · hành mỏng <b>{_safe_text(df)}</b> · "
            f"hành bản mệnh <b>{_safe_text(anchor['dm_el'])}</b> (tháng sinh {_safe_text(anchor['month_branch'])})."
        )
        closing = (
            f"Với tổ hợp {anchor['chain']} (trội {ex}, mỏng {df}), theo dõi thể trạng thực tế là ưu tiên số một; "
            f"có triệu chứng thì khám bác sĩ chuyên khoa vì lá số không thay cho y khoa."
        )
        return guard, strip, closing

    return str(data.get("paradigm_guard", "")), "", str(data.get("closing", ""))


def _compact_life_narrative(key: str, text: str, state: dict | None = None) -> str:
    """Rút gọn các câu mô tả lặp trong 4 miền đời sống nhưng giữ số liệu lá số."""
    cleaned = _strip_boilerplate(text)
    if key == "tom_dem":
        cleaned = re.sub(r"Đây là phép đếm[^.]*\.", "", cleaned).strip()
        cleaned = re.sub(r"Sổ có \d+ câu của chương[^.]*\.", "", cleaned).strip()
        if state:
            anchor = _chart_anchor(state)
            m = re.search(r"(\d+)\s+câu sách khen,\s*(\d+)\s+câu sách dặn[^0-9]*(\d+)\s+câu mô tả", cleaned)
            if m:
                return f"Lá {anchor['chain']}: {m.group(1)} dấu hiệu thuận · {m.group(2)} cần dè chừng · {m.group(3)} mô tả trung tính."
    if key == "loi_van" and state:
        from .constants import BRANCH_ELEMENT, STEM_ELEMENT
        anchor = _chart_anchor(state)
        cycles = ((state.get("dai_van") or {}).get("cycles") or []) if isinstance(state.get("dai_van"), dict) else []
        good = [
            f"{c['stem']} {c['branch']} ({c['start_age']}–{c['end_age']})"
            for c in cycles
            if isinstance(c, dict)
            and (STEM_ELEMENT.get(c.get("stem", "")) == anchor["dung"] or BRANCH_ELEMENT.get(c.get("branch", "")) == anchor["dung"])
        ]
        watch = [
            f"{c['stem']} {c['branch']} ({c['start_age']}–{c['end_age']})"
            for c in cycles
            if isinstance(c, dict)
            and STEM_ELEMENT.get(c.get("stem", "")) == anchor["ky"]
            and BRANCH_ELEMENT.get(c.get("branch", "")) == anchor["ky"]
        ]
        bits = [f"Chặng mang hành cân bằng {anchor['dung']}: {', '.join(good[:4]) or 'không nổi rõ'}."]
        if watch:
            bits.append(f"Chặng cần tiết chế ({anchor['ky']} trùng đôi): {', '.join(watch[:3])}.")
        return " ".join(bits)
    return cleaned


def _compose_life_domain_section(
    title: str,
    data: dict,
    sections_layout: list[tuple[str, str]],
    *,
    state: dict | None = None,
    domain_key: str | None = None,
) -> str:
    """Generic life domain section (hon_nhan / su_nghiep / tai_van / suc_khoe)."""
    guard_txt, strip_html, closing_txt = _domain_anchor_guard_and_closing(domain_key or "", data, state)
    parts = [f'<h2>{title}</h2>']
    if guard_txt:
        parts.append(f'<div class="paradigm-note">{_safe_clean(guard_txt)}</div>')
    if strip_html:
        parts.append(f'<div class="fact-strip">{strip_html}</div>')
    for key, label in sections_layout:
        val = data.get(key)
        if not val:
            continue
        parts.append(f'<h3>{_safe_text(label)}</h3>')
        if isinstance(val, dict) and "narrative" in val:
            nar = _compact_life_narrative(key, str(val["narrative"]), state=state)
            if nar:
                parts.append(f'<p>{_render_md_bold(nar)}</p>')
            for pkey in ("plain_dual", "branch_element_plain", "partner_element_plain", "hanh_tai_plain"):
                note = _plain_dual_note(val.get(pkey))
                if note:
                    parts.append(note)
        elif isinstance(val, list):
            for item in val[:8]:
                if isinstance(item, dict) and "narrative" in item:
                    item_nar = _strip_boilerplate(item["narrative"])
                    parts.append(
                        f'<div class="section-block">'
                        f'<b>{_safe_text(item.get("name", ""))}</b><br>'
                        f'{_render_md_bold(item_nar)}</div>'
                    )
                    note = _plain_dual_note(item.get("plain_dual"))
                    if note:
                        parts.append(note)
                elif isinstance(item, dict) and key == "nghe_theo_hanh" and item.get("element"):
                    el = str(item.get("element") or "")
                    vai = str(item.get("vai") or "")
                    cue = _EL_PRACTICAL_CUE.get(el, ("môi trường phù hợp", "phương thuận", "chọn việc vừa sức"))
                    anchor = _chart_anchor(state)
                    loi = _strip_boilerplate(str(item.get("loi_sach") or ""))
                    if len(loi) > 120:
                        loi = loi[:117].rsplit(",", 1)[0].rsplit(" ", 1)[0] + "…"
                    parts.append(
                        f'<div class="section-block"><b>{_safe_text(vai.title())} · hành {_safe_text(el)}</b> '
                        f'(lá {_safe_text(anchor["m_gz"] or anchor["d_gz"])}, hướng {_safe_text(cue[1])})<br>'
                        f'{_safe_clean(loi)}</div>'
                    )
                elif isinstance(item, str):
                    parts.append(f'<p>• {_render_md_bold(_strip_boilerplate(item))}</p>')
        elif isinstance(val, str):
            val_nar = _compact_life_narrative(key, val, state=state)
            if val_nar:
                parts.append(f'<p>{_render_md_bold(val_nar)}</p>')
    if closing_txt:
        parts.append(f'<div class="closing">{_safe_clean(closing_txt)}</div>')
    return "\n".join(parts)


def _compose_ha_lac_section(ha_lac_luan: dict) -> str:
    t = ha_lac_luan["tien_thien_luan"]
    h = ha_lac_luan["hau_thien_luan"]
    tj = ha_lac_luan["trajectory_luan"]
    parts = ['<h2>VII. Hà Lạc: hai quẻ và mười hai đại vận</h2>']
    parts.append(
        f'<div class="paradigm-note">'
        f'Cặp quẻ <b>{_safe_text(t["name_vi"])}</b> (quẻ {t["king_wen"]}) → '
        f'<b>{_safe_text(h["name_vi"])}</b> (quẻ {h["king_wen"]}): chỉ trình bày cấu trúc hào và thứ tự năm, '
        f'không đoán trước sự kiện cụ thể.</div>'
    )

    parts.append(
        '<table class="compact-table"><tr><th>Quẻ</th><th>Tên quẻ</th><th>Thượng / Hạ quái</th><th>Nguyên đường</th></tr>'
        f'<tr><td>Tiên thiên (tiền vận)</td>'
        f'<td><b>{_safe_text(t["name_vi"])}</b> (quẻ {t["king_wen"]})</td>'
        f'<td>{_safe_text(t["upper_trigram"])} / {_safe_text(t["lower_trigram"])}</td>'
        f'<td>hào {t["nguyen_duong_line"]}</td></tr>'
        f'<tr><td>Hậu thiên (hậu vận)</td>'
        f'<td><b>{_safe_text(h["name_vi"])}</b> (quẻ {h["king_wen"]})</td>'
        f'<td>{_safe_text(h["upper_trigram"])} / {_safe_text(h["lower_trigram"])}</td>'
        f'<td>hào {h["nguyen_duong_line"]}</td></tr>'
        '</table>'
    )

    cur = tj.get("current") if isinstance(tj.get("current"), dict) else None
    cur_line = (
        f"Chặng hiện tại: hào {cur['line_position']} quẻ "
        f"{'Tiên thiên ' + t['name_vi'] if cur['hexagram'] == 'tien' else 'Hậu thiên ' + h['name_vi']} "
        f"({cur['age_start']}–{cur['age_end']} tuổi)."
        if cur
        else ""
    )
    parts.append('<h3>Mười hai chặng Hà Lạc & chuỗi quẻ theo từng năm</h3>')
    if cur_line:
        parts.append(f'<div class="fact-strip">{_safe_text(cur_line)}</div>')
    parts.append(
        '<table class="compact-table"><tr><th>Chặng</th><th>Quẻ · Hào</th><th>Tuổi</th>'
        '<th>Lời hào (nghĩa Việt)</th><th>Quẻ từng năm (năm: quẻ·hào)</th></tr>'
    )
    for s in tj["stages"]:
        q_name = t["name_vi"] if s["hexagram"] == "tien" else h["name_vi"]
        marker = "★ " if s["is_current"] else ("● " if s["is_nguyen_duong"] else "")
        cls = ' class="row-current"' if s["is_current"] else ""
        lh = s.get("loi_hao") if isinstance(s.get("loi_hao"), dict) else {}
        loi_txt = str(lh.get("loi_kinh_nay") or lh.get("loi_kinh_nghia") or "").strip()
        if len(loi_txt) > 95:
            loi_txt = loi_txt[:92].rsplit(" ", 1)[0] + "…"
        vn_list = s.get("van_nam") if isinstance(s.get("van_nam"), list) else []
        vn_txt = " · ".join(
            f"{v.get('nam')}: {v.get('que')} h{v.get('hao_chu')}"
            for v in vn_list
            if isinstance(v, dict) and v.get("nam") and v.get("que")
        ) or "—"
        pol_txt = "dương·9n" if s["polarity"] == "yang" else "âm·6n"
        parts.append(
            f'<tr{cls}><td>{marker}{s["stage_index"]}</td>'
            f'<td><b>{_safe_text(q_name)}</b> h{s["line_position"]} ({pol_txt})</td>'
            f'<td>{s["age_start"]}–{s["age_end"]}</td>'
            f'<td>{_safe_clean(loi_txt or "—")}</td>'
            f'<td>{_safe_text(vn_txt)}</td></tr>'
        )
    parts.append('</table>')
    parts.append(
        f'<div class="closing">Tổng 12 chặng: Tiên thiên {_safe_text(t["name_vi"])} '
        f'(nguyên đường hào {t["nguyen_duong_line"]}) sang Hậu thiên {_safe_text(h["name_vi"])} '
        f'(nguyên đường hào {h["nguyen_duong_line"]}). '
        f'Đọc lời hào để tự soi thái độ ứng xử ở từng chặng tuổi.</div>'
    )
    return "\n".join(parts)


# ─── Public API ─────────────────────────────────────────────────────────────


METHOD_ID = "bat_tu_bao_menh_pdf_v1"


def compose_bao_menh_html(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    gender: str = "nam",
    current_age: int | None = None,
    birth_province: str | None = None,
    birth_longitude: float | None = None,
) -> str:
    """Compose full Báo Mệnh as HTML string (ready to convert to PDF)."""
    from . import (
        analyze_hon_nhan,
        analyze_luu_nien,
        analyze_suc_khoe,
        analyze_su_nghiep,
        analyze_tai_van,
        cast_bat_tu,
        compose_luan_giai,
    )
    from engine.ha_lac import cast_ha_lac, compose_ha_lac_luan_giai, tuoi_ha_lac
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public

    prov_clean, resolved_lon, birth_mien, loc_source = _resolve_birth_location(
        birth_province=birth_province,
        birth_longitude=birth_longitude,
    )

    # Cast trước để múi giờ không hợp lệ fail-fast (HTTP 422), sau đó lấy giờ theo đúng múi giờ người xem.
    state = cast_bat_tu(
        birth_datetime_local=birth_datetime_local,
        timezone=timezone,
        gender=gender,
        birth_longitude=resolved_lon,
        birth_mien=birth_mien,
    )
    now_local = _now_in_tz(timezone)

    # Auto-compute current_age
    if current_age is None:
        try:
            birth_year = int(birth_datetime_local[:4])
            current_age = now_local.year - birth_year
        except (ValueError, IndexError):
            current_age = None

    # Analyze all
    luan = compose_luan_giai(state, current_age=current_age)
    luu_nien = analyze_luu_nien(state, current_age=current_age)
    hon_nhan = analyze_hon_nhan(state)
    su_nghiep = analyze_su_nghiep(state)
    tai_van = analyze_tai_van(state)
    suc_khoe = analyze_suc_khoe(state)
    ha_lac_state = cast_ha_lac(birth_datetime_local=birth_datetime_local,
                               timezone=timezone, gender=gender)
    ha_lac_luan = compose_ha_lac_luan_giai(ha_lac_state, current_age=tuoi_ha_lac(ha_lac_state))

    luan = sanitize_bat_tu_public(luan)
    luu_nien = sanitize_bat_tu_public(luu_nien)
    hon_nhan = sanitize_bat_tu_public(hon_nhan)
    su_nghiep = sanitize_bat_tu_public(su_nghiep)
    tai_van = sanitize_bat_tu_public(tai_van)
    suc_khoe = sanitize_bat_tu_public(suc_khoe)
    ha_lac_luan = sanitize_bat_tu_public(ha_lac_luan)

    anchor = _chart_anchor(state)
    birth_location_note = _format_birth_location_note(prov_clean, resolved_lon, loc_source)
    body_parts = [
        _compose_cover(
            birth_datetime_local,
            gender,
            state["tu_tru"],
            issued_at=now_local,
            state=state,
            birth_location_note=birth_location_note,
        ),
        _compose_plain_dual_block(state),
        _compose_luan_giai_section(luan, state=state),
        _compose_luu_nien_section(luu_nien, state=state),
        _compose_life_domain_section(
            "III. Hôn nhân",
            hon_nhan,
            [("cung_phoi", "Cung phối hôn (chi ngày)"), ("partner_star", "Sao vợ, sao chồng"), ("overall", "Phép đếm"),
             ("loi_sach", "Câu của chương «Hôn nhân» khớp với lá"), ("timing_suggestions", "Vận cưới hỏi theo sách")],
            state=state,
            domain_key="hon_nhan",
        ),
        _compose_life_domain_section(
            "IV. Sự nghiệp",
            su_nghiep,
            [("nghe_theo_hanh", "Nghề và phương theo hành của dụng thần, hỉ thần"),
             ("dominant_thap_than_styles", "Mười thần lộ trên can"),
             ("tom_dem", "Phép đếm"),
             ("loi_sach", "Câu của chương «Quan vận» khớp với lá"),
             ("loi_van", "Về vận")],
            state=state,
            domain_key="su_nghiep",
        ),
        _compose_life_domain_section(
            "V. Tài vận",
            tai_van,
            [("tai_map", "Tài trong lá"), ("dm_tai_balance", "Bản mệnh so với tài"),
             ("tom_dem", "Phép đếm"),
             ("loi_sach", "Câu của chương «Tài vận» khớp với lá"),
             ("loi_van", "Về vận")],
            state=state,
            domain_key="tai_van",
        ),
        _compose_life_domain_section(
            "VI. Sức khỏe",
            suc_khoe,
            [("imbalance", "Số độ từng hành"),
             ("tang_phu_warnings", "Hai hành lệch nhất và tạng phủ sách xếp"),
             ("constitution", "Hành của bản mệnh"),
             ("tom_dem", "Phép đếm"),
             ("loi_sach", "Câu của chương «Bệnh tật» khớp với lá")],
            state=state,
            domain_key="suc_khoe",
        ),
        _compose_ha_lac_section(ha_lac_luan),
        '<div class="footer-citation">',
        f'<b>Hệ quy chiếu</b>: Tứ Trụ ({_safe_text(anchor["chain"] or "4 trụ")}) và Hà Lạc Lý Số cổ truyền.',
        f'<br>YI-CHRONOS lập ngày {now_local.strftime("%Y-%m-%d %H:%M")}',
        '</div>',
    ]
    body = "\n".join(body_parts)
    title = _safe_text(f'{birth_datetime_local}')
    return re.sub(r"\{\{(TITLE|BODY)\}\}", lambda m: title if m.group(1) == "TITLE" else body, HTML_TEMPLATE)


def generate_bao_menh_pdf(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    gender: str = "nam",
    current_age: int | None = None,
    output_path: str | Path | None = None,
    birth_province: str | None = None,
    birth_longitude: float | None = None,
) -> bytes:
    """Generate Báo Mệnh PDF.

    Args:
        birth_datetime_local: ISO datetime
        timezone, gender, current_age, birth_province, birth_longitude: as cast_bat_tu
        output_path: optional path to save the PDF. If None, only returns bytes.

    Returns:
        PDF bytes.
    """
    import weasyprint  # Lazy import

    html = compose_bao_menh_html(
        birth_datetime_local=birth_datetime_local,
        timezone=timezone,
        gender=gender,
        current_age=current_age,
        birth_province=birth_province,
        birth_longitude=birth_longitude,
    )
    pdf_bytes = weasyprint.HTML(string=html).write_pdf()
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_bytes(pdf_bytes)
    return pdf_bytes
