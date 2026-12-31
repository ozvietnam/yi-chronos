# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 13 — Toàn cảnh 354 ngày năm Đinh Mùi 2027 & đối xứng 3.600 cặp xông đất."""
from __future__ import annotations

import json

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_13 import OUT_JSON, run_dot_13


def test_dot13_artifact_matches_live_computation() -> None:
    assert OUT_JSON.is_file(), f"Thiếu {OUT_JSON}"
    stored = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    live = run_dot_13()
    assert stored == live, "so-lieu-dot-13.json lệch với run_dot_13() sống"
    assert stored["zero_pii"] is True
    assert stored["zero_llm"] is True


def test_dot13_key_invariants() -> None:
    d = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    t32 = d["tn32_lunar_year_2027"]
    assert t32["n_days"] == 354
    assert t32["n_leap_months"] == 0
    assert t32["n_months_30"] + t32["n_months_29"] == 12
    assert sum(m["n_days"] for m in t32["months"]) == 354
    assert t32["next_tet_2028"] == "2028-01-26"
    assert t32["end_date"] == "2028-01-25"
    assert t32["months"][-1]["n_days"] == 29  # Tháng Chạp 2027 thiếu 29 ngày

    t33 = d["tn33_xong_dat_3600"]
    assert t33["audit_base_rates"]["total_pairs"] == 3600
    assert sum(v["n_pairs"] for v in t33["by_host_branch"].values()) == 3600
    # Năm 2027 Đinh Mùi: chủ nhà tuổi Mùi trùng chi năm -> chỉ tránh 1 chi Sửu (11/12 = 91,67%)
    assert t33["by_host_branch"]["Mùi"]["no_clash_count"] == 275
    assert t33["by_host_branch"]["Mùi"]["no_clash_pct"] == 91.67
    assert t33["by_host_branch"]["Hợi"]["no_clash_count"] == 250
