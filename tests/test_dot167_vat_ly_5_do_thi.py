"""Kiểm thử tái lập không ghi đĩa cho Chuyên khảo 03 Phong Thủy (`PT6–PT7`, Đợt 167)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "phong_thuy_lab"))

import kiem_chung_vat_ly_5_do_thi as mod  # noqa: E402


def test_vat_ly_5_do_thi_and_la_ban_36000_match_saved_json():
    saved_path = mod.OUT_PATH
    before_bytes = saved_path.read_bytes()
    before_mtime = saved_path.stat().st_mtime_ns

    live = mod.run_all(write=False)

    assert saved_path.read_bytes() == before_bytes
    assert saved_path.stat().st_mtime_ns == before_mtime
    assert live == json.loads(before_bytes.decode("utf-8"))

    cities = {c["name"]: c for c in live["pt6_cities_360_sweep"]}
    assert list(cities.keys()) == ["Hà Nội", "Huế", "Đà Nẵng", "TP.HCM", "Cà Mau"]
    for c in cities.values():
        assert c["best_score"] == 90.0
        assert c["best_deg"] == 135
        assert c["worst_score"] == 5.3
        assert c["worst_deg"] == 258
        assert c["west_265_score"] == 5.8
        assert c["summer_noon_side"] == "Bắc"
        assert c["winter_noon_side"] == "Nam"
        assert sum(c["grades_360"].values()) == 360
        assert c["dong_minus_tay"] >= 44.0

    assert cities["Cà Mau"]["lat_cold_weight"] == 0.2
    assert cities["TP.HCM"]["dong_tu_avg"] == cities["Cà Mau"]["dong_tu_avg"]
    assert cities["TP.HCM"]["tay_tu_avg"] == cities["Cà Mau"]["tay_tu_avg"]

    lb = live["pt7_la_ban_24_son_36000"]
    assert lb["grid_points"] == 36000
    assert lb["son_count"] == 24
    assert lb["toa_huong_tam_nguyen_long_preserved"] == 24
    assert lb["symbol_types"] == {"can": 8, "chi": 12, "quái": 4}
    assert lb["tam_nguyen_long_counts"] == {"Nhân": 8, "Thiên": 8, "Địa": 8}
    assert sum(z["points"] for z in lb["boundary_zones"].values()) == 36000
    assert lb["boundary_zones"]["dai_khong_vong"]["points"] == 2408
    assert lb["boundary_zones"]["kiem_huong"]["points"] == 12016
    assert lb["boundary_zones"]["chinh_huong"]["points"] == 21576

    flips = {r["location"]: r for r in lb["declination_flips"]}
    assert flips["Hà Nội"]["son_flip_pct"] == 10.0
    assert flips["Hà Nội"]["quai_flip_pct"] == 3.33
    assert flips["Biên giới Bắc"]["son_flip_pct"] == 13.33
    assert flips["Biên giới Bắc"]["quai_flip_pct"] == 4.44
    for r in flips.values():
        assert r["son_flip_count"] == 3 * r["quai_flip_count"]
