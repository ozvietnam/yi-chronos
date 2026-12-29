"""Kiểm thử hồi quy Ca 299 (P1-03 `day_pillar_convention` & P2-03 `life_overview` tuổi ta / trích dẫn)."""
from __future__ import annotations

import pytest

from core.chronos import calculate_chronos_state
from engine.bat_tu import cast_bat_tu
from engine.yi_wiki.life_overview import generate_life_overview


def test_day_pillar_convention_early_vs_late_zi_1988():
    iso = "1988-06-05T23:30:00"
    bt_default = cast_bat_tu(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender="nam")
    bt_early = cast_bat_tu(
        birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender="nam", day_pillar_convention="early_zi"
    )
    bt_late = cast_bat_tu(
        birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender="nam", day_pillar_convention="late_zi"
    )
    bt_mid = cast_bat_tu(
        birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender="nam", day_pillar_convention="midnight"
    )

    assert bt_default["tu_tru"]["pillars"]["day"]["stem"] == "Nhâm"
    assert bt_early["tu_tru"]["pillars"]["day"]["stem"] == "Nhâm"
    assert bt_early["tu_tru"]["pillars"]["day"]["branch"] == "Thìn"
    assert bt_early["tu_tru"]["pillars"]["hour"]["stem"] == "Canh"
    assert bt_early["tu_tru"]["day_pillar_convention"] == "sxtwl_zao_zi"

    # Dạ Tý giữ trụ ngày cũ (Tân Mão) + giờ theo Ngũ Thử Độn của Tân (Mậu Tý)
    assert bt_late["tu_tru"]["pillars"]["day"]["stem"] == "Tân"
    assert bt_late["tu_tru"]["pillars"]["day"]["branch"] == "Mão"
    assert bt_late["tu_tru"]["pillars"]["hour"]["stem"] == "Mậu"
    assert bt_late["tu_tru"]["pillars"]["hour"]["branch"] == "Tý"
    assert bt_late["tu_tru"]["day_pillar_convention"] == "sxtwl_wan_zi"
    assert bt_mid["tu_tru"]["pillars"]["day"]["stem"] == "Tân"

    with pytest.raises(ValueError, match="day_pillar_convention"):
        calculate_chronos_state(iso, "Asia/Ho_Chi_Minh", day_pillar_convention="khong_hop_le")


def test_yi_zi_convention_env_read_dynamically(monkeypatch):
    iso = "1988-06-05T23:30:00"
    monkeypatch.setenv("YI_ZI_CONVENTION", "late")
    late = calculate_chronos_state(iso, "Asia/Ho_Chi_Minh")
    assert late.day_pillar_convention == "sxtwl_wan_zi"
    assert late.ganzhi.day == "Tân Mão"

    monkeypatch.setenv("YI_ZI_CONVENTION", "early")
    early = calculate_chronos_state(iso, "Asia/Ho_Chi_Minh")
    assert early.day_pillar_convention == "sxtwl_zao_zi"
    assert early.ganzhi.day == "Nhâm Thìn"


def test_life_overview_preserves_name_age_and_citations():
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from core import doi_gio
    from engine.tu_vi.from_birth import nam_am_lich, nam_am_lich_hien_tai

    iso = "1990-01-15T10:00:00"  # Trước Tết Canh Ngọ (năm âm 1989, năm dương 1990)
    today = datetime.now(ZoneInfo(doi_gio.mui_hien_tai("Asia/Ho_Chi_Minh"))).date()
    r = generate_life_overview(
        birth_iso=iso,
        gender="nam",
        name="Hồ sơ kiểm thử",
        timezone="Asia/Ho_Chi_Minh",
    )
    assert r["meta"]["name"] == "Hồ sơ kiểm thử"
    assert r["meta"]["tuoi"] == nam_am_lich_hien_tai() - nam_am_lich(iso, "Asia/Ho_Chi_Minh") + 1
    assert r["meta"]["tuoi_tay"] == today.year - 1990 - ((today.month, today.day) < (1, 15))
    assert "tuổi ta" in r["meta"]["tuoi_note"]
    assert r["section_3_dung_than"]["source_ref"]
    assert r["section_4_dai_van"]["source_ref"]
    assert r["section_4_dai_van"]["tuoi"] == r["meta"]["tuoi"]
    assert r["section_5_ha_lac"]["source_ref"]
