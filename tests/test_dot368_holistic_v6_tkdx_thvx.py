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
