"""Báo cáo Bát Tự — tổng quan một người theo Bát Tự (Tử Bình) và Hà Lạc.

Gọi hai phép tính chính của hệ (`cast_bat_tu`, `cast_ha_lac`) rồi xếp thành mười mục bằng lời thường
để màn hình in ra. Không tự tính lại, không nuốt lỗi: bản trước gọi sai tên tham số rồi bắt mọi lỗi,
nên ba mục dụng thần, đại vận, Hà Lạc rỗng suốt nhiều tháng mà không ai biết (ADR-0031).
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional


STEM_HANH = {"Giáp":"Mộc","Ất":"Mộc","Bính":"Hoả","Đinh":"Hoả",
             "Mậu":"Thổ","Kỷ":"Thổ","Canh":"Kim","Tân":"Kim",
             "Nhâm":"Thuỷ","Quý":"Thuỷ"}
BRANCH_HANH = {"Tý":"Thuỷ","Sửu":"Thổ","Dần":"Mộc","Mão":"Mộc",
               "Thìn":"Thổ","Tỵ":"Hoả","Ngọ":"Hoả","Mùi":"Thổ",
               "Thân":"Kim","Dậu":"Kim","Tuất":"Thổ","Hợi":"Thuỷ"}
CON_GIAP = {"Tý":"Chuột","Sửu":"Trâu","Dần":"Hổ","Mão":"Mèo","Thìn":"Rồng",
            "Tỵ":"Rắn","Ngọ":"Ngựa","Mùi":"Dê","Thân":"Khỉ","Dậu":"Gà",
            "Tuất":"Chó","Hợi":"Lợn"}

# Mô tả tính cách 10 Thiên Can
STEM_PROFILE = {
    "Giáp": {"label": "Giáp Mộc (大樹)", "image": "Cây đại thụ",
             "personality": "Thẳng tính, có lý tưởng, chủ động dẫn nhịp. Cần cân bằng: bớt cứng nhắc, linh hoạt hơn khi đổi bối cảnh."},
    "Ất": {"label": "Ất Mộc (花草)", "image": "Hoa cỏ",
           "personality": "Mềm dẻo, biết thích nghi, tinh tế và giàu thiện cảm. Cần cân bằng: chốt quyết định dứt khoát và giữ ranh giới rõ."},
    "Bính": {"label": "Bính Hoả (太陽)", "image": "Mặt trời",
             "personality": "Sáng rực, nhiệt huyết, hào sảng, minh bạch. Cần cân bằng: điều tiết nhịp nghỉ để tránh nóng vội hay quá tải."},
    "Đinh": {"label": "Đinh Hoả (燈火)", "image": "Đèn nến",
             "personality": "Tinh tế, bền bỉ, nội tâm sâu và chú ý chi tiết. Cần cân bằng: nuôi sự tự tin và ổn định nhịp cảm xúc."},
    "Mậu": {"label": "Mậu Thổ (高山)", "image": "Núi cao",
            "personality": "Vững chắc, giữ chữ tín, kiên định và giỏi tổ chức. Cần cân bằng: cởi mở hơn khi cần điều chỉnh cách làm."},
    "Kỷ": {"label": "Kỷ Thổ (田土)", "image": "Đất ruộng",
           "personality": "Khiêm tốn, kiên nhẫn, biết chăm lo và vun đắp. Cần cân bằng: chủ động nêu nhu cầu và đặt ranh giới công bằng."},
    "Canh": {"label": "Canh Kim (鋼鐵)", "image": "Sắt thép",
             "personality": "Kỷ luật, công bằng, mạnh mẽ và rõ nguyên tắc. Cần cân bằng: thêm độ mềm khi trao đổi trong đội nhóm."},
    "Tân": {"label": "Tân Kim (珠寶)", "image": "Vàng bạc châu báu",
            "personality": "Tinh tế, có gu thẩm mỹ, chuẩn mực và sắc bén. Cần cân bằng: đón nhận góp ý bình tĩnh, bớt cầu toàn quá tay."},
    "Nhâm": {"label": "Nhâm Thuỷ (江河)", "image": "Sông lớn",
             "personality": "Linh hoạt, trí tuệ, thích nghi nhanh và tầm nhìn rộng. Cần cân bằng: gom ưu tiên để tránh phân tán."},
    "Quý": {"label": "Quý Thuỷ (雨露)", "image": "Mưa móc",
            "personality": "Tinh ý, kín đáo, chịu khó tìm hiểu sâu. Cần cân bằng: bớt do dự và chia sẻ góc nhìn kịp lúc."},
}

# Hành thiên hướng sự nghiệp
CAREER_BY_HANH = {
    "Mộc": ["Giáo dục", "Xuất bản", "Gỗ + nội thất", "Nông nghiệp", "Thuốc + y tế", "Văn hoá", "Thời trang"],
    "Hoả": ["Truyền thông", "Điện tử + công nghệ", "Năng lượng", "Quảng cáo", "Nghệ thuật biểu diễn", "Nấu nướng"],
    "Thổ": ["Bất động sản", "Xây dựng", "Nông sản", "Bảo hiểm", "Hành chính công", "Khoáng sản"],
    "Kim": ["Tài chính ngân hàng", "Cơ khí chính xác", "Quản lý chất lượng", "Trang sức", "Hải quan + chính quy", "Vận tải"],
    "Thuỷ": ["Logistics + vận chuyển", "Du lịch", "Đồ uống", "Thủy sản", "Truyền thông số", "Ngoại giao"],
}

# Sức khoẻ theo hành
HEALTH_BY_HANH = {
    "Mộc": "Gan, mật, mắt, gân — cẩn thận căng thẳng kéo dài, tức giận",
    "Hoả": "Tim, ruột non, mạch máu — tránh quá sức và căng thẳng kéo dài",
    "Thổ": "Tì, vị, dạ dày, da — ăn uống ổn định, tránh ẩm ướt",
    "Kim": "Phổi, đại tràng, da, mũi — không khí trong lành, tránh hút thuốc",
    "Thuỷ": "Thận, bàng quang, tai, xương — uống đủ nước, ngủ đủ",
}

# Hành may mặn
COLOR_BY_HANH = {
    "Mộc": "Xanh lá, xanh ngọc",
    "Hoả": "Đỏ, hồng, tím",
    "Thổ": "Vàng, nâu, da bò",
    "Kim": "Trắng, bạc, xám sáng",
    "Thuỷ": "Đen, xanh navy",
}
DIRECTION_BY_HANH = {
    "Mộc": "Đông", "Hoả": "Nam", "Thổ": "Đông Bắc / Tây Nam",
    "Kim": "Tây", "Thuỷ": "Bắc",
}
NUMBER_BY_HANH = {
    "Mộc": [3, 8], "Hoả": [2, 7], "Thổ": [5, 10], "Kim": [4, 9], "Thuỷ": [1, 6],
}


_TEN_HANH = {"kim": "Kim", "mộc": "Mộc", "thủy": "Thuỷ", "thuỷ": "Thuỷ", "hỏa": "Hoả", "hoả": "Hoả", "thổ": "Thổ"}

# Năm quan hệ giữa một hành với hành của ngày sinh, theo bảng thập thần của engine.bat_tu.
VAI = {
    "self": "cùng hành với bạn: bạn bè, đồng đội, sức của chính mình",
    "output": "hành bạn sinh ra: tài năng, lời nói, sản phẩm và cộng sự đồng hành",
    "wealth": "hành bạn chế được: nguồn lực và những việc phải lo liệu",
    "pressure": "hành chế bạn: chức trách, kỷ luật, áp lực",
    "seal": "hành sinh ra bạn: học hành, giấy tờ, nguồn nâng đỡ",
}
_MANH_YEU = {"strong": "đang mạnh", "weak": "đang yếu"}


def _nam_nay() -> int:
    from engine.tu_vi.from_birth import nam_am_lich_hien_tai
    return nam_am_lich_hien_tai()


def _gioi(gender: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFC", str(gender or "")).strip().lower()
    return "nữ" if s in ("nữ", "nu", "female", "f") else "nam"


def _dung_than(bt: dict) -> dict:
    """Hành nên dựa vào, nói thành câu. Hai cách chọn (sức mạnh yếu, mùa sinh) khác nhau thì nói rõ là khác."""
    d = bt["dung_than"]
    vai, hanh = d["all_roles"], _TEN_HANH[d["dung_than_element"]]
    ngay = _TEN_HANH[bt["ngu_hanh"]["day_master_assessment"]["day_master_element"]]
    loi = [
        f"Ngày sinh của bạn thuộc hành {ngay}, đặt giữa cả tám chữ thì {_MANH_YEU.get(d['strength_tag'], 'không mạnh không yếu')}.",
        f"Hành nên dựa vào là {hanh}, tức {VAI[vai[d['dung_than_element']]]}. Sách gọi đó là dụng thần.",
    ]
    hy, mua = d.get("hy_than_element"), d.get("climate_dung_than")
    if hy and hy != d["dung_than_element"]:
        loi.append(f"Hành đi kèm, giúp thêm cho nó, là {_TEN_HANH[hy]}.")
    khac = bool(mua) and mua != d["dung_than_element"]
    if khac:
        loi.append(f"Xét riêng theo mùa sinh thì sách lại khuyên {_TEN_HANH[mua]}. Hai cách xem cho hai đáp án, nên mục này chỉ để tham khảo.")
    if bt.get("extreme_pattern"):
        loi.append("Tám chữ của bạn lệch hẳn về một phía. Sách có cách xem riêng cho trường hợp ấy, đáp án có thể khác.")
    return {"hanh": hanh, "loi": loi, "chac": not khac and not bt.get("extreme_pattern")}


def _dai_van(bt: dict, tuoi: int) -> list[dict]:
    vai = bt["dung_than"]["all_roles"]
    out: list[dict] = []
    for c in bt["dai_van"]["cycles"]:
        row = {
            "can_chi": f"{c['stem']} {c['branch']}",
            "tu": c["start_age"],
            "den": c["end_age"],
            "dang_di": c["start_age"] <= tuoi <= c["end_age"],
            "loi": f"Can {c['stem']} thuộc {STEM_HANH[c['stem']]}, {VAI[next(v for h, v in vai.items() if _TEN_HANH[h] == STEM_HANH[c['stem']])]}."
        }
        if isinstance(c.get("stem_plain"), dict):
            row["stem_plain"] = c["stem_plain"]
        if isinstance(c.get("nap_am_plain"), dict):
            row["nap_am_plain"] = c["nap_am_plain"]
        out.append(row)
    return out


def _ha_lac(hl: dict, tuoi: int) -> dict:
    que = {}
    for khoa, goc in (("tien", "tien_thien_quai"), ("hau", "hau_thien_quai")):
        cac = [c for c in hl["decade_trajectory"] if c["hexagram"] == khoa]
        que[khoa] = {"ten": hl[goc]["name_vi"], "tren": hl[goc]["upper_trigram"], "duoi": hl[goc]["lower_trigram"],
                     "hao_chu": hl[goc]["nguyen_duong_line"], "tu": cac[0]["age_start"], "den": cac[-1]["age_end"]}
    chang = [{"que": que[c["hexagram"]]["ten"], "hao": c["line_position"], "tu": c["age_start"], "den": c["age_end"],
              "hao_chu": c["is_nguyen_duong"], "dang_di": c["age_start"] <= tuoi <= c["age_end"]}
             for c in hl["decade_trajectory"]]
    return {**que, "chang": chang}


def _ngu_hanh_count(pillars: dict) -> dict:
    """Đếm ngũ hành trong 4 trụ (8 chữ)."""
    c = {"Mộc": 0, "Hoả": 0, "Thổ": 0, "Kim": 0, "Thuỷ": 0}
    for pos in ["year", "month", "day", "hour"]:
        p = pillars.get(pos, {})
        # Stem element string vd "kim", "hoả" — uppercase đầu
        se = (p.get("stem_element") or "").capitalize()
        if se == "Thủy": se = "Thuỷ"
        if se == "Hỏa": se = "Hoả"
        if se in c: c[se] += 1
        be = (p.get("branch_element") or "").capitalize()
        if be == "Thủy": be = "Thuỷ"
        if be == "Hỏa": be = "Hoả"
        if be in c: c[be] += 1
    return c


def generate_life_overview(
    birth_iso: str,
    gender: str = "nam",
    name: str = "Bạn",
    spouse_birth_iso: Optional[str] = None,
    spouse_name: str = "Người kia",
    timezone: Optional[str] = None,
    spouse_timezone: Optional[str] = None,
) -> dict:
    """Tạo báo cáo.

    Args:
        birth_iso: vd "1988-05-02T08:00:00"
        gender: "nam" | "nữ" (nhận cả "nu")
        name: tên hiển thị
        spouse_birth_iso: (optional) sinh thần vợ/chồng — để tính hợp tuổi
    """
    from engine.bat_tu.cast import cast_bat_tu
    from engine.ha_lac.cast import cast_ha_lac
    from engine.yi_wiki.marriage_compat import NAP_AM

    gender = _gioi(gender)
    timezone = timezone or "Asia/Ho_Chi_Minh"
    bt = cast_bat_tu(birth_datetime_local=birth_iso, timezone=timezone, gender=gender)
    from zoneinfo import ZoneInfo
    from core import doi_gio
    from engine.tu_vi.from_birth import nam_am_lich
    _bstr = str(birth_iso).strip()
    _by = int(_bstr) if (len(_bstr) == 4 and _bstr.isdigit()) else nam_am_lich(_bstr, timezone)
    tuoi = _nam_nay() - _by + 1
    _today = datetime.now(ZoneInfo(doi_gio.mui_hien_tai(timezone))).date()
    if len(_bstr) == 4 and _bstr.isdigit():
        tuoi_tay = _today.year - int(_bstr)
    else:
        _bdate = datetime.fromisoformat(_bstr.replace("Z", "+00:00").replace(" ", "T")).date()
        tuoi_tay = _today.year - _bdate.year - ((_today.month, _today.day) < (_bdate.month, _bdate.day))

    # ─── 1: Bốn trụ ────────────────────────────────────────
    tt = bt["tu_tru"]
    pillars = tt["pillars"]
    day_pillar = pillars["day"]
    year_pillar = pillars["year"]

    nhat_chu = day_pillar["stem"]
    nhat_chu_hanh = STEM_HANH[nhat_chu]
    year_stem = year_pillar["stem"]
    year_branch = year_pillar["branch"]

    # Hành 8 chữ
    hanh_count = _ngu_hanh_count(pillars)
    thieu_hanh = [h for h, c in hanh_count.items() if c <= 1]
    thua_hanh = [h for h, c in hanh_count.items() if c >= 4]

    # Nạp âm
    nap_am_name, nap_am_hanh = NAP_AM.get((year_stem, year_branch), ("Unknown", "?"))

    # ─── 3, 4, 5: Dụng thần, Đại Vận, Hà Lạc ───────────────
    dung_than = _dung_than(bt)
    dai_van = _dai_van(bt, tuoi)
    hl_goc = cast_ha_lac(birth_datetime_local=birth_iso, timezone=timezone, gender=gender)
    ha_lac = _ha_lac(hl_goc, _nam_nay() - hl_goc["nam_sinh"] + 1)      # Hà Lạc đếm năm sinh là tuổi 1 («Tám chữ Hà Lạc», tr. 40)

    # ─── 7: Hai người (nếu có) ─────────────────────────────
    marriage = None
    if spouse_birth_iso:
        from engine.yi_wiki.marriage_compat import analyze_compatibility
        mr = analyze_compatibility(birth_iso, spouse_birth_iso, name, spouse_name, timezone, spouse_timezone)
        marriage = {
            "person_b": {
                "name": mr.person_b.name,
                "year": f"{mr.person_b.year_stem} {mr.person_b.year_branch}",
                "nap_am": mr.person_b.nap_am_name,
                "nap_am_plain": mr.nap_am_relation.get("person_b_plain"),
                "day_plain": mr.nhat_chu_relation.get("person_b_plain"),
            },
            "nap_am_relation_plain": mr.nap_am_relation.get("relation_plain"),
            "nhat_chu_relation_plain": mr.nhat_chu_relation.get("relation_plain"),
            "total_score": mr.total_score,
            "grade": mr.grade,
            "summary": mr.summary,
            "blessings": mr.blessings,
            "warnings": mr.warnings,
        }

    # ─── SECTION 6: Stem profile ───────────────────────────
    stem_profile = STEM_PROFILE.get(nhat_chu, {})

    # ─── 6, 8, 9: Việc hợp, sức khoẻ, màu và hướng ─────────
    dung_hanh = dung_than["hanh"]
    career_candidates = CAREER_BY_HANH[dung_hanh] + CAREER_BY_HANH[nhat_chu_hanh]
    health_notes = {h: HEALTH_BY_HANH[h] for h in (thieu_hanh + [nhat_chu_hanh])}
    favorable = {"colors": COLOR_BY_HANH[dung_hanh], "direction": DIRECTION_BY_HANH[dung_hanh], "numbers": NUMBER_BY_HANH[dung_hanh]}
    dang_di = next((v for v in dai_van if v["dang_di"]), None)
    avoid_hanh = thua_hanh
    avoid_colors = [COLOR_BY_HANH[h] for h in avoid_hanh if h in COLOR_BY_HANH]

    # ─── Cặp Hình Tượng Kép đời thường 2027 (ADR-0053/0054, cộng thêm, 0 LLM) ─
    from engine.bat_tu.dung_than_plain import dung_than_role_plain_pair
    from engine.bat_tu.nap_am_plain import nap_am_plain_pair
    from engine.bat_tu.seasonal_bridges import get_seasonal_bridge
    from engine.bat_tu.thap_than_plain import thien_can_plain_pair

    month_branch = (pillars.get("month") or {}).get("branch", "")
    try:
        seasonal_bridge = (
            get_seasonal_bridge(nhat_chu, month_branch)
            if nhat_chu and month_branch
            else None
        )
    except (ValueError, KeyError, TypeError):
        seasonal_bridge = None

    # ─── Kiểm chứng tổ hợp toàn cục chống Đoạn kiến (holistic_verifier v6, cộng thêm, 0 LLM) ─
    holistic_summary = None
    if isinstance(pillars, dict) and all(
        isinstance(pillars.get(k), dict) for k in ("year", "month", "day", "hour")
    ):
        try:
            from engine.bat_tu.holistic_verifier import verify_holistic_bat_tu
            from engine.bat_tu.public_sanitize import clean_bat_tu_public_text

            hv = verify_holistic_bat_tu(pillars, include_imagery=False)
            combos = hv.get("combo_checks") if isinstance(hv.get("combo_checks"), dict) else {}
            headline = clean_bat_tu_public_text(
                str((hv.get("tier1_plain_vi") or {}).get("headline") or "")
            ).strip()
            summary_vi = clean_bat_tu_public_text(str(combos.get("summary_vi") or "")).strip()
            tkdx = [
                {
                    "positions": clean_bat_tu_public_text(str(x.get("positions") or "")).strip(),
                    "label": clean_bat_tu_public_text(str(x.get("label") or "")).strip(),
                }
                for x in (combos.get("thien_khac_dia_xung") or [])
                if isinstance(x, dict) and x.get("label")
            ]
            thvx = [
                {
                    "position": clean_bat_tu_public_text(str(x.get("position") or "")).strip(),
                    "branch": clean_bat_tu_public_text(str(x.get("branch") or "")).strip(),
                }
                for x in (combos.get("tham_hop_vong_xung") or [])
                if isinstance(x, dict) and x.get("position") and x.get("branch")
            ]
            if headline or summary_vi or tkdx or thvx:
                holistic_summary = {
                    "verifier_revision": hv.get("verifier_revision"),
                    "headline": headline,
                    "summary_vi": summary_vi,
                    "thien_khac_dia_xung": tkdx,
                    "tham_hop_vong_xung": thvx,
                }
        except (ValueError, KeyError, TypeError):
            holistic_summary = None

    # ─── ASSEMBLE FULL REPORT ──────────────────────────────
    return {
        "holistic_summary": holistic_summary,
        "meta": {
            "name": (name or "").strip() or "Bạn",
            "gender": gender,
            "birth_iso": birth_iso,
            "report_version": "2.0",
            "tuoi": tuoi,
            "tuoi_tay": tuoi_tay,
            "tuoi_note": "Tính theo tuổi ta (năm sinh tính là 1 tuổi), đồng bộ Trang đầu và Hoàng Cực.",
            "source_ref": bt.get("source_ref", "Thiệu Vĩ Hoa «Dự đoán theo Tứ trụ»"),
        },
        "section_1_tu_tru": {
            "title": "I. Bốn trụ của ngày sinh",
            "ganzhi": tt["ganzhi_raw"],
            "pillars": pillars,
            "nap_am": {
                "name": nap_am_name,
                "hanh": nap_am_hanh,
                "plain_dual": nap_am_plain_pair(nap_am_name),
            },
            "hanh_count": hanh_count,
            "thieu_hanh": thieu_hanh,
            "thua_hanh": thua_hanh,
            "con_giap": CON_GIAP.get(year_branch, "?"),
        },
        "section_2_day_master": {
            "title": "II. Ngày sinh nói gì về tính nết",
            "nhat_chu": nhat_chu,
            "nhat_chu_hanh": nhat_chu_hanh,
            "stem_profile": stem_profile,
            "plain_dual": thien_can_plain_pair(nhat_chu),
            "seasonal_bridge": seasonal_bridge,
            "vai": [{"hanh": _TEN_HANH[h], "vai": VAI[v]} for h, v in bt["dung_than"]["all_roles"].items()],
        },
        "section_3_dung_than": {
            "title": "III. Hành nên dựa vào",
            "source_ref": "Thiệu Vĩ Hoa «Dự đoán theo Tứ trụ» (tr. 331–355) & «Cùng Thông Bảo Giám»",
            "plain_dual": dung_than_role_plain_pair("dung"),
            **dung_than,
        },
        "section_4_dai_van": {
            "title": "IV. Các chặng mười năm",
            "tuoi": tuoi,
            "tuoi_tay": tuoi_tay,
            "source_ref": "Thiệu Vĩ Hoa «Dự đoán theo Tứ trụ» (phép khởi đại vận)",
            "vans": dai_van,
        },
        "section_5_ha_lac": {
            "title": "V. Hai quẻ của đời mình, theo Hà Lạc",
            "source_ref": "«Tám chữ Hà Lạc» (tr. 40, năm sinh tính là tuổi 1)",
            **ha_lac,
        },
        "section_6_career": {
            "title": "VI. Việc hợp với mình",
            "candidates": list(dict.fromkeys(career_candidates))[:12],
            "dung_hanh": dung_hanh,
        },
        "section_7_marriage": {
            "title": "VII. Hai người với nhau",
            "marriage": marriage,
            "note": "" if marriage else "Bạn chưa nhập ngày sinh của vợ hoặc chồng nên mục này để trống.",
        },
        "section_8_health": {
            "title": "VIII. Sức khoẻ, chỗ nên giữ gìn",
            "health_notes": health_notes,
            "weak_areas": thieu_hanh,
            "medical_guard_vi": "Mục này chỉ tham khảo theo lối đọc ngũ hành xưa, không thay thế tư vấn, chẩn đoán hay điều trị y khoa.",
        },
        "section_9_favorable": {
            "title": "IX. Màu, hướng và số theo lối xưa",
            "favorable": favorable,
            "avoid_colors": avoid_colors,
            "avoid_hanh": avoid_hanh,
        },
        "section_10_advice": {
            "title": "X. Tóm lại",
            "key_principles": [c for c in (
                f"Ngày sinh hành {nhat_chu_hanh}, ví như {stem_profile['image'].lower()}. {stem_profile['personality']}",
                dung_than["loi"][1],
                dang_di and f"Bạn đang ở chặng {dang_di['tu']} đến {dang_di['den']} tuổi. {dang_di['loi']}",
                f"Theo lối xưa, màu hợp là {favorable['colors'].lower()}, hướng hợp là {favorable['direction']}.",
                "Đây là phần trời cho. Dùng nó thế nào là việc của mình.",
            ) if c],
        },
    }
