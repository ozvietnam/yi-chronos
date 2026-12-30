# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 9–11 — Xông Đất Tết Đinh Mùi 2027 & tỷ lệ nền 3.600 cặp Hoa Giáp (`0-LLM`, `Zero-PII`)."""
from __future__ import annotations

import pytest

from engine.phong_thuy.xong_dat import (
    audit_xong_dat_base_rates,
    evaluate_xong_dat_pair,
    jiazi_info,
    recommend_xong_dat_for_host,
    year_to_jiazi_index,
)


def test_jiazi_anchors_and_dinh_mui_2027():
    assert jiazi_info(year_to_jiazi_index(1984))["can_chi"] == "Giáp Tý"
    assert jiazi_info(year_to_jiazi_index(1984))["nap_am"] == "Hải Trung Kim"
    assert jiazi_info(year_to_jiazi_index(2027))["can_chi"] == "Đinh Mùi"
    assert jiazi_info(year_to_jiazi_index(2027))["nap_am"] == "Thiên Hà Thủy"


def test_evaluate_clash_and_harmony_2027():
    # Tuổi Sửu (1985 Ất Sửu) xung trực diện năm Đinh Mùi 2027
    clash_year = evaluate_xong_dat_pair(1990, 1985, target_year=2027)
    assert clash_year["has_clash"] is True
    assert clash_year["band"] == "nen_tranh_xung"

    # Tuổi Ngọ (1990 Canh Ngọ) lục hợp Đinh Mùi 2027; 2002 Nhâm Ngọ vừa thiên can hợp Đinh vừa lục hợp Mùi
    good = evaluate_xong_dat_pair(1990, 2002, target_year=2027)
    assert good["has_clash"] is False
    assert any("Thiên can hợp năm Đinh Mùi" in r for r in good["reasons"])
    assert any("Lục hợp năm Đinh Mùi" in r for r in good["reasons"])


def test_recommend_excludes_clash_and_audit_3600_base_rate():
    rec = recommend_xong_dat_for_host(1984, target_year=2027, min_guest_year=1955, max_guest_year=2010, top_k=5)
    assert rec["total_evaluated"] == 56
    assert len(rec["top_guests"]) == 5
    assert all(not g["has_clash"] for g in rec["top_guests"])

    with pytest.raises(ValueError):
        recommend_xong_dat_for_host(1984, min_guest_year=2010, max_guest_year=1990)

    br = audit_xong_dat_base_rates(2027)
    assert br["total_pairs"] == 3600
    assert br["no_clash"]["hit_count"] == 3025
    assert br["bands"]["uu_tien_cao"]["hit_count"] == 548
    assert br["bands"]["kha_hoa"]["hit_count"] == 1417
    assert br["bands"]["trung_binh_hoac_luu_y"]["hit_count"] == 1060
    assert br["bands"]["nen_tranh_xung"]["hit_count"] == 575
    assert br["no_clash"]["ok"] is True
    assert sum(b["hit_count"] for b in br["bands"].values()) == 3600
    assert 80.0 < br["no_clash"]["pct"] < 87.0
    with pytest.raises(ValueError):
        recommend_xong_dat_for_host(1984, top_k=-1)
