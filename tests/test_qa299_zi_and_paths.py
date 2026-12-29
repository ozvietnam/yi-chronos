# -*- coding: utf-8 -*-
"""Kiểm thử vá QA Ca 299: P1-03 (`YI_ZI_CONVENTION` ở `lich_conversion.py` / `from_birth.py` / `song_la_gio_ty.py`).

Lưu ý: phần bỏ `/Users/` ở `engine/tu_vi/analyzer.py` (P2-02) đã được PR #210 phụ trách bằng `YI_PROJECT_ROOT`.
"""
from __future__ import annotations

from engine.tu_vi.an_sao import BRANCHES_TVI
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.tu_vi.song_la_gio_ty import dung_song_la_da_ty
from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar


def test_p1_03_solar_to_lunar_respects_yi_zi_convention_and_override(monkeypatch):
    s = SolarDateTime(year=1988, month=6, day=5, hour=23, minute=30)

    monkeypatch.delenv("YI_ZI_CONVENTION", raising=False)
    l_default = solar_to_lunar(s)
    assert (l_default.lunar_month, l_default.lunar_day) == (4, 22)

    monkeypatch.setenv("YI_ZI_CONVENTION", "late")
    l_late = solar_to_lunar(s)
    assert (l_late.lunar_month, l_late.lunar_day) == (4, 21)

    # Khoảng trắng thừa vẫn phải được cắt sạch (.strip())
    monkeypatch.setenv("YI_ZI_CONVENTION", " late ")
    assert solar_to_lunar(s).lunar_day == 21

    # Tham số early_zi tường minh ghi đè biến môi trường
    assert solar_to_lunar(s, early_zi=True).lunar_day == 22
    assert solar_to_lunar(s, early_zi=False).lunar_day == 21


def test_p1_03_cast_la_so_from_birth_switches_with_yi_zi_convention(monkeypatch):
    monkeypatch.setenv("YI_ZI_CONVENTION", "early")
    ch_early = cast_la_so_from_birth(
        birth_datetime_local="1988-06-05T23:30:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert ch_early["lunar_day"] == 22
    assert BRANCHES_TVI[ch_early["chinh_tinh"]["Tử Vi"]] == "Mão"

    monkeypatch.setenv("YI_ZI_CONVENTION", "late")
    ch_late = cast_la_so_from_birth(
        birth_datetime_local="1988-06-05T23:30:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    assert ch_late["lunar_day"] == 21
    assert BRANCHES_TVI[ch_late["chinh_tinh"]["Tử Vi"]] == "Tuất"

    # Ghi đè early_zi=True tường minh khi env='late'
    ch_override = cast_la_so_from_birth(
        birth_datetime_local="1988-06-05T23:30:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
        early_zi=True,
    )
    assert ch_override["lunar_day"] == 22
    assert BRANCHES_TVI[ch_override["chinh_tinh"]["Tử Vi"]] == "Mão"


def test_p1_song_la_gio_ty_stays_distinct_when_late_env_active(monkeypatch):
    monkeypatch.setenv("YI_ZI_CONVENTION", "late")
    res = dung_song_la_da_ty(
        birth_datetime_local="1988-06-05T23:30:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    assert res["la_a"]["tu_vi_branch"] == "Mão"
    assert res["la_b"]["tu_vi_branch"] == "Tuất"
    assert res["so_sanh"]["chinh_tinh_trung_nhau"] == 0
    assert res["khong_can_phan_biet"] is False
    assert len(res["cau_hoi_hieu_chuan"]) == 3
