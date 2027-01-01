"""Khóa tính năm âm lịch / tuổi mụ trong hon_nhan_song_phai.py (mốc trước Tết)."""
from __future__ import annotations

from datetime import datetime as _dt

import engine.cross_paradigm.hon_nhan_song_phai as M
import engine.tu_vi.from_birth as FB


def _pin_vn_now(monkeypatch, iso_str: str) -> None:
    fixed = _dt.fromisoformat(iso_str)
    monkeypatch.setattr(FB, "_bay_gio_vn", lambda: fixed)


def test_age_now_uses_lunar_year_before_tet(monkeypatch):
    # 2027-01-01 vẫn là năm âm lịch 2026 (Bính Ngọ), Tết Đinh Mùi = 2027-02-06.
    _pin_vn_now(monkeypatch, "2027-01-01T10:00")
    assert M._age_now({"birth_datetime_local": "1990-05-15T10:00"}) == 37
    # Sinh 1990-01-15 (năm âm lịch 1989) -> 2026 - 1989 + 1 = 38.
    assert M._age_now({"birth_datetime_local": "1990-01-15T10:00"}) == 38
    # Giao thừa 1990-01-26 23:30 tính sang mùng 1 Tết Canh Ngọ (早子時) -> 37.
    assert M._age_now({"birth_datetime_local": "1990-01-26T23:30"}) == 37
    assert M._age_now({"birth_datetime_local": "1990-01-26T22:00"}) == 38


def test_age_now_invalid_or_missing_returns_none():
    assert M._age_now({}) is None
    assert M._age_now({"birth_datetime_local": ""}) is None
    assert M._age_now({"birth_datetime_local": "   "}) is None
    assert M._age_now({"birth_datetime_local": "invalid"}) is None
    assert M._age_now({"birth_datetime_local": 19900515}) is None


def test_age_now_switches_after_tet(monkeypatch):
    _pin_vn_now(monkeypatch, "2027-02-07T10:00")
    assert M._age_now({"birth_datetime_local": "1990-05-15T10:00"}) == 38
    assert M._age_now({"birth_datetime_local": "1990-01-15T10:00"}) == 39


def test_asp3_ung_ky_keeps_current_lunar_year_and_selects_lunar_dai_van(monkeypatch):
    _pin_vn_now(monkeypatch, "2027-01-01T10:00")
    ctx = {
        "state": {"birth_datetime_local": "1990-05-15T10:00", "timezone": "Asia/Ho_Chi_Minh"},
        "tv": {
            "quy_luat_v2": {
                "9_luu_nien_markers": [
                    {"year": 2025, "note": "2025: mốc cũ"},
                    {"year": 2026, "note": "2026: mốc năm âm hiện tại"},
                    {"year": 2027, "note": "2027: mốc năm kế"},
                    {"year": 2028, "note": "2028: mốc tiếp"},
                ],
                "8_dai_van_phu_the_chain": [
                    {
                        "start_age": 28,
                        "end_age": 37,
                        "phu_the_branch": "Dần",
                        "phu_the_chinh_tinh": ["Thiên Đồng"],
                    },
                    {
                        "start_age": 38,
                        "end_age": 47,
                        "phu_the_branch": "Mão",
                        "phu_the_chinh_tinh": ["Vũ Khúc"],
                    },
                ],
            }
        },
        "bt": {},
    }
    res = M._asp3_ung_ky(ctx)
    # Tuổi mụ 37 rơi đúng đại vận 28-37 (không bị lệch +1 sang 38-47).
    assert "28-37 tuổi" in res["lead"]
    assert "38-47 tuổi" not in res["lead"]
    # Vẫn giữ mốc năm âm lịch 2026 (không bị rớt khi dương lịch đã sang 2027-01-01).
    assert "2026: mốc năm âm hiện tại" in res["lead"]
    assert "2025: mốc cũ" not in res["lead"]
