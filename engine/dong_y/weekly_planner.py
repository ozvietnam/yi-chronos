"""Weekly Health Planner — Lịch dưỡng sinh 7 ngày cá nhân hóa theo đủ 5 hành.

Nguyên tắc đọc đồng dạng: lịch khung để chủ động sắp xếp nghỉ ngơi, ăn uống và
vận động theo từng bản mệnh — không phán bệnh theo ngày.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timedelta, timezone

_VN_TZ = timezone(timedelta(hours=7))

NGAY_CHI_TANG_PHU: dict[str, dict] = {
    "Tý":   {"gio_vuong": "23h-1h", "tang": "Mật", "mood": "Linh hoạt, giàu ý tưởng mới"},
    "Sửu":  {"gio_vuong": "1h-3h", "tang": "Gan", "mood": "Trầm ổn, hợp tích lũy sức bền"},
    "Dần":  {"gio_vuong": "3h-5h", "tang": "Phổi", "mood": "Khởi nhịp sớm, hít thở sâu"},
    "Mão":  {"gio_vuong": "5h-7h", "tang": "Đại trường", "mood": "Nhẹ nhàng, dễ thanh lọc sáng"},
    "Thìn": {"gio_vuong": "7h-9h", "tang": "Dạ dày", "mood": "Sẵn sàng nạp năng lượng đều"},
    "Tỵ":   {"gio_vuong": "9h-11h", "tang": "Tỳ", "mood": "Tập trung tốt cho việc chính"},
    "Ngọ":  {"gio_vuong": "11h-13h", "tang": "Tim", "mood": "Năng lượng cao, cần nghỉ trưa"},
    "Mùi":  {"gio_vuong": "13h-15h", "tang": "Tiểu trường", "mood": "Sáng suốt khi sàng lọc việc"},
    "Thân": {"gio_vuong": "15h-17h", "tang": "Bàng quang", "mood": "Hợp rà gọn và khép đầu mục"},
    "Dậu":  {"gio_vuong": "17h-19h", "tang": "Thận", "mood": "Thu nhịp dần về buổi tối"},
    "Tuất": {"gio_vuong": "19h-21h", "tang": "Màng tim", "mood": "Thư giãn nhẹ, trò chuyện ấm"},
    "Hợi":  {"gio_vuong": "21h-23h", "tang": "Điều nhiệt", "mood": "Êm dịu, chuẩn bị giấc ngủ sâu"},
}

CHI_ELEMENT: dict[str, str] = {
    "Tý": "thủy", "Hợi": "thủy",
    "Dần": "mộc", "Mão": "mộc",
    "Tỵ": "hỏa", "Ngọ": "hỏa",
    "Thìn": "thổ", "Tuất": "thổ", "Sửu": "thổ", "Mùi": "thổ",
    "Thân": "kim", "Dậu": "kim",
}

_SINH = {"mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc"}
_KHAC = {"mộc": "thổ", "thổ": "thủy", "thủy": "hỏa", "hỏa": "kim", "kim": "mộc"}

_ELEMENT_FOODS: dict[str, dict[str, list[str]]] = {
    "thủy": {
        "mộc": ["Canh đậu đen hạt sen", "Cá hấp gừng", "Nước mè đen ấm"],
        "hỏa": ["Cháo ý dĩ đậu đỏ", "Súp nấm ấm", "Trà táo tàu gừng nhẹ"],
        "thổ": ["Hạt óc chó rang nhạt", "Cá thu kho gừng", "Canh củ mài"],
        "kim": ["Lê hầm đậu đen", "Nước ấm buổi sớm", "Tôm hấp sả"],
        "thủy": ["Rong biển nấu đậu phụ", "Trà kỷ tử ấm", "Hạt điều nhạt"],
    },
    "mộc": {
        "mộc": ["Rau cải luộc dầu vừng", "Đậu xanh nguyên vỏ", "Mộc nhĩ xào tỏi"],
        "hỏa": ["Canh rau ngót thịt băm", "Bông cải xanh hấp", "Trà hoa cúc ấm"],
        "thổ": ["Đậu cô ve xào nhẹ", "Súp bí đỏ rau mùi", "Chè đậu xanh ít ngọt"],
        "kim": ["Cần tây táo xanh", "Rau chân vịt trụng", "Trà bạc hà dịu"],
        "thủy": ["Nấm hương cải thìa", "Kỷ tử hãm nước nóng", "Rau muống luộc"],
    },
    "hỏa": {
        "mộc": ["Canh mướp đắng nấu thịt", "Trà tâm sen nhạt", "Đậu đỏ ninh mềm"],
        "hỏa": ["Canh bí đao thanh mát", "Nước râu ngô", "Súp cà chua trứng"],
        "thổ": ["Cháo hạt sen bí đỏ", "Táo tàu hấp ấm", "Trà hoa nhài dịu"],
        "kim": ["Nước lê mật ong loãng", "Dưa leo gọt vỏ", "Chè long nhãn"],
        "thủy": ["Đậu đỏ hầm gừng lát", "Canh củ sen ấm", "Trà gạo lứt rang"],
    },
    "thổ": {
        "mộc": ["Cháo gạo lứt cà rốt", "Khoai lang hấp nóng", "Súp bắp non"],
        "hỏa": ["Bí đỏ nướng nhẹ", "Yến mạch nấu chuối", "Nước gừng mật ong"],
        "thổ": ["Cơm gạo lứt mè rang", "Canh khoai sọ", "Trà cam thảo nhạt"],
        "kim": ["Cháo kê táo đỏ", "Súp củ cải bí đỏ", "Hạnh nhân sấy khô"],
        "thủy": ["Khoai môn hầm xương", "Đậu nành rang ấm", "Trà trần bì"],
    },
    "kim": {
        "mộc": ["Canh củ cải trắng nấm", "Lê tươi hấp đường phèn", "Hạt hạnh nhân"],
        "hỏa": ["Nước ép lê gừng ấm", "Mộc nhĩ trắng ninh táo", "Cháo trắng hành"],
        "thổ": ["Súp lơ trắng hấp", "Yến mạch hạt chia", "Nước vỏ quýt ấm"],
        "kim": ["Củ sen luộc chấm vừng", "Canh cải thảo gừng", "Mè trắng rang"],
        "thủy": ["Bạch quả hầm loãng", "Nước ấm pha chanh loãng", "Canh bí xanh"],
    },
}

_DM_MOVEMENT: dict[str, dict[str, str]] = {
    "mộc": {
        "🟢": "Đi bộ nhanh 30 phút và giãn cơ hai bên sườn.",
        "🟡": "Ngồi hít thở 15 phút, xoay khớp vai chậm rãi.",
        "🟠": "Tản bộ thong thả sau bữa trưa khoảng 12 phút.",
        "🔴": "Ưu tiên nghỉ ngơi, xoa bóp nhẹ vùng gáy và vai.",
    },
    "hỏa": {
        "🟢": "Đạp xe nhẹ hoặc bơi chậm giữ nhịp tim êm.",
        "🟡": "Tập kéo giãn lưng trên khoảng 15 phút cuối chiều.",
        "🟠": "Đi dạo nơi râm mát, tránh vận động gắt giữa trưa.",
        "🔴": "Làm nóng khớp cổ chân tay trong nhà trước khi tập.",
    },
    "thổ": {
        "🟢": "Luyện bước chân đều 35 phút trên đường bằng phẳng.",
        "🟡": "Tập hít thở nở lồng ngực khoảng 10–15 phút sáng.",
        "🟠": "Đi bộ chậm sau bữa tối giúp dạ dày nhẹ nhàng.",
        "🔴": "Nằm nghỉ trưa 20 phút, hạn chế nâng đồ quá nặng.",
    },
    "kim": {
        "🟢": "Tập thở sâu kết hợp chạy bộ nhẹ ngoài nắng sớm.",
        "🟡": "Duỗi lưng và cổ tay giữa mỗi phiên ngồi dài.",
        "🟠": "Giãn cơ nhẹ tại chỗ, rời máy tính đúng giờ chiều.",
        "🔴": "Hạ cường độ vận động, chọn bài tập mềm dịu buổi tối.",
    },
    "thủy": {
        "🟢": "Vươn giãn cột sống và đi bộ chậm nơi nhiều cây.",
        "🟡": "Xoay khớp hông và nghỉ mắt xa màn hình đều đặn.",
        "🟠": "Tập thăng bằng nhẹ nhàng, giữ ấm thắt lưng khi ra gió.",
        "🔴": "Đi lại thong thả trong phòng, không ngồi lì quá lâu.",
    },
}

_DM_NUM_CODES: dict[str, dict[str, tuple[str, str]]] = {
    "mộc": {
        "🟢": ("640 (bổ gan, mềm gân)", "650.070 (nuôi sức bền tối)"),
        "🟡": ("640.30.80 (êm đầu óc)", "40.60 (thả lỏng mắt)"),
        "🟠": ("650.30.820 (ấm tiêu hóa)", "640 (dịu gan)"),
        "🔴": ("80.20 (mềm cổ vai)", "260.50.30.80 (hạ căng)"),
    },
    "hỏa": {
        "🟢": ("30.80 (giữ lửa đều)", "640.30 (dưỡng tâm ấm)"),
        "🟡": ("80.30 (nhẹ bụng sáng)", "260.80 (thư thái chiều)"),
        "🟠": ("20.60 (êm cổ họng)", "650.070 (lắng giấc tối)"),
        "🔴": ("650.070 (ấm lưng dưới)", "30.80.60 (dễ vào giấc)"),
    },
    "thổ": {
        "🟢": ("820.60 (chắc nền bụng)", "650.30 (giữ sức đều)"),
        "🟡": ("80.20 (thông đường thở)", "650.80 (êm dạ dày)"),
        "🟠": ("650.070 (ấm chân tay)", "820 (ngủ sâu bụng êm)"),
        "🔴": ("640.820 (dịu tức ngực)", "30.820 (an tĩnh tối)"),
    },
    "kim": {
        "🟢": ("20.820 (sáng khoái sớm)", "650.20 (sạch khí phổi)"),
        "🟡": ("650.070 (đủ ẩm cổ)", "20.60 (mềm khớp tay)"),
        "🟠": ("640.20 (nhả áp vai)", "80.650 (bồi giấc đêm)"),
        "🔴": ("260.50 (hạ nóng gắt)", "20.30.80 (dịu tinh thần)"),
    },
    "thủy": {
        "🟢": ("650.070 (tích lực bền)", "20.650 (thư giãn lưng)"),
        "🟡": ("640.650 (mượt nhịp làm)", "40.650 (nghỉ mắt tối)"),
        "🟠": ("30.650 (ấm tay chân)", "650.30 (lắng đầu óc)"),
        "🔴": ("820.650 (nhẹ tiêu hóa)", "650.070 (ổn định giấc)"),
    },
}

_DM_PRESSURE_REMINDER: dict[str, str] = {
    "mộc": "Kim ép Mộc: che kín vùng cổ gáy trước gió điều hòa và giảm bớt việc ngoài lịch.",
    "hỏa": "Thủy lấn Hỏa: giữ ấm thắt lưng lẫn bàn chân, ưu tiên trà ấm thay nước lạnh.",
    "thổ": "Mộc khắc Thổ: ăn đúng giờ, hạn chế đồ chua cay và chợp mắt ngắn giữa trưa.",
    "kim": "Hỏa nung Kim: tránh thức khuya, bớt cà phê chiều và giữ phòng thoáng dịu.",
    "thủy": "Thổ chặn Thủy: ăn thanh đạm, nhai chậm, đứng lên vận động nhẹ mỗi 90 phút.",
}

_DM_FIRE_DAY_REMINDER: dict[str, str] = {
    "mộc": "Ngày Hỏa dễ khô mắt: chớp mắt đều và giảm bớt trà cà phê buổi chiều.",
    "hỏa": "Ngày Hỏa trùng bản mệnh: hạ nhịp nói chuyện chiều, uống nước ấm từng ngụm.",
    "thổ": "Ngày Hỏa sinh Thổ: bữa tối vừa phải để bụng nhẹ nhàng trước khi nghỉ.",
    "kim": "Ngày Hỏa nung Kim: tránh đồ cay nóng và giữ phòng mát thoáng ban đêm.",
    "thủy": "Ngày Hỏa hao Thủy: bổ sung nước ấm rải đều trong ngày, tránh thức khuya.",
}

_MOOD_TONE_BY_LEVEL: dict[str, dict[str, str]] = {
    "mộc": {"🟢": "thuận đà mở bước", "🟡": "giữ nhịp êm mắt", "🟠": "dưỡng sức ăn uống", "🔴": "giảm tải giữ cổ vai"},
    "hỏa": {"🟢": "nhiệt huyết vừa vặn", "🟡": "hạ nhiệt chiều muộn", "🟠": "chừa khoảng lặng trưa", "🔴": "giữ ấm lưng chân"},
    "thổ": {"🟢": "vững vàng nề nếp", "🟡": "thở sâu nhẹ bụng", "🟠": "ăn chậm đúng bữa", "🔴": "dịu bụng bớt căng"},
    "kim": {"🟢": "gọn gàng sáng rõ", "🟡": "đủ ẩm đường thở", "🟠": "khép việc đúng giờ", "🔴": "giảm nóng buông áp"},
    "thủy": {"🟢": "sâu lắng tích lực", "🟡": "tách bạch nghỉ làm", "🟠": "bảo vệ mắt lưng", "🔴": "đi nhẹ ăn thanh"},
}

WEEKDAY_VN: dict[int, str] = {
    0: "Thứ Hai", 1: "Thứ Ba", 2: "Thứ Tư", 3: "Thứ Năm",
    4: "Thứ Sáu", 5: "Thứ Bảy", 6: "Chủ Nhật",
}


@dataclass
class DayPlan:
    """1 ngày dưỡng sinh."""

    date_str: str
    day_index: int
    weekday_vn: str
    chi_ngay: str
    can_ngay: str
    can_chi: str
    chi_element: str
    relation_to_dm: str
    level: str
    gio_vuong: str
    tang_dac_biet: str
    mood: str
    bai_niem_sang: str
    bai_niem_toi: str
    thuc_an_dac_biet: list[str]
    van_dong: str
    reminder: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class WeeklyPlannerResult:
    """Lịch 7 ngày."""

    start_date: str
    day_master: str
    day_master_element: str
    days: list[dict]
    summary: str
    iron_rule: str

    def to_dict(self) -> dict:
        return asdict(self)


def _compute_day_pillar(year: int, month: int, day: int) -> tuple[str, str]:
    """Tính can chi ngày từ mốc chuẩn khớp `engine.bat_tu.extract_tu_tru`: 2026-01-01 = Ất Hợi."""
    heavenly = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
    earthly = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
    anchor = datetime(2026, 1, 1)
    delta = (datetime(year, month, day) - anchor).days
    return heavenly[(1 + delta) % 10], earthly[(11 + delta) % 12]


def _level_relation(chi_el: str, dm_el: str) -> tuple[str, str]:
    """Trả (biểu tượng mức, giải thích dễ hiểu) theo đúng hành bản mệnh `dm_el`."""
    dm_lbl = dm_el.title() if dm_el else "bản mệnh"
    chi_lbl = chi_el.title() if chi_el else "ngày"
    if chi_el == dm_el:
        return "🟢", f"Đồng hành {dm_lbl} — thuận tay chủ động"
    if _SINH.get(chi_el) == dm_el:
        return "🟢", f"{chi_lbl} nuôi {dm_lbl} — hợp hồi sức và nạp nền"
    if _SINH.get(dm_el) == chi_el:
        return "🟡", f"{dm_lbl} sinh {chi_lbl} — dễ tỏa sức, chừa giờ nghỉ"
    if _KHAC.get(dm_el) == chi_el:
        return "🟠", f"{dm_lbl} khắc {chi_lbl} — hơi tốn lực, ăn ngủ đúng giờ"
    if _KHAC.get(chi_el) == dm_el:
        return "🔴", f"{chi_lbl} khắc {dm_lbl} — áp lực tăng, nên giảm tải"
    return "🟡", "Nhịp trung bình — giữ sinh hoạt đều"


def build_weekly_plan(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    gender: str = "nam",
    start_date: str | None = None,
) -> WeeklyPlannerResult:
    """Sinh lịch dưỡng sinh 7 ngày cá nhân hóa theo đúng 5 hành bản mệnh."""
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.constants import STEM_ELEMENT as SE

    base = extract_tu_tru(birth_datetime_local, timezone)
    pillars = base["pillars"]
    dm_stem = pillars["day"]["stem"]
    dm_el = SE.get(dm_stem, "").lower()
    if dm_el not in _DM_NUM_CODES:
        dm_el = "thổ"

    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
    else:
        today_vn = datetime.now(_VN_TZ)
        start = datetime(today_vn.year, today_vn.month, today_vn.day)

    days = []
    for i in range(7):
        d = start + timedelta(days=i)
        can, chi = _compute_day_pillar(d.year, d.month, d.day)
        chi_el = CHI_ELEMENT.get(chi, "thổ")
        level, relation = _level_relation(chi_el, dm_el)
        info = NGAY_CHI_TANG_PHU.get(chi, {})

        bai_sang, bai_toi = _DM_NUM_CODES[dm_el][level]
        thuc_an = list(_ELEMENT_FOODS.get(chi_el, _ELEMENT_FOODS["thổ"]).get(dm_el, ["Ăn cân đối bốn mùa"]))
        van_dong = _DM_MOVEMENT[dm_el][level]

        if level == "🔴":
            reminder = _DM_PRESSURE_REMINDER[dm_el]
        elif chi in ("Sửu", "Tý"):
            reminder = "Khung đêm 23h–3h dưỡng gan mật — rời màn hình sớm để ngủ sâu."
        elif chi_el == "hỏa":
            reminder = _DM_FIRE_DAY_REMINDER[dm_el]
        else:
            reminder = ""

        mood_base = info.get("mood", "Nhịp nhẹ nhàng")
        mood_tone = _MOOD_TONE_BY_LEVEL[dm_el].get(level, "cân nhịp vừa sức")
        mood_vi = f"{mood_base} — {mood_tone}"

        days.append(DayPlan(
            date_str=d.strftime("%Y-%m-%d"),
            day_index=i + 1,
            weekday_vn=WEEKDAY_VN.get(d.weekday(), ""),
            chi_ngay=chi,
            can_ngay=can,
            can_chi=f"{can} {chi}",
            chi_element=chi_el,
            relation_to_dm=relation,
            level=level,
            gio_vuong=info.get("gio_vuong", ""),
            tang_dac_biet=info.get("tang", ""),
            mood=mood_vi,
            bai_niem_sang=bai_sang,
            bai_niem_toi=bai_toi,
            thuc_an_dac_biet=thuc_an,
            van_dong=van_dong,
            reminder=reminder,
        ).to_dict())

    green = sum(1 for d in days if d["level"] == "🟢")
    yellow = sum(1 for d in days if d["level"] == "🟡")
    orange = sum(1 for d in days if d["level"] == "🟠")
    red = sum(1 for d in days if d["level"] == "🔴")
    summary = (
        f"Bản mệnh {dm_stem} ({dm_el.title()}) · 7 ngày từ {start.strftime('%d/%m/%Y')}: "
        f"{green} thuận lực, {yellow} tỏa sức, {orange} tốn nhịp, {red} cần giảm tải."
    )

    return WeeklyPlannerResult(
        start_date=start.strftime("%Y-%m-%d"),
        day_master=dm_stem,
        day_master_element=dm_el,
        days=days,
        summary=summary,
        iron_rule=(
            "Nguyên tắc đọc đồng dạng: lịch là khung gợi ý tham khảo, không dự đoán bệnh theo ngày — "
            "giúp chủ động điều chỉnh nghỉ ngơi và ăn uống phù hợp."
        ),
    )


def render_weekly_markdown(result: WeeklyPlannerResult) -> str:
    """Render markdown lịch 7 ngày thuần Việt (0 nhãn tiếng Anh 'Mood:')."""
    lines = [
        f"# Lịch Dưỡng Sinh 7 Ngày — bắt đầu {result.start_date}\n",
        f"**Bản mệnh:** {result.day_master} ({result.day_master_element.title()})\n",
        f"{result.summary}\n",
        "---\n",
    ]
    for d in result.days:
        lines.append(f"## {d['level']} Ngày {d['day_index']} — {d['weekday_vn']} {d['date_str']}")
        lines.append(f"**{d['can_chi']}** ({d['chi_element'].title()}) — {d['relation_to_dm']}")
        lines.append(f"- **Giờ vượng:** {d['gio_vuong']} → tạng **{d['tang_dac_biet']}**")
        lines.append(f"- **Nhịp cảm xúc:** {d['mood']}")
        lines.append(f"- **Gợi ý sáng:** `{d['bai_niem_sang']}`")
        lines.append(f"- **Gợi ý tối:** `{d['bai_niem_toi']}`")
        lines.append(f"- **Thực phẩm dưỡng:** {' · '.join(d['thuc_an_dac_biet'])}")
        lines.append(f"- **Vận động:** {d['van_dong']}")
        if d["reminder"]:
            lines.append(f"- {d['reminder']}")
        lines.append("")
    lines.append(f"\n---\n{result.iron_rule}")
    return "\n".join(lines)
