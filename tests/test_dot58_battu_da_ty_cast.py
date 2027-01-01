# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 58: `cast_bat_tu` tự trả đối chiếu song song `da_ty_dual_convention`
khi giờ áp dụng (sau chuẩn ADR-0040 + giờ mặt trời thật) rơi vào 23:00–23:59 (Dạ Tý).
"""
from __future__ import annotations

from core import doi_gio
from engine.bat_tu import cast_bat_tu


def test_cast_23h_adds_da_ty_dual_convention() -> None:
    out = cast_bat_tu(birth_datetime_local="1990-03-15T23:30", gender="nam")
    dt = out["da_ty_dual_convention"]
    assert dt["early_zi"]["day_pillar"] != dt["late_zi"]["day_pillar"]
    assert "23:00–23:59" in dt["note_vi"]
    assert dt["dung_than_changed"] == (
        dt["early_zi"]["dung_than_element"] != dt["late_zi"]["dung_than_element"]
    )
    # Không rò jargon kỹ thuật ra ghi chú người dùng
    for bad in ("early_zi", "late_zi", "ADR", "Iron Rule"):
        assert bad not in dt["note_vi"]


def test_cast_daytime_omits_da_ty_dual_convention() -> None:
    out = cast_bat_tu(birth_datetime_local="1990-03-15T10:00", gender="nam")
    assert "da_ty_dual_convention" not in out


def test_cast_da_ty_respects_env_late_convention(monkeypatch) -> None:
    early_ref = cast_bat_tu(birth_datetime_local="1990-03-15T23:30", gender="nam")
    monkeypatch.setenv("YI_ZI_CONVENTION", "late")
    late_default = cast_bat_tu(birth_datetime_local="1990-03-15T23:30", gender="nam")
    # Khi mặc định đổi sang late, nhãn early_zi và late_zi phải giữ đúng trụ ngày của từng quy ước
    assert late_default["da_ty_dual_convention"]["early_zi"] == early_ref["da_ty_dual_convention"]["early_zi"]
    assert late_default["da_ty_dual_convention"]["late_zi"] == early_ref["da_ty_dual_convention"]["late_zi"]


def test_cast_da_ty_respects_adr0040_saigon_clock_shift() -> None:
    # 1965-05-10 23:30 đồng hồ UTC+8 lùi 1h theo ADR-0040 -> 22:30 (không còn giờ Dạ Tý)
    out_out = cast_bat_tu(
        birth_datetime_local="1965-05-10T23:30",
        timezone=doi_gio.MUI_TAM,
        gender="nam",
    )
    assert "da_ty_dual_convention" not in out_out

    # 1965-05-11 00:30 đồng hồ UTC+8 lùi 1h theo ADR-0040 -> 1965-05-10 23:30 (có Dạ Tý!)
    out_in = cast_bat_tu(
        birth_datetime_local="1965-05-11T00:30",
        timezone=doi_gio.MUI_TAM,
        gender="nam",
    )
    assert "da_ty_dual_convention" in out_in
    assert (
        out_in["da_ty_dual_convention"]["early_zi"]["day_pillar"]
        != out_in["da_ty_dual_convention"]["late_zi"]["day_pillar"]
    )


def test_cast_da_ty_respects_true_solar_time() -> None:
    # 22:55 theo giờ hành chính chưa tới 23h -> không có Dạ Tý
    civil = cast_bat_tu(birth_datetime_local="1990-06-05T22:55", gender="nam")
    assert "da_ty_dual_convention" not in civil
    # Kinh độ 107.08°Đ đẩy giờ mặt trời thật qua 23:00 -> phải hiện đối chiếu Dạ Tý
    solar = cast_bat_tu(birth_datetime_local="1990-06-05T22:55", gender="nam", birth_longitude=107.08)
    assert "da_ty_dual_convention" in solar
    assert (
        solar["da_ty_dual_convention"]["early_zi"]["day_pillar"]
        != solar["da_ty_dual_convention"]["late_zi"]["day_pillar"]
    )


def test_explicit_day_pillar_convention_skips_auto_dual_note() -> None:
    out = cast_bat_tu(
        birth_datetime_local="1990-03-15T23:30",
        gender="nam",
        day_pillar_convention="late_zi",
    )
    assert "da_ty_dual_convention" not in out


def test_cast_international_timezones_and_mien_guard() -> None:
    from engine.tu_vi.from_birth import cast_la_so_from_birth

    for dt, tz, lon, expected in (
        ("1990-08-14T10:50", "Asia/Tokyo", 139.69, "Ngọ"),
        ("1990-08-14T10:50", "Etc/GMT-8", 109.3, "Tỵ"),
        ("2020-01-15T10:00", "Pacific/Auckland", 174.76, "Thìn"),
    ):
        bt = cast_bat_tu(birth_datetime_local=dt, timezone=tz, birth_longitude=lon)["tu_tru"]["pillars"]["hour"]["branch"]
        tv = cast_la_so_from_birth(birth_datetime_local=dt, timezone=tz, birth_longitude=lon)["hour_branch"]
        assert bt == tv == expected, (dt, tz, lon, bt, tv, expected)

    # Giữ nguyên birth_mien='nam' (ADR-0040): 1965-05-10 23:30 lùi 1h thành 22:30 (không Dạ Tý)
    out_nam = cast_bat_tu(
        birth_datetime_local="1965-05-10T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        birth_mien="nam",
    )
    assert "da_ty_dual_convention" not in out_nam

    # Guard kinh độ không hợp lệ (NaN / bool) không vỡ
    base = cast_bat_tu(birth_datetime_local="1990-08-14T10:50", timezone="Asia/Tokyo")
    assert cast_bat_tu(birth_datetime_local="1990-08-14T10:50", timezone="Asia/Tokyo", birth_longitude=float("nan"))["tu_tru"]["pillars"]["hour"]["branch"] == base["tu_tru"]["pillars"]["hour"]["branch"]
    assert cast_bat_tu(birth_datetime_local="1990-08-14T10:50", timezone="Asia/Tokyo", birth_longitude=True)["tu_tru"]["pillars"]["hour"]["branch"] == base["tu_tru"]["pillars"]["hour"]["branch"]
