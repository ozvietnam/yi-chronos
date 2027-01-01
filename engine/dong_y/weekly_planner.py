"""Weekly Health Planner — Lịch dưỡng sinh 7 ngày cá nhân hóa theo đủ 5 hành.

Kết hợp:
- Hành bản mệnh (can ngày) + nhóm hành cần lưu ý (`ky_than_elements`)
- Từng ngày 1 can chi → giờ vượng tạng phủ + nhịp tinh thần + gợi ý dưỡng sinh riêng
- 0 nhãn tiếng Anh dư thừa, 0 chẩn đoán bệnh, 0 rập khuôn 1 hành duy nhất
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone

_VN_TZ = timezone(timedelta(hours=7))
_SINH = {"mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc"}
_KHAC = {"mộc": "thổ", "thổ": "thủy", "thủy": "hỏa", "hỏa": "kim", "kim": "mộc"}
_EL_NAME = {"mộc": "Mộc", "hỏa": "Hỏa", "thổ": "Thổ", "kim": "Kim", "thủy": "Thủy"}

# Mapping chi ngày → giờ vượng tạng phủ
NGAY_CHI_TANG_PHU: dict[str, dict] = {
    "Tý": {"gio_vuong": "23h-1h", "tang": "Đởm", "mood": "Linh hoạt, giàu ý tưởng"},
    "Sửu": {"gio_vuong": "1h-3h", "tang": "Can/Gan", "mood": "Tích tụ, dưỡng huyết"},
    "Dần": {"gio_vuong": "3h-5h", "tang": "Phế", "mood": "Khởi đầu, mở hơi thở"},
    "Mão": {"gio_vuong": "5h-7h", "tang": "Đại trường", "mood": "Thanh lọc, sắp xếp"},
    "Thìn": {"gio_vuong": "7h-9h", "tang": "Vị", "mood": "Tiếp nhận, ăn lành"},
    "Tỵ": {"gio_vuong": "9h-11h", "tang": "Tỳ", "mood": "Vận hóa, tập trung"},
    "Ngọ": {"gio_vuong": "11h-13h", "tang": "Tâm/Tim", "mood": "Sáng rõ, nhiều nhiệt lượng"},
    "Mùi": {"gio_vuong": "13h-15h", "tang": "Tiểu trường", "mood": "Chắt lọc, chiêm nghiệm"},
    "Thân": {"gio_vuong": "15h-17h", "tang": "Bàng quang", "mood": "Gọn gàng, xả tồn đọng"},
    "Dậu": {"gio_vuong": "17h-19h", "tang": "Thận", "mood": "Lắng lại, nội dưỡng"},
    "Tuất": {"gio_vuong": "19h-21h", "tang": "Tâm bào", "mood": "Dịu nhịp, thả lỏng"},
    "Hợi": {"gio_vuong": "21h-23h", "tang": "Tam tiêu", "mood": "An thần, chuẩn bị ngủ"},
}

CHI_ELEMENT: dict[str, str] = {
    "Tý": "thủy", "Hợi": "thủy",
    "Dần": "mộc", "Mão": "mộc",
    "Tỵ": "hỏa", "Ngọ": "hỏa",
    "Thìn": "thổ", "Tuất": "thổ", "Sửu": "thổ", "Mùi": "thổ",
    "Thân": "kim", "Dậu": "kim",
}

# Nội dung cá nhân hóa thực sự riêng biệt theo từng hành bản mệnh (hạ thấp trùng lặp giữa các hành)
_DM_WEEKLY_PROFILE: dict[str, dict] = {
    "mộc": {
        "codes": {
            "🟢": ("640 (mềm gân cốt)", "650.070 (lưu thông thân dưới)"),
            "🟡": ("640.30.80 (êm đầu óc)", "640 (dưỡng Can tối)"),
            "🟠": ("40.60.3800 (nhẹ hông sườn)", "3820 (ấm bụng)"),
            "🔴": ("430.20 (thả lỏng thân trên)", "640 (nghỉ sâu)"),
        },
        "foods": {
            "thủy": ["đậu đen rang nấu trà", "mè đen rắc cơm gạo lứt", "canh rong biển nhạt"],
            "mộc": ["rau cải xanh luộc", "kỷ tử hãm nước ấm", "giá đỗ xào nhanh"],
            "hỏa": ["trà tâm sen loãng", "mướp đắng nhồi nấm", "táo đỏ lượng vừa"],
            "thổ": ["bí đỏ hấp gừng", "súp khoai lang vàng", "cháo yến mạch ấm"],
            "kim": ["lê hấp đường phèn ít", "củ cải trắng hầm", "mộc nhĩ trắng nấu canh"],
        },
        "move": {
            "🟢": "Vươn vai mở hông sườn 20 phút, dạo bộ công viên xanh",
            "🟡": "Giãn cơ cổ–vai–lưng nhẹ nhàng, hạn chế tập cường độ gắt",
            "🟠": "Đứng dậy xoay eo sau mỗi giờ ngồi và dạo chậm sau bữa tối",
            "🔴": "Ưu tiên thả lỏng gân cốt tại nhà, tránh gió lạnh sớm",
        },
        "ap_reminder": "Hành Mộc gặp ngày Kim rèn: chia nhỏ việc khó, giữ ấm vùng vai–ngực và tránh bực dọc kéo dài.",
        "ky_tag": "Ngày trùng nhóm hành dễ gây căng cho hệ Can–gân: đi chậm và ngủ trước 23h.",
    },
    "hỏa": {
        "codes": {
            "🟢": ("720.40 (ổn định hơi thở)", "640.30.80 (dịu giấc ngủ)"),
            "🟡": ("3820 (nhẹ dạ dày)", "720.40 (êm ngực)"),
            "🟠": ("260.50 (cân nhịp thở)", "640.30.80 (hạ nhiệt)"),
            "🔴": ("260 (lắng tâm trí)", "720.40 (nghỉ tĩnh)"),
        },
        "foods": {
            "thủy": ["cháo đậu đen nhạt", "canh bí đao tươi", "trà lá vối loãng"],
            "mộc": ["rau diếp cá tươi vừa", "bông cải xanh hấp", "kỷ tử pha nước mát"],
            "hỏa": ["hạt sen nấu táo đỏ", "canh khổ qua thanh nhiệt", "nước ép lựu pha loãng"],
            "thổ": ["canh củ sen hầm mềm", "khoai sọ nấu nấm", "chuối chín lượng nhỏ"],
            "kim": ["nước ép lê tươi", "hạt hạnh nhân rang nhạt", "bách hợp nấu súp nhẹ"],
        },
        "move": {
            "🟢": "Đi dạo bóng râm sáng sớm, chợp mắt trưa 15 phút phục hồi",
            "🟡": "Đạp xe nhẹ nhàng hoặc bơi thư thả, uống từng ngụm nước mát",
            "🟠": "Tập thở chậm 4–7–8 lúc xế chiều để hạ nhịp vội vàng",
            "🔴": "Giảm lịch họp gấp, nghỉ mắt định kỳ và tránh nắng gắt buổi trưa",
        },
        "ap_reminder": "Hành Hỏa gặp ngày Thủy hãm nhiệt: giữ ấm lòng bàn tay chân, hạ tốc độ nói và ngủ trưa ngắn.",
        "ky_tag": "Ngày rơi vào nhóm hành tăng nhiệt/áp cho Tâm: bớt cà phê đậm sau 14h.",
    },
    "thổ": {
        "codes": {
            "🟢": ("3820 (ấm bụng, dễ tiêu)", "820 (thả cơ bắp)"),
            "🟡": ("820 (nhẹ cơ vai)", "2000.60 (thoáng hơi thở)"),
            "🟠": ("650.3820 (ấm Tỳ–Thận)", "3820 (giữ nền bụng)"),
            "🔴": ("40.60.3800 (điều hòa Can–Vị)", "3820 (nhẹ bữa tối)"),
        },
        "foods": {
            "thủy": ["canh củ cải gừng ấm", "cháo hạt kê loãng", "mè đen nghiền mịn"],
            "mộc": ["rau mồng tơi luộc ấm", "đậu cô ve xào ít dầu", "chanh mật ong ấm sáng"],
            "hỏa": ["canh cà chua trứng ấm", "củ dền luộc ngọt tự nhiên", "gạo lứt nấu mềm"],
            "thổ": ["khoai lang mật hấp", "súp bí đỏ hạt điều", "táo tàu ngâm trà gừng"],
            "kim": ["lê nấu quế nhạt", "cháo ý dĩ hạt sen", "củ sen kho nấm hương"],
        },
        "move": {
            "🟢": "Ăn sáng đúng khung 7h–9h, xoa bụng nhẹ sau bữa trưa 20 phút",
            "🟡": "Tập nhịp vừa phải ngoài trời khô ráo, hít thở sâu bằng mũi",
            "🟠": "Đi bộ nhẹ quanh sân 15 phút, kiêng đồ uống đá lạnh cả ngày",
            "🔴": "Chia nhỏ bữa ăn ấm mềm, tránh vừa ăn vừa xử lý công việc căng",
        },
        "ap_reminder": "Hành Thổ gặp ngày Mộc lấn nền: nhai chậm, tránh bỏ bữa sáng và giữ ấm vùng bụng.",
        "ky_tag": "Ngày thuộc nhóm hành dễ ảnh hưởng tiêu hóa: kiêng đồ sống lạnh và ăn khuya.",
    },
    "kim": {
        "codes": {
            "🟢": ("2000.60 (thoáng da và phổi)", "8000.70 (dưỡng ẩm thở)"),
            "🟡": ("260 (dưỡng ẩm sâu)", "2000.60 (dịu cổ họng)"),
            "🟠": ("430.20 (mềm lồng ngực)", "8000.70 (bù ẩm)"),
            "🔴": ("260.50.30.80 (hạ nhiệt căng)", "2000.60 (thở sâu)"),
        },
        "foods": {
            "thủy": ["súp nấm tuyết hầm", "đậu nành luộc ấm", "nước ấm pha chút mật ong"],
            "mộc": ["cải bó xôi chần ấm", "táo xanh ăn kèm hạt", "súp đậu xanh thanh"],
            "hỏa": ["trà cúc hoa nhạt", "mướp hương nấu tôm", "nước ấm rải đều cả ngày"],
            "thổ": ["cháo củ mài (hoài sơn)", "bí xanh luộc mềm", "hạnh nhân bóc vỏ"],
            "kim": ["lê hấp gừng mỏng", "củ cải trắng luộc chấm vừng", "yến mạch nấu sữa hạt"],
        },
        "move": {
            "🟢": "Tập hít thở bụng sâu khung 5h–7h nơi thoáng gió sạch",
            "🟡": "Giãn mở lồng ngực, giữ cổ họng ấm và đặt ly nước gần bàn",
            "🟠": "Xoay khớp vai tròn chậm và đi dạo hít không khí trong lành",
            "🔴": "Bù ẩm phòng làm việc, tránh ngồi luồng gió máy lạnh trực tiếp",
        },
        "ap_reminder": "Hành Kim gặp ngày Hỏa rèn: tăng nước ấm từng ngụm, thở chậm khi bận và tránh phòng quá khô nóng.",
        "ky_tag": "Ngày nằm trong nhóm hành dễ gây khô nóng đường thở: giữ ẩm họng và da tay.",
    },
    "thủy": {
        "codes": {
            "🟢": ("260 (giữ sức bền nền)", "650.070 (ấm thân dưới)"),
            "🟡": ("640 (giãn gân lưng)", "260 (ngủ liền mạch)"),
            "🟠": ("650.3820 (ấm bụng–lưng)", "650.070 (thư giãn chân)"),
            "🔴": ("3820 (kiện nền ẩm ấm)", "260 (ngủ sớm)"),
        },
        "foods": {
            "thủy": ["chè đậu đen ít đường", "canh xương hầm nấm đông cô", "óc chó ăn buổi chiều"],
            "mộc": ["măng tây xào tỏi nhẹ", "rau chân vịt luộc", "đậu lăng hầm ấm"],
            "hỏa": ["trà gừng táo đỏ loãng", "cà rốt luộc ngọt", "hạt dẻ rang ấm"],
            "thổ": ["cháo gạo lứt đỗ đỏ", "khoai môn nấu mềm", "súp bí đỏ nấu đậu phộng"],
            "kim": ["canh củ cải thịt nạc", "hạt điều rang nhạt", "mè trắng rắc cháo sáng"],
        },
        "move": {
            "🟢": "Xoay cổ chân và giãn thắt lưng 15 phút, ngâm chân nước ấm tối",
            "🟡": "Tập yoga kéo dài cột sống nhẹ, giữ ấm gáy khi trời mát",
            "🟠": "Đi bộ ngắn sau bữa chiều, mang tất mỏng khi ngồi phòng lạnh",
            "🔴": "Tắt màn hình sớm hơn 30 phút, kiêng tắm khuya bằng nước lạnh",
        },
        "ap_reminder": "Hành Thủy gặp ngày Thổ chắn dòng: giữ ấm thắt lưng – bàn chân, bớt mặn và đi ngủ sớm.",
        "ky_tag": "Ngày trùng nhóm hành gây hao sức bền: ưu tiên đồ chín ấm và tránh thức qua 0h.",
    },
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


WEEKDAY_VN: dict[int, str] = {
    0: "Thứ Hai", 1: "Thứ Ba", 2: "Thứ Tư", 3: "Thứ Năm",
    4: "Thứ Sáu", 5: "Thứ Bảy", 6: "Chủ Nhật",
}


def _compute_day_pillar(year: int, month: int, day: int) -> tuple[str, str]:
    """Tính can chi ngày từ mốc chuẩn khớp `engine.bat_tu.extract_tu_tru`: 2026-01-01 = Ất Hợi."""
    heavenly = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
    earthly = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
    delta = (datetime(year, month, day) - datetime(2026, 1, 1)).days
    return heavenly[(1 + delta) % 10], earthly[(11 + delta) % 12]


def _level_relation(chi_el: str, dm_el: str) -> tuple[str, str]:
    """Trả về (emoji, mô tả đời thường đúng cặp hành — không gán cứng Mộc)."""
    dl, cl = _EL_NAME.get(dm_el, dm_el), _EL_NAME.get(chi_el, chi_el)
    if chi_el == dm_el:
        return "🟢", f"Đồng nhịp {dl}–{cl} — giữ đà ổn định"
    if _SINH.get(chi_el) == dm_el:
        return "🟢", f"Bồi dưỡng nền ({cl} sinh {dl}) — dễ hồi sức"
    if _SINH.get(dm_el) == chi_el:
        return "🟡", f"Xả bớt lực ({dl} sinh {cl}) — nhớ nghỉ xen kẽ"
    if _KHAC.get(dm_el) == chi_el:
        return "🟠", f"Điều phối ({dl} quản {cl}) — gọn việc, ăn đều"
    if _KHAC.get(chi_el) == dm_el:
        return "🔴", f"Tải cao ({cl} rèn {dl}) — chậm nhịp giữ an toàn"
    return "·", "Trung hòa"


def build_weekly_plan(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    gender: str = "nam",
    start_date: str | None = None,
) -> WeeklyPlannerResult:
    """Engine chính dựng lịch dưỡng sinh 7 ngày riêng theo hành bản mệnh & nhóm kỵ thần."""
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.constants import STEM_ELEMENT as SE
    from engine.bat_tu.phu_uc_route import route_phu_uc

    base = extract_tu_tru(birth_datetime_local, timezone)
    pillars = base["pillars"]
    dm_stem = pillars["day"]["stem"]
    dm_el = SE.get(dm_stem, "")
    profile = _DM_WEEKLY_PROFILE.get(dm_el) or _DM_WEEKLY_PROFILE["thổ"]

    phu_uc = route_phu_uc({"pillars": pillars})
    ky_els = {str(x).strip().lower() for x in (phu_uc.ky_than_elements or [])}

    if start_date:
        start = datetime.strptime(start_date, "%Y-%m-%d")
    else:
        today_vn = datetime.now(_VN_TZ)
        start = datetime(today_vn.year, today_vn.month, today_vn.day)

    days = []
    for i in range(7):
        d = start + timedelta(days=i)
        can, chi = _compute_day_pillar(d.year, d.month, d.day)
        chi_el = CHI_ELEMENT.get(chi, "")
        level, relation = _level_relation(chi_el, dm_el)
        info = NGAY_CHI_TANG_PHU.get(chi, {})

        bai_sang, bai_toi = profile["codes"].get(level, ("260", "3820"))
        thuc_an = list(profile["foods"].get(chi_el, ["Ăn cân đối ngũ vị"]))
        van_dong = profile["move"].get(level, "Đi bộ vừa phải 15–20 phút")

        notes = []
        if level == "🔴":
            notes.append(profile["ap_reminder"])
        elif chi in ("Tý", "Sửu"):
            notes.append(f"🌙 Giờ {info.get('gio_vuong', '23h-3h')} hợp nghỉ sâu; tắt màn hình sớm.")
        if chi_el in ky_els:
            notes.append(profile["ky_tag"])
        reminder = " ".join(notes)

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
            mood=f"{info.get('mood', '')} ({_EL_NAME.get(dm_el, dm_el)} gặp {_EL_NAME.get(chi_el, chi_el)})",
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
    dm_lbl = _EL_NAME.get(dm_el, dm_el)
    summary = (
        f"7 ngày hành {dm_lbl} ({dm_stem}) từ {start.strftime('%Y-%m-%d')}: "
        f"{green} ngày 🟢 (nền vững) + {yellow} ngày 🟡 (xả sức) + "
        f"{orange} ngày 🟠 (điều phối) + {red} ngày 🔴 (chậm nhịp)."
    )

    return WeeklyPlannerResult(
        start_date=start.strftime("%Y-%m-%d"),
        day_master=dm_stem,
        day_master_element=dm_el,
        days=days,
        summary=summary,
        iron_rule=(
            "🪷 Nguyên tắc đọc đồng dạng: lịch là khung gợi ý tham khảo, không ép buộc "
            "và không thay thế tư vấn y khoa — chọn nhịp phù hợp thực tế mỗi ngày."
        ),
    )


def render_weekly_markdown(result: WeeklyPlannerResult) -> str:
    """Render markdown lịch 7 ngày hoàn toàn tiếng Việt."""
    lines = [
        f"# 📅 Lịch Dưỡng Sinh 7 Ngày — bắt đầu {result.start_date}\n",
        f"**Bản mệnh (can ngày):** {result.day_master} ({result.day_master_element})\n",
        f"{result.summary}\n",
        "---\n",
    ]
    for d in result.days:
        lines.append(f"## {d['level']} Ngày {d['day_index']} — {d['weekday_vn']} {d['date_str']}")
        lines.append(f"**{d['can_chi']}** ({d['chi_element']}) — {d['relation_to_dm']}")
        lines.append(f"- ⏰ **Giờ vượng:** {d['gio_vuong']} → tạng **{d['tang_dac_biet']}**")
        lines.append(f"- 🎭 **Nhịp tinh thần:** {d['mood']}")
        lines.append(f"- 🌅 **Bài tham khảo sáng:** `{d['bai_niem_sang']}`")
        lines.append(f"- 🌙 **Bài tham khảo tối:** `{d['bai_niem_toi']}`")
        lines.append(f"- 🍵 **Thực phẩm dưỡng:** {' · '.join(d['thuc_an_dac_biet'])}")
        lines.append(f"- 🚶 **Vận động:** {d['van_dong']}")
        if d["reminder"]:
            lines.append(f"- {d['reminder']}")
        lines.append("")
    lines.append(f"\n---\n{result.iron_rule}")
    return "\n".join(lines)
