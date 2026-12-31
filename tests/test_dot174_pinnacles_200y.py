"""Kiểm thử tái lập không ghi đĩa cho Chuyên khảo 03 Thần Số Học (`TS3–TS4`, Đợt 174)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "than_so_lab"))

import kiem_chung_pinnacles_200y as mod  # noqa: E402


def test_pinnacles_and_challenges_200y_match_saved_json():
    saved_path = mod.OUT_PATH
    before_bytes = saved_path.read_bytes()
    before_mtime = saved_path.stat().st_mtime_ns

    live = mod.run_all(write=False)

    assert saved_path.read_bytes() == before_bytes
    assert saved_path.stat().st_mtime_ns == before_mtime
    assert live == json.loads(before_bytes.decode("utf-8"))

    assert live["total_days"] == 73049
    s = live["ts3_summary"]
    assert s["any_pinnacle_master"]["count"] == 22475
    assert s["any_challenge_zero"]["count"] == 25887
    assert s["all_four_challenges_zero"]["count"] == 922

    assert live["ts3_pinnacles"]["P1"]["has_33"] == 200
    assert live["ts3_pinnacles"]["P2"]["has_33"] == 307
    assert live["ts3_pinnacles"]["P3"]["has_33"] == 0
    assert live["ts3_pinnacles"]["P4"]["has_33"] == 210

    proof = live["ts3_p3_33_proof"]
    assert proof["p3_33_triples_with_y_up_to_33"] == []
    assert proof["years_1900_2099_with_y_red_33"] == []
    assert proof["years_1900_2099_with_y_red_22"] == 7
    assert proof["years_1900_2099_with_y_red_11"] == 12

    assert live["ts4_challenges"]["C3"]["ratio_1_over_8"] == 40.37
    assert live["ts4_challenges"]["C3"]["values"]["1"]["count"] == 18935
    assert live["ts4_challenges"]["C3"]["values"]["8"]["count"] == 469
    assert live["ts4_theoretical_uniform"]["c3_ratio_1_over_8"] == 48.0
