"""Gói Phong Thủy Dương Trạch & Trạch Nhật (`PUBLIC-DOMAIN`, 0-LLM).

Phân tách minh bạch 2 tầng tri thức:
- `TIER_A_DERIVABLE`: hình học 24 sơn, ma phương Lạc Thư tổng 15, nhóm XOR `Z_2^3` Bát Trạch,
  quỹ đạo Mặt Trời & gió mùa vật lý kiến trúc Việt Nam.
- `TIER_C_HERITAGE_CONSENSUS`: Huyền Không Phi Tinh, Du Niên Bát Trạch, lịch Trạch Nhật
  (*Hiệp Kỷ Biện Phương Thư* & *Ngọc Hạp Ký*).
"""
from __future__ import annotations

from typing import Any

from .bat_trach import du_nien_star, evaluate_bat_trach, verify_z2_cubed_group
from .la_ban_24_son import SON_24, la_ban_lookup, list_24_son, quai_from_azimuth
from .lac_thu_phi_tinh import (
    LO_THU_GRID,
    count_all_3x3_magic_squares,
    nguyet_tinh_center,
    nien_tinh_center,
    phi_tinh_chart,
    van_of_year,
    verify_lo_shu_properties,
)
from .trach_nhat import analyze_trach_nhat_day, scan_trach_nhat_range
from .vat_ly_kien_truc import analyze_building_physics, solar_noon_altitude

PARADIGM_GUARD = (
    "Đọc đồng dạng không gian & lịch truyền thống: tách bạch rõ "
    "vật lý kiến trúc đo được khỏi hệ quy ước Bát Trạch / Phi Tinh / Trạch Nhật truyền thống. "
    "Không hù dọa tai họa, không thay thế kỹ sư kiến trúc hay bác sĩ."
)


def analyze_duong_trach(
    facing_deg: float,
    *,
    year_or_birth: int | str = 1988,
    gender: str = "nam",
    survey_year: int | None = None,
    solar_month_index: int = 1,
    lat_deg: float = 21.03,
    lon_deg: float = 105.85,
    magnetic_declination_deg: float = 0.0,
    overhang_ratio: float = 0.45,
    trung_cung_mode: str = "classical",
) -> dict[str, Any]:
    """Phân tích tổng hợp 1 căn nhà: La bàn 24 sơn · Bát Trạch · Phi Tinh · Vật lý kiến trúc."""
    if survey_year is None:
        from datetime import datetime
        from zoneinfo import ZoneInfo

        survey_year = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).year
    la_ban = la_ban_lookup(facing_deg, magnetic_declination_deg=magnetic_declination_deg)
    true_deg = la_ban["true_north_deg"]
    bt = evaluate_bat_trach(year_or_birth, gender, true_deg, trung_cung_mode=trung_cung_mode)
    pt = phi_tinh_chart(survey_year, solar_month_index)
    physics = analyze_building_physics(true_deg, lat_deg=lat_deg, lon_deg=lon_deg, overhang_ratio=overhang_ratio)

    bt_cat = bt["du_nien"]["nhom"] == "cat"
    phys_good = physics["metrics"]["climate_score"] >= 60.0
    if bt_cat and phys_good:
        reconciliation = "ĐỒNG THUẬN TỐT — vừa hợp Bát Trạch truyền thống, vừa thuận nắng gió thực tế."
    elif bt_cat and not phys_good:
        reconciliation = (
            "LỆCH PHA — hợp Bát Trạch truyền thống nhưng bất lợi nắng/gió thực tế; "
            "ưu tiên giải pháp cách nhiệt, lam chắn nắng & thông gió cơ học."
        )
    elif (not bt_cat) and phys_good:
        reconciliation = (
            "LỆCH PHA — thuận khí hậu thực tế dù khác nhóm Bát Trạch truyền thống; "
            "giữ công năng thoáng sáng, dùng bố trí nội thất nhẹ nhàng thay vì đập phá."
        )
    else:
        reconciliation = (
            "CẦN CẢI THIỆN ĐA LỚP — cả vật lý khí hậu lẫn Bát Trạch đều chưa tối ưu; "
            "ưu tiên xử lý nhiệt, ánh sáng và đối lưu trước tiên."
        )

    return {
        "paradigm_guard": PARADIGM_GUARD,
        "reconciliation_tier_a_vs_c": reconciliation,
        "la_ban": la_ban,
        "bat_trach": bt,
        "phi_tinh": pt,
        "vat_ly_kien_truc": physics,
    }


__all__ = [
    "LO_THU_GRID",
    "PARADIGM_GUARD",
    "SON_24",
    "analyze_building_physics",
    "analyze_duong_trach",
    "analyze_trach_nhat_day",
    "count_all_3x3_magic_squares",
    "du_nien_star",
    "evaluate_bat_trach",
    "la_ban_lookup",
    "list_24_son",
    "nguyet_tinh_center",
    "nien_tinh_center",
    "phi_tinh_chart",
    "quai_from_azimuth",
    "scan_trach_nhat_range",
    "solar_noon_altitude",
    "van_of_year",
    "verify_lo_shu_properties",
    "verify_z2_cubed_group",
]
