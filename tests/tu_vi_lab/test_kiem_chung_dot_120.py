"""Kiểm thử hồi quy Đợt 120 — Chuyên khảo 56: đường cong vận hạn life_arc & lỗi nhảy tháng anchor_day=15."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.van_han import _solar_month_to_lunar  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-120.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/56-GIAI-PHAU-DUONG-CONG-VAN-HAN-LIFE-ARC-VA-ANCHOR-15.md"


def test_dot120_life_arc_flood_and_anchor_15() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")

    dv = d["layers"]["dai_van_2_tang"]
    ln = d["layers"]["luu_nien_3_tang"]
    nm = d["layers"]["luu_nguyet_4_tang"]

    assert (dv["n_points"], ln["n_points"], nm["n_points"]) == (4800, 9600, 2880)
    assert dv["diem_quay"]["pct"] == 49.5
    assert ln["diem_quay"]["pct"] == 91.42
    assert nm["diem_quay"]["pct"] == 100.0
    assert nm["duong_hanh"]["TĨNH"]["count"] == 0
    assert ln["duong_hanh"]["CẨN"]["pct"] == 59.25
    assert nm["duong_hanh"]["CẨN"]["pct"] == 62.5
    assert nm["counterfactual_song_ky_only"]["TĨNH"]["pct"] == 37.15

    # Xác nhận sống lỗi anchor_day=15 (2010 lặp tháng 1 âm, 2026 nhảy cóc tháng 4 âm)
    a15 = d["anchor_15_calendar_1950_2049"]
    assert a15["dup_count"] == 4
    assert a15["skipped_lunar_year_count"] == 41
    assert _solar_month_to_lunar(2010, 2, 15)[:3] == (2010, 1, False)
    assert _solar_month_to_lunar(2010, 3, 15)[:3] == (2010, 1, False)
    assert _solar_month_to_lunar(2026, 5, 15)[:3] == (2026, 3, False)
    assert _solar_month_to_lunar(2026, 6, 15)[:3] == (2026, 5, False)

    for tok in ("49,50%", "91,42%", "100,00%", "59,25%", "62,5%", "0,0%", "41 / 100", "37,15%", "2026-05-15"):
        assert tok in md, f"Thiếu số liệu: {tok}"
