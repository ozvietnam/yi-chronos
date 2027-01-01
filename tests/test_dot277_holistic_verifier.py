# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 277: engine/bat_tu/holistic_verifier.py (decisions/0052)."""
from __future__ import annotations

import pytest

from engine.bat_tu.holistic_verifier import (
    compute_thanh_troc,
    compute_true_solar_time,
    separate_talent_spectrum,
    verify_holistic_bat_tu,
)

_SAMPLE_BALANCED = {
    "year": {"stem": "Giáp", "branch": "Tý"},
    "month": {"stem": "Bính", "branch": "Dần"},
    "day": {"stem": "Mậu", "branch": "Thìn"},
    "hour": {"stem": "Canh", "branch": "Thân"},
}

_SAMPLE_CLASHED = {
    "year": {"stem": "Giáp", "branch": "Tý"},
    "month": {"stem": "Bính", "branch": "Ngọ"},
    "day": {"stem": "Mậu", "branch": "Mão"},
    "hour": {"stem": "Canh", "branch": "Dậu"},
}

_FORBIDDEN_TIER1_JARGON = (
    "Tỷ Kiên",
    "Kiếp Tài",
    "Kiêu Thần",
    "Thực Thần",
    "Thương Quan",
    "Chính Quan",
    "Thất Sát",
    "Chính Ấn",
    "Thiên Ấn",
    "Dụng Thần",
)


@pytest.mark.parametrize("bad_val", [True, False, float("nan"), float("inf"), 10**400, 181.0, -181.0])
def test_true_solar_time_rejects_bad_longitude(bad_val: object) -> None:
    with pytest.raises(ValueError, match="lon_deg"):
        compute_true_solar_time("2027-02-06T08:30", lon_deg=bad_val)  # type: ignore[arg-type]


def test_true_solar_time_detects_hour_branch_shift() -> None:
    # Đà Nẵng ~108.2°E (+12.8m) + EoT đầu tháng 2 (~-14m) vs kinh độ Đông hơn (110°E -> +20m)
    res_shift = compute_true_solar_time("2027-06-15T00:50", lon_deg=110.0)
    assert res_shift["clock_hour_branch"] == "Tý"
    assert res_shift["solar_hour_branch"] == "Sửu"
    assert res_shift["shifted_hour_branch"] is True
    assert res_shift["boundary_risk"] is True
    assert "chuyển khung giờ sinh" in res_shift["summary_vi"]

    res_stable = compute_true_solar_time("2027-06-15T10:00", lon_deg=105.85)
    assert res_stable["shifted_hour_branch"] is False
    assert res_stable["boundary_risk"] is False


def test_thanh_troc_is_holistic_across_all_four_pillars() -> None:
    bal = compute_thanh_troc(_SAMPLE_BALANCED)
    clashed = compute_thanh_troc(_SAMPLE_CLASHED)
    assert bal["score"] > clashed["score"]
    assert clashed["clash_count"] == 2
    assert bal["epistemic_tier"] == "TIER_C_HERITAGE_CONSENSUS"
    assert "không phải lời đoán định mệnh" in bal["anti_doan_kien_note"]


def test_talent_spectrum_sums_to_100_and_tier1_has_no_jargon() -> None:
    spec = separate_talent_spectrum(_SAMPLE_BALANCED)
    assert len(spec["axes"]) == 5
    assert spec["sum_pct"] == 100.0
    assert abs(sum(ax["share_pct"] for ax in spec["axes"]) - 100.0) < 1e-6

    full = verify_holistic_bat_tu(
        _SAMPLE_BALANCED,
        birth_datetime_local="2027-06-15T10:00",
        lon_deg=105.85,
        do_vuong_info={"ty_le_phe_minh": 48.0},
    )
    assert full["schema_version"] == "holistic_verifier_v1"
    tier1_blob = " ".join(full["tier1_plain_vi"]["lines"]) + " " + " ".join(
        ax["label_vi"] + " " + ax["desc_vi"] for ax in full["tier1_plain_vi"]["talent_axes"]
    )
    for term in _FORBIDDEN_TIER1_JARGON:
        assert term not in tier1_blob, f"Rò thuật ngữ Hán-Việt ở Tầng 1: {term}"
    # Thuật ngữ và cổ thư nằm gọn ở Tầng 3
    assert "Trích Thiên Tủy (phạm vi công cộng)" in full["tier3_classical"]["sources"]
    assert full["tier3_classical"]["talent_term_map"]["Tự chủ & bám trụ"] == ["Tỷ Kiên", "Kiếp Tài"]
