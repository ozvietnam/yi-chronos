# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 14: bác bỏ tuyên bố quá mức 'tam hợp = chuỗi ngũ-hành-SINH 100%'."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab.kiem_dinh_tam_hop_ngu_hanh import run_tam_hop_audit


def test_dot14_tam_hop_monte_carlo_matches_snapshot():
    res = run_tam_hop_audit()
    assert res["n_main_stars"] == 14
    assert res["groups"]["tu_vu_liem"]["valid_sinh_chain_combos"] == 1
    assert res["groups"]["sat_pha_tham"]["valid_sinh_chain_combos"] == 2
    assert res["groups"]["sat_pha_tham"]["total_element_combos"] == 4
    assert res["groups"]["co_nguyet_dong_luong"]["first_element_is_sinh_chain"] is False
    assert res["groups"]["phu_tuong"]["first_element_is_sinh_chain"] is False
    assert res["groups"]["cu_nhat"]["first_element_is_sinh_chain"] is False

    mc = res["monte_carlo"]
    assert mc["iterations"] == 50_000
    assert mc["p_both_triples_sinh_first_element"] > 0.05
    assert mc["p_both_triples_sinh_allowing_dual_elements"] > 0.05
    assert mc["reject_h0_at_005"] is False

    pol = res["q4_phu_thi_polarity"]
    assert pol["total_lines"] == 786
    assert pol["pos_keyword_lines"] + pol["neg_keyword_lines"] - pol["both_pos_and_neg_lines"] + pol["neutral_lines"] == 786

    snap_path = Path(__file__).resolve().parents[1] / "docs/nghien-cuu-tu-vi/so-lieu-dot-14-tam-hop.json"
    assert json.loads(snap_path.read_text(encoding="utf-8")) == res
