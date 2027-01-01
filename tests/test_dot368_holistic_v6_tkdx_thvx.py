"""Kiểm thử `holistic_verifier` v6: Thiên Khắc Địa Xung & Tham Hợp Vong Xung chống Đoạn kiến (Đợt 368)."""

from __future__ import annotations

from engine.bat_tu.holistic_verifier import evaluate_global_combos, verify_holistic_bat_tu


def test_detects_thien_khac_dia_xung_with_harmony_buffer_note() -> None:
    pillars = {
        "year": {"stem": "Giáp", "branch": "Tý"},
        "month": {"stem": "Canh", "branch": "Ngọ"},
        "day": {"stem": "Kỷ", "branch": "Sửu"},
        "hour": {"stem": "Ất", "branch": "Mão"},
    }
    res = evaluate_global_combos(pillars)
    tkdx = res["thien_khac_dia_xung"]
    assert len(tkdx) == 1
    assert tkdx[0]["label"] == "Giáp Tý–Canh Ngọ"
    assert tkdx[0]["adjacent"] is True
    assert any("Thiên Khắc Địa Xung:" in n for n in res["classical_terms_tier3"])
    assert any("trong lá làm đệm" in s for s in res["signals_vi"])
    assert not any("kề bên làm đệm" in s for s in res["signals_vi"])

    ver = verify_holistic_bat_tu(pillars, include_imagery=False)
    assert ver["verifier_revision"] == 6


def test_detects_tham_hop_vong_xung_when_branch_both_clashes_and_hops() -> None:
    pillars = {
        "year": {"stem": "Giáp", "branch": "Tý"},
        "month": {"stem": "Ất", "branch": "Sửu"},
        "day": {"stem": "Bính", "branch": "Ngọ"},
        "hour": {"stem": "Mậu", "branch": "Thìn"},
    }
    res = evaluate_global_combos(pillars)
    thvx = res["tham_hop_vong_xung"]
    branches = {x["branch"] for x in thvx}
    assert "Tý" in branches
    assert any("Tham Hợp Vong Xung:" in n for n in res["classical_terms_tier3"])
    assert any("tránh kết luận cứng" in s for s in res["signals_vi"])


def test_quiet_chart_returns_empty_v6_lists() -> None:
    neutral_pillars = {
        "year": {"stem": "Ất", "branch": "Dần"},
        "month": {"stem": "Đinh", "branch": "Tỵ"},
        "day": {"stem": "Kỷ", "branch": "Thìn"},
        "hour": {"stem": "Tân", "branch": "Dậu"},
    }
    res = evaluate_global_combos(neutral_pillars)
    assert res["thien_khac_dia_xung"] == []
    assert res["tham_hop_vong_xung"] == []


def test_std_meridian_and_solar_time_wrap_across_antimeridian() -> None:
    from datetime import datetime
    from engine.bat_tu.holistic_verifier import compute_true_solar_time, std_meridian_for_tz

    # Pacific/Auckland mùa hè (UTC+13 → 195°E quấn vòng thành -165.0°)
    auck_m = std_meridian_for_tz("Pacific/Auckland", at_dt=datetime(2020, 1, 15, 10, 0))
    assert auck_m == -165.0
    auck_tst = compute_true_solar_time("2020-01-15T10:00", lon_deg=174.76, std_meridian_deg=auck_m)
    assert auck_tst["solar_datetime"].startswith("2020-01-15T08:3")
    assert auck_tst["solar_hour_branch"] == "Thìn"

    # Pacific/Kiritimati (UTC+14 → 210°E quấn vòng thành -150.0°)
    assert std_meridian_for_tz("Pacific/Kiritimati", at_dt=datetime(2020, 1, 15, 10, 0)) == -150.0

    # Chiều ngược đường đổi ngày: UTC-11 (-165°), lon=+179°E → delta = -16°, lệch ~-64 phút
    niue_tst = compute_true_solar_time("2020-01-15T10:00", lon_deg=179.0, std_meridian_deg=-165.0)
    assert niue_tst["solar_datetime"].startswith("2020-01-15T08:")


def test_verify_holistic_bat_tu_defaults_lon_by_timezone() -> None:
    pillars = {
        "year": {"stem": "Giáp", "branch": "Tý"},
        "month": {"stem": "Bính", "branch": "Dần"},
        "day": {"stem": "Mậu", "branch": "Thìn"},
        "hour": {"stem": "Canh", "branch": "Thân"},
    }
    vn = verify_holistic_bat_tu(pillars, birth_datetime_local="1995-07-04T10:15", include_imagery=False)
    assert vn["gio_mat_troi_that"]["lon_deg"] == 105.85

    for tz_s, exp_m in (("Asia/Tokyo", 135.0), ("America/New_York", -75.0), ("Pacific/Auckland", -165.0)):
        dt_s = "2020-01-15T10:00"
        res = verify_holistic_bat_tu(pillars, birth_datetime_local=dt_s, timezone=tz_s, include_imagery=False)
        gm = res["gio_mat_troi_that"]
        assert gm["std_meridian_deg"] == exp_m
        assert gm["lon_deg"] == exp_m
        assert gm["longitude_offset_min"] == 0.0
