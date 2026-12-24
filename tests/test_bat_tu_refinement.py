"""Tests for Bát Tự refinement: Dụng Thần heuristic + accurate starting age."""

from __future__ import annotations

from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from engine.bat_tu import cast_bat_tu
from engine.bat_tu.dung_than import classify_elements_role
from engine.bat_tu.starting_age import (
    compute_starting_age,
    next_tiet_khi_date,
    prev_tiet_khi_date,
)


# ─── Dụng Thần heuristic ──────────────────────────────────────────────────────


def test_classify_elements_role_for_thuy_day_master():
    """Day Master thủy: roles relative to it."""
    roles = classify_elements_role("thủy")
    # Self: thủy
    assert roles["thủy"] == "self"
    # Seal: element that generates thủy = kim
    assert roles["kim"] == "seal"
    # Output: element thủy generates = mộc
    assert roles["mộc"] == "output"
    # Wealth: element thủy controls = hỏa
    assert roles["hỏa"] == "wealth"
    # Pressure: element that controls thủy = thổ
    assert roles["thổ"] == "pressure"


def test_classify_elements_role_for_tho_day_master():
    """Day Master thổ: roles."""
    roles = classify_elements_role("thổ")
    assert roles["thổ"] == "self"
    assert roles["hỏa"] == "seal"        # hỏa sinh thổ
    assert roles["kim"] == "output"      # thổ sinh kim
    assert roles["thủy"] == "wealth"     # thổ khắc thủy
    assert roles["mộc"] == "pressure"    # mộc khắc thổ


def test_dung_than_tra_ve_du_cac_truong():
    d = cast_bat_tu(birth_datetime_local="1985-08-15T10:30:00", gender="nam")["dung_than"]
    for khoa in ("dung_than_element", "hy_than_element", "ky_than_element", "all_roles", "trang", "loi_sach"):
        assert khoa in d
    assert len(d["all_roles"]) == 5


# ─── Starting age (accurate via tiết khí) ─────────────────────────────────────


def test_next_tiet_khi_after_birth():
    """For a birth on a known date, next tiết khí must be within ~30 days."""
    birth = datetime(1985, 8, 15, 10, 30, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
    nxt = next_tiet_khi_date(birth)
    delta_days = (nxt - birth).total_seconds() / 86400
    assert 0 < delta_days < 32   # within ~1 month


def test_prev_tiet_khi_before_birth():
    birth = datetime(1985, 8, 15, 10, 30, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
    prv = prev_tiet_khi_date(birth)
    delta_days = (birth - prv).total_seconds() / 86400
    assert 0 < delta_days < 32


def test_compute_starting_age_forward():
    """For thuận direction: age based on distance to NEXT tiết khí."""
    birth = datetime(1985, 8, 15, 10, 30, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
    sa = compute_starting_age(birth, direction=+1)
    assert 1 <= sa["starting_age"] <= 10
    assert sa["estimation_method"] == "tiet_khi_3day_rule"
    assert sa["distance_days"] > 0


def test_compute_starting_age_backward():
    """For nghịch direction: age based on distance to PREVIOUS tiết khí."""
    birth = datetime(1985, 8, 15, 10, 30, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
    sa = compute_starting_age(birth, direction=-1)
    assert 1 <= sa["starting_age"] <= 10
    # 1985-08-15 → previous tiết khí ~ Lập Thu (Aug 7-8) → ~10 days → age 3.
    assert sa["starting_age"] == 3


def test_compute_starting_age_clamps_to_1_10():
    """Result must always be in [1, 10]."""
    # Birth right on a tiết khí — distance ≈ 0 days.
    birth = datetime(1985, 8, 7, 12, 0, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
    sa = compute_starting_age(birth, direction=+1)
    assert 1 <= sa["starting_age"] <= 10


# ─── Integration via cast_bat_tu ──────────────────────────────────────────────


def test_cast_bat_tu_includes_dung_than():
    r = cast_bat_tu(birth_datetime_local="1985-08-15T10:30:00", gender="nam")
    assert "dung_than" in r
    dt = r["dung_than"]
    assert dt["dung_than_element"] in ("kim", "mộc", "thủy", "hỏa", "thổ")
    assert dt["hy_than_element"] in ("kim", "mộc", "thủy", "hỏa", "thổ")
    assert dt["ky_than_element"] in ("kim", "mộc", "thủy", "hỏa", "thổ")


def test_cast_bat_tu_uses_accurate_starting_age():
    """When birth_datetime_local is passed, Đại Vận should use tiết khí computation."""
    r = cast_bat_tu(birth_datetime_local="1985-08-15T10:30:00", gender="nam")
    dv = r["dai_van"]
    assert dv["starting_age_estimation"] == "tiet_khi_3day_rule"
    assert dv["distance_days_to_reference_tiet_khi"] is not None
    assert dv["reference_tiet_khi_date"] is not None
    # For 1985-08-15 nam, year stem Ất (yin) + nam → nghịch → use previous tiết khí.
    # Previous tiết khí is Lập Thu (Aug 7-8) — distance ~10 days → starting age 3.
    assert dv["direction_label"] == "nghịch"
    assert dv["starting_age"] == 3


def test_cast_bat_tu_dung_than_cua_la_da_biet():
    """1985-08-15 10:30 → Ất Sửu / Giáp Thân / Bính Tuất / Quý Tỵ: Bính sinh tháng Thân, nhật chủ nhược."""
    r = cast_bat_tu(birth_datetime_local="1985-08-15T10:30:00", gender="nam")
    assert r["tu_tru"]["day_master"]["stem"] == "Bính"
    d = r["dung_than"]
    assert d["strength_tag"] == "weak"
    # Nhật chủ nhược thì dụng thần của cách phổ thông là ấn hoặc tỉ kiếp (tr. 378–381).
    assert d["dung_than_role"] in ("seal", "self")
    assert len({d["dung_than_element"], d["hy_than_element"], d["ky_than_element"]}) == 3
