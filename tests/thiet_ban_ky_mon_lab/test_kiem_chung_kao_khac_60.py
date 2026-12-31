"""Kiểm thử tái lập không ghi đĩa cho Chuyên khảo 04 Thiết Bản (`TB6–TB7`, Đợt 166)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "thiet_ban_ky_mon_lab"))

import kiem_chung_kao_khac_60 as mod  # noqa: E402
from engine.thiet_ban.kao_khac import kao_khac_cha_me  # noqa: E402


def test_kao_khac_60_matches_saved_json_and_invariants():
    saved_path = mod.OUT_PATH
    before_bytes = saved_path.read_bytes()
    before_mtime = saved_path.stat().st_mtime_ns

    live = mod.run_all(write=False)

    assert saved_path.read_bytes() == before_bytes
    assert saved_path.stat().st_mtime_ns == before_mtime
    assert live == json.loads(before_bytes.decode("utf-8"))

    r60 = live["tb6_hoa_giap_60"]
    assert r60["total_pairs"] == 60
    assert r60["reachable_upper_count"] == 8
    assert r60["reachable_lower_count"] == 4
    assert r60["distinct_hexagrams"] == 27
    assert r60["parity_allowed_hexagrams"] == 32
    assert len(r60["unreachable_within_parity_allowed"]) == 5
    assert r60["missing_palace_elements"] == ["thủy"]
    assert r60["sources"] == {"hien": 48, "phuc_than": 12}
    assert r60["hien_zero_zodiac"] == ["Dần", "Mão", "Thân", "Dậu"]
    assert r60["total_zero_zodiac"] == ["Dần", "Thân", "Dậu"]
    assert r60["top3_ty_ngo_hoi_count"] == 30
    assert r60["chi2_vs_uniform_df11"] == 36.4
    assert r60["zero_match_parent_pairs_out_of_144"] == 9
    assert r60["multi_hien_cases"] == 35
    assert r60["multi_hien_distinct_chi_cases"] == 28
    assert r60["multi_phuc_cases"] == 0

    assert live["tb6_unrestricted_120_summary"]["exact_2x_hoa_giap_60"] is True
    assert live["tb6_all_64_hexagrams"]["selected_zero_zodiac"] == []
    assert live["tb6_all_64_hexagrams"]["any_visible_zero_zodiac"] == []

    ld = live["tb7_luu_do_tables"]
    assert ld["constant_offset_khon_minus_can"] == 602
    assert ld["all_12_offset_constant"] is True
    assert ld["overlap_between_can_and_khon"] is False
    assert ld["parity_step_all_50"] is True

    # Ghi chú API mới phản ánh đúng số liệu hậu Phục Thần và không rò mã ADR.
    sample = kao_khac_cha_me("Giáp", "Tý")
    note = sample["adr_0002_note"]
    assert "ADR-0002" not in note
    assert "Lưu ý học thuật" in note
    assert "48/60" in note and "12/60" in note and "23/144" in note
    assert "Dần/Thân/Dậu" in note and "3/60" in note
