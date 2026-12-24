"""Tests for core/chronos.py.

Note: This module has known simplifications compared to strict tradition:
- Year pillar changes at the exact moment of Lập xuân, month pillar at the exact
  moment of the twelve 節 (see the "giờ giao tiết" section at the end).

Day-pillar absolute calibration is a known issue (TODO: cross-check vs
Hồ Ngọc Đức published almanac). Tests here verify determinism + format
consistency rather than absolute values.
"""

from __future__ import annotations

import random
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from core.chronos import (
    BRANCHES,
    SOLAR_TERMS,
    STEMS,
    calculate_chronos_state,
    estimate_moon_phase,
    sexagenary_name,
)


def test_sexagenary_name_format() -> None:
    name = sexagenary_name(0)
    assert name == "Giáp Tý"
    assert sexagenary_name(59) == "Quý Hợi"
    # Index wraps modulo 60.
    assert sexagenary_name(60) == sexagenary_name(0)


def test_sexagenary_name_all_60_unique() -> None:
    seen = {sexagenary_name(i) for i in range(60)}
    assert len(seen) == 60


@pytest.mark.parametrize("year,expected", [
    (1984, "Giáp Tý"),    # Canonical start of 60-year cycle.
    (2024, "Giáp Thìn"),  # Year of the Dragon, Tết Feb 10 2024.
    (2025, "Ất Tỵ"),      # Year of the Snake.
    (2026, "Bính Ngọ"),   # Year of the Horse.
])
def test_year_pillar_after_tet(year: int, expected: str) -> None:
    """Spot-check year pillar at Mar 15 (well after Tết) of the given year."""
    state = calculate_chronos_state(f"{year}-03-15T12:00:00", "Asia/Ho_Chi_Minh")
    assert state.ganzhi.year == expected


def test_ganzhi_format_validity() -> None:
    state = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    pattern = re.compile(rf"^({'|'.join(STEMS)}) ({'|'.join(BRANCHES)})$")
    for pillar in (state.ganzhi.year, state.ganzhi.month, state.ganzhi.day, state.ganzhi.hour):
        assert pattern.match(pillar), f"Invalid pillar format: {pillar}"


@pytest.mark.parametrize("hour,expected_branch", [
    (23, "Tý"),
    (0, "Tý"),
    (1, "Sửu"),
    (3, "Dần"),
    (5, "Mão"),
    (11, "Ngọ"),
    (13, "Mùi"),
    (21, "Hợi"),
])
def test_hour_branch_mapping(hour: int, expected_branch: str) -> None:
    """Hour branches: Tý=23-1, Sửu=1-3, Dần=3-5, Mão=5-7, ..."""
    state = calculate_chronos_state(f"2026-05-10T{hour:02d}:00:00", "Asia/Ho_Chi_Minh")
    assert state.ganzhi.hour.split()[1] == expected_branch


def test_determinism_same_input_same_output() -> None:
    a = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    b = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    assert a.model_dump() == b.model_dump()


def test_solar_term_at_vernal_equinox_is_xuan_phan() -> None:
    """Around Mar 20-21, solar longitude ~0° → tiết Xuân phân."""
    state = calculate_chronos_state("2026-03-21T12:00:00", "Asia/Ho_Chi_Minh")
    assert state.solar_term.name_vi in ("Xuân phân", "Kinh trập"), \
        f"Expected Xuân phân near vernal equinox, got {state.solar_term.name_vi}"


def test_solar_term_id_in_valid_range() -> None:
    state = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    assert 1 <= state.solar_term.id <= 24
    assert state.solar_term.name_vi in SOLAR_TERMS


def test_solar_longitude_in_valid_range() -> None:
    state = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    assert 0 <= state.solar_term.solar_longitude < 360


def test_almanac_lunar_date_format() -> None:
    state = calculate_chronos_state("2024-02-10T12:00:00", "Asia/Ho_Chi_Minh")
    # 2024-02-10 = Tết Giáp Thìn = lunar 01/01/2024.
    assert state.almanac.lunar_date == "01/01/2024"
    assert state.almanac.lunar_is_leap_month is False


def test_almanac_weekday_correct() -> None:
    # 2024-02-10 was a Saturday.
    state = calculate_chronos_state("2024-02-10T12:00:00", "Asia/Ho_Chi_Minh")
    assert state.almanac.weekday_vi == "Thứ Bảy"


def test_almanac_truc_in_valid_set() -> None:
    valid_truc = {"Kiến", "Trừ", "Mãn", "Bình", "Định", "Chấp", "Phá", "Nguy", "Thành", "Thu", "Khai", "Bế"}
    state = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    assert state.almanac.truc_of_day in valid_truc


def test_moon_phase_illumination_in_range() -> None:
    state = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    assert 0 <= state.moon_phase.illumination <= 1
    assert 0 <= state.moon_phase.phase_norm <= 1


def test_moon_phase_at_known_full_moon() -> None:
    """Jan 25 2024 was a full moon. Allow neighboring phase names too (1-day window)."""
    from datetime import datetime, timezone

    full_moon_dt = datetime(2024, 1, 25, 17, 54, tzinfo=timezone.utc)
    phase = estimate_moon_phase(full_moon_dt)
    assert phase.name in ("full_moon", "waxing_gibbous", "waning_gibbous"), \
        f"Expected full-moon family near 2024-01-25, got {phase.name}"
    assert phase.illumination > 0.9


def test_cycle_60_idx_in_range() -> None:
    state = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    assert 0 <= state.cycle_60_idx < 60


def test_local_datetime_preserves_timezone() -> None:
    state = calculate_chronos_state("2026-05-10T12:00:00", "Asia/Ho_Chi_Minh")
    assert "+07:00" in state.local_datetime or state.local_datetime.endswith("+07:00")


# --- Trụ năm, trụ tháng đổi đúng giờ giao tiết -------------------------------------------
#
# «Nếu sinh vào đúng ngày giao tiết thì phải tra xem giao tiết lúc mấy giờ để lấy trụ tháng cho
# chính xác.» (Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 41; ví dụ làm trọn ở tr. 268–269)

VN = ZoneInfo("Asia/Ho_Chi_Minh")


def _tru(luc: str) -> tuple[str, str, str]:
    """Trụ năm, tháng, ngày của một giờ đồng hồ Bắc Kinh, vì ví dụ của sách theo lịch Trung Quốc."""
    g = calculate_chronos_state(luc, "Asia/Shanghai").ganzhi
    return g.year, g.month, g.day


@pytest.mark.parametrize("truoc,sau,tru_truoc,tru_sau", [
    # tr. 268, ví dụ 1. Sách giả thiết lập xuân lúc 3h30; lịch thật là 22h42, nên lấy giờ hai bên mốc thật.
    ("1988-02-04T22:30:00", "1988-02-04T22:50:00",
     ("Đinh Mão", "Quý Sửu", "Kỷ Sửu"), ("Mậu Thìn", "Giáp Dần", "Kỷ Sửu")),
    # tr. 268, ví dụ 2. Sách in tháng "tân hợi"; tháng chạp là tháng Sửu, đúng phép là Tân Sửu.
    ("1987-02-04T16:45:00", "1987-02-04T16:55:00",
     ("Bính Dần", "Tân Sửu", "Giáp Thân"), ("Đinh Mão", "Nhâm Dần", "Giáp Thân")),
    # tr. 269, lập thu. Lịch Trung Quốc năm ấy dùng giờ mùa hè: 9h29 giờ chuẩn là 10h29 đồng hồ.
    ("1987-08-08T10:20:00", "1987-08-08T10:40:00",
     ("Đinh Mão", "Đinh Mùi", "Kỷ Sửu"), ("Đinh Mão", "Mậu Thân", "Kỷ Sửu")),
])
def test_vi_du_cua_sach_truoc_va_sau_gio_giao_tiet(truoc, sau, tru_truoc, tru_sau) -> None:
    assert _tru(truoc) == tru_truoc
    assert _tru(sau) == tru_sau


def _tru_theo_mat_troi(luc: datetime) -> tuple[str, str]:
    """Trụ năm, trụ tháng tính lại từ kinh độ Mặt trời của bảng JPL, không dùng thư viện lịch."""
    from engine.sky import _ecliptic_longitude, _load_ephemeris

    eph, ts = _load_ephemeris()
    kinh_do, _ = _ecliptic_longitude(eph, "sun", ts.from_datetime(luc.astimezone(timezone.utc)))
    thang = int(((kinh_do - 315) % 360) // 30)              # Lập xuân ở 315°; 0 là tháng Dần
    nam = luc.year - (luc.month <= 2 and thang >= 10)       # trước Lập xuân còn thuộc năm cũ
    can = (nam - 4) % 10
    can_dan = (can % 5) * 2 + 2                             # ngũ hổ độn
    return (
        f"{STEMS[can]} {BRANCHES[(nam - 4) % 12]}",
        f"{STEMS[(can_dan + thang) % 10]} {BRANCHES[(thang + 2) % 12]}",
    )


def _tru_nam_thang(luc: datetime) -> tuple[str, str]:
    # Gửi kèm độ lệch múi giờ: 1943–1975 giờ đồng hồ trần thì chưa đủ để biết là lúc nào (ADR-0040)
    g = calculate_chronos_state(luc.isoformat(), "Asia/Ho_Chi_Minh").ganzhi
    return g.year, g.month


def test_tru_nam_thang_khop_mat_troi_that_o_thoi_diem_ngau_nhien() -> None:
    rng = random.Random(24)
    for _ in range(300):
        luc = datetime(1940, 1, 1, tzinfo=VN) + timedelta(minutes=rng.randrange(100 * 365 * 1440))
        assert _tru_nam_thang(luc) == _tru_theo_mat_troi(luc), luc


def test_tru_nam_thang_khop_mat_troi_that_sat_gio_giao_tiet() -> None:
    from core.tiet_khi import tiet_khi_trong_nam

    for nam in (1955, 1988, 2000, 2026):
        for so, moc in tiet_khi_trong_nam(nam):
            if so % 2:
                for phut in (-600, -5, 5, 600):
                    luc = (moc + timedelta(minutes=phut)).astimezone(VN)
                    assert _tru_nam_thang(luc) == _tru_theo_mat_troi(luc), luc


def test_gio_mat_troi_that_khong_doi_moc_giao_tiet() -> None:
    """Dời giờ theo kinh độ nơi sinh chỉ đụng trụ ngày, trụ giờ. Giao tiết là một lúc chung cho cả Trái đất."""
    from engine.bat_tu.cast import cast_bat_tu

    for luc in ("1988-02-04T21:35:00", "1988-02-04T21:50:00"):   # lập xuân 21h42 giờ Việt Nam
        thuong = cast_bat_tu(birth_datetime_local=luc)["tu_tru"]["ganzhi_raw"]
        for kinh_do in (102.0, 109.5):
            doi = cast_bat_tu(birth_datetime_local=luc, birth_longitude=kinh_do)["tu_tru"]["ganzhi_raw"]
            assert (doi["year"], doi["month"]) == (thuong["year"], thuong["month"]), (luc, kinh_do)


def test_mot_ngay_chi_co_mot_truc_ke_ca_ngay_giao_tiet() -> None:
    from core.tiet_khi import tiet_khi_trong_nam

    for so, moc in tiet_khi_trong_nam(2026):
        ngay = moc.astimezone(VN).date()
        truc = {
            calculate_chronos_state(f"{ngay}T{gio:02d}:30:00", "Asia/Ho_Chi_Minh").almanac.truc_of_day
            for gio in range(23)
        }
        assert len(truc) == 1, (ngay, truc)


def test_khong_con_cho_nao_lay_tru_thang_theo_ca_ngay() -> None:
    """Vá một hàm chưa phải vá một lỗi (ADR-0009): quét mã tìm chỗ còn lấy can chi năm, tháng theo cả ngày."""
    goc = Path(__file__).resolve().parents[1]
    duoc_phep = {
        "core/chronos.py",                             # chỉ cho Trực của ngày
        "engine/yi_wiki/lich_conversion.py",           # nhãn can chi năm; Tử Vi không dùng (ADR-0009)
        "engine/ky_mon/vendored/kinqimen/config.py",   # mã ngoài của Kỳ Môn, xem ADR-0039
    }
    thay = {
        str(tep.relative_to(goc))
        for thu_muc in ("api", "core", "engine")
        for tep in (goc / thu_muc).rglob("*.py")
        if re.search(r"get(Year|Month)GZ", tep.read_text(encoding="utf-8"))
    }
    assert thay == duoc_phep
