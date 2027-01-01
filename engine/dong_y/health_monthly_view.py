"""Health Monthly View — Lịch sức khỏe cá nhân 12 tháng theo Lưu Nguyệt (đủ 5 hành).

Kết hợp:
1. Bát Tự Lưu Nguyệt — 12 can chi tháng + tương tác ngũ hành với bản mệnh
2. Đông y Tạng phủ — giờ vượng kinh của từng địa chi tháng
3. Gợi ý dưỡng sinh thường ngày theo đúng từng hành (không dùng mẫu cứng riêng một người)

Lưu ý đọc đồng dạng: lịch phản ánh nhịp khí theo tháng để chủ động điều chỉnh
sinh hoạt, không dự đoán ngày cụ thể phát sinh bệnh.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone

_VN_TZ = timezone(timedelta(hours=7))

_ASCII_MAP = {"mộc": "moc", "hỏa": "hoa", "thổ": "tho", "kim": "kim", "thủy": "thuy"}
_SINH = {"mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc"}
_KHAC = {"mộc": "thổ", "thổ": "thủy", "thủy": "hỏa", "hỏa": "kim", "kim": "mộc"}

_ROLE_LABELS: dict[str, dict[str, tuple[str, str]]] = {
    "mộc": {
        "nuoi": ("🟢", "Tháng nuôi dưỡng — hợp hồi sức và nạp nền"),
        "dong": ("🟢", "Tháng đồng hành — dễ chủ động bắt tay làm"),
        "tiet": ("🟡", "Tháng tiêu năng lượng — nên chia nhịp nghỉ"),
        "hao": ("🟠", "Tháng dễ tốn sức — ưu tiên giữ đều bữa ăn"),
        "ap": ("🔴", "Tháng chịu sức ép — giữ ấm cổ vai và giảm tải"),
    },
    "hỏa": {
        "nuoi": ("🟢", "Tháng tiếp thêm lực — hợp lấy lại độ bền"),
        "dong": ("🟢", "Tháng sáng rõ — dễ đẩy việc cần nhiệt huyết"),
        "tiet": ("🟡", "Tháng xả lực ra ngoài — bớt ôm việc phụ"),
        "hao": ("🟠", "Tháng dễ cạn hơi — chừa giờ lắng buổi chiều"),
        "ap": ("🔴", "Tháng dễ lạnh trong — giữ ấm lưng và ngủ sớm"),
    },
    "thổ": {
        "nuoi": ("🟢", "Tháng bồi nền — hợp ổn định nhịp ăn ngủ"),
        "dong": ("🟢", "Tháng vững vàng — thuận dựng thói quen dài"),
        "tiet": ("🟡", "Tháng rút sức đều — chú ý đường thở sạch"),
        "hao": ("🟠", "Tháng dễ hao sức — tránh thức khuya dài ngày"),
        "ap": ("🔴", "Tháng dễ căng cơ — thả lỏng vai lưng thường xuyên"),
    },
    "kim": {
        "nuoi": ("🟢", "Tháng nâng đỡ — thuận sắp lại nề nếp sống"),
        "dong": ("🟢", "Tháng gọn rõ — hợp chốt kế hoạch vừa sức"),
        "tiet": ("🟡", "Tháng dễ khô mệt — bổ sung nước ấm rải đều"),
        "hao": ("🟠", "Tháng hao lực bền — hạn chế chạy đua tiến độ"),
        "ap": ("🔴", "Tháng dễ nóng trong — hạ nhịp tối, bớt đồ cay"),
    },
    "thủy": {
        "nuoi": ("🟢", "Tháng tích lực — hợp nghỉ ngơi và đọc sâu"),
        "dong": ("🟢", "Tháng thuận dòng — dễ thích ứng việc mới"),
        "tiet": ("🟡", "Tháng tỏa sức dần — giữ giờ nghỉ ngắn xen kẽ"),
        "hao": ("🟠", "Tháng dễ mỏi mắt — giảm màn hình sát giờ ngủ"),
        "ap": ("🔴", "Tháng dễ nặng bụng — ăn thanh đạm, đúng giờ"),
    },
}

# Tương thích các mã tra cứu cũ (đã chuyển 100% sang tiếng Việt thường, đủ 5 hành)
DM_MONTH_PARADIGM: dict[str, dict[str, str]] = {}
for _dm_el, _roles in _ROLE_LABELS.items():
    _row: dict[str, str] = {}
    for _tgt in ("mộc", "hỏa", "thổ", "kim", "thủy"):
        _rk = _ASCII_MAP[_tgt]
        if _tgt == _dm_el:
            _lvl, _m = _roles["dong"]
        elif _SINH.get(_tgt) == _dm_el:
            _lvl, _m = _roles["nuoi"]
        elif _SINH.get(_dm_el) == _tgt:
            _lvl, _m = _roles["tiet"]
        elif _KHAC.get(_dm_el) == _tgt:
            _lvl, _m = _roles["hao"]
        else:
            _lvl, _m = _roles["ap"]
        _row[f"{_rk}_lvl"] = _lvl
        _row[f"{_rk}_meaning"] = _m
    DM_MONTH_PARADIGM[_dm_el] = _row

# Gợi ý dưỡng sinh theo hành tháng × vai trò đối với bản mệnh (0 nhánh rỗng "Tổng quát")
ELEMENT_HEALTH_GUIDE: dict[str, dict] = {
    "thủy": {
        "tang_dac_biet": "Thận · Bàng quang",
        "tuong_so_goi_y": "650.070 (giữ ấm thận khí)",
        "hanh_dong": [
            "Tăng đậu đen, mè đen, canh hầm ấm buổi tối",
            "Ngủ trước 23h và giữ ấm gan bàn chân",
            "Đi bộ thong thả, hít thở sâu bằng bụng",
        ],
        "tranh": ["Ăn quá mặn", "Ngồi lạnh lâu không xoay người"],
    },
    "mộc": {
        "tang_dac_biet": "Gan · Mật · Gân cơ",
        "tuong_so_goi_y": "640 (dịu gan, giãn gân)",
        "hanh_dong": [
            "Ưu tiên rau lá xanh đậm, đậu xanh, táo đỏ",
            "Vươn vai và giãn cơ nhẹ mỗi buổi sáng",
            "Đi bộ trên mặt phẳng, tránh bật nhảy đột ngột",
        ],
        "tranh": ["Rượu bia mạnh", "Cà phê đặc sau 15h", "Nén bực tức kéo dài"],
    },
    "hỏa": {
        "tang_dac_biet": "Tim · Tiểu trường",
        "tuong_so_goi_y": "640.30.80 (hạ nhịp, ngủ êm)",
        "hanh_dong": [
            "Dùng trà sen nhạt, đậu đỏ hoặc hạt sen ấm",
            "Thư giãn mắt và thở chậm 15 phút buổi tối",
            "Chia nhỏ việc căng thành các chặng ngắn",
        ],
        "tranh": ["Tranh luận gay gắt sát giờ nghỉ", "Đồ cay nóng liên tục", "Thức khuya"],
    },
    "thổ": {
        "tang_dac_biet": "Tỳ · Dạ dày",
        "tuong_so_goi_y": "650.30.820 (ổn định tiêu hóa)",
        "hanh_dong": [
            "Ăn gạo lứt, bí đỏ, khoai lang và cháo ấm",
            "Giữ đúng giờ ăn sáng trước 8h30",
            "Xoa bụng nhẹ theo chiều kim đồng hồ sau bữa",
        ],
        "tranh": ["Đồ lạnh sống buổi tối", "Bỏ bữa sáng", "Vừa ăn vừa làm việc gấp"],
    },
    "kim": {
        "tang_dac_biet": "Phổi · Đại trường · Vùng cổ vai",
        "tuong_so_goi_y": "80.20 (thông thoáng hô hấp)",
        "hanh_dong": [
            "Ăn lê hấp, củ cải trắng, mộc nhĩ trắng ấm",
            "Đeo khăn mỏng khi gặp gió lạnh hoặc máy lạnh",
            "Tập thở bụng chậm 10 nhịp mỗi sáng sớm",
        ],
        "tranh": ["Gió lùa thẳng gáy", "Nói lớn kéo dài nơi khô lạnh", "Ôm việc quá sức"],
    },
}

_DM_ELEMENT_CARE_NOTE: dict[str, dict[str, str]] = {
    "mộc": {
        "🟢": "Bản mệnh Mộc được tiếp nhựa tốt: tranh thủ rèn sức bền bằng đi bộ sớm và ngủ đúng giờ.",
        "🟡": "Bản mệnh Mộc dễ tỏa sức nhanh: xen nghỉ ngắn để mắt và cổ vai không bị mỏi âm ỉ.",
        "🟠": "Bản mệnh Mộc tiêu lực giữ nhịp: ăn ấm, đúng bữa để tránh nặng bụng chiều.",
        "🔴": "Kim ép Mộc: che gió vùng gáy, bớt lịch họp sát giờ và giãn vai mỗi 2 tiếng.",
    },
    "hỏa": {
        "🟢": "Bản mệnh Hỏa sáng ấm vừa vặn: giữ giờ ngủ đều để không hụt hơi cuối tuần.",
        "🟡": "Bản mệnh Hỏa dễ xả nhiệt nhiều: giảm bớt đồ chiên cay và tăng nước ấm nhẹ.",
        "🟠": "Bản mệnh Hỏa hao lực bền: bớt nhận thêm mục tiêu gấp trong tháng này.",
        "🔴": "Thủy lấn Hỏa: giữ ấm thắt lưng và cổ chân, ưu tiên vận động dịu trong nhà.",
    },
    "thổ": {
        "🟢": "Bản mệnh Thổ thêm nền chắc: rất hợp chỉnh lại giờ ăn và tập kéo giãn nhẹ.",
        "🟡": "Bản mệnh Thổ dễ khô đường thở: tăng canh rau củ và tập hít thở sâu.",
        "🟠": "Bản mệnh Thổ tốn sức xoay vòng: hạn chế ăn khuya, giữ bụng nhẹ trước ngủ.",
        "🔴": "Mộc khắc Thổ: giảm bực dọc khi làm việc dồn, ưu tiên nghỉ trưa 20 phút.",
    },
    "kim": {
        "🟢": "Bản mệnh Kim sáng rõ gọn gàng: giữ thói quen đi bộ ngoài trời lúc nắng dịu.",
        "🟡": "Bản mệnh Kim dễ hao độ ẩm: uống nước ấm từng ngụm nhỏ thay đồ uống đá.",
        "🟠": "Bản mệnh Kim mệt do gánh việc: khóa gọn đầu mục mỗi ngày và rời bàn đúng giờ.",
        "🔴": "Hỏa nung Kim: tránh thức đêm, giảm cà phê và hạ ánh sáng phòng sau 21h.",
    },
    "thủy": {
        "🟢": "Bản mệnh Thủy tích lực sâu: rất thuận bồi ngủ sớm và thả lỏng cơ lưng.",
        "🟡": "Bản mệnh Thủy tỏa sức dần: chia rõ khung giờ làm sâu và khung giờ nghỉ ngơi.",
        "🟠": "Bản mệnh Thủy dễ mỏi mắt: giữ khoảng cách màn hình và chớp mắt thư giãn.",
        "🔴": "Thổ chặn Thủy: ăn thanh đạm, nhai chậm, tránh ngồi ì một chỗ quá 90 phút.",
    },
}

_DM_STRATEGY_TEMPLATES: dict[str, dict[str, str]] = {
    "mộc": {
        "green": "Dành {n} tháng xanh (Thủy–Mộc) để phát triển sức bền gân cơ và khởi động việc mới có kế hoạch.",
        "red": "Giữ nhịp chậm ở tháng {ms} (Kim ép Mộc): che ấm vùng cổ vai, cắt bớt đầu việc phát sinh ngoài kế hoạch.",
        "yellow": "Tháng vàng (Hỏa) dễ cạn sức mắt và đầu: thêm 15 phút nghỉ yên mỗi tối.",
        "orange": "Tháng cam (Thổ) dễ rối nhịp ăn: giữ bữa sáng ấm và ăn tối trước 19h30.",
    },
    "hỏa": {
        "green": "Tận dụng {n} tháng xanh (Mộc–Hỏa) để xây độ bền tim mạch bằng vận động đều vừa sức.",
        "red": "Chú trọng giữ ấm ở tháng {ms} (Thủy lấn Hỏa): mang áo khoác nhẹ khi đổi gió, ngủ trước khuya.",
        "yellow": "Tháng vàng (Thổ) dễ nặng mình: đi bộ thong thả 20 phút sau bữa chiều.",
        "orange": "Tháng cam (Kim) dễ khô rát họng: uống nước ấm rải đều và hạ âm lượng lúc nói nhiều.",
    },
    "thổ": {
        "green": "Nhân {n} tháng xanh (Hỏa–Thổ) để cố định khung giờ sinh hoạt, chuẩn hóa thói quen ăn uống lành mạnh.",
        "red": "Tháng {ms} (Mộc khắc Thổ) nên giữ bụng êm: giảm đồ chua cay, ưu tiên chợp mắt ngắn buổi trưa.",
        "yellow": "Tháng vàng (Kim) dễ hao hơi: tập thở sâu buổi sáng để phổi thông thoáng.",
        "orange": "Tháng cam (Thủy) dễ lạnh tay chân: tránh đồ đá và ngâm chân nước ấm tối.",
    },
    "kim": {
        "green": "Chọn {n} tháng xanh (Thổ–Kim) để rà soát lịch khám định kỳ và gom nếp sống thật gọn.",
        "red": "Ở tháng {ms} (Hỏa nung Kim), hạ nhiệt buổi tối bằng cách tắt thiết bị sớm và ăn thêm canh mát.",
        "yellow": "Tháng vàng (Thủy) dễ mỏi lưng: tránh ngồi vẹo tư thế, xen đứng giãn cơ mỗi giờ.",
        "orange": "Tháng cam (Mộc) dễ căng vai: đừng gánh cùng lúc quá hai dự án hạn gấp.",
    },
    "thủy": {
        "green": "Gom lực trong {n} tháng xanh (Kim–Thủy) qua ngủ đủ giấc, đọc chậm và giữ ấm vùng lưng dưới.",
        "red": "Tháng {ms} (Thổ chặn Thủy) cần giữ nhẹ đường ruột: ăn chín uống ấm, tránh thức ăn nhiều dầu.",
        "yellow": "Tháng vàng (Mộc) dễ mở quá nhiều việc: viết lại danh sách ba mục thiết yếu mỗi sáng.",
        "orange": "Tháng cam (Hỏa) dễ bồn chồn tối: giảm trà đặc chiều và tắt đèn sáng gắt sau 21h.",
    },
}

THANG_TANG_PHU: dict[str, str] = {
    "Dần": "Phổi (3h–5h)",
    "Mão": "Đại trường (5h–7h)",
    "Thìn": "Dạ dày (7h–9h)",
    "Tỵ": "Tỳ (9h–11h)",
    "Ngọ": "Tim (11h–13h)",
    "Mùi": "Tiểu trường (13h–15h)",
    "Thân": "Bàng quang (15h–17h)",
    "Dậu": "Thận (17h–19h)",
    "Tuất": "Màng tim (19h–21h)",
    "Hợi": "Điều nhiệt (21h–23h)",
    "Tý": "Mật (23h–1h)",
    "Sửu": "Gan (1h–3h)",
}


@dataclass
class MonthHealthForecast:
    """1 tháng — gợi ý dưỡng sinh cá nhân hóa."""

    month_index: int
    month_solar_approx: int
    tiet_khi: str
    stem: str
    branch: str
    stem_element: str
    branch_element: str
    level: str
    level_meaning: str
    tang_dac_biet: str
    gio_vuong: str
    tuong_so_goi_y: str
    hanh_dong: list[str]
    tranh: list[str]
    cross_chan_thuong: str

    def to_dict(self) -> dict:
        return asdict(self)


def _level_for_element(dm_element: str, target_element: str) -> tuple[str, str]:
    """Trả về (level, meaning) tiếng Việt thường cho hành tháng so với bản mệnh."""
    dm_low = str(dm_element or "").strip().lower()
    tgt_low = str(target_element or "").strip().lower()
    tk = _ASCII_MAP.get(tgt_low, tgt_low)
    row = DM_MONTH_PARADIGM.get(dm_low, {})
    return row.get(f"{tk}_lvl", "🟡"), row.get(f"{tk}_meaning", "Giữ nhịp điều độ")


def _guide_for_level(level: str, element: str, dm_element: str = "") -> dict:
    """Trả hướng dẫn dưỡng sinh cụ thể cho ĐỦ 5 hành (0 fallback 'Tổng quát')."""
    el_low = str(element or "").strip().lower()
    base = ELEMENT_HEALTH_GUIDE.get(el_low) or ELEMENT_HEALTH_GUIDE["thổ"]
    dm_low = str(dm_element or "").strip().lower()
    note = _DM_ELEMENT_CARE_NOTE.get(dm_low, {}).get(level, "")
    actions = list(base["hanh_dong"])
    if note:
        actions.insert(0, note)
    return {
        "tang_dac_biet": base["tang_dac_biet"],
        "tuong_so_goi_y": base["tuong_so_goi_y"],
        "hanh_dong": actions,
        "tranh": list(base["tranh"]),
    }


def _cross_chan_thuong_for_month(level: str, element: str, dm_element: str) -> str:
    """Gợi ý dưỡng sinh theo tương tác thực giữa hành tháng và hành bản mệnh (đủ 5 hành)."""
    dm_low = str(dm_element or "").strip().lower()
    el_low = str(element or "").strip().lower()
    note = _DM_ELEMENT_CARE_NOTE.get(dm_low, {}).get(level, "")
    if not note:
        return ""
    return f"Tháng hành {el_low.title()}: {note}"


def _build_strategy(dm_element: str, green_months: list, red_months: list) -> list[str]:
    """Lời khuyên chiến lược cả năm cho ĐỦ 5 hành bản mệnh."""
    dm_low = str(dm_element or "").strip().lower()
    tpl = _DM_STRATEGY_TEMPLATES.get(dm_low) or _DM_STRATEGY_TEMPLATES["thổ"]
    ms = ", ".join(str(f.month_index) for f in red_months) if red_months else "cao điểm"
    return [
        tpl["green"].format(n=len(green_months)),
        tpl["red"].format(ms=ms),
        tpl["yellow"],
        tpl["orange"],
    ]


def build_monthly_health_view(tu_tru: dict, current_year: int | None = None) -> dict:
    """Sinh lịch sức khỏe 12 tháng cá nhân hóa cho đủ 5 hành."""
    if current_year is None:
        current_year = datetime.now(_VN_TZ).year
    from engine.bat_tu.luu_nien import _compute_luu_nguyet, compute_luu_nien_pillar_by_year
    from engine.bat_tu.constants import STEM_ELEMENT as SE

    year_pillar_stem = tu_tru.get("luu_nien_year_stem")
    if not year_pillar_stem:
        year_pillar_stem = compute_luu_nien_pillar_by_year(current_year)["stem"]

    pillars = tu_tru["pillars"]
    dm_stem = pillars["day"]["stem"]
    dm_element = SE.get(dm_stem, "").lower()

    months_raw = _compute_luu_nguyet(year_pillar_stem, current_year)
    forecasts = []
    for m in months_raw:
        primary_element = m["branch_element"].lower()
        level, meaning = _level_for_element(dm_element, primary_element)
        guide = _guide_for_level(level, primary_element, dm_element=dm_element)
        cross = _cross_chan_thuong_for_month(level, primary_element, dm_element)
        forecasts.append(MonthHealthForecast(
            month_index=m["month_index"],
            month_solar_approx=m.get("month_solar", m["month_index"] + 1),
            tiet_khi=m["tiet_khi"],
            stem=m["stem"],
            branch=m["branch"],
            stem_element=m["stem_element"],
            branch_element=m["branch_element"],
            level=level,
            level_meaning=meaning,
            tang_dac_biet=guide["tang_dac_biet"],
            gio_vuong=THANG_TANG_PHU.get(m["branch"], ""),
            tuong_so_goi_y=guide["tuong_so_goi_y"],
            hanh_dong=guide["hanh_dong"],
            tranh=guide["tranh"],
            cross_chan_thuong=cross,
        ))

    green = [f for f in forecasts if f.level == "🟢"]
    yellow = [f for f in forecasts if f.level == "🟡"]
    orange = [f for f in forecasts if f.level == "🟠"]
    red = [f for f in forecasts if f.level == "🔴"]

    summary = {
        "tong_quat": (
            f"Năm {current_year} — bản mệnh {dm_stem} ({dm_element.title()}). "
            f"Gồm {len(green)} tháng 🟢, {len(yellow)} tháng 🟡, "
            f"{len(orange)} tháng 🟠, {len(red)} tháng 🔴."
        ),
        "thang_tot_nhat": [f"Tháng {f.month_index} ({f.tiet_khi}) — {f.level_meaning}" for f in green],
        "thang_can_trong": [f"Tháng {f.month_index} ({f.tiet_khi}) — {f.level_meaning}" for f in red],
        "loi_khuyen_chien_luoc": _build_strategy(dm_element, green, red),
    }

    return {
        "current_year": current_year,
        "day_master": dm_stem,
        "day_master_element": dm_element,
        "months": [f.to_dict() for f in forecasts],
        "summary": summary,
        "paradigm_note": (
            "Lịch phản ánh nhịp khí theo tháng để chủ động dưỡng sức và sắp xếp công việc — "
            "không dự đoán ngày cụ thể phát sinh bệnh, không thay thế khám bác sĩ."
        ),
        "sources": [
            "Bát Tự Lưu Nguyệt (cổ pháp Tứ Trụ)",
            "Đông y Tạng phủ ↔ Giờ vượng kinh (Hoàng Đế Nội Kinh)",
            "Liệu pháp Tượng Số (quy ước tham khảo dưỡng sinh)",
        ],
    }


def render_monthly_view_markdown(view: dict) -> str:
    """Render markdown lịch 12 tháng."""
    lines = [
        f"# Lịch Sức Khỏe 12 Tháng — Năm {view['current_year']}\n",
        f"{view['summary']['tong_quat']}\n",
        "## Chiến lược cả năm",
    ]
    for s in view["summary"]["loi_khuyen_chien_luoc"]:
        lines.append(f"- {s}")
    lines.append("")
    for m in view["months"]:
        lines.append(f"### {m['level']} Tháng {m['month_index']} ({m['tiet_khi']}) — {m['stem']} {m['branch']}")
        lines.append(f"- Tạng ưu tiên: **{m['tang_dac_biet']}** · Giờ vượng: {m['gio_vuong']}")
        lines.append(f"- Gợi ý nhịp: {m['level_meaning']}")
        if m.get("cross_chan_thuong"):
            lines.append(f"- {m['cross_chan_thuong']}")
        lines.append(f"- Nên làm: {' · '.join(m['hanh_dong'])}")
        lines.append(f"- Nên tránh: {' · '.join(m['tranh'])}")
        lines.append("")
    lines.append(f"---\n{view['paradigm_note']}")
    return "\n".join(lines)
