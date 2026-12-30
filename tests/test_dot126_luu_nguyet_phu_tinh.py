"""Hồi quy Đợt 126: luu_nguyet_rhythm phải an đủ 4 phụ tinh hóa được (0/240 ô mất cung đích)."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from engine.tu_vi.an_sao import (
    BRANCHES_TVI,
    hour_index_from_branch,
    huu_bat,
    ta_phu,
    van_khuc,
    van_xuong,
)
from engine.tu_vi.from_birth import thang_an_sao
from engine.tu_vi.luu_nguyet import _PHU_TINH, luu_nguyet_rhythm
from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

VN = timezone(timedelta(hours=7))
SYNTH = datetime(1990, 5, 15, 10, 0, tzinfo=VN)
LAT, LON = 21.03, 105.85


def test_luu_nguyet_maps_all_four_aux_stars_over_5_year_cycle() -> None:
    out = luu_nguyet_rhythm(SYNTH, LAT, LON, 2024, 2028)
    lun = solar_to_lunar(SolarDateTime(SYNTH.year, SYNTH.month, SYNTH.day, SYNTH.hour, SYNTH.minute))
    m_star = thang_an_sao(lun.lunar_month, lun.lunar_day, lun.is_leap_month)
    h_idx = hour_index_from_branch(lun.hour_chi)
    expected_aux = {
        "Tả Phù": BRANCHES_TVI[ta_phu(m_star)],
        "Hữu Bật": BRANCHES_TVI[huu_bat(m_star)],
        "Văn Xương": BRANCHES_TVI[van_xuong(h_idx)],
        "Văn Khúc": BRANCHES_TVI[van_khuc(h_idx)],
    }

    total_slots = 0
    aux_slots = 0
    for yr in out["years"]:
        for m in yr["months"]:
            for info in m["hoa"].values():
                total_slots += 1
                assert info["branch"] is not None, f"Mất branch ở {yr['year']} T{m['month']}: {info}"
                assert info["palace"] != "(phụ tinh)", f"Còn rơi phụ tinh ở {yr['year']} T{m['month']}: {info}"
                assert info["palace"] in out["palace_to_branch"]
                assert out["palace_to_branch"][info["palace"]] == info["branch"]
                if info["star"] in _PHU_TINH:
                    aux_slots += 1
                    assert info["branch"] == expected_aux[info["star"]]

    assert total_slots == 240
    assert aux_slots == 36
