# -*- coding: utf-8 -*-
"""Kiểm chứng tính nhất quán & tái lập của báo cáo thực chứng Đợt 7."""
from __future__ import annotations

import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-7.json"
_MD = _ROOT / "docs/nghien-cuu-bat-tu/07-DO-NEN-TUONG-HOP-BAT-TU-THAN-SO-VA-TET-2027.md"


def test_dot_7_json_and_report_consistency() -> None:
    data = json.loads(_JSON.read_text(encoding="utf-8"))
    ts = data["than_so_exact_9_pow_8"]
    assert ts["total_combinations"] == 43046721
    assert ts["min_pct"] == 33 and ts["max_pct"] == 100
    assert abs(ts["mean_pct"] - 71.1954) < 0.001

    bt = data["bat_tu_compat_1950_2009"]
    assert bt["nam_nu_seed_2027"]["min_score"] == -6
    assert bt["nam_nu_seed_2027"]["max_score"] == 11
    assert bt["cung_gioi_seed_2027"]["min_score"] == -6
    assert bt["cung_gioi_seed_2027"]["max_score"] == 9
    assert abs(bt["nam_nu_seed_2027"]["mean_score"] - bt["nam_nu_seed_42"]["mean_score"]) < 0.1
    assert abs(bt["cung_gioi_seed_2027"]["mean_score"] - bt["cung_gioi_seed_42"]["mean_score"]) < 0.1

    tet = data["tet_dinh_mui_2027_khai_truong_10_days"]
    assert len(tet) == 10
    assert tet[0]["date"] == "2027-02-06" and tet[0]["lunar"] == "01/01"
    assert tet[8]["date"] == "2027-02-14" and tet[8]["day_can_chi"] == "Giáp Tý"
    assert all(r["n_auspicious_hours"] == 6 for r in tet)

    md = _MD.read_text(encoding="utf-8")
    for tok in ("43.046.721", "71,20", "2027-02-06", "2027-02-14", "Giáp Tý", "Tam Nương"):
        assert tok in md, tok
