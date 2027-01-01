"""Health Monthly View — Lịch sức khỏe cá nhân 12 tháng theo Lưu Nguyệt (đủ 5 hành).

Kết hợp:
1. Bát Tự Lưu Nguyệt — 12 can chi tháng + tương tác ngũ hành với bản mệnh
2. Đông y Tạng phủ — giờ vượng kinh của từng địa chi tháng
3. Gợi ý dưỡng sinh cá nhân hóa theo cặp (hành tháng × hành bản mệnh), không dùng mẫu cứng riêng một người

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
        "nuoi": ("🟢", "Nuôi dưỡng gân gan — hợp hồi sức"),
        "dong": ("🟢", "Đồng hành — dễ chủ động bắt tay làm"),
        "tiet": ("🟡", "Tỏa nhiệt nhanh — nên chia nhịp nghỉ"),
        "hao": ("🟠", "Tiêu sức giữ nhịp — giữ đều bữa ăn"),
        "ap": ("🔴", "Chịu sức ép — che ấm cổ vai, giảm tải"),
    },
    "hỏa": {
        "nuoi": ("🟢", "Tiếp lực ấm — thuận lấy lại độ bền"),
        "dong": ("🟢", "Sáng rõ — hợp thúc việc cần nhiệt huyết"),
        "tiet": ("🟡", "Xả lực ra ngoài — bớt ôm việc phụ"),
        "hao": ("🟠", "Dễ cạn hơi — chừa giờ lắng buổi chiều"),
        "ap": ("🔴", "Dễ lạnh trong — giữ ấm lưng, ngủ sớm"),
    },
    "thổ": {
        "nuoi": ("🟢", "Bồi nền chắc — thuận ổn định ăn ngủ"),
        "dong": ("🟢", "Vững vàng — hợp dựng thói quen dài"),
        "tiet": ("🟡", "Rút sức đều — giữ đường thở sạch"),
        "hao": ("🟠", "Hao lực bền — tránh thức khuya dài ngày"),
        "ap": ("🔴", "Dễ căng cơ bụng — thả lỏng vai thường xuyên"),
    },
    "kim": {
        "nuoi": ("🟢", "Nâng đỡ nề nếp — thuận sắp gọn sinh hoạt"),
        "dong": ("🟢", "Gọn rõ — dễ chốt kế hoạch vừa sức"),
        "tiet": ("🟡", "Dễ khô mệt — uống nước ấm rải đều"),
        "hao": ("🟠", "Mệt do gánh việc — hạn chế đua tiến độ"),
        "ap": ("🔴", "Dễ nóng trong — hạ nhịp tối, bớt cay"),
    },
    "thủy": {
        "nuoi": ("🟢", "Tích lực sâu — thuận nghỉ ngơi đọc chậm"),
        "dong": ("🟢", "Thuận dòng — dễ thích ứng việc mới"),
        "tiet": ("🟡", "Tỏa sức dần — xen giờ nghỉ ngắn"),
        "hao": ("🟠", "Dễ mỏi mắt — giảm màn hình sát ngủ"),
        "ap": ("🔴", "Dễ nặng bụng — ăn thanh đạm đúng giờ"),
    },
}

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

# Thực đơn & tượng số nền theo hành tháng
_MONTH_ELEMENT_BASE: dict[str, dict] = {
    "thủy": {"tang": "Thận · Bàng quang", "code": "650.070", "food": "đậu đen, mè đen"},
    "mộc": {"tang": "Gan · Mật · Gân cơ", "code": "640", "food": "rau lá xanh, đậu xanh"},
    "hỏa": {"tang": "Tim · Tiểu trường", "code": "640.30.80", "food": "đậu đỏ, hạt sen"},
    "thổ": {"tang": "Tỳ · Dạ dày", "code": "650.30.820", "food": "gạo lứt, bí đỏ"},
    "kim": {"tang": "Phổi · Đại trường", "code": "80.20", "food": "lê hấp, củ cải trắng"},
}

# Hành động, điều tránh và tương tác cá nhân hóa sâu theo ĐÚNG hành bản mệnh (5×5 khác biệt thật)
_DM_MONTHLY_PROFILE: dict[str, dict] = {
    "mộc": {
        "code_suffix": "mềm gân",
        "actions": {
            "🟢": "Tập đi bộ nhanh buổi sớm cùng bữa {food}; vươn sườn nhẹ.",
            "🟡": "Ngồi yên nhắm mắt mười lăm phút tối, thêm {food} ấm.",
            "🟠": "Ăn sáng đúng giờ với {food}, xoa bụng theo vòng tròn.",
            "🔴": "Đeo khăn cổ tránh gió máy lạnh; tối ăn {food} ấm bụng.",
        },
        "avoid": {
            "🟢": ["Rượu bia mạnh", "Gắng sức đột ngột ở gân chân"],
            "🟡": ["Tranh luận gắt khuya", "Cà phê đặc sau 15h"],
            "🟠": ["Bỏ bữa sáng", "Nước đá lạnh buổi tối"],
            "🔴": ["Gió lùa trực tiếp gáy", "Ôm việc ngoài lịch tuần"],
        },
        "cross": {
            "🟢": "Nhựa Mộc đang đầy: giữ thói quen khởi động sớm để bền sức cả quý.",
            "🟡": "Cẩn trọng mỏi mắt do ánh sáng màn hình khi làm việc liên tục.",
            "🟠": "Dễ chướng hơi lúc trưa nếu ăn vội ngay cạnh bàn làm việc.",
            "🔴": "Kim ép Mộc: giảm họp nối tiếp và xoay vai đều mỗi hai giờ.",
        },
    },
    "hỏa": {
        "code_suffix": "đều tâm",
        "actions": {
            "🟢": "Đạp xe chậm hoặc bơi nhẹ giờ mát, bổ sung {food}.",
            "🟡": "Đọc sách giấy giảm ánh đèn gắt, nhâm nhi {food} nhạt.",
            "🟠": "Nghỉ trưa hai mươi phút nơi râm thoáng, dùng {food}.",
            "🔴": "Giữ ấm thắt lưng và cổ chân chiều lạnh, ưu tiên {food}.",
        },
        "avoid": {
            "🟢": ["Vận động quá ngưỡng giữa nắng", "Căng cảm xúc đột ngột"],
            "🟡": ["Đồ chiên cay nóng liên tục", "Chơi game khuya kích nhịp tim"],
            "🟠": ["Chạy nhiều việc gấp song song", "Trà đặc lúc bụng đói"],
            "🔴": ["Tắm khuya nước lạnh", "Mặc phong phanh khi trở gió"],
        },
        "cross": {
            "🟢": "Hỏa ấm đều nhịp: rất hợp duy trì thể thao nhẹ bốn buổi mỗi tuần.",
            "🟡": "Tránh tích nhiệt buổi chiều bằng nước ấm từng ngụm nhỏ.",
            "🟠": "Chừa một buổi tối trống hẳn lịch mỗi tuần để tim mạch lắng lại.",
            "🔴": "Thủy lấn Hỏa: sưởi ấm bàn tay chân và giảm thức quá nửa đêm.",
        },
    },
    "thổ": {
        "code_suffix": "êm vị",
        "actions": {
            "🟢": "Duy trì bữa trưa ấm có {food}; đi bộ đều nửa giờ.",
            "🟡": "Hít thở chậm sâu mỗi sớm bên cửa thoáng, dùng {food}.",
            "🟠": "Nấu cháo loãng hoặc món hấp {food} thay đồ dầu mỡ.",
            "🔴": "Thả lỏng vai hàm sau bữa chiều, thêm {food} dễ tiêu.",
        },
        "avoid": {
            "🟢": ["Ăn quá no vào sát giờ nằm", "Ngồi gù lưng kéo dài"],
            "🟡": ["Không khí phòng khô thiếu thoáng", "Nước ngọt có ga lạnh"],
            "🟠": ["Bữa phụ khuya sau 21h", "Vừa đi vừa ăn qua loa"],
            "🔴": ["Món chua cay gắt bụng", "Bê vác nặng khi đang mỏi"],
        },
        "cross": {
            "🟢": "Nền Thổ vững chắc: thuận cố định một khung giờ ngủ dậy xuyên suốt.",
            "🟡": "Chú ý giữ ẩm cổ họng bằng nước ấm vào khung giờ sáng sớm.",
            "🟠": "Cắt bớt đường tinh luyện giúp buổi chiều tỉnh táo nhẹ nhàng hơn.",
            "🔴": "Mộc khắc Thổ: tách rõ bữa ăn khỏi cuộc trao đổi căng thẳng.",
        },
    },
    "kim": {
        "code_suffix": "thông phế",
        "actions": {
            "🟢": "Hít sâu đón nắng mai kèm bữa {food} thanh nhẹ.",
            "🟡": "Giãn cổ tay và uống từng ngụm nước ấm cùng {food}.",
            "🟠": "Khép màn hình đúng giờ, ăn tối nhẹ nhàng có {food}.",
            "🔴": "Tắt thiết bị sáng gắt sau 21h, thêm canh mát {food}.",
        },
        "avoid": {
            "🟢": ["Không gian bụi bí thiếu khí tươi", "Nói liên tục mất hơi"],
            "🟡": ["Đồ uống đá lạnh sát sáng", "Quên nghỉ mắt sau một giờ"],
            "🟠": ["Gánh cùng lúc quá hai hạn gấp", "Siết chuẩn cầu toàn khuya"],
            "🔴": ["Thức đêm qua 24h liên tiếp", "Gia vị cay nồng buổi tối"],
        },
        "cross": {
            "🟢": "Khí Kim sáng rõ: hợp sắp lịch kiểm tra sức khỏe định kỳ gọn gàng.",
            "🟡": "Chú ý độ ẩm không khí phòng điều hòa tránh khô rát mũi họng.",
            "🟠": "Chia nhỏ đầu mục lớn giúp vai gáy đỡ gồng suốt cả ngày.",
            "🔴": "Hỏa nung Kim: hạ âm thanh, giảm đèn trắng và hít thở êm trước ngủ.",
        },
    },
    "thủy": {
        "code_suffix": "bền thận",
        "actions": {
            "🟢": "Kéo giãn lưng dưới nhẹ nhàng, dùng {food} ấm nóng.",
            "🟡": "Chia rõ giờ tập trung và nghỉ xa màn hình, ăn {food}.",
            "🟠": "Ngâm chân nước ấm mười phút tối, bổ sung {food}.",
            "🔴": "Ăn chín nhai chậm với {food}; đứng dậy mỗi chín mươi phút.",
        },
        "avoid": {
            "🟢": ["Ngồi lì một tư thế quá lâu", "Đồ ăn quá mặn buổi tối"],
            "🟡": ["Ôm nhiều dự án phụ lan man", "Đọc tin tức dồn dập khuya"],
            "🟠": ["Làm việc sát màn hình thiếu sáng", "Uống nhiều cà phê sáng đói"],
            "🔴": ["Thực phẩm béo khó tiêu tối", "Nước lạnh khi bụng đang đói"],
        },
        "cross": {
            "🟢": "Nguồn Thủy dồi dào: tận dụng ngủ sâu trước khuya nạp lại dự trữ.",
            "🟡": "Lập ba mục thiết yếu mỗi sáng giúp đầu óc khỏi phân tán năng lượng.",
            "🟠": "Chớp mắt thư giãn và nhìn xa cửa sổ sau mỗi năm mươi phút.",
            "🔴": "Thổ chặn Thủy: đi lại quanh phòng nhẹ nhàng hỗ trợ tuần hoàn bụng.",
        },
    },
}

_DM_STRATEGY_TEMPLATES: dict[str, dict[str, str]] = {
    "mộc": {
        "green": "Dành {n} tháng xanh (Thủy–Mộc) rèn sức bền gân cơ và khởi động việc mới có kế hoạch.",
        "red": "Giữ nhịp chậm ở tháng {ms} (Kim ép Mộc): che ấm cổ vai, cắt đầu việc phát sinh.",
        "yellow": "Tháng vàng (Hỏa) dễ mỏi mắt đầu: thêm mười lăm phút nghỉ yên mỗi tối.",
        "orange": "Tháng cam (Thổ) dễ rối bữa: giữ bữa sáng ấm và dùng tối sớm.",
    },
    "hỏa": {
        "green": "Tận dụng {n} tháng xanh (Mộc–Hỏa) xây độ bền tim mạch bằng vận động vừa sức.",
        "red": "Chú trọng giữ ấm ở tháng {ms} (Thủy lấn Hỏa): mang áo khoác nhẹ, ngủ trước khuya.",
        "yellow": "Tháng vàng (Thổ) dễ nặng mình: dạo bộ thong thả hai mươi phút chiều.",
        "orange": "Tháng cam (Kim) dễ rát họng: uống ấm rải đều và hạ giọng lúc nói nhiều.",
    },
    "thổ": {
        "green": "Nhân {n} tháng xanh (Hỏa–Thổ) cố định khung giờ sinh hoạt và chuẩn hóa ăn uống.",
        "red": "Tháng {ms} (Mộc khắc Thổ) giữ bụng êm: giảm chua cay, chợp mắt trưa ngắn.",
        "yellow": "Tháng vàng (Kim) dễ hao hơi: tập thở sâu sớm để phổi thông thoáng.",
        "orange": "Tháng cam (Thủy) dễ lạnh tay chân: tránh đồ đá và ngâm chân ấm tối.",
    },
    "kim": {
        "green": "Chọn {n} tháng xanh (Thổ–Kim) rà soát lịch khám định kỳ và gom nếp sống gọn.",
        "red": "Tháng {ms} (Hỏa nung Kim): hạ nhiệt tối bằng cách tắt thiết bị sớm, ăn canh mát.",
        "yellow": "Tháng vàng (Thủy) dễ mỏi lưng: giữ thẳng tư thế và đứng giãn cơ mỗi giờ.",
        "orange": "Tháng cam (Mộc) dễ căng vai: đừng gánh quá hai dự án hạn gấp.",
    },
    "thủy": {
        "green": "Gom lực trong {n} tháng xanh (Kim–Thủy) qua ngủ đủ, đọc chậm, ấm lưng dưới.",
        "red": "Tháng {ms} (Thổ chặn Thủy) giữ nhẹ ruột: ăn chín uống ấm, bớt dầu mỡ.",
        "yellow": "Tháng vàng (Mộc) dễ tản ý: viết lại đúng ba mục thiết yếu mỗi sáng.",
        "orange": "Tháng cam (Hỏa) dễ bồn chồn tối: giảm trà đặc chiều và tắt đèn gắt.",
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
    dm_low = str(dm_element or "").strip().lower()
    tgt_low = str(target_element or "").strip().lower()
    tk = _ASCII_MAP.get(tgt_low, tgt_low)
    row = DM_MONTH_PARADIGM.get(dm_low, {})
    return row.get(f"{tk}_lvl", "🟡"), row.get(f"{tk}_meaning", "Giữ nhịp điều độ")


def _guide_for_level(level: str, element: str, dm_element: str = "") -> dict:
    """Trả hướng dẫn cá nhân hóa theo cặp (hành tháng × hành bản mệnh), không trùng chéo."""
    el_low = str(element or "").strip().lower()
    dm_low = str(dm_element or "").strip().lower()
    base = _MONTH_ELEMENT_BASE.get(el_low) or _MONTH_ELEMENT_BASE["thổ"]
    prof = _DM_MONTHLY_PROFILE.get(dm_low) or _DM_MONTHLY_PROFILE["thổ"]
    lvl_key = level if level in prof["actions"] else "🟡"
    action_main = prof["actions"][lvl_key].format(food=base["food"])
    return {
        "tang_dac_biet": base["tang"],
        "tuong_so_goi_y": f"{base['code']} ({prof['code_suffix']})",
        "hanh_dong": [action_main],
        "tranh": list(prof["avoid"][lvl_key]),
    }


def _cross_chan_thuong_for_month(level: str, element: str, dm_element: str) -> str:
    """Gợi ý tương tác ngắn gọn, không lặp lại `hanh_dong[0]`."""
    dm_low = str(dm_element or "").strip().lower()
    el_low = str(element or "").strip().lower()
    prof = _DM_MONTHLY_PROFILE.get(dm_low) or _DM_MONTHLY_PROFILE["thổ"]
    lvl_key = level if level in prof["cross"] else "🟡"
    return f"Tương tác {el_low.title()}–{dm_low.title() or 'bản mệnh'}: {prof['cross'][lvl_key]}"


def _build_strategy(dm_element: str, green_months: list, red_months: list) -> list[str]:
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
