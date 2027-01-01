"""Kiểm thử Mai Hoa Dịch Số theo giờ & 12 canh giờ (v3-roadmap #13/#20, Đợt 414)."""

from __future__ import annotations

import re

import pytest

from core.hexagram import flip_line
from engine.mai_hoa.cast import METHOD_ID, cast_mai_hoa_day_hours, cast_mai_hoa_hourly


def test_cast_mai_hoa_hourly_structure_and_bien_flip() -> None:
    res = cast_mai_hoa_hourly("2027-02-15T09:30:00", timezone="Asia/Ho_Chi_Minh")
    assert res["method_id"] == METHOD_ID
    assert res["chanh"]["name_vi"]
    assert res["ho"]["name_vi"]
    assert res["bien"]["name_vi"]
    assert 1 <= res["moving_line"] <= 6
    assert res["bien"]["binary"] == flip_line(res["chanh"]["binary"], res["moving_line"])
    assert res["the"]["side"] != res["dung"]["side"]
    if res["moving_line"] <= 3:
        assert res["dung"]["side"] == "lower" and res["the"]["side"] == "upper"
    else:
        assert res["dung"]["side"] == "upper" and res["the"]["side"] == "lower"
    assert res["the"]["plain_dual"] is not None
    assert res["dung"]["plain_dual"] is not None
    assert res["the_dung_relation"]["code"] in {
        "bi_hoa", "dung_sinh_the", "the_sinh_dung", "the_khac_dung", "dung_khac_the",
    }
    assert "không đoán trước sự cố" in res["framing_note_vi"].lower()
    assert not re.search(r"\b(hung|cát)\b", res["plain_summary_vi"], flags=re.IGNORECASE)


def test_cast_mai_hoa_day_hours_covers_all_12_branches() -> None:
    rows = cast_mai_hoa_day_hours("2027-03-01", timezone="Asia/Ho_Chi_Minh")
    assert len(rows) == 12
    assert [r["hour_branch"] for r in rows] == [
        "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
    ]
    for idx, row in enumerate(rows, start=1):
        assert row["inputs"]["hour_branch_idx"] == idx


def test_cast_mai_hoa_day_hours_rejects_bad_date() -> None:
    for bad in ("2027-13-99", "2027-03-01xyz", "2027-3-1", "2027-03-01T12:00:00", ""):
        with pytest.raises(ValueError):
            cast_mai_hoa_day_hours(bad)


def test_cast_mai_hoa_day_hours_covers_both_lower_and_upper_moving_lines() -> None:
    rows = cast_mai_hoa_day_hours("2027-03-01", timezone="Asia/Ho_Chi_Minh")
    low = [r for r in rows if r["moving_line"] <= 3]
    high = [r for r in rows if r["moving_line"] >= 4]
    assert low and high
    for r in low:
        assert r["dung"]["side"] == "lower"
        assert r["the"]["side"] == "upper"
    for r in high:
        assert r["dung"]["side"] == "upper"
        assert r["the"]["side"] == "lower"


def test_cast_mai_hoa_hourly_respects_timezone() -> None:
    # Cùng một khoảnh khắc UTC: VN (2027-01-01 00:30 ICT) vs NY (2026-12-31 12:30 EST) → khác ngày âm & quẻ.
    vn = cast_mai_hoa_hourly("2027-01-01T00:30:00", timezone="Asia/Ho_Chi_Minh")
    ny = cast_mai_hoa_hourly("2026-12-31T12:30:00", timezone="America/New_York")
    assert vn["timezone"] == "Asia/Ho_Chi_Minh"
    assert ny["timezone"] == "America/New_York"
    assert vn["inputs"]["lunar_day"] != ny["inputs"]["lunar_day"]
    assert vn["chanh"]["binary"] != ny["chanh"]["binary"]
    # Kiểm chứng thêm với mốc giờ VN 00:30 vs NY 00:30 cho cùng ngày dương → vẫn lưu đúng timezone yêu cầu.
    ny_same_local = cast_mai_hoa_hourly("2027-01-01T00:30:00", timezone="America/New_York")
    assert ny_same_local["timezone"] == "America/New_York"
