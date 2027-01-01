"""Báo Mệnh PDF — compose tổng hợp tất cả luận giải Bát Tự + Hà Lạc vào 1 PDF.

Bookflow v2.0 paradigm: PDF là **artifact xuất bản chính thức** (không phải sandbox web).

Pipeline:
1. Cast Bát Tự + Hà Lạc
2. Run all luận giải engines (luan_giai, luu_nien, hon_nhan, su_nghiep, tai_van, suc_khoe, ha_lac_luan)
3. Compose Markdown narrative đầy đủ
4. Convert Markdown → HTML via Pandoc
5. Render HTML → PDF via WeasyPrint

Output: data/user_publications/Bao_Menh_<sanitized_birth>.pdf
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path
from typing import Any


# ─── HTML template với CSS đẹp ──────────────────────────────────────────────

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<title>Báo Mệnh Bát Tự — {{TITLE}}</title>
<style>
@page {
  size: A4;
  margin: 22mm 20mm 22mm 20mm;
  @bottom-center {
    content: counter(page) " / " counter(pages);
    font-size: 9pt;
    color: #888;
  }
  @top-right {
    content: "YI-CHRONOS · Báo Mệnh Bát Tự";
    font-size: 8pt;
    color: #aaa;
  }
}
@page :first {
  @top-right { content: ""; }
}
body {
  font-family: "Charter", "Iowan Old Style", "Noto Serif", Georgia, serif;
  font-size: 11pt;
  line-height: 1.55;
  color: #1f1f1f;
}
h1 {
  font-size: 22pt;
  color: #6b3410;
  border-bottom: 3px double #a87635;
  padding-bottom: 8px;
  margin-top: 0;
}
h2 {
  font-size: 16pt;
  color: #6b3410;
  margin-top: 20px;
  border-bottom: 1px solid #d4b08a;
  padding-bottom: 4px;
  page-break-after: avoid;
}
h3 {
  font-size: 13pt;
  color: #8b4513;
  margin-top: 14px;
  page-break-after: avoid;
}
h4 {
  font-size: 11pt;
  color: #6b3410;
  margin-top: 10px;
}
.cover {
  text-align: center;
  padding: 40mm 0;
  page-break-after: always;
}
.cover h1 {
  font-size: 32pt;
  border-bottom: none;
}
.cover .subtitle {
  font-size: 14pt;
  color: #6b3410;
  margin-top: 10px;
  font-style: italic;
}
.cover .meta {
  margin-top: 60mm;
  font-size: 11pt;
  color: #555;
}
.cover .meta b { color: #1f1f1f; }
.cover .paradigm-quote {
  margin-top: 40mm;
  font-size: 10pt;
  color: #555;
  font-style: italic;
  padding: 0 30mm;
  line-height: 1.7;
}
.paradigm-note {
  background: #f5ebd9;
  border-left: 4px solid #a87635;
  padding: 10px 14px;
  margin: 12px 0;
  font-style: italic;
  font-size: 10pt;
  color: #555;
}
.section-block {
  margin: 12px 0;
  padding: 10px 12px;
  background: #fdfaf5;
  border-left: 3px solid #c89c5f;
  border-radius: 0 4px 4px 0;
}
.warning {
  background: #fdf0eb;
  border-left: 3px solid #d65a4a;
}
.favorable {
  background: #f0f6e8;
  border-left: 3px solid #5ab07a;
}
.tag {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 3px;
  background: #e0ccaa;
  font-size: 9pt;
  font-weight: bold;
  color: #6b3410;
  margin-right: 4px;
}
table {
  border-collapse: collapse;
  width: 100%;
  margin: 8px 0;
  font-size: 10pt;
}
th, td {
  border: 1px solid #d4b08a;
  padding: 4px 8px;
  text-align: left;
}
th { background: #f5ebd9; color: #6b3410; }
ul, ol { margin: 6px 0 6px 22px; }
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
  padding: 8px;
  background: #fdfaf5;
  border: 1px solid #d4b08a;
  font-size: 10pt;
}
.pillar-cell .position {
  font-size: 9pt;
  color: #555;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.pillar-cell .ganzhi {
  font-size: 18pt;
  color: #6b3410;
  font-weight: bold;
  margin: 4px 0;
}
.closing {
  margin-top: 14px;
  padding: 10px 14px;
  background: #faf3e6;
  border-left: 3px solid #c89c5f;
  font-style: italic;
  font-size: 10pt;
}
.footer-citation {
  margin-top: 30px;
  padding-top: 8px;
  border-top: 1px solid #d4b08a;
  font-size: 9pt;
  color: #888;
}
</style>
</head>
<body>
{{BODY}}
</body>
</html>
"""


# ─── Helpers ────────────────────────────────────────────────────────────────


def _safe_text(s: Any) -> str:
    if s is None:
        return ""
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _render_md_bold(s: str) -> str:
    """Convert **bold** to <b>."""
    if not s:
        return ""
    s = _safe_text(s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return s


def _now_in_tz(timezone: str) -> datetime:
    """Lấy thời điểm hiện tại theo đúng múi giờ người xem (tránh lệch ngày/năm UTC)."""
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from core import doi_gio

    try:
        return datetime.now(ZoneInfo(doi_gio.mui_hien_tai(timezone or "Asia/Ho_Chi_Minh")))
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        return datetime.now(ZoneInfo("UTC"))


def _compose_cover(birth: str, gender: str, tu_tru: dict, issued_at: datetime | None = None) -> str:
    p = tu_tru["pillars"]
    ts = issued_at if issued_at is not None else _now_in_tz("Asia/Ho_Chi_Minh")
    return f"""
<div class="cover">
  <h1>📜 Báo Mệnh Bát Tự</h1>
  <div class="subtitle">Tử Bình + Hà Lạc · YI-CHRONOS</div>
  <div class="pillar-grid" style="margin-top:40mm">
    <div class="pillar-cell">
      <div class="position">Trụ Năm</div>
      <div class="ganzhi">{_safe_text(p['year']['stem'])}<br>{_safe_text(p['year']['branch'])}</div>
    </div>
    <div class="pillar-cell">
      <div class="position">Trụ Tháng</div>
      <div class="ganzhi">{_safe_text(p['month']['stem'])}<br>{_safe_text(p['month']['branch'])}</div>
    </div>
    <div class="pillar-cell">
      <div class="position">Trụ Ngày</div>
      <div class="ganzhi" style="color:#a87635">{_safe_text(p['day']['stem'])}<br>{_safe_text(p['day']['branch'])}</div>
    </div>
    <div class="pillar-cell">
      <div class="position">Trụ Giờ</div>
      <div class="ganzhi">{_safe_text(p['hour']['stem'])}<br>{_safe_text(p['hour']['branch'])}</div>
    </div>
  </div>
  <div class="meta">
    <b>Sinh thần</b>: {_safe_text(birth)} ({_safe_text(gender)})<br>
    <b>Nhật Chủ</b>: {_safe_text(tu_tru['day_master']['stem'])} ({_safe_text(tu_tru['day_master']['element'])})<br>
    <b>Ngày phát hành</b>: {ts.strftime('%d/%m/%Y %H:%M')}
  </div>
  <div class="paradigm-quote">
    Bản này đọc cấu trúc của lá số theo hệ quy chiếu cổ truyền. Nó không đoán trước việc gì sẽ xảy ra,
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

    if isinstance(pillars, dict) and all(isinstance(pillars.get(k), dict) for k in ("year", "month", "day", "hour")):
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


def _compose_luan_giai_section(luan: dict) -> str:
    """Compose luận giải tổng hợp section."""
    parts = ["<h2>I. Bài luận cấu trúc Tứ Trụ</h2>"]
    parts.append(f'<div class="paradigm-note">{_render_md_bold(luan["paradigm_guard"])}</div>')
    parts.append(f'<p>{_render_md_bold(luan["overview"])}</p>')

    # Cường độ
    c = luan["cuong_do_nhat_chu"]
    parts.append(f'<h3>Nhật chủ vượng hay nhược</h3>')
    parts.append(f'<p><span class="tag">{_safe_text(c["label"].upper())}</span> '
                 f'Phe mình {c["ty_le_phe_minh"]}% · mốc của sách 40%</p>')
    parts.append(f'<p>{_render_md_bold(c["narrative"])}</p>')

    # Ngũ hành
    n = luan["ngu_hanh_balance"]
    parts.append(f'<h3>Ngũ hành theo số độ</h3>')
    parts.append(f'<p>{_render_md_bold(n["narrative"])}</p>')

    # Cách Cục
    cc = luan["cach_cuc_luan"]
    if cc.get("present"):
        parts.append(f'<h3>Cách Cục</h3>')
        parts.append(f'<p>{_render_md_bold(cc["narrative"])}</p>')

    # Extreme pattern (nếu có)
    ext = luan.get("extreme_pattern_luan")
    if ext:
        parts.append(f'<h3>{_safe_text(ext["type_label"])}</h3>')
        parts.append(f'<div class="section-block warning">'
                     f'<p>{_render_md_bold(ext["narrative"])}</p></div>')

    # Dụng Thần
    dt = luan["dung_than_luan"]
    parts.append(f'<h3>Dụng thần, hỉ thần, kỵ thần</h3>')
    parts.append(f'<p>{_render_md_bold(dt["narrative"])}</p>')

    # Thập Thần dominant
    tt = luan["thap_than_pattern"]
    if tt.get("profiles"):
        parts.append(f'<h3>Mười thần lộ trên can</h3>')
        for p in tt["profiles"]:
            parts.append(f'<h4>{_safe_text(p["name"])} ({_safe_text(", ".join(p["positions"]))})</h4>')
            parts.append(f'<p>{_render_md_bold(p["narrative"])}</p>')

    # Favorable + warnings
    if luan.get("favorable_combinations"):
        parts.append(f'<h3>Tổ hợp mười thần sách khen</h3>')
        for fc in luan["favorable_combinations"]:
            parts.append(f'<div class="section-block favorable">'
                         f'<b>✦ {_safe_text(fc["name"])}</b><br>{_safe_text(fc["narrative"])}</div>')
    if luan.get("warnings"):
        parts.append(f'<h3>Tổ hợp mười thần sách dặn dè chừng</h3>')
        for w in luan["warnings"]:
            parts.append(f'<div class="section-block warning">'
                         f'<b>⚠ {_safe_text(w["name"])}</b><br>{_safe_text(w["narrative"])}</div>')

    # Đại Vận current
    dv = luan["dai_van_current"]
    parts.append(f'<h3>Đại vận đang đi</h3>')
    parts.append(f'<p>{_render_md_bold(dv["narrative"])}</p>')

    # Bổ Hướng
    bh = luan["bo_huong"]
    parts.append(f'<h3>Bổ theo dụng thần</h3>')
    parts.append(f'<p>{_render_md_bold(bh["narrative"])}</p>')
    if bh.get("recommend"):
        parts.append('<table><tr><th>Loại</th><th>Hành</th><th>Nghề</th><th>Màu</th><th>Phương</th></tr>')
        for key, rec in bh["recommend"].items():
            parts.append(
                f'<tr><td>{"★ Dụng thần" if key=="dung" else "Hỉ thần"}</td>'
                f'<td>{_safe_text(rec["element"])}</td>'
                f'<td>{_safe_text(", ".join(rec["nghe_nghiep"]))}</td>'
                f'<td>{_safe_text(", ".join(rec["mau_sac"]))}</td>'
                f'<td>{_safe_text(", ".join(rec["phuong_vi"]))}</td></tr>'
            )
        parts.append('</table>')

    for khoa, tieu_de in (("muoi_than_tru", "Mười thần ở từng trụ"), ("tinh_cach", "Câu của chương «Tính cách»")):
        cau = (luan.get(khoa) or {}).get("loi_sach") or []
        if cau:
            parts.append(f"<h3>{tieu_de}</h3>")
            parts += [f'<div class="section-block"><b>{_safe_text(c["name"])}</b><br>{_safe_text(c["narrative"])}</div>'
                      for c in cau]

    parts.append(f'<div class="closing">{_render_md_bold(luan["closing"])}</div>')
    return "\n".join(parts)


def _compose_luu_nien_section(luu_nien: dict) -> str:
    parts = [f'<h2>II. Lưu niên {luu_nien["target_year"]}</h2>']
    parts.append(f'<div class="paradigm-note">{_render_md_bold(luu_nien["paradigm_guard"])}</div>')
    ln = luu_nien["luu_nien"]
    parts.append(f'<p><b>Năm {ln["year_solar"]}: {_safe_text(ln["stem"])} {_safe_text(ln["branch"])}</b> '
                 f'(can {_safe_text(ln["stem_element"])}, chi {_safe_text(ln["branch_element"])}). '
                 f'Can năm là <b>{_safe_text(ln["thap_than_vs_dm"])}</b> của nhật chủ.</p>')

    ov = luu_nien["overall_verdict"]
    polarity_class = "favorable" if "thuận" in ov["verdict"] else ("warning" if "thử thách" in ov["verdict"] else "")
    parts.append(f'<div class="section-block {polarity_class}">')
    parts.append(f'<p><span class="tag">{_safe_text(ov.get("nhan", ""))}</span></p>')
    parts.append(f'<p>{_render_md_bold(ov["narrative"])}</p></div>')

    vs_dv = luu_nien.get("vs_dai_van") if isinstance(luu_nien.get("vs_dai_van"), dict) else {}
    for dv_key, dv_title in (
        ("tue_van_plain", "Nhịp giao thoa Tuế–Vận đời thường 2027"),
        ("tinh_lam_plain", "Lưu ý Tuế vận tịnh lâm"),
    ):
        dv_note = _plain_dual_note(vs_dv.get(dv_key), dv_title)
        if dv_note:
            parts.append(dv_note)

    parts.append('<h3>Dấu hiệu «năm hạn» sách kê</h3>')
    parts.append(f'<p>{_safe_text(luu_nien.get("nam_han_ghi_chu", ""))}</p>')
    for h in luu_nien.get("nam_han") or []:
        tr_label = f'tr. {_safe_text(h["trang"])}' if h.get("trang") else "Dấu hiệu lưu niên theo Tứ Trụ"
        parts.append(f'<div class="section-block"><b>{tr_label}</b><br>«{_safe_text(h["cau"])}»<br>'
                     f'{_safe_text(h["vi_sao"])}</div>')

    if luu_nien.get("luu_nguyet"):
        parts.append('<h3>Mười hai tháng theo tiết khí</h3>')
        parts.append('<table><tr><th>Tháng</th><th>Tiết</th><th>Can chi</th><th>Mười thần</th>'
                     '<th>So với dụng thần</th></tr>')
        for m in luu_nien["luu_nguyet"]:
            parts.append(
                f'<tr><td>{m["month_index"]}</td>'
                f'<td>{_safe_text(m["tiet_khi"])}</td>'
                f'<td>{_safe_text(m["stem"])} {_safe_text(m["branch"])}</td>'
                f'<td>{_safe_text(m["thap_than"])}</td>'
                f'<td>{_safe_text(m.get("nhan", ""))}</td></tr>'
            )
        parts.append('</table>')

    parts.append(f'<p>{_render_md_bold(luu_nien["bo_huong_nam"]["narrative"])}</p>')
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


def _compose_life_domain_section(title: str, data: dict, sections_layout: list[tuple[str, str]]) -> str:
    """Generic life domain section (hon_nhan / su_nghiep / tai_van / suc_khoe)."""
    parts = [f'<h2>{title}</h2>']
    parts.append(f'<div class="paradigm-note">{_safe_text(data.get("paradigm_guard", ""))}</div>')
    for key, label in sections_layout:
        val = data.get(key)
        if not val:
            continue
        parts.append(f'<h3>{_safe_text(label)}</h3>')
        if isinstance(val, dict) and "narrative" in val:
            parts.append(f'<p>{_render_md_bold(val["narrative"])}</p>')
            for pkey in ("plain_dual", "branch_element_plain", "partner_element_plain", "hanh_tai_plain"):
                note = _plain_dual_note(val.get(pkey))
                if note:
                    parts.append(note)
        elif isinstance(val, list):
            for item in val[:8]:
                if isinstance(item, dict) and "narrative" in item:
                    parts.append(f'<div class="section-block">'
                                 f'<b>{_safe_text(item.get("name", ""))}</b><br>'
                                 f'{_render_md_bold(item["narrative"])}</div>')
                    note = _plain_dual_note(item.get("plain_dual"))
                    if note:
                        parts.append(note)
                elif isinstance(item, str):
                    parts.append(f'<p>• {_render_md_bold(item)}</p>')
        elif isinstance(val, str):
            parts.append(f'<p>{_render_md_bold(val)}</p>')
    closing = data.get("closing")
    if closing:
        parts.append(f'<div class="closing">{_safe_text(closing)}</div>')
    return "\n".join(parts)


def _compose_ha_lac_section(ha_lac_luan: dict) -> str:
    parts = ['<h2>VII. Hà Lạc: hai quẻ và mười hai đại vận</h2>']
    parts.append(f'<div class="paradigm-note">{_safe_text(ha_lac_luan["paradigm_guard"])}</div>')
    parts.append(f'<p>{_render_md_bold(ha_lac_luan["overview"])}</p>')

    # 2 quẻ
    t = ha_lac_luan["tien_thien_luan"]
    h = ha_lac_luan["hau_thien_luan"]
    parts.append('<table><tr><th>Quẻ</th><th>Tên quẻ</th><th>Quẻ trên / quẻ dưới</th><th>Nguyên đường</th></tr>')
    parts.append(f'<tr><td>Tiên thiên (tiền vận)</td>'
                 f'<td><b>{_safe_text(t["name_vi"])}</b> (quẻ {t["king_wen"]})</td>'
                 f'<td>{_safe_text(t["upper_trigram"])} / {_safe_text(t["lower_trigram"])}</td>'
                 f'<td>hào {t["nguyen_duong_line"]}</td></tr>')
    parts.append(f'<tr><td>Hậu thiên (hậu vận)</td>'
                 f'<td><b>{_safe_text(h["name_vi"])}</b> (quẻ {h["king_wen"]})</td>'
                 f'<td>{_safe_text(h["upper_trigram"])} / {_safe_text(h["lower_trigram"])}</td>'
                 f'<td>hào {h["nguyen_duong_line"]}</td></tr>')
    parts.append('</table>')

    # 12 hào
    tj = ha_lac_luan["trajectory_luan"]
    parts.append(f'<h3>Mười hai đại vận</h3>')
    parts.append(f'<p>{_safe_text(tj["summary_narrative"])}</p>')
    if tj.get("current"):
        parts.append(f'<p>{_render_md_bold(tj["current_narrative"])}</p>')
    parts.append('<table><tr><th>Chặng</th><th>Quẻ</th><th>Hào</th><th>Tuổi</th><th>Thứ tự</th></tr>')
    for s in tj["stages"]:
        marker = "★ " if s["is_current"] else ("● " if s["is_nguyen_duong"] else "")
        parts.append(
            f'<tr><td>{marker}{s["stage_index"]}</td>'
            f'<td>{"Tiên thiên" if s["hexagram"]=="tien" else "Hậu thiên"}</td>'
            f'<td>hào {s["line_position"]} ({"dương" if s["polarity"] == "yang" else "âm"}, {s["years_span"]} năm)</td>'
            f'<td>{s["age_start"]}-{s["age_end"]}</td>'
            f'<td>{_safe_text(s["phase_label"])}</td></tr>'
        )
    parts.append('</table>')

    parts.append(f'<p>{_render_md_bold(ha_lac_luan["bo_huong_stage"])}</p>')
    parts.append(f'<div class="closing">{_safe_text(ha_lac_luan["closing"])}</div>')
    return "\n".join(parts)


# ─── Public API ─────────────────────────────────────────────────────────────


METHOD_ID = "bat_tu_bao_menh_pdf_v1"


def compose_bao_menh_html(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    gender: str = "nam",
    current_age: int | None = None,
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
    from engine.ha_lac import cast_ha_lac, compose_ha_lac_luan_giai

    # Cast trước để múi giờ không hợp lệ fail-fast (HTTP 422), sau đó lấy giờ theo đúng múi giờ người xem.
    state = cast_bat_tu(birth_datetime_local=birth_datetime_local,
                        timezone=timezone, gender=gender)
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
    from engine.ha_lac import tuoi_ha_lac
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    ha_lac_luan = compose_ha_lac_luan_giai(ha_lac_state, current_age=tuoi_ha_lac(ha_lac_state))
    luan = sanitize_bat_tu_public(luan)
    luu_nien = sanitize_bat_tu_public(luu_nien)
    hon_nhan = sanitize_bat_tu_public(hon_nhan)
    su_nghiep = sanitize_bat_tu_public(su_nghiep)
    tai_van = sanitize_bat_tu_public(tai_van)
    suc_khoe = sanitize_bat_tu_public(suc_khoe)
    ha_lac_luan = sanitize_bat_tu_public(ha_lac_luan)

    # Compose body
    body_parts = [
        _compose_cover(birth_datetime_local, gender, state["tu_tru"], issued_at=now_local),
        _compose_plain_dual_block(state),
        _compose_luan_giai_section(luan),
        _compose_luu_nien_section(luu_nien),
        _compose_life_domain_section(
            "III. Hôn nhân",
            hon_nhan,
            [("cung_phoi", "Cung phối hôn (chi ngày)"), ("partner_star", "Sao vợ, sao chồng"), ("overall", "Phép đếm"),
             ("loi_sach", "Câu của chương «Hôn nhân» khớp với lá"), ("timing_suggestions", "Vận cưới hỏi theo sách")],
        ),
        _compose_life_domain_section(
            "IV. Sự nghiệp",
            su_nghiep,
            [("nghe_theo_hanh", "Nghề và phương theo hành của dụng thần, hỉ thần"),
             ("dominant_thap_than_styles", "Mười thần lộ trên can"),
             ("tom_dem", "Phép đếm"),
             ("loi_sach", "Câu của chương «Quan vận» khớp với lá"),
             ("loi_van", "Về vận")],
        ),
        _compose_life_domain_section(
            "V. Tài vận",
            tai_van,
            [("tai_map", "Tài trong lá"), ("dm_tai_balance", "Nhật chủ so với tài"),
             ("tom_dem", "Phép đếm"),
             ("loi_sach", "Câu của chương «Tài vận» khớp với lá"),
             ("loi_van", "Về vận")],
        ),
        _compose_life_domain_section(
            "VI. Sức khỏe",
            suc_khoe,
            [("imbalance", "Số độ từng hành"),
             ("tang_phu_warnings", "Hai hành lệch nhất và tạng phủ sách xếp"),
             ("constitution", "Hành của nhật chủ"),
             ("tom_dem", "Phép đếm"),
             ("loi_sach", "Câu của chương «Bệnh tật» khớp với lá")],
        ),
        _compose_ha_lac_section(ha_lac_luan),
        # Citation footer
        '<div class="footer-citation">',
        '<b>Hệ quy chiếu</b>: Tứ Trụ và Hà Lạc Lý Số cổ truyền.',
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
) -> bytes:
    """Generate Báo Mệnh PDF.

    Args:
        birth_datetime_local: ISO datetime
        timezone, gender, current_age: as cast_bat_tu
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
    )
    pdf_bytes = weasyprint.HTML(string=html).write_pdf()
    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        Path(output_path).write_bytes(pdf_bytes)
    return pdf_bytes
