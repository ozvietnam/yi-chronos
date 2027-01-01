"""Bệnh-Thuốc Detector — phát hiện bệnh + tìm thần thuốc (TTT chương 18).

Paradigm CỐT (Nhậm Thiết Tiều, TTT chương 18 dòng 2511):
> "Hữu bệnh phương vi quý, vô thương bát thị kỳ."
>  (Có bệnh có thuốc chữa mới là quý; không bệnh không thuốc thì kỳ.)

> "Có bệnh có thuốc chữa, cát hung dễ dàng nghiệm đúng,
>  không bệnh không thuốc, hoạ phúc khó đoán."

Bệnh trong Bát Tự = khuyết tật cấu trúc lá số:
- Tài nhiều khắc Ấn (DM nhược không cứu được)
- Quan Sát vượng khắc DM (không có Ấn hóa)
- Tỷ Kiếp đoạt Tài (DM vượng tranh tài)
- Thực Thương kiến Quan (vô thuốc → hung)
- Nguyên Lưu tắc mạch (dòng không thông)
- Hư phù (DM lộ mà không có gốc)

Thuốc = thần CHẾ được bệnh:
- Tài nhiều → thuốc là Tỷ Kiếp (chế Tài) hoặc Quan (chế Tỷ Kiếp đoạt Tài lại)
- Quan vượng → thuốc là Ấn (hóa Quan) hoặc Thực Thương (chế Quan)
- Thực Thương kiến Quan → thuốc là Ấn (chế Thực Thương cứu Quan)
- Mạch tắc → thuốc là element dẫn mạch
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict


@dataclass
class BenhThuoc:
    """1 cặp Bệnh + Thuốc."""

    benh_name: str           # vd "Tài nhiều khắc Ấn"
    benh_severity: str       # "nhẹ" / "vừa" / "nặng"
    benh_evidence: str       # paradigm cụ thể trong lá số
    thuoc_thần: str          # vd "Tỷ Kiếp"
    thuoc_element: str       # vd "mộc"
    thuoc_present: bool      # đã có trong lá số chưa?
    thuoc_position: str      # vị trí (nếu có)
    fix_suggestion: str      # hướng hành động
    trich_sach: str          # citation

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class BenhThuocResult:
    """Kết quả tổng."""

    benh_list: list[BenhThuoc]
    benh_count: int
    co_thuoc_count: int           # bệnh đã có thuốc
    vo_thuoc_count: int           # bệnh chưa có thuốc
    overall_grade: str            # "quý" / "trung bình" / "khó đoán" / "rất hung"
    narrative: str
    trich_dan: list[dict] = field(default_factory=list)
    plain_dual: dict[str, str] | None = None

    def to_dict(self) -> dict:
        return {
            "benh_list": [b.to_dict() for b in self.benh_list],
            "benh_count": self.benh_count,
            "co_thuoc_count": self.co_thuoc_count,
            "vo_thuoc_count": self.vo_thuoc_count,
            "overall_grade": self.overall_grade,
            "narrative": self.narrative,
            "trich_dan": self.trich_dan,
            "plain_dual": self.plain_dual,
        }


def detect_benh_thuoc(tu_tru: dict) -> BenhThuocResult:
    """Engine chính — phát hiện bệnh + thuốc."""
    from .phu_uc_route import STEM_ELEMENT, _count_pressure, ELEMENT_RELATION
    from .thong_can import summarize_day_master_thong_can

    pillars = tu_tru["pillars"]
    day_master_stem = pillars["day"]["stem"]
    dm_element = STEM_ELEMENT.get(day_master_stem, "")

    # Diagnostics
    tc = summarize_day_master_thong_can(pillars)
    tc_score = tc.get("score", 0)
    pressure = _count_pressure(pillars, dm_element)
    rel = ELEMENT_RELATION.get(dm_element, {})

    benh_list: list[BenhThuoc] = []

    # ─── Bệnh 1: Tài nhiều khắc Ấn ──────────────────────────────────────
    if pressure.get("tài", 0) >= 3.0 and pressure.get("ấn", 0) < 1.5 and tc_score < 2.0:
        thuoc_el = rel.get("tỷ", "")
        thuoc_present = pressure.get("tỷ", 0) >= 1.0
        benh_list.append(BenhThuoc(
            benh_name="Tài nhiều khắc Ấn",
            benh_severity="nặng" if pressure["tài"] >= 4.0 else "vừa",
            benh_evidence=(
                f"Tài áp lực {pressure['tài']:.1f} >= 3.0 + Ấn yếu {pressure.get('ấn', 0):.1f} < 1.5 "
                f"+ Nhật chủ thông căn {tc_score} < 2.0. Ấn không cứu được Nhật chủ."
            ),
            thuoc_thần="Tỷ Kiếp",
            thuoc_element=thuoc_el,
            thuoc_present=thuoc_present,
            thuoc_position=("có" if thuoc_present else "chưa lộ rõ — cần vận bù"),
            fix_suggestion=(
                f"Tìm đồng đạo cùng hành {thuoc_el.title()} để chế bớt Tài "
                f"+ bảo vệ học vấn (Ấn) khỏi bị tiền của kéo đi."
            ),
            trich_sach="Trích Thiên Tủy TH1 (dòng 1682)",
        ))

    # ─── Bệnh 2: Quan Sát vượng không có Ấn hóa ─────────────────────────
    if pressure.get("quan_sát", 0) >= 3.0 and pressure.get("ấn", 0) < 1.5 and tc_score < 2.0:
        has_thuc_che_sat = pressure.get("thực_thương", 0) >= 1.5
        has_an_hoa = pressure.get("ấn", 0) >= 0.5
        thuoc_el = rel.get("thực_thương", "") if has_thuc_che_sat else rel.get("ấn", "")
        thuoc_present = bool(has_thuc_che_sat or has_an_hoa)
        if has_thuc_che_sat:
            thuoc_than = "Thực Thương chế Sát"
            thuoc_pos = "có Thực Thương chế Sát"
        elif has_an_hoa:
            thuoc_than = "Chính Ấn (ưu tiên hơn Kiêu Thần)"
            thuoc_pos = "có Ấn trợ hóa"
        else:
            thuoc_than = "Chính Ấn (ưu tiên hơn Kiêu Thần)"
            thuoc_pos = "cần vận Ấn (Thủy cho Mộc, Mộc cho Hỏa, ...)"
        fix_msg = (
            f"Phát huy năng lực biểu đạt / kỹ năng (Thực Thương hành {thuoc_el.title()}) "
            "để chế hóa áp lực Quan Sát một cách có kiểm soát."
            if has_thuc_che_sat
            else (
                f"Học vấn / mentor có {thuoc_el.title()} để hóa áp lực Quan Sát. "
                "KHÔNG đối đầu trực diện."
            )
        )
        benh_list.append(BenhThuoc(
            benh_name="Quan Sát vượng + Ấn vô lực",
            benh_severity="nặng" if pressure["quan_sát"] >= 4.0 else "vừa",
            benh_evidence=(
                f"Quan Sát áp lực {pressure['quan_sát']:.1f} + Ấn {pressure.get('ấn', 0):.1f} < 1.5. "
                "Áp lực ngoài lớn không có thần hóa."
            ),
            thuoc_thần=thuoc_than,
            thuoc_element=thuoc_el,
            thuoc_present=thuoc_present,
            thuoc_position=thuoc_pos,
            fix_suggestion=fix_msg,
            trich_sach="Trích Thiên Tủy TH2 (dòng 1683)",
        ))

    # ─── Bệnh 3: Tỷ Kiếp đoạt Tài (DM vượng) ──────────────────────────
    if pressure.get("tỷ", 0) >= 3.0 and pressure.get("tài", 0) >= 1.0 and tc_score >= 4.0:
        thuoc_el = rel.get("quan_sát", "")
        thuoc_present = pressure.get("quan_sát", 0) >= 1.0
        benh_list.append(BenhThuoc(
            benh_name="Tỷ Kiếp đoạt Tài",
            benh_severity="nặng" if pressure["tỷ"] >= 4.0 else "vừa",
            benh_evidence=(
                f"Tỷ Kiếp áp lực {pressure['tỷ']:.1f} >= 3.0 + có Tài {pressure['tài']:.1f}. "
                "Lực đồng hành mạnh dễ làm phân tán dòng tài lực."
            ),
            thuoc_thần="Quan Sát (chế Tỷ Kiếp)",
            thuoc_element=thuoc_el,
            thuoc_present=thuoc_present,
            thuoc_position=("có" if thuoc_present else "chưa lộ"),
            fix_suggestion=(
                "Cần kỷ luật / cấp trên / luật pháp để bảo vệ tài. "
                "Tránh hợp tác đồng đạo trong việc liên quan tiền."
            ),
            trich_sach="Dự đoán Tứ Trụ Thiệu Vĩ Hoa",
        ))

    # ─── Bệnh 4: Hư Phù (DM lộ mà không có gốc) ────────────────────────
    if tc_score == 0 and pressure.get("ấn", 0) + pressure.get("tỷ", 0) < 2.0:
        thuoc_el_an = rel.get("ấn", "")
        thuoc_el_ty = rel.get("tỷ", "")
        support_total = pressure.get("ấn", 0) + pressure.get("tỷ", 0)
        thuoc_present = support_total >= 1.0
        benh_list.append(BenhThuoc(
            benh_name="Hư Phù (Nhật chủ không có gốc)",
            benh_severity="nặng",
            benh_evidence=(
                f"Điểm thông căn = 0, Ấn+Tỷ tổng {support_total:.1f} < 2.0. "
                "Nhật chủ ít gốc nâng đỡ, dễ mỏi khi áp lực dồn mạnh."
            ),
            thuoc_thần=f"Ấn ({thuoc_el_an}) + Tỷ Kiếp ({thuoc_el_ty})",
            thuoc_element=f"{thuoc_el_an} + {thuoc_el_ty}",
            thuoc_present=thuoc_present,
            thuoc_position=("có Ấn/Tỷ lộ trợ thân" if thuoc_present else "cần vận Ấn-Tỷ bù lại"),
            fix_suggestion=(
                "Bồi gốc tinh thần (học vấn) + tìm đồng đạo. "
                "Không gồng làm việc lớn lúc gốc còn yếu."
            ),
            trich_sach="Trích Thiên Tủy về Hư Phù",
        ))

    # ─── Bệnh 5: Nguyên Lưu tắc mạch ────────────────────────────────────
    try:
        from .constants import BRANCH_HIDDEN_STEMS
        from .nguyen_luu_trace import trace_nguyen_luu
        nl = trace_nguyen_luu(tu_tru)
        if (
            nl.chan_tro_element
            and len(nl.luu_chain) <= 2
            and not (nl.diem_dich_la_hi_than or nl.diem_dich_la_dm)
        ):
            hidden_elements = {
                STEM_ELEMENT.get(hs, "")
                for pos in ("year", "month", "day", "hour")
                for hs in BRANCH_HIDDEN_STEMS.get(pillars.get(pos, {}).get("branch", ""), ())
            }
            thuoc_present = nl.chan_tro_element in hidden_elements
            benh_list.append(BenhThuoc(
                benh_name="Nguyên Lưu tắc mạch",
                benh_severity="vừa",
                benh_evidence=(
                    f"Dòng chảy chỉ đi {len(nl.luu_chain)} bước (từ {nl.nguyen_element.title()}). "
                    f"Mạch đứt tại {nl.chan_tro_element.title()} ({nl.chan_tro_position})."
                ),
                thuoc_thần=f"Hành dẫn mạch: {nl.chan_tro_element.title()}",
                thuoc_element=nl.chan_tro_element,
                thuoc_present=thuoc_present,
                thuoc_position=("tàng căn ẩn dẫn mạch" if thuoc_present else "cần vận bù"),
                fix_suggestion=(
                    f"Tìm môi trường/cơ hội có {nl.chan_tro_element.title()} để dẫn dòng khí "
                    "vượng đi tiếp. Đại vận có thể bù."
                ),
                trich_sach="Trích Thiên Tủy chương 19 (Nguyên Lưu)",
            ))
    except Exception:
        pass

    # ─── Tổng hợp ────────────────────────────────────────────────────────
    benh_count = len(benh_list)
    co_thuoc = sum(1 for b in benh_list if b.thuoc_present)
    vo_thuoc = benh_count - co_thuoc

    if benh_count == 0:
        grade = "khó_đoán"  # vô bệnh vô thuốc — TTT chương 18: hoạ phúc khó đoán
        grade_text = "Không có điểm lệch nổi bật — nhịp cấu trúc cân bằng hơn (sách cổ gọi 'vô bệnh vô thuốc', Trích Thiên Tủy ch.18)"
    elif co_thuoc == benh_count:
        grade = "quý"
        grade_text = "Hữu bệnh + đủ thuốc = QUÝ (theo nguyên tắc Trích Thiên Tủy ch.18)"
    elif co_thuoc > vo_thuoc:
        grade = "trung_bình"
        grade_text = f"Có {co_thuoc}/{benh_count} bệnh đã có thuốc, còn {vo_thuoc} cần vận bù"
    else:
        grade = "rất_hung"
        grade_text = f"Có {vo_thuoc}/{benh_count} bệnh chưa có thuốc — cần đại vận hỗ trợ"

    narrative_parts = [
        f"**Tổng số bệnh phát hiện:** {benh_count}",
        f"**Đã có thuốc:** {co_thuoc} bệnh",
        f"**Chưa có thuốc:** {vo_thuoc} bệnh",
        f"**Đánh giá:** {grade_text}",
    ]
    for i, b in enumerate(benh_list, 1):
        status = "✅ có thuốc" if b.thuoc_present else "⚠️ chưa thuốc"
        narrative_parts.append(
            f"\n**Bệnh {i}** ({b.benh_severity}): {b.benh_name} — {status}\n"
            f"- Bằng chứng: {b.benh_evidence}\n"
            f"- Thuốc: {b.thuoc_thần} ({b.thuoc_element})\n"
            f"- Vị trí thuốc: {b.thuoc_position}\n"
            f"- Hành động: {b.fix_suggestion}"
        )

    from .dung_than_plain import dung_than_method_plain_pair

    return BenhThuocResult(
        benh_list=benh_list,
        benh_count=benh_count,
        co_thuoc_count=co_thuoc,
        vo_thuoc_count=vo_thuoc,
        overall_grade=grade,
        narrative="\n\n".join(narrative_parts),
        trich_dan=[
            {
                "sach": "Trích Thiên Tủy chương 18 (Trung Hòa)",
                "dong": 2511,
                "noi_dung": (
                    "Hữu bệnh phương vi quý, vô thương bát thị kỳ. "
                    "Có bệnh có thuốc chữa, cát hung dễ dàng nghiệm đúng, "
                    "không bệnh không thuốc, hoạ phúc khó đoán."
                ),
            },
        ],
        plain_dual=dung_than_method_plain_pair("benh_duoc"),
    )


def render_benh_thuoc_markdown(result: BenhThuocResult) -> str:
    """Render markdown."""
    grade_emoji = {
        "quý": "✨",
        "trung_bình": "🟡",
        "rất_hung": "🔴",
        "khó_đoán": "⚪",
    }
    emoji = grade_emoji.get(result.overall_grade, "?")
    lines = [
        f"## 💊 Đối chiếu Bệnh–Thuốc (Trích Thiên Tủy ch.18) {emoji}\n",
        result.narrative,
        f"\n### 📖 Trích dẫn — Trích Thiên Tủy",
    ]
    for td in result.trich_dan:
        dong_str = f" (dòng {td['dong']})" if td.get("dong") else ""
        lines.append(f"\n> _{td['noi_dung']}_  ")
        lines.append(f"> — **{td['sach']}**{dong_str}")
    lines.append(
        "\n🪷 _Nguyên tắc đọc đồng dạng + Đức năng thắng số: Bệnh có thuốc rồi — hành động vẫn ở chính bạn._"
    )
    pd = result.plain_dual if isinstance(result.plain_dual, dict) else None
    if pd and pd.get("tuong_doi_song_hien_dai"):
        label = pd.get("plain_label") or "Gỡ đúng điểm nghẽn cấu trúc"
        thien_nhien = str(pd.get("tuong_thien_nhien") or "").rstrip(".")
        hien_dai = str(pd["tuong_doi_song_hien_dai"]).rstrip(".")
        dieu_tiet = pd.get("dieu_tiet") or ""
        parts = [f"Đời sống 2027: {hien_dai}."]
        if thien_nhien:
            parts.insert(0, f"{thien_nhien} ·")
        if dieu_tiet:
            parts.append(dieu_tiet)
        lines.append(f"\n> **Diễn giải đời thường ({label}):** {' '.join(parts)}")
    return "\n".join(lines)
