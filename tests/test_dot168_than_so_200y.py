"""Kiểm thử tái lập không ghi đĩa cho Chuyên khảo 02 Thần Số Học (`TS1–TS2`, Đợt 168)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "than_so_lab"))

import kiem_chung_than_so_200y as mod  # noqa: E402


def test_than_so_200y_and_compat_81_pow_4_match_saved_json():
    saved_path = mod.OUT_PATH
    before_bytes = saved_path.read_bytes()
    before_mtime = saved_path.stat().st_mtime_ns

    live = mod.run_all(write=False)

    assert saved_path.read_bytes() == before_bytes
    assert saved_path.stat().st_mtime_ns == before_mtime
    assert live == json.loads(before_bytes.decode("utf-8"))

    lp = live["ts1_life_path_200y"]
    assert lp["years"] == [1900, 2099]
    assert lp["total_days"] == 73049
    assert lp["keep_master_per_component"]["11"]["count"] == 4464
    assert lp["keep_master_per_component"]["22"]["count"] == 2463
    assert lp["keep_master_per_component"]["33"]["count"] == 393
    assert "33" not in lp["naive_total_sum"]
    assert lp["masters_keep_total"]["count"] == 7320
    assert lp["masters_naive_total"]["count"] == 6986
    assert lp["method_disagreement_days"]["count"] == 8256
    assert sum(lp["method_disagreement_pairs"].values()) == 8256
    assert lp["years_with_lp33_count"] == 177
    assert lp["years_without_lp33_count"] == 23
    assert sum(lp["root_collapsed_1_9"][str(d)]["count"] for d in range(1, 10)) == 73049
    assert sum(v for k, v in lp["lp33_by_decade"].items() if "1930s" <= k <= "1990s") == 252

    cm = live["ts2_compatibility_matrix"]
    assert cm["exact_81_pow_4"]["total_combinations"] == 43046721
    assert cm["exact_81_pow_4"]["mean_pct"] == 71.2
    assert cm["exact_81_pow_4"]["low_pct"] == 11.49
    assert cm["by_root_digit"]["4"]["mean_pct"] == 62.96
    assert cm["digit4_vs_peak_gap_pct"] == 11.11

    ch = live["ts2_chaldean_compounds"]
    assert ch["compound_count"] == 43
    assert ch["contiguous_10_to_52"] is True
    assert ch["single_planet_count"] == 9
    assert ch["empty_fields_count"] == 0
