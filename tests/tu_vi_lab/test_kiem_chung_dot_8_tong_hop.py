# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 8 tổng hợp: N=120 Lưu Niên Jaccard, Meton 2014–2032, Hợp Tuổi 3.600 & TT_161."""
from __future__ import annotations

from scripts.tu_vi_lab.kiem_chung_dot_8_tong_hop import run_dot_8_audit


def test_dot_8_full_n120_and_cross_invariants():
    res = run_dot_8_audit(n_profiles=120, seed=20270801)
    assert res["llm_calls"] == 0
    assert res["pii_records"] == 0
    assert res["n_profiles"] == 120

    # 120 hồ sơ → 120*119/2 = 7.140 cặp duy nhất; khóa chống Barnum mean_jaccard < 0.15
    for key in ("luu_nien_jaccard_2027_dinh_mui", "luu_nien_jaccard_2025_at_ty_nhuan_6"):
        j = res[key]
        assert j["n_pairs"] == 7140
        assert 0.0 < j["mean_jaccard"] < 0.15, f"{key}: mean_jaccard={j['mean_jaccard']}"

    # Chu kỳ Meton 19 năm đúng 7 năm nhuận âm lịch
    meton = res["meton_2014_2032"]
    assert meton["n_years"] == 19
    assert meton["n_leap_years"] == 7
    assert meton["tet_dates"]["2027"] == "2027-02-06"
    assert meton["leap_years"]["2025"] == 6

    # Giao hoán tuyệt đối trên đủ 3.600 cặp Hoa Giáp
    ht = res["hop_tuoi_3600"]
    assert ht["asymmetry_violations"] == 0
    assert sum(ht["chi_144_counts"].values()) == 144
    assert sum(ht["hoa_giap_3600_bands"].values()) == 3600

    # Khớp chuẩn TT_161
    pw = res["brightness_agreement_tt161"]["pairwise_agreement"]
    assert pw["tan_bien_vs_toan_thu_zh"] == {"common_cells": 161, "exact_match_cells": 54, "exact_match_pct": 33.54}
    assert pw["tan_bien_vs_trung_chau"] == {"common_cells": 168, "exact_match_cells": 61, "exact_match_pct": 36.31}
    assert pw["toan_thu_zh_vs_trung_chau"] == {"common_cells": 161, "exact_match_cells": 102, "exact_match_pct": 63.35}
