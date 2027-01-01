"""Health Monthly View — Lịch sức khỏe cá nhân theo Lưu Nguyệt (đủ cả 5 hành).

Kết hợp:
1. **Bát Tự Lưu Nguyệt** — 12 can chi tháng + tương tác ngũ hành với can ngày (cả 5 hành Mộc/Hỏa/Thổ/Kim/Thủy)
2. **Đông y Tạng phủ** — giờ vượng kinh theo địa chi tháng + thói quen dưỡng sinh tham khảo
3. **Bối cảnh mùa sinh** — tháng sinh trong lá số giúp phân biệt người cùng hành ngày

Nguyên tắc: lịch là cấu trúc khí theo tháng để chủ động dưỡng nhịp sinh hoạt —
không phán đoán ngày phát sinh bệnh và không thay thế tư vấn y khoa.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone

_VN_TZ = timezone(timedelta(hours=7))
_ASCII_MAP = {"mộc": "moc", "hỏa": "hoa", "thổ": "tho", "kim": "kim", "thủy": "thuy"}
_SINH = {"mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc"}
_KHAC = {"mộc": "thổ", "thổ": "thủy", "thủy": "hỏa", "hỏa": "kim", "kim": "mộc"}

_ELEMENT_LABEL = {
    "mộc": "Mộc",
    "hỏa": "Hỏa",
    "thổ": "Thổ",
    "kim": "Kim",
    "thủy": "Thủy",
}

# Hồ sơ dưỡng sinh cốt lõi theo đủ 5 hành (Hoàng Đế Nội Kinh — tham khảo lối sống, không thay thế y khoa)
_DM_ORGAN_PROFILE: dict[str, dict] = {
    "mộc": {
        "tang": "Can – Đởm và hệ gân",
        "gio_ngu": "23h–3h (giờ Đởm–Can)",
        "foods_base": ["rau lá xanh đậm, đậu xanh và kỷ tử", "ngũ cốc nguyên cám thanh nhẹ, ít dầu mỡ"],
        "routine": "vươn vai mở hông sườn, đi bộ thư thả trên mặt phẳng",
        "avoid_base": "rượu bia đậm, thức khuya kéo dài, kìm nén bực dọc",
        "codes": {
            "duong": "640 (tham khảo dưỡng Can–Thận, mềm gân cốt)",
            "dong": "40.60.3800 (tham khảo thông thoáng hông sườn)",
            "tiet": "640.30.80 (tham khảo dịu đầu óc, dễ ngủ)",
            "hao": "650.070 (tham khảo giữ ấm thân dưới, tiêu hóa đều)",
            "ap": "430.20 (tham khảo giảm căng mỏi vùng thân trên)",
        },
        "strategy_focus": "ưu tiên giữ mềm dẻo hệ gân, ngủ sâu trước 23h và xả bớt căng thẳng tích tụ",
    },
    "hỏa": {
        "tang": "Tâm – Tiểu trường và tuần hoàn",
        "gio_ngu": "chợp mắt trưa 11h–13h (15–20 phút) và ngủ tối đều giờ",
        "foods_base": ["hạt sen, táo đỏ lượng vừa và mướp đắng thanh mát", "đậu đỏ, trà hoa cúc nhạt hoặc nước ấm"],
        "routine": "thở chậm 4–7–8, đi dạo bóng râm và hạ nhịp sau 20h",
        "avoid_base": "cà phê đậm sau 14h, tranh luận nảy lửa, làm việc liên tục dưới nắng nóng",
        "codes": {
            "duong": "720.40 (tham khảo ổn định nhịp thở và an thần)",
            "dong": "640.30.80 (tham khảo hạ nhiệt cảm xúc, ngủ êm)",
            "tiet": "3820 (tham khảo hỗ trợ tiêu hóa nhẹ nhàng)",
            "hao": "260.50 (tham khảo dưỡng nhịp đều, giảm hụt hơi)",
            "ap": "260 (tham khảo lắng tâm trí, tránh gồng nóng)",
        },
        "strategy_focus": "ưu tiên hạ bớt độ vội vàng, ngủ trưa ngắn dưỡng tinh thần và uống đủ nước mát",
    },
    "thổ": {
        "tang": "Tỳ – Vị và hệ tiêu hóa",
        "gio_ngu": "ăn sáng–trưa đúng khung 7h–11h (giờ Vị–Tỳ), hạn chế ăn đêm",
        "foods_base": ["bí đỏ, khoai lang hấp và gạo lứt mềm", "cháo ấm, gừng tươi lượng nhỏ buổi sáng"],
        "routine": "xoa bụng nhẹ theo chiều kim đồng hồ sau bữa ăn 20 phút",
        "avoid_base": "đồ đá lạnh sống, bỏ bữa sáng, vừa ăn vừa nhìn màn hình căng thẳng",
        "codes": {
            "duong": "3820 (tham khảo giữ ấm bụng, tiêu hóa nhịp nhàng)",
            "dong": "820 (tham khảo thư giãn cơ bắp, ăn ngủ điều độ)",
            "tiet": "720.40 (tham khảo nhẹ ngực, thông khí đều)",
            "hao": "650.3820 (tham khảo bồi dưỡng nền ẩm ấm cho Tỳ–Thận)",
            "ap": "40.60.3800 (tham khảo điều hòa Can–Vị khi nhiều việc)",
        },
        "strategy_focus": "ưu tiên ăn chín uống ấm đúng giờ, nhai chậm và không ôm đồm nhiều việc sát giờ ăn",
    },
    "kim": {
        "tang": "Phế – Đại trường và làn da",
        "gio_ngu": "tập thở sâu khung sáng 5h–7h (giờ Đại trường–Phế), giữ ấm cổ ngực",
        "foods_base": ["lê hấp, củ cải trắng, mộc nhĩ trắng thanh ẩm", "hạnh nhân rang nhạt và nước ấm mật ong"],
        "routine": "đi bộ hít khí trời trong lành sáng sớm, vỗ nhẹ lồng ngực thư giãn",
        "avoid_base": "khói bụi khô lạnh, ngồi máy lạnh phả thẳng mặt, nín thở khi tập trung sâu",
        "codes": {
            "duong": "8000.70 (tham khảo dưỡng ẩm đường thở và cơ vai)",
            "dong": "2000.60 (tham khảo chăm sóc làn da và hô hấp thoáng)",
            "tiet": "260 (tham khảo giữ ẩm sâu và dịu mệt mỏi)",
            "hao": "430.20 (tham khảo thả lỏng vùng ngực – gân cốt)",
            "ap": "260.50.30.80 (tham khảo hạ nhiệt áp lực, làm dịu tinh thần)",
        },
        "strategy_focus": "ưu tiên giữ ẩm đường hô hấp, hít thở sâu đều nhịp và tránh môi trường quá khô nóng",
    },
    "thủy": {
        "tang": "Thận – Bàng quang và sức bền nền",
        "gio_ngu": "ngâm chân nước ấm 17h–19h hoặc trước ngủ, tắt màn hình sớm",
        "foods_base": ["đậu đen, mè đen rang chín và hạt óc chó lượng vừa", "canh nấm ấm, rong biển nhạt ít muối"],
        "routine": "giữ ấm lưng dưới – bàn chân, xoay cổ chân nhẹ và giãn thắt lưng",
        "avoid_base": "ăn mặn kéo dài, nhịn uống nước, tắm khuya nước lạnh và thức qua 0h",
        "codes": {
            "duong": "260 (tham khảo dưỡng sức bền và lắng tâm trí)",
            "dong": "650.070 (tham khảo giữ ấm thân dưới, lưu thông đều)",
            "tiet": "640 (tham khảo thả lỏng gân lưng, ngủ sâu hơn)",
            "hao": "650.3820 (tham khảo cân bằng ấm áp vùng bụng – thắt lưng)",
            "ap": "3820 (tham khảo kiện nền tiêu hóa khi ẩm lạnh kéo dài)",
        },
        "strategy_focus": "ưu tiên bảo toàn pin dự trữ, giữ ấm thắt lưng – bàn chân và duy trì giấc ngủ liền mạch",
    },
}

_MONTH_ENV_CUE: dict[str, dict] = {
    "mộc": {
        "nhan": "khí Mộc phát tán, vươn mở",
        "action": "mở rộng góc nhìn ngoài trời, giãn cơ nhẹ buổi sáng",
        "avoid": "cố ép lịch quá kín khi cơ thể đang cần thông thoáng",
    },
    "hỏa": {
        "nhan": "khí Hỏa ấm nóng, dễ tăng nhịp",
        "action": "uống đủ nước từng ngụm nhỏ, chia quãng nghỉ mắt mỗi 45 phút",
        "avoid": "dồn việc khó vào giờ nắng gắt trưa chiều",
    },
    "thổ": {
        "nhan": "khí Thổ chuyển mùa, ẩm và chậm",
        "action": "giữ bữa ăn thanh gọn, dọn thoáng không gian sống và làm việc",
        "avoid": "ăn đồ ngọt béo dày hoặc ngồi lì một chỗ cả buổi",
    },
    "kim": {
        "nhan": "khí Kim khô mát, hướng vào trong",
        "action": "bù ẩm không khí phòng ngủ, sắp xếp gọn gàng đầu việc tồn đọng",
        "avoid": "thức dậy lao ngay vào gió lạnh sớm mà chưa khởi động nhẹ",
    },
    "thủy": {
        "nhan": "khí Thủy lạnh lắng, thích hợp tích lũy",
        "action": "ưu tiên đồ nấu chín ấm, kéo dài giấc ngủ thêm 20–30 phút nếu cần",
        "avoid": "đốt sức cường độ cao liên tiếp nhiều ngày khi trời trở lạnh",
    },
}

# Bảng ý nghĩa đời thường theo đủ 5 hành bản mệnh (không dùng thuật ngữ cổ gây khó hiểu)
DM_MONTH_PARADIGM: dict[str, dict] = {}
for _dm in ("mộc", "hỏa", "thổ", "kim", "thủy"):
    _row: dict[str, str] = {}
    for _tg in ("mộc", "hỏa", "thổ", "kim", "thủy"):
        _tk = _ASCII_MAP[_tg]
        _dl, _tl = _ELEMENT_LABEL[_dm], _ELEMENT_LABEL[_tg]
        if _SINH[_tg] == _dm:
            _row[f"{_tk}_lvl"] = "🟢"
            _row[f"{_tk}_meaning"] = f"Bồi dưỡng nền — tháng {_tl} nâng đỡ bản mệnh {_dl}, dễ hồi sức"
        elif _tg == _dm:
            _row[f"{_tk}_lvl"] = "🟢"
            _row[f"{_tk}_meaning"] = f"Đồng nhịp — tháng {_tl} tiếp sức cho {_dl}, thuận giữ đà bền"
        elif _SINH[_dm] == _tg:
            _row[f"{_tk}_lvl"] = "🟡"
            _row[f"{_tk}_meaning"] = f"Xả bớt năng lượng — {_dl} sinh {_tl}, chú ý nghỉ xen kẽ kẻo hụt pin"
        elif _KHAC[_dm] == _tg:
            _row[f"{_tk}_lvl"] = "🟠"
            _row[f"{_tk}_meaning"] = f"Tốn sức điều phối — {_dl} quản {_tl}, nên giữ lịch gọn và ăn đều"
        else:
            _row[f"{_tk}_lvl"] = "🔴"
            _row[f"{_tk}_meaning"] = f"Tải cao cần chậm nhịp — {_tl} rèn {_dl}, ưu tiên giữ biên an toàn"
    DM_MONTH_PARADIGM[_dm] = _row


def _relation_role(dm_element: str, target_element: str) -> str:
    if _SINH.get(target_element) == dm_element:
        return "duong"
    if target_element == dm_element:
        return "dong"
    if _SINH.get(dm_element) == target_element:
        return "tiet"
    if _KHAC.get(dm_element) == target_element:
        return "hao"
    return "ap"


# Giữ LEVEL_HEALTH_GUIDE phủ đủ 5 hành nền (phương án tra cứu công khai cho caller cũ)
LEVEL_HEALTH_GUIDE: dict[str, dict] = {}
for _role_lvl, _el_key in (
    ("🟢", "thủy"),
    ("🟢", "mộc"),
    ("🟢", "hỏa"),
    ("🟢", "thổ"),
    ("🟢", "kim"),
    ("🟡", "hỏa"),
    ("🟠", "thổ"),
    ("🔴", "kim"),
):
    _prof = _DM_ORGAN_PROFILE[_el_key]
    _env = _MONTH_ENV_CUE[_el_key]
    _gk = f"{_role_lvl}_{_ASCII_MAP[_el_key]}"
    LEVEL_HEALTH_GUIDE[_gk] = {
        "tang_dac_biet": _prof["tang"],
        "tuong_so_goi_y": _prof["codes"]["duong" if _role_lvl == "🟢" else ("tiet" if _role_lvl == "🟡" else ("hao" if _role_lvl == "🟠" else "ap"))],
        "hanh_dong": [
            f"Ưu tiên {_prof['foods_base'][0]}",
            f"Chú trọng {_prof['gio_ngu']}",
            _prof["routine"].capitalize(),
        ],
        "tranh": [_prof["avoid_base"].capitalize(), _env["avoid"].capitalize()],
    }


# 12 tháng Đông y — giờ vượng kinh + tạng tương ứng
THANG_TANG_PHU: dict[str, str] = {
    "Dần": "Phế (3h-5h)",
    "Mão": "Đại trường (5h-7h)",
    "Thìn": "Vị (7h-9h)",
    "Tỵ": "Tỳ (9h-11h)",
    "Ngọ": "Tâm (11h-13h)",
    "Mùi": "Tiểu trường (13h-15h)",
    "Thân": "Bàng quang (15h-17h)",
    "Dậu": "Thận (17h-19h)",
    "Tuất": "Tâm bào (19h-21h)",
    "Hợi": "Tam tiêu (21h-23h)",
    "Tý": "Đởm (23h-1h)",
    "Sửu": "Can (1h-3h)",
}


@dataclass
class MonthHealthForecast:
    """1 tháng — gợi ý dưỡng sinh tham khảo."""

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
    target_key = _ASCII_MAP.get(target_element, target_element)
    dm_map = DM_MONTH_PARADIGM.get(dm_element, {})
    return dm_map.get(f"{target_key}_lvl", "·"), dm_map.get(f"{target_key}_meaning", "Trung hòa")


def _guide_for_level(level: str, element: str, dm_element: str | None = None) -> dict:
    """Trả hướng dẫn dưỡng sinh chi tiết theo cặp `(dm_element, tháng element)` — không rơi về 'Tổng quát'."""
    dm = dm_element if dm_element in _DM_ORGAN_PROFILE else (element if element in _DM_ORGAN_PROFILE else "thổ")
    el = element if element in _DM_ORGAN_PROFILE else dm
    prof = _DM_ORGAN_PROFILE[dm]
    el_prof = _DM_ORGAN_PROFILE[el]
    env = _MONTH_ENV_CUE[el]
    role = _relation_role(dm, el)
    dm_lbl, el_lbl = _ELEMENT_LABEL[dm], _ELEMENT_LABEL[el]

    if role == "duong":
        lead = f"Tháng {el_lbl} bồi dưỡng {dm_lbl}: tranh thủ hồi phục {prof['tang'].lower()}."
        avoid_extra = f"Tránh bỏ lỡ nhịp nghỉ vì chủ quan khi đang khỏe ({env['avoid']})."
    elif role == "dong":
        lead = f"Tháng {el_lbl} đồng điệu {dm_lbl}: thuận giữ đều thói quen {prof['routine']}."
        avoid_extra = f"Tránh đẩy tốc độ quá gắt dẫn tới hụt hơi cuối tháng."
    elif role == "tiet":
        lead = f"Tháng {el_lbl} làm {dm_lbl} xả sức dần: ưu tiên {prof['gio_ngu']} và bổ sung nhẹ {el_prof['foods_base'][0]}."
        avoid_extra = f"Tránh thức đêm nối tiếp và làm việc không có khoảng nghỉ ngắn."
    elif role == "hao":
        lead = f"Tháng {el_lbl} khiến {dm_lbl} tốn sức điều phối: giữ lịch gọn quanh {prof['tang'].lower()}."
        avoid_extra = f"Tránh ôm thêm việc mới sát hạn khi năng lượng nền chưa dư."
    else:
        lead = f"Tháng {el_lbl} tạo tải cao lên {dm_lbl}: giảm cường độ, chú ý kết hợp dưỡng {prof['tang'].lower()} lẫn {el_prof['tang'].lower()}."
        avoid_extra = f"Tránh va chạm gay gắt và thay đổi đột ngột lịch ăn ngủ."

    return {
        "tang_dac_biet": f"{prof['tang']} (phối hợp {el_prof['tang'].split(' và ')[0]})" if el != dm else prof["tang"],
        "tuong_so_goi_y": prof["codes"][role],
        "hanh_dong": [
            lead,
            f"Thực phẩm hợp tháng {el_lbl}: {prof['foods_base'][0]}; đan xen {el_prof['foods_base'][1]}.",
            f"Nhịp sinh hoạt: {env['action']}; {prof['routine']}.",
        ],
        "tranh": [
            prof["avoid_base"].capitalize(),
            avoid_extra,
        ],
    }


def _cross_chan_thuong_for_month(
    level: str,
    element: str,
    dm_element: str,
    birth_month_el: str | None = None,
) -> str:
    """Liên kết tương tác hành tháng với bản mệnh (đủ cả 5 hành) và mùa sinh nếu có."""
    if dm_element not in _DM_ORGAN_PROFILE or element not in _DM_ORGAN_PROFILE:
        return ""
    prof = _DM_ORGAN_PROFILE[dm_element]
    env = _MONTH_ENV_CUE[element]
    role = _relation_role(dm_element, element)
    dm_lbl, el_lbl = _ELEMENT_LABEL[dm_element], _ELEMENT_LABEL[element]
    role_desc = {
        "duong": f"Tháng {el_lbl} sinh trợ cho {dm_lbl} ({env['nhan']}) — thời điểm đẹp để bồi đắp {prof['tang'].lower()}.",
        "dong": f"Tháng {el_lbl} cộng hưởng cùng {dm_lbl} ({env['nhan']}) — dễ duy trì phong độ nếu giữ nhịp ăn ngủ đều.",
        "tiet": f"Tháng {el_lbl} rút bớt lực của {dm_lbl} ({env['nhan']}) — nên tăng cường nghỉ ngắn và giảm bớt việc phụ.",
        "hao": f"Tháng {el_lbl} khiến {dm_lbl} phải gồng quản ({env['nhan']}) — ưu tiên tiết kiệm sức và đơn giản hóa kế hoạch.",
        "ap": f"Tháng {el_lbl} rèn ép {dm_lbl} ({env['nhan']}) — nên chậm nhịp, giữ ấm/dưỡng ẩm tùy mùa và chia nhỏ mục tiêu.",
    }[role]
    if birth_month_el in _DM_ORGAN_PROFILE:
        bm_lbl = _ELEMENT_LABEL[birth_month_el]
        if birth_month_el == element:
            role_desc += f" Trùng hành mùa sinh ({bm_lbl}) nên cảm nhận nhịp tháng thường rõ hơn."
        elif _KHAC.get(birth_month_el) == element or _KHAC.get(element) == birth_month_el:
            role_desc += f" Khác pha với mùa sinh ({bm_lbl}) nên chú ý thích nghi dần khi giao tiết."
    return f"{role_desc} (Tham khảo dưỡng sinh, không thay thế tư vấn y khoa.)"


def _build_strategy(
    dm_element: str,
    green_months: list,
    red_months: list,
    *,
    birth_month_el: str | None = None,
    yellow_months: list | None = None,
    orange_months: list | None = None,
    chart_counts: dict[str, int] | None = None,
) -> list[str]:
    """Lời khuyên chiến lược cả năm cho đủ cả 5 hành bản mệnh."""
    prof = _DM_ORGAN_PROFILE.get(dm_element)
    if not prof:
        return []
    dm_lbl = _ELEMENT_LABEL[dm_element]
    strategy = [
        f"Trục dưỡng sinh cả năm cho hành {dm_lbl}: {prof['strategy_focus']} (trọng tâm {prof['tang'].lower()}).",
    ]
    if green_months:
        g_str = ", ".join(str(f.month_index) for f in green_months)
        strategy.append(
            f"Tận dụng {len(green_months)} tháng nền vững (tháng {g_str}) để khởi động thói quen mới và bồi đắp {prof['gio_ngu']}."
        )
    if red_months:
        r_str = ", ".join(str(f.month_index) for f in red_months)
        strategy.append(
            f"Nhóm tháng tải cao (tháng {r_str}): hạ nhịp cường độ, giữ lịch ăn–ngủ ổn định và tránh ôm việc gấp ngoài kế hoạch."
        )
    if yellow_months or orange_months:
        y_cnt = len(yellow_months or [])
        o_cnt = len(orange_months or [])
        strategy.append(
            f"Phân bổ năng lượng đều qua {y_cnt} tháng xả sức (🟡) và {o_cnt} tháng điều phối (🟠): "
            f"xen kẽ ngày nghỉ thật và hạn chế {prof['avoid_base']}."
        )
    if birth_month_el in _DM_ORGAN_PROFILE:
        bm_lbl = _ELEMENT_LABEL[birth_month_el]
        bm_prof = _DM_ORGAN_PROFILE[birth_month_el]
        strategy.append(
            f"Điểm riêng theo mùa sinh hành {bm_lbl}: lưu ý giữ cân bằng {_MONTH_ENV_CUE[birth_month_el]['nhan']} "
            f"và để tâm thêm tới {bm_prof['tang'].lower()} mỗi đợt giao mùa."
        )
    if chart_counts:
        top_el, top_n = max(chart_counts.items(), key=lambda kv: (kv[1], kv[0]))
        low_el, low_n = min(chart_counts.items(), key=lambda kv: (kv[1], kv[0]))
        if top_el in _ELEMENT_LABEL and low_el in _ELEMENT_LABEL and top_el != low_el:
            strategy.append(
                f"Cân bằng nội tại theo 4 trụ: hành {_ELEMENT_LABEL[top_el]} chiếm ưu thế ({top_n}/8 vị trí), "
                f"hành {_ELEMENT_LABEL[low_el]} mỏng hơn ({low_n}/8) — ưu tiên bồi nhẹ thói quen nhóm {_ELEMENT_LABEL[low_el]} "
                f"({_DM_ORGAN_PROFILE[low_el]['foods_base'][0]})."
            )
    return strategy


def build_monthly_health_view(tu_tru: dict, current_year: int | None = None) -> dict:
    """Engine chính — sinh lịch 12 tháng sức khỏe cá nhân cho đủ cả 5 hành."""
    if current_year is None:
        current_year = datetime.now(_VN_TZ).year
    from engine.bat_tu.constants import BRANCH_ELEMENT as BE
    from engine.bat_tu.constants import STEM_ELEMENT as SE
    from engine.bat_tu.luu_nien import _compute_luu_nguyet, compute_luu_nien_pillar_by_year

    year_pillar_stem = tu_tru.get("luu_nien_year_stem")
    if not year_pillar_stem:
        year_pillar_stem = compute_luu_nien_pillar_by_year(current_year)["stem"]

    pillars = tu_tru["pillars"]
    dm_stem = pillars["day"]["stem"]
    dm_element = SE.get(dm_stem, "")
    month_branch = (pillars.get("month") or {}).get("branch", "")
    birth_month_el = BE.get(month_branch, "") if month_branch else None
    chart_counts: dict[str, int] = {k: 0 for k in _ELEMENT_LABEL}
    for pos in ("year", "month", "day", "hour"):
        p = pillars.get(pos) or {}
        se = SE.get(p.get("stem", ""), "")
        be = BE.get(p.get("branch", ""), "")
        if se in chart_counts:
            chart_counts[se] += 1
        if be in chart_counts:
            chart_counts[be] += 1

    months_raw = _compute_luu_nguyet(year_pillar_stem, current_year)

    forecasts = []
    for m in months_raw:
        primary_element = m["branch_element"].lower()
        level, meaning = _level_for_element(dm_element, primary_element)
        guide = _guide_for_level(level, primary_element, dm_element=dm_element)
        cross = _cross_chan_thuong_for_month(level, primary_element, dm_element, birth_month_el=birth_month_el)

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

    dm_lbl = _ELEMENT_LABEL.get(dm_element, dm_element)
    season_note = (
        f" · mùa sinh hành {_ELEMENT_LABEL[birth_month_el]}"
        if birth_month_el in _ELEMENT_LABEL
        else ""
    )
    summary = {
        "tong_quat": (
            f"Năm {current_year} — Bản mệnh hành {dm_lbl} ({dm_stem}){season_note}. "
            f"Có {len(green)} tháng 🟢, {len(yellow)} tháng 🟡, "
            f"{len(orange)} tháng 🟠, {len(red)} tháng 🔴."
        ),
        "thang_tot_nhat": [f"Tháng {f.month_index} ({f.tiet_khi}) — {f.level_meaning}" for f in green],
        "thang_can_trong": [f"Tháng {f.month_index} ({f.tiet_khi}) — {f.level_meaning}" for f in red],
        "loi_khuyen_chien_luoc": _build_strategy(
            dm_element,
            green,
            red,
            birth_month_el=birth_month_el,
            yellow_months=yellow,
            orange_months=orange,
            chart_counts=chart_counts if sum(chart_counts.values()) == 8 else None,
        ),
    }

    return {
        "current_year": current_year,
        "day_master": dm_stem,
        "day_master_element": dm_element,
        "months": [f.to_dict() for f in forecasts],
        "summary": summary,
        "paradigm_note": (
            "🪷 Lịch là cấu trúc khí theo tháng — không dự đoán ngày cụ thể phát sinh bệnh "
            "và không thay thế tư vấn y khoa. Mục đích: chủ động giữ nhịp sinh hoạt hợp từng mùa."
        ),
        "sources": [
            "Bát Tự Lưu Nguyệt (cổ pháp Tứ Trụ)",
            "Đông y Tạng phủ ↔ Giờ vượng kinh (Hoàng Đế Nội Kinh)",
            "Liệu pháp Tượng Số (quy ước Chu Dịch ứng Đông y)",
        ],
    }


def render_monthly_view_markdown(view: dict) -> str:
    """Render markdown lịch 12 tháng."""
    lines = [
        f"# 📅 Lịch Sức Khỏe 12 Tháng — Năm {view['current_year']}\n",
        f"**Bản mệnh (can ngày):** {view['day_master']} ({view['day_master_element']})\n",
        f"## 🎯 Tổng quan năm\n{view['summary']['tong_quat']}\n",
        "## 📌 Chiến lược cả năm\n",
    ]
    for s in view["summary"]["loi_khuyen_chien_luoc"]:
        lines.append(f"- {s}")

    lines.append("\n## 🗓 12 Tháng (theo Tiết khí)\n")
    for m in view["months"]:
        lines.append(
            f"### {m['level']} Tháng {m['month_index']} — {m['tiet_khi']} "
            f"({m['stem']} {m['branch']}, hành {m['branch_element']})"
        )
        lines.append(f"- **{m['level_meaning']}**")
        lines.append(f"- Tạng dưỡng: **{m['tang_dac_biet']}** ({m['gio_vuong']})")
        lines.append(f"- Tượng số tham khảo: `{m['tuong_so_goi_y']}`")
        if m["cross_chan_thuong"]:
            lines.append(f"- 🩺 _{m['cross_chan_thuong']}_")
        lines.append("- **Nên:**")
        for h in m["hanh_dong"]:
            lines.append(f"  - {h}")
        lines.append("- **Tránh:**")
        for t in m["tranh"]:
            lines.append(f"  - {t}")
        lines.append("")

    lines.append(f"\n---\n\n{view['paradigm_note']}")
    return "\n".join(lines)
