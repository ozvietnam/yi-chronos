# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 1 — Gieo Quẻ Đầu Xuân, Chọn Ngày/Giờ Xuất Hành · Khai Trương · Mở Hàng Tết 2027."""
from __future__ import annotations

import pytest

from engine.phong_thuy.tet_xuat_hanh import (
    HY_TAI_THAN_BY_DAY_STEM,
    PURPOSE_PROFILES,
    _wilson_95_pct,
    analyze_tet_feng_shui_2027,
    evaluate_tet_day,
    get_auspicious_hours_for_day,
    gieo_que_dau_xuan,
    scan_tet_season_2027,
)


def test_hy_tai_than_covers_all_10_stems():
    assert set(HY_TAI_THAN_BY_DAY_STEM.keys()) == {
        "Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý",
    }
    for stem, dirs in HY_TAI_THAN_BY_DAY_STEM.items():
        assert set(dirs.keys()) == {"hy_than", "tai_than"}, stem
        assert dirs["hy_than"] and dirs["tai_than"], stem
    # Khóa chuẩn Hỷ Thần *Hiệp Kỷ*
    assert HY_TAI_THAN_BY_DAY_STEM["Giáp"]["hy_than"] == "Đông Bắc"
    assert HY_TAI_THAN_BY_DAY_STEM["Bính"]["hy_than"] == "Tây Nam"
    assert HY_TAI_THAN_BY_DAY_STEM["Đinh"]["hy_than"] == "Chính Nam"
    assert HY_TAI_THAN_BY_DAY_STEM["Mậu"]["hy_than"] == "Đông Nam"


def test_auspicious_hours_always_exact_6_of_12_and_anchors():
    expected_tl = {
        "Tý": "Thân", "Ngọ": "Thân", "Sửu": "Tuất", "Mùi": "Tuất",
        "Dần": "Tý", "Thân": "Tý", "Mão": "Dần", "Dậu": "Dần",
        "Thìn": "Thìn", "Tuất": "Thìn", "Tỵ": "Ngọ", "Hợi": "Ngọ",
    }
    for br, tl_branch in expected_tl.items():
        hours = get_auspicious_hours_for_day(br)
        assert len(hours) == 12
        assert sum(1 for h in hours if h["is_hoang_dao"]) == 6
        tl = next(h for h in hours if h["than"] == "Thanh Long")
        assert tl["branch"] == tl_branch, (br, tl)
    with pytest.raises(ValueError):
        get_auspicious_hours_for_day("Không Hợp Lệ")


def test_wilson_95_fail_closed_under_30():
    assert _wilson_95_pct(10, 29) == (None, None, None)
    assert _wilson_95_pct(-1, 30) == (None, None, None)
    assert _wilson_95_pct(31, 30) == (None, None, None)
    pct, lo, hi = _wilson_95_pct(19, 30)
    assert pct == 63.33 and 0.0 <= lo <= pct <= hi <= 100.0


def test_tet_dinh_mui_2027_mung_1_and_tam_nuong():
    m1 = evaluate_tet_day("2027-02-06", purpose="xuat_hanh")
    assert m1["lunar"]["label"] == "01/01"
    assert m1["can_chi"]["day"] == "Bính Thìn"
    assert m1["can_chi"]["year_lunar"] == "Đinh Mùi"
    assert m1["directions"]["hy_than"] == "Tây Nam"
    assert m1["directions"]["tai_than"] == "Chính Đông"
    assert m1["directions"]["hac_than"]["gua_zh"] == "震"
    assert m1["directions"]["hac_than"]["direction_vi"] == "Chính Đông"
    assert m1["directions"]["hac_than_overlap_note_vi"] is not None
    assert "Tài Thần" in m1["directions"]["hac_than_overlap_note_vi"]
    assert m1["flags_ky"] == []
    assert len(m1["auspicious_hours"]) == 6

    # Ngày Hạc Thần tại thiên (2027-03-15 Quý Tỵ): không xung phương Hỷ/Tài Thần
    heaven = evaluate_tet_day("2027-03-15", purpose="xuat_hanh")
    assert heaven["directions"]["hac_than"]["in_heaven"] is True
    assert heaven["directions"]["hac_than_overlap_note_vi"] is None

    m3 = evaluate_tet_day("2027-02-08", purpose="khai_truong")
    assert m3["lunar"]["label"] == "03/01"
    assert "Tam Nương" in m3["flags_ky"]
    assert m3["tier"] == "can_nhac"


@pytest.mark.parametrize("purpose", sorted(PURPOSE_PROFILES.keys()))
def test_scan_tet_season_2027_ranks_clean_days_first_and_wilson_n30(purpose):
    res = scan_tet_season_2027("2027-02-06", 15, purpose=purpose, birth_year=1990)
    assert res["days"] == 15
    assert len(res["items"]) == 15
    assert len(res["top_days"]) == 5
    # Ngày đầu bảng xếp hạng phải sạch cờ kỵ
    top_iso = res["top_days"][0]["date"]
    top_item = next(it for it in res["items"] if it["date"] == top_iso)
    assert top_item["flags_ky"] == []
    # Base rate tháng Giêng đo đúng n=30 >= 30 với khoảng Wilson 95% hợp lệ
    br = res["base_rate_month_30"]
    assert br["sample_size"] == 30
    lo, hi = br["clean_wilson95"]
    assert 0.0 <= lo <= br["clean_days_pct"] <= hi <= 100.0
    assert 10 <= br["hoang_dao_count"] <= 20


def test_gieo_que_dau_xuan_deterministic_and_both_the_dung_branches():
    q1 = gieo_que_dau_xuan("2027-02-06", "Thìn", topic_vi="Khai trương")
    q2 = gieo_que_dau_xuan("2027-02-06", "Thìn", topic_vi="Khai trương")
    assert q1 == q2
    assert q1["year_lunar"] == "Đinh Mùi"
    assert q1["lunar_label"] == "01/01"
    assert q1["moving_line"] == 3
    assert q1["the_dung_relation"] == "DUNG_SINH_THE"
    # Kiểm nhánh mv >= 4 (giờ Tỵ: 10+6=16, 16%6=4)
    q_hi = gieo_que_dau_xuan("2027-02-06", "Tỵ")
    assert q_hi["moving_line"] >= 4
    assert q_hi["the_dung_relation"] in {
        "TY_HOA", "DUNG_SINH_THE", "DUNG_KHAC_THE", "THE_KHAC_DUNG", "THE_SINH_DUNG",
    }
    assert "không phải lời tiên tri" in q1["adr0002_note_vi"]
    with pytest.raises(ValueError):
        gieo_que_dau_xuan("2027-02-06", "Sai")


def test_analyze_tet_feng_shui_2027_owner_phi_tinh_and_2026_lunar():
    fs = analyze_tet_feng_shui_2027(1990, "nam", survey_year=2027, solar_month_index=1)
    assert len(fs["cat_directions"]) == 4
    assert len(fs["hung_directions"]) == 4
    assert fs["tet_day_date"] == "2027-02-06"
    assert fs["phi_tinh"]["thai_tue_palace"] == 2
    assert fs["phi_tinh"]["tue_pha_palace"] == 8
    assert fs["tet_day_directions"]["hy_than"] == "Tây Nam"
    # Xác minh không fallback sang 01/01 dương lịch khi survey_year != 2027 (Tết Bính Ngọ 2026 = 2026-02-17)
    fs26 = analyze_tet_feng_shui_2027(1990, "nam", survey_year=2026, solar_month_index=1)
    assert fs26["tet_day_date"] == "2026-02-17"


def test_invalid_purpose_raises():
    with pytest.raises(ValueError):
        evaluate_tet_day("2027-02-06", purpose="invalid")
