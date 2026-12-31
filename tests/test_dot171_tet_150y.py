"""Kiểm thử tái lập không ghi đĩa cho Chuyên khảo 05 (`TET150`, Đợt 171)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "phong_thuy_lab"))

import kiem_chung_tet_150y as mod  # noqa: E402


def test_tet_150y_matches_saved_json_and_invariants():
    saved_path = mod.OUT_PATH
    before_bytes = saved_path.read_bytes()
    before_mtime = saved_path.stat().st_mtime_ns

    live = mod.run_all(write=False)

    assert saved_path.read_bytes() == before_bytes
    assert saved_path.stat().st_mtime_ns == before_mtime
    assert live == json.loads(before_bytes.decode("utf-8"))

    assert live["total_tet_days"] == 150
    s = live["summary"]
    assert s["hoang_dao"]["count"] == 77
    assert s["flagged_ky"]["count"] == 13
    assert s["clean_hoang_dao"]["count"] == 77
    assert s["hoang_dao_and_ky"] == 0
    assert s["hac_in_heaven"]["count"] == 42
    assert s["hac_overlap_hy_tai"]["count"] == 34
    assert s["longest_clean_hd_streak"] == {"length": 8, "start_year": 1901, "end_year": 1908}
    assert s["tied_longest_clean_hd_streaks"] == [
        {"length": 8, "start_year": 1901, "end_year": 1908},
        {"length": 8, "start_year": 2024, "end_year": 2031},
    ]

    assert live["flag_counts"] == {"Nguyệt Phá": 13}
    assert len(live["flagged_years"]) == 13
    assert all(r["truc"] == "Phá" for r in live["flagged_years"])
    dan_count = sum(1 for r in live["flagged_years"] if r["solar_month_branch"] == "Dần")
    suu_count = sum(1 for r in live["flagged_years"] if r["solar_month_branch"] == "Sửu")
    assert (dan_count, suu_count) == (8, 5)

    w = {r["year"]: r for r in live["window_2024_2035"]}
    assert all(
        w[y]["is_hoang_dao"] and not w[y]["flags_ky"] and w[y]["label_vi"] == "Rất thuận (tham khảo)"
        for y in range(2024, 2032)
    )
    assert w[2027]["day_pillar"] == "Bính Thìn"
    assert w[2027]["hac_overlap"] is True
