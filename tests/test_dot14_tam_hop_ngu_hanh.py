# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 14: tổ hợp chính xác bác bỏ 'tam hợp = chuỗi ngũ-hành-SINH 100%' & đếm ranh giới từ Q4."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab.kiem_dinh_tam_hop_ngu_hanh import run_tam_hop_audit


def test_dot14_tam_hop_exact_combinatorics_matches_snapshot():
    res = run_tam_hop_audit()
    assert res["n_main_stars"] == 14
    assert res["groups"]["tu_vu_liem"]["valid_chain_orders"] == [["hỏa", "thổ", "kim"]]
    assert res["groups"]["tu_vu_liem"]["valid_sinh_chain_combos_fixed_order"] == 0
    assert res["groups"]["sat_pha_tham"]["valid_chain_orders"] == [["kim", "thủy", "mộc"], ["thủy", "mộc", "hỏa"]]
    assert res["groups"]["sat_pha_tham"]["valid_sinh_chain_combos_fixed_order"] == 1
    assert res["groups"]["co_nguyet_dong_luong"]["first_element_is_sinh_chain_any_perm"] is False
    assert res["groups"]["phu_tuong"]["first_element_is_sinh_chain_any_perm"] is False
    assert res["groups"]["cu_nhat"]["first_element_is_sinh_chain_any_perm"] is False

    ex = res["exact_combinatorics"]
    assert ex["total_ordered_disjoint_triple_pairs"] == 60_060
    assert ex["both_first_count"] == 3_864
    assert ex["at_least_one_first_count"] == 27_156
    assert ex["both_dual_count"] == 6_126
    assert ex["p_both_triples_sinh_first_element"] > 0.05
    assert ex["p_both_triples_sinh_allowing_dual_elements"] > 0.05
    assert ex["reject_h0_at_005"] is False

    pol = res["q4_phu_thi_polarity_word_boundary"]
    assert pol["total_lines"] == 786
    assert pol["pos_keyword_lines"] == 283
    assert pol["neg_keyword_lines"] == 204
    assert pol["both_pos_and_neg_lines"] == 67
    assert pol["neutral_lines"] == 366
    assert pol["pos_keyword_lines"] + pol["neg_keyword_lines"] - pol["both_pos_and_neg_lines"] + pol["neutral_lines"] == 786

    snap_path = Path(__file__).resolve().parents[1] / "docs/nghien-cuu-tu-vi/so-lieu-dot-14-tam-hop.json"
    assert json.loads(snap_path.read_text(encoding="utf-8")) == res
