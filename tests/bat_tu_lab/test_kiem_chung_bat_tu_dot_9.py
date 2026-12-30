# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 9: khóa tính nhất quán giữa `so-lieu-dot-9.json` và báo cáo `09-*.md`."""
from __future__ import annotations

import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-9.json"
_MD = _ROOT / "docs/nghien-cuu-bat-tu/09-KY-MON-HAI-PHAI-VA-MA-TRAN-60-TUOI-TET-2027.md"


def test_dot_9_json_and_report_consistency() -> None:
    data = json.loads(_JSON.read_text(encoding="utf-8"))
    md = _MD.read_text(encoding="utf-8")

    assert data["zero_pii"] is True and data["zero_llm"] is True

    rnd = data["ky_mon_divergence"]["random_2020_2029"]
    assert rnd["n"] == 1000
    assert rnd["cuc_diff"] == 395 and rnd["cuc_diff_pct"] == 39.5
    assert rnd["top_di_xa_diff"] == 331 and rnd["top_di_xa_diff_pct"] == 33.1
    assert rnd["top_khoi_nghiep_diff"] == 335 and rnd["top_khoi_nghiep_diff_pct"] == 33.5

    tet_km = data["ky_mon_divergence"]["tet_2027_mung_1_10"]
    assert tet_km["n_hours_total"] == 120
    assert tet_km["cuc_diff"] == 32 and tet_km["cuc_diff_pct"] == 26.67
    assert tet_km["top_di_xa_diff"] == 28 and tet_km["top_khoi_nghiep_diff"] == 28
    # Mùng 1 -> Mùng 7 đồng thuận 100%
    assert sum(d["cuc_diff_count"] for d in tet_km["days"][:7]) == 0
    assert [d["cuc_diff_count"] for d in tet_km["days"][7:]] == [8, 12, 12]

    for purpose in ("xuat_hanh", "khai_truong"):
        mat = data["tet_2027_60_age_matrix"][purpose]
        assert mat["n_years"] == 60 and mat["n_evals"] == 600
        assert mat["years_with_at_least_1_clean_hd_no_clash"] == 60
        assert mat["owner_kind_counts"] == {
            "binh_hoa": 550,
            "luc_xung_chi": 30,
            "thien_khac_dia_xung": 20,
        }
        assert sum(mat["tier_totals"].values()) == 600

    for tok in ("39,5%", "33,1%", "33,5%", "26,67%", "23,33%", "60/60", "550", "2027-02-06", "2027-02-14"):
        assert tok in md, f"Missing {tok!r} in report 09"
