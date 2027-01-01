# -*- coding: utf-8 -*-
"""Hồi quy bỏ mốc cứng 2026: 5 điểm chạy tự lấy năm hiện tại theo múi giờ / âm lịch."""

from datetime import datetime
from zoneinfo import ZoneInfo

from engine.dong_y.cau_noi_suc_khoe import _default_solar_year, cau_noi_suc_khoe, mat_bat_tu
from engine.phong_thuy import analyze_duong_trach
from engine.yi_wiki.tam_nguyen_cuu_van import build_context


def test_runtime_defaults_not_hardcoded_2026() -> None:
    expected_vn_year = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).year
    assert expected_vn_year >= 2027
    assert _default_solar_year("Asia/Ho_Chi_Minh") == expected_vn_year
    assert _default_solar_year("Invalid/Zone_Fallback") == expected_vn_year

    bt = mat_bat_tu("1990-05-17T08:30", gender="nam", timezone="Asia/Ho_Chi_Minh")
    assert bt["year"] == expected_vn_year

    cn = cau_noi_suc_khoe(birth_datetime_local="1990-05-17T08:30", gender="nam", timezone="Asia/Ho_Chi_Minh")
    assert cn["hai_mat"]["bat_tu_KHI_NAO"]["year"] == expected_vn_year

    pt = analyze_duong_trach(180.0, year_or_birth=1990, gender="nam")
    assert pt["phi_tinh"]["year"] == expected_vn_year

    ctx = build_context()
    assert f"Năm {expected_vn_year} = Cung" in ctx
