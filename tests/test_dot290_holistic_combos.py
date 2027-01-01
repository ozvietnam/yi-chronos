"""Kiểm thử Đợt 290: `holistic_verifier` v2 (tổ hợp toàn cục + cặp hình tượng kép + cầu nối 3 môn)."""
from __future__ import annotations

import re

from engine.bat_tu.holistic_verifier import evaluate_global_combos, verify_holistic_bat_tu


def test_tam_hop_and_pure_yang_and_zero_feudal_metaphors() -> None:
    pillars = {
        "year": {"stem": "Giáp", "branch": "Thân"},
        "month": {"stem": "Bính", "branch": "Tý"},
        "day": {"stem": "Nhâm", "branch": "Thìn"},
        "hour": {"stem": "Canh", "branch": "Tuất"},
    }
    combos = evaluate_global_combos(pillars)
    assert len(combos["tam_hop"]) == 1
    assert combos["tam_hop"][0]["element"] == "thủy"
    assert combos["ban_tam_hop"] == []
    assert combos["polarity_balance"]["pure_polarity"] == "thuần_dương"
    assert "6,25%" in combos["polarity_balance"]["label_vi"]
    assert combos["adjacent_clashes"] == ["ngày–giờ (Thìn–Tuất)"]
    assert combos["non_adjacent_clashes"] == []

    feudal = re.compile(r"vua|chúa|quan lại|triều đình|thê thiếp|cung tần|trạng nguyên|gia nô|đế vương", re.IGNORECASE)
    snake = re.compile(r"\b[a-z0-9]+_[a-z0-9]+\b")
    prose = combos["summary_vi"] + " " + " ".join(combos["signals_vi"])
    assert not feudal.search(prose)
    assert not snake.search(prose)


def test_tam_hoi_and_ban_tam_hop_and_repeated_pillars() -> None:
    spring_pillars = {
        "year": {"stem": "Ất", "branch": "Dần"},
        "month": {"stem": "Kỷ", "branch": "Mão"},
        "day": {"stem": "Kỷ", "branch": "Mão"},
        "hour": {"stem": "Đinh", "branch": "Thìn"},
    }
    combos = evaluate_global_combos(spring_pillars)
    assert len(combos["tam_hoi"]) == 1
    assert combos["tam_hoi"][0]["element"] == "mộc"
    assert combos["polarity_balance"]["pure_polarity"] == "thuần_âm"
    assert len(combos["repeated_pillars"]) == 1
    assert combos["repeated_pillars"][0]["pillar"] == "Kỷ Mão"

    half_pillars = {
        "year": {"stem": "Giáp", "branch": "Thân"},
        "month": {"stem": "Bính", "branch": "Tý"},
        "day": {"stem": "Mậu", "branch": "Dần"},
        "hour": {"stem": "Canh", "branch": "Ngọ"},
    }
    half = evaluate_global_combos(half_pillars)
    assert half["tam_hop"] == []
    assert any(x["element"] == "thủy" for x in half["ban_tam_hop"])


def test_verify_holistic_v2_embeds_dual_imagery_bridge_and_combos() -> None:
    pillars = {
        "year": {"stem": "Canh", "branch": "Ngọ"},
        "month": {"stem": "Mậu", "branch": "Ngọ"},
        "day": {"stem": "Nhâm", "branch": "Tý"},
        "hour": {"stem": "Tân", "branch": "Sửu"},
    }
    res = verify_holistic_bat_tu(pillars, birth_datetime_local="1990-06-15T02:10")
    assert res["verifier_revision"] == 6
    assert "combo_checks" in res
    assert res["combo_checks"]["adjacent_clashes"]
    assert res["hinh_tuong_mua"]["title_vi"]
    assert res["hinh_tuong_mua"]["tuong_doi_song_hien_dai"]
    assert res["cau_noi_ba_mon"]["chu_dich"]["full_name_vi"] == "Thiên Phong Cấu"
    assert res["tier3_classical"]["combo_notes"]

    bare = verify_holistic_bat_tu(pillars, include_imagery=False)
    assert "combo_checks" in bare
    assert "hinh_tuong_mua" not in bare
    assert "cau_noi_ba_mon" not in bare
