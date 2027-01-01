"""Kiểm thử Đợt 304: `holistic_verifier` v3 (Lục Hợp + Ngũ Hợp thiên can + Tự Hình chống Đoạn kiến)."""

from __future__ import annotations

import re

from engine.bat_tu.holistic_verifier import evaluate_global_combos, verify_holistic_bat_tu


def test_luc_hop_and_ngu_hop_buffer_adjacent_clash() -> None:
    # Năm–tháng có Mão–Tuất (Lục Hợp) + Giáp–Kỷ (Ngũ Hợp thiên can); ngày–giờ có Tý–Ngọ (Lục Xung liền kề).
    pillars = {
        "year": {"stem": "Giáp", "branch": "Mão"},
        "month": {"stem": "Kỷ", "branch": "Tuất"},
        "day": {"stem": "Bính", "branch": "Tý"},
        "hour": {"stem": "Mậu", "branch": "Ngọ"},
    }
    combos = evaluate_global_combos(pillars)
    assert len(combos["luc_hop"]) == 1
    assert combos["luc_hop"][0]["label"] == "Mão–Tuất"
    assert combos["luc_hop"][0]["adjacent"] is True
    assert len(combos["ngu_hop_can"]) == 1
    assert combos["ngu_hop_can"][0]["label"] == "Giáp–Kỷ"
    assert combos["adjacent_clashes"] == ["ngày–giờ (Tý–Ngọ)"]
    assert "cặp hòa giải đi kèm" in combos["summary_vi"]

    notes = " | ".join(combos["classical_terms_tier3"])
    assert "Lục Hợp:" in notes
    assert "Thiên Can Ngũ Hợp:" in notes

    feudal = re.compile(r"vua|chúa|quan lại|triều đình|thê thiếp|cung tần|trạng nguyên|gia nô|đế vương", re.IGNORECASE)
    snake = re.compile(r"\b[a-z0-9]+_[a-z0-9]+\b")
    prose = combos["summary_vi"] + " " + " ".join(combos["signals_vi"])
    assert not feudal.search(prose)
    assert not snake.search(prose)


def test_tu_hinh_detected_with_calm_plain_language() -> None:
    pillars = {
        "year": {"stem": "Giáp", "branch": "Dậu"},
        "month": {"stem": "Bính", "branch": "Dậu"},
        "day": {"stem": "Mậu", "branch": "Dần"},
        "hour": {"stem": "Canh", "branch": "Tý"},
    }
    combos = evaluate_global_combos(pillars)
    assert len(combos["tu_hinh"]) == 1
    assert combos["tu_hinh"][0]["branch"] == "Dậu"
    assert combos["tu_hinh"][0]["count"] == 2
    assert "tự lặp chi" in combos["summary_vi"]
    assert any("Tự Hình: Dậu" in n for n in combos["classical_terms_tier3"])
    assert "yểu" not in combos["summary_vi"].lower()

    res = verify_holistic_bat_tu(pillars, include_imagery=False)
    assert res["verifier_revision"] == 5
    assert res["combo_checks"]["tu_hinh"] == combos["tu_hinh"]


def test_calm_balanced_chart_has_no_false_harmonies_or_self_punish() -> None:
    pillars = {
        "year": {"stem": "Giáp", "branch": "Dần"},
        "month": {"stem": "Bính", "branch": "Thìn"},
        "day": {"stem": "Mậu", "branch": "Mùi"},
        "hour": {"stem": "Canh", "branch": "Tuất"},
    }
    combos = evaluate_global_combos(pillars)
    assert combos["luc_hop"] == []
    assert combos["ngu_hop_can"] == []
    assert combos["tu_hinh"] == []


def test_ngu_hop_can_pairs_stay_in_parity_with_cach_cuc_table() -> None:
    from engine.bat_tu.cach_cuc import NGU_HOP_HOA
    from engine.bat_tu.holistic_verifier import _NGU_HOP_CAN_PAIRS

    local_map = {pair: el for pair, el, _ in _NGU_HOP_CAN_PAIRS}
    assert local_map == NGU_HOP_HOA
    assert len(local_map) == 5
