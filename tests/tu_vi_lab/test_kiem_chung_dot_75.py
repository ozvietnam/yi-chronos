"""Khóa tái lập Đợt 75: giải phẫu `518.400` lá *Chiếu Đởm Kinh*, bảng `10` cung (`203` câu) & `36` hình mẫu *Thiên Quan*."""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-75-cdk-18sao-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "39-GIAI-PHAU-TOAN-HOC-CHIEU-DOM-KINH-18-PHI-TINH-518K.md"


def test_dot75_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    assert d["unique_cdk_charts"] == 17280
    assert d["cross_check"] == {"random_charts": 300, "mismatches": 0}

    inv = d["star_inventory"]
    assert inv["engine_star_count"] == 19
    assert inv["canonical_phi_tinh_count"] == 18
    assert inv["extra_in_engine"] == ["Không"]
    assert inv["missing_in_engine"] == []
    assert inv["stars_missing_mieu_list"] == ["tu"]

    assert d["uniformity"]["non_uniform_stars"] == []
    assert d["uniformity"]["menh_uniform_43200_each"] is True

    locks = d["algebraic_locks_mod12"]
    assert locks["sum_hinh_plus_truong_mod12"] == [9]
    assert locks["pair_diffs"]["Diêu-Hình"] == [4]
    assert locks["khoc_equals_tu_count"] == 86400
    assert locks["khoc_equals_menh_count"] == 43200
    assert locks["dai_han_direction_flipped_vs_mainstream_count"] == 518400

    pol = d["polarity_analysis"]
    assert pol["mean_matched_out_of_18"] == 9.0
    assert pol["hist_total_out_of_18"] == {"6": 129600, "8": 129600, "10": 129600, "12": 129600}
    assert pol["hist_group_a_no_khong_out_of_11"] == {"4": 259200, "7": 259200}
    assert pol["hist_group_b_out_of_4"] == {"1": 259200, "3": 259200}

    cung = d["cung_rules_audit"]
    assert cung["palace_count"] == 10
    assert cung["total_rules"] == 203
    assert cung["dup_prefix_line_id_count"] == 203
    assert cung["dup_full_key_count"] == 0
    assert cung["missing_standard_palaces"] == ["Mệnh", "Tài Bạch", "Phụ Mẫu"]
    assert cung["dup_hv_count"] == 8

    tq = d["thien_quan_36_audit"]
    assert tq["total_archetypes"] == 36
    assert tq["unique_hour_khac_pairs"] == 36
    assert tq["empty_summary_vi"] == 0


def test_dot75_live_khoc_tu_theorem_and_md_tokens() -> None:
    # Verify Khoc == Tu occurs exclusively on Mao and Dau year branches
    hits = [
        yb for yb in ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
        if cast_chieu_dom_kinh("Giáp", yb, 1, "Tý", "nam")["stars"]["Khốc"]
        == cast_chieu_dom_kinh("Giáp", yb, 1, "Tý", "nam")["stars"]["Tử"]
    ]
    assert hits == ["Mão", "Dậu"]

    # Check Van mieu_palaces are all Yang palaces directly from source JSON (explaining 50% match_or_mieu)
    phi = json.loads((ROOT / "data" / "tu_vi" / "chieu_dom_kinh_18_phi_tinh.json").read_text(encoding="utf-8"))
    van = next(x for x in phi["phi_tinh_9_duong"] if x["id"] == "van")
    assert set(van["an_position_mieu"]) <= set(phi["duong_palaces"])
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    by_id = {x["id"]: x for x in d["polarity_analysis"]["per_star"]}
    assert by_id["van"]["match_or_mieu_pct"] == 50.0
    assert by_id["tu"]["match_or_mieu_pct"] == 50.0

    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "17.280", "43.200", "86.400", "16,6667%", "129.600",
        "203 / 203", "r004-r004-l001", "Mệnh", "Tài Bạch", "Phụ Mẫu",
        "Tướng Mạo", "100,0%", "0 / 300", "36 / 36", "75,0%", "388.800",
    ):
        assert tok in md, f"Missing token {tok!r}"
