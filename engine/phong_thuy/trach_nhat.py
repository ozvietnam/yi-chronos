"""Trạch Nhật — *Hiệp Kỷ Biện Phương Thư* & *Ngọc Hạp Ký* (PUBLIC-DOMAIN).

Tính xác định hoàn toàn trên lịch thiên văn `sxtwl` (`core.tiet_khi` + `core.chronos._lunar_via_sxtwl`
+ `core.doi_gio` theo `ADR-0040`):
- **12 Kiến Trừ (`Trực`):** `Kiến, Trừ, Mãn, Bình, Định, Chấp, Phá, Nguy, Thành, Thu, Khai, Bế`.
- **12 Thần Hoàng Đạo / Hắc Đạo:** Thanh Long, Minh Đường, Thiên Hình, Chu Tước, Kim Quỹ, Thiên Đức...
- **28 Nhị Thập Bát Tú:** neo đối chiếu chéo hai nguồn lịch `2024-02-10 = Đê Thổ Lạc` và `2026-01-01 = Tỉnh Mộc Hãn`.
- **Hung Nhật & Tỷ Lệ Nền (`Base Rate`):** minh bạch hóa tần suất `Tam Nương` + `Nguyệt Kỵ` = `9/30 = 30%` mỗi tháng!
"""
from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo

from core import doi_gio
from core.chronos import _lunar_via_sxtwl, gio_lap_la
from core.doi_gio import gio_chuan
from core.tiet_khi import tiet_khi_hien_tai

_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

STEMS: tuple[str, ...] = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES: tuple[str, ...] = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")

# 12 Kiến Trừ (Trực) — nguồn Ngọc Hạp Ký / Hiệp Kỷ Biện Phương Thư (PUBLIC-DOMAIN)
KIEN_TRU_12: tuple[dict[str, str], ...] = (
    {"ten": "Kiến", "loai": "binh", "hop": "Khởi động nhẹ, xuất hành, lập kế hoạch", "tranh": "Đào móng lớn"},
    {"ten": "Trừ", "loai": "cat", "hop": "Dọn dẹp, chữa bệnh, gỡ bỏ cái cũ/hỏng", "tranh": "Cưới hỏi lớn"},
    {"ten": "Mãn", "loai": "cat", "hop": "Bổ sung kho, khai trương nhỏ, cảm tạ", "tranh": "Kiện tụng"},
    {"ten": "Bình", "loai": "binh", "hop": "Công việc thường ngày, sửa đường, cân bằng", "tranh": "Quyết định mạo hiểm"},
    {"ten": "Định", "loai": "cat", "hop": "Ký kết ổn định, nhập học, sắp xếp nhân sự", "tranh": "Di chuyển xa gấp"},
    {"ten": "Chấp", "loai": "binh", "hop": "Giữ nguyên tắc, kiểm kê, rà soát quy trình", "tranh": "Mở rộng đột biến"},
    {"ten": "Phá", "loai": "luu_y", "hop": "Tháo dỡ nhà cũ, chữa trị dứt điểm, kết thúc việc cũ", "tranh": "Khởi sự cầu bền"},
    {"ten": "Nguy", "loai": "luu_y", "hop": "An vị giường, cẩn trọng cao độ, kiểm an toàn", "tranh": "Leo cao, đi sông biển"},
    {"ten": "Thành", "loai": "cat", "hop": "Hoàn tất giao dịch, khai trương, cưới hỏi", "tranh": "Tranh chấp"},
    {"ten": "Thu", "loai": "cat", "hop": "Thu hoạch, chốt sổ, nghiệm thu", "tranh": "Tang lễ"},
    {"ten": "Khai", "loai": "cat", "hop": "Mở đầu dự án, động thổ, đi xa", "tranh": "Đóng kín / an táng"},
    {"ten": "Bế", "loai": "luu_y", "hop": "Nghỉ ngơi, đắp đê, lưu trữ đóng gói", "tranh": "Khởi công / mở cửa hàng"},
)

# 12 Thần Hoàng Đạo / Hắc Đạo
HOANG_HAC_12: tuple[tuple[str, bool], ...] = (
    ("Thanh Long", True),
    ("Minh Đường", True),
    ("Thiên Hình", False),
    ("Chu Tước", False),
    ("Kim Quỹ", True),
    ("Thiên Đức", True),
    ("Bạch Hổ", False),
    ("Ngọc Đường", True),
    ("Thiên Lao", False),
    ("Huyền Vũ", False),
    ("Tư Mệnh", True),
    ("Câu Trận", False),
)
# Chi khởi Thanh Long theo tháng tiết khí (tháng Dần=2 → Tý=0; cặp tháng lục hợp đồng khởi)
_THANH_LONG_START_BY_MONTH_BRANCH: dict[int, int] = {
    2: 0, 8: 0,    # Dần, Thân → Tý
    3: 2, 9: 2,    # Mão, Dậu → Dần
    4: 4, 10: 4,   # Thìn, Tuất → Thìn
    5: 6, 11: 6,   # Tỵ, Hợi → Ngọ
    6: 8, 0: 8,    # Ngọ, Tý → Thân
    7: 10, 1: 10,  # Mùi, Sửu → Tuất
}

# 28 Nhị Thập Bát Tú (chuẩn Đông phương → Bắc → Tây → Nam)
# Đã đối chiếu chéo: 2024-02-10 = Đê (idx 2, 氐土貉 Đê Thổ Lạc), 2026-01-01 = Tỉnh (idx 21, 井木犴 Tỉnh Mộc Hãn).
NHI_THAP_BAT_TU_28: tuple[tuple[str, str, str], ...] = (
    ("Giác", "Mộc Giao", "cat"),
    ("Cang", "Kim Long", "luu_y"),
    ("Đê", "Thổ Lạc", "luu_y"),
    ("Phòng", "Nhật Thố", "cat"),
    ("Tâm", "Nguyệt Hồ", "luu_y"),
    ("Vĩ", "Hỏa Hổ", "cat"),
    ("Cơ", "Thủy Báo", "cat"),
    ("Đẩu", "Mộc Giải", "cat"),
    ("Ngưu", "Kim Ngưu", "luu_y"),
    ("Nữ", "Thổ Bức", "luu_y"),
    ("Hư", "Nhật Thử", "luu_y"),
    ("Nguy", "Nguyệt Yến", "luu_y"),
    ("Thất", "Hỏa Trư", "cat"),
    ("Bích", "Thủy Du", "cat"),
    ("Khuê", "Mộc Lang", "luu_y"),
    ("Lâu", "Kim Cẩu", "cat"),
    ("Vị", "Thổ Trĩ", "cat"),
    ("Mão", "Nhật Kê", "luu_y"),
    ("Tất", "Nguyệt Ô", "cat"),
    ("Chủy", "Hỏa Hầu", "luu_y"),
    ("Sâm", "Thủy Viên", "cat"),
    ("Tỉnh", "Mộc Hãn", "cat"),
    ("Quỷ", "Kim Dương", "luu_y"),
    ("Liễu", "Thổ Chương", "luu_y"),
    ("Tinh", "Nhật Mã", "luu_y"),
    ("Trương", "Nguyệt Lộc", "cat"),
    ("Dực", "Hỏa Xà", "luu_y"),
    ("Chẩn", "Thủy Dẫn", "cat"),
)
_TU_ANCHOR_DATE = date(2024, 2, 10)
_TU_ANCHOR_INDEX = 2  # Đê Thổ Lạc

# Tam Nương, Nguyệt Kỵ, Dương Công Kỵ Nhật (theo tháng âm 1..12)
TAM_NUONG_DAYS: frozenset[int] = frozenset({3, 7, 13, 18, 22, 27})
NGUYET_KY_DAYS: frozenset[int] = frozenset({5, 14, 23})
DUONG_CONG_KY_BY_LUNAR_MONTH: dict[int, tuple[int, ...]] = {
    1: (13,), 2: (11,), 3: (9,), 4: (7,), 5: (5,), 6: (3,),
    7: (1, 29), 8: (27,), 9: (25,), 10: (23,), 11: (21,), 12: (19,),
}

# Tên 24 tiết khí theo chỉ số 0-based/1-based của `core.tiet_khi` (0=Đông Chí, 1=Tiểu Hàn, 3=Lập Xuân, ..., 23=Đại Tuyết).
_TIET_KHI_NAME_BY_SO: dict[int, str] = {
    0: "Đông Chí", 1: "Tiểu Hàn", 2: "Đại Hàn", 3: "Lập Xuân", 4: "Vũ Thủy",
    5: "Kinh Trập", 6: "Xuân Phân", 7: "Thanh Minh", 8: "Cốc Vũ",
    9: "Lập Hạ", 10: "Tiểu Mãn", 11: "Mang Chủng", 12: "Hạ Chí",
    13: "Tiểu Thử", 14: "Đại Thử", 15: "Lập Thu", 16: "Xử Thử",
    17: "Bạch Lộ", 18: "Thu Phân", 19: "Hàn Lộ", 20: "Sương Giáng",
    21: "Lập Đông", 22: "Tiểu Tuyết", 23: "Đại Tuyết",
}


def _day_sexagenary(d: date) -> tuple[int, int]:
    """Can Chi ngày chuẩn lịch Gregory (neo đã kiểm chứng: 2024-02-10 = Giáp Thìn)."""
    anchor = date(2024, 2, 10)  # Giáp Thìn: stem=0, branch=4
    delta = (d - anchor).days
    return (delta % 10), ((4 + delta) % 12)


def _parse_iso_date(val: str | date) -> date:
    if isinstance(val, date):
        return val
    if not isinstance(val, str) or not _ISO_DATE_RE.fullmatch(val):
        raise ValueError(f"Ngày phải có đúng định dạng YYYY-MM-DD: {val!r}")
    return date.fromisoformat(val)


def _solar_month_branch_idx(d: date, timezone: str = "Asia/Ho_Chi_Minh") -> tuple[int, str, str, int]:
    """Trả `(branch_idx_tháng, tiết_khởi_tháng, tiết_khí_gần_nhất, solar_month_index_1_12)` thống nhất `core.chronos`.

    - `tiết_khởi_tháng`: 12 Tiết lẻ chuyển tháng (từ `core.chronos._chi_thang_cua_ngay_lich`, ngày giao tiết
      đầu tháng thuộc tháng mới trọn ngày).
    - `tiết_khí_gần_nhất`: cả 24 Tiết + Trung khí (qua `core.tiet_khi.tiet_khi_hien_tai`), vd sau Đông Chí
      21/12 trả đúng `"Đông Chí"`.
    """
    from core.chronos import _chi_thang_cua_ngay_lich

    dt_noon = datetime(d.year, d.month, d.day, 12, 0, 0)
    tz = ZoneInfo(doi_gio.mui_dung(dt_noon, timezone))
    month_branch_idx = int(_chi_thang_cua_ngay_lich(dt_noon, early_zi=False))
    solar_month_idx = ((month_branch_idx - 2) % 12) + 1  # 1=Dần (Lập Xuân) .. 12=Sửu (Tiểu Hàn)
    so_tiet_start = ((month_branch_idx - 2) % 12 * 2 + 3) % 24
    so_latest, _ = tiet_khi_hien_tai(datetime(d.year, d.month, d.day, 23, 59, 59, tzinfo=tz))
    return (
        month_branch_idx,
        _TIET_KHI_NAME_BY_SO[so_tiet_start],
        _TIET_KHI_NAME_BY_SO[so_latest % 24],
        solar_month_idx,
    )


def _nhi_thap_bat_tu(d: date) -> dict[str, str]:
    idx = (_TU_ANCHOR_INDEX + (d - _TU_ANCHOR_DATE).days) % 28
    ten, dong_vat, loai = NHI_THAP_BAT_TU_28[idx]
    return {"index": str(idx), "ten": ten, "ten_day_du": f"{ten} {dong_vat}", "loai": loai}


def analyze_trach_nhat_day(
    target_date: str | date,
    *,
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_year: int | None = None,
) -> dict[str, Any]:
    """Phân tích đầy đủ 1 ngày theo *Hiệp Kỷ Biện Phương Thư* & lịch thiên văn `sxtwl` (`core.tiet_khi`)."""
    ZoneInfo(doi_gio.mui_hien_tai(timezone))
    d = _parse_iso_date(target_date)
    dt_noon_iso = f"{d.isoformat()}T12:00:00"
    chuan = gio_chuan(dt_noon_iso, timezone)
    dt_lap_la = gio_lap_la(chuan, timezone)
    from core.tiet_khi import nam_lap_xuan

    lunar_day, lunar_month, lunar_year, is_leap = _lunar_via_sxtwl(dt_lap_la)
    solar_year = nam_lap_xuan(dt_lap_la)

    day_stem_i, day_branch_i = _day_sexagenary(d)
    month_branch_i, month_start_tiet, latest_tiet, solar_month_idx = _solar_month_branch_idx(d, timezone)
    year_stem_i, year_branch_i = (lunar_year - 4) % 10, (lunar_year - 4) % 12
    solar_yr_stem_i, solar_yr_branch_i = (solar_year - 4) % 10, (solar_year - 4) % 12

    # 12 Kiến Trừ
    truc_idx = (day_branch_i - month_branch_i) % 12
    truc = KIEN_TRU_12[truc_idx]

    # 12 Thần Hoàng Đạo / Hắc Đạo
    tl_start = _THANH_LONG_START_BY_MONTH_BRANCH[month_branch_i]
    hh_name, is_hoang_dao = HOANG_HAC_12[(day_branch_i - tl_start) % 12]

    # 28 Nhị Thập Bát Tú
    tu = _nhi_thap_bat_tu(d)

    # Nhãn kỵ truyền thống (ghi minh bạch tỷ lệ nền)
    flags_ky: list[str] = []
    if day_branch_i == (month_branch_i + 6) % 12:
        flags_ky.append("Nguyệt Phá")
    if lunar_day in TAM_NUONG_DAYS:
        flags_ky.append("Tam Nương")
    if lunar_day in NGUYET_KY_DAYS:
        flags_ky.append("Nguyệt Kỵ")
    if lunar_day in DUONG_CONG_KY_BY_LUNAR_MONTH.get(lunar_month, ()):
        flags_ky.append("Dương Công Kỵ Nhật")

    clash_note = None
    if birth_year is not None:
        ys_owner = (birth_year - 4) % 10
        yb_owner = (birth_year - 4) % 12
        is_chi_xung = day_branch_i == (yb_owner + 6) % 12
        is_can_khac = (day_stem_i - ys_owner) % 10 in (4, 6)
        if is_chi_xung and is_can_khac:
            clash_note = {"loai": "thien_khac_dia_xung", "ghi_chu": f"Can chi ngày khắc xung năm sinh {birth_year}."}
        elif is_chi_xung:
            clash_note = {"loai": "luc_xung_chi", "ghi_chu": f"Chi ngày ({BRANCHES[day_branch_i]}) lục xung chi năm {BRANCHES[yb_owner]}."}
        else:
            clash_note = {"loai": "binh_hoa", "ghi_chu": f"Không xung chi năm sinh {birth_year} ({STEMS[ys_owner]} {BRANCHES[yb_owner]})."}

    # Xếp loại tham khảo nhẹ nhàng (không hù dọa)
    score = 0
    score += 1 if is_hoang_dao else -1
    score += 1 if truc["loai"] == "cat" else (-1 if truc["loai"] == "luu_y" else 0)
    score += 1 if tu["loai"] == "cat" else -1
    score -= len(flags_ky)
    if score >= 2 and not flags_ky:
        summary = "Thuận lợi (tham khảo)"
    elif flags_ky:
        summary = "Nên cân nhắc / ưu tiên việc gọn nhẹ"
    else:
        summary = "Bình hòa"

    return {
        "date": d.isoformat(),
        "weekday": d.weekday(),  # 0=Mon .. 6=Sun
        "lunar": {
            "day": lunar_day,
            "month": lunar_month,
            "year": lunar_year,
            "is_leap": is_leap,
            "label": f"{lunar_day:02d}/{lunar_month:02d}" + (" (nhuận)" if is_leap else ""),
        },
        "can_chi": {
            "day": f"{STEMS[day_stem_i]} {BRANCHES[day_branch_i]}",
            "year": f"{STEMS[solar_yr_stem_i]} {BRANCHES[solar_yr_branch_i]}",
            "year_lunar": f"{STEMS[year_stem_i]} {BRANCHES[year_branch_i]}",
        },
        "tiet_khi": {
            "latest": latest_tiet,
            "month_start_tiet": month_start_tiet,
            "solar_month_index": solar_month_idx,
            "month_branch": BRANCHES[month_branch_i],
        },
        "truc": {"index": truc_idx, **truc},
        "hoang_hac": {"ten": hh_name, "is_hoang_dao": is_hoang_dao, "loai": "Hoàng Đạo" if is_hoang_dao else "Hắc Đạo"},
        "nhi_thap_bat_tu": tu,
        "flags_ky": flags_ky,
        "owner_compatibility": clash_note,
        "summary_score": score,
        "summary_label": summary,
        "base_rate_note": (
            "Riêng Tam Nương (6 ngày) + Nguyệt Kỵ (3 ngày) đã chiếm 9/30 ≈ 30% mọi tháng âm; "
            "lịch Hoàng Đạo / Hắc Đạo luôn đúng 50/50. Chỉ dùng để tham khảo nhịp công việc (TIER_C)."
        ),
    }


def scan_trach_nhat_range(
    start_date: str | date,
    days: int = 14,
    *,
    timezone: str = "Asia/Ho_Chi_Minh",
    birth_year: int | None = None,
) -> dict[str, Any]:
    """Quét dải `1..60` ngày để hiển thị bảng lịch Trạch Nhật trên web."""
    ZoneInfo(doi_gio.mui_hien_tai(timezone))
    d0 = _parse_iso_date(start_date)
    n = max(1, min(int(days), 60))
    items = [analyze_trach_nhat_day(d0 + timedelta(days=i), timezone=timezone, birth_year=birth_year) for i in range(n)]
    hoang_count = sum(1 for it in items if it["hoang_hac"]["is_hoang_dao"])
    ky_count = sum(1 for it in items if it["flags_ky"])
    return {
        "start_date": d0.isoformat(),
        "days": n,
        "hoang_dao_count": hoang_count,
        "flagged_ky_count": ky_count,
        "hoang_dao_rate": round(hoang_count / n, 4),
        "flagged_ky_rate": round(ky_count / n, 4),
        "items": items,
        "epistemic_note": (
            "Nguồn PUBLIC-DOMAIN: Hiệp Kỷ Biện Phương Thư & Ngọc Hạp Ký trên nền lịch thiên văn sxtwl (core.tiet_khi). "
            "Không dùng để phán định tốt/xấu tuyệt đối hay thay thế quyết định thực tế (Iron Rule #4/#6/#8)."
        ),
    }
