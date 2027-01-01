"""Kiểm thử Đợt 306: `holistic_verifier` v4 (Tam Hình + Nhị Hình Tý–Mão + Lục Hại tái sử dụng `luu_nien.py`)."""

from __future__ import annotations

import re

from engine.bat_tu.holistic_verifier import evaluate_global_combos, verify_holistic_bat_tu


def test_tam_hinh_and_luc_hai_reuse_luu_nien_with_calm_prose() -> None:
    pillars = {
        "year": {"stem": "Giáp", "branch": "Dần"},
        "month": {"stem": "Bính", "branch": "Tỵ"},
        "day": {"stem": "Mậu", "branch": "Thân"},
        "hour": {"stem": "Canh", "branch": "Hợi"},
    }
    combos = evaluate_global_combos(pillars)
    assert combos["tam_hinh"] == [{"label": "Dần–Tỵ–Thân", "kind": "tam_hinh"}]
    # Dần–Tỵ và Thân–Hợi đều nằm trong LUC_HAI
    labels = {x["label"] for x in combos["luc_hai"]}
    assert labels == {"Dần–Tỵ", "Thân–Hợi"}
    notes = " | ".join(combos["classical_terms_tier3"])
    assert "Tam Hình: Dần–Tỵ–Thân" in notes
    assert "Lục Hại:" in notes

    feudal = re.compile(r"vua|chúa|quan lại|triều đình|thê thiếp|cung tần|vô lễ|tương hại|yểu|đại phú", re.IGNORECASE)
    snake = re.compile(r"\b[a-z0-9]+_[a-z0-9]+\b")
    prose = combos["summary_vi"] + " " + " ".join(combos["signals_vi"])
    assert not feudal.search(prose)
    assert not snake.search(prose)


def test_ty_mao_nhi_hinh_and_clean_chart() -> None:
    pillars = {
        "year": {"stem": "Giáp", "branch": "Tý"},
        "month": {"stem": "Bính", "branch": "Mão"},
        "day": {"stem": "Mậu", "branch": "Tuất"},
        "hour": {"stem": "Canh", "branch": "Dậu"},
    }
    combos = evaluate_global_combos(pillars)
    assert combos["tam_hinh"] == [{"label": "Tý–Mão", "kind": "nhi_hinh"}]
    assert any(x["label"] == "Tuất–Dậu" for x in combos["luc_hai"])

    res = verify_holistic_bat_tu(pillars, include_imagery=False)
    assert res["verifier_revision"] == 4
    assert res["combo_checks"]["tam_hinh"] == combos["tam_hinh"]
    assert res["combo_checks"]["luc_hai"] == combos["luc_hai"]

    clean = {
        "year": {"stem": "Giáp", "branch": "Tý"},
        "month": {"stem": "Bính", "branch": "Dần"},
        "day": {"stem": "Mậu", "branch": "Thìn"},
        "hour": {"stem": "Canh", "branch": "Ngọ"},
    }
    c = evaluate_global_combos(clean)
    assert c["tam_hinh"] == []
    assert c["luc_hai"] == []
