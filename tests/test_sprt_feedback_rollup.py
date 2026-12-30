# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 10: vòng tổng hợp phản hồi ẩn danh SPRT + Wilson 95% + rào chống PII."""
from __future__ import annotations

import pytest

from engine.yi_wiki.sprt_feedback_rollup import (
    rollup_anonymous_feedback,
    wald_sprt_decision,
    wilson_95_interval,
)


def test_rejects_pii_and_unknown_columns_fail_closed():
    for bad_key in ("user_id", "person_key", "note", "email", "phone", "birth_date", "name", "ip", "full_name"):
        with pytest.raises(ValueError, match="PII"):
            rollup_anonymous_feedback(
                [{"outcome": "dung", "zi_convention": "early", "count": 5, bad_key: "secret"}]
            )
    with pytest.raises(ValueError, match="zi_convention"):
        rollup_anonymous_feedback([{"outcome": "dung", "zi_convention": "user@example.com", "count": 5}])
    with pytest.raises(ValueError, match="count"):
        rollup_anonymous_feedback([{"outcome": "dung", "zi_convention": "early", "count": True}])
    with pytest.raises(ValueError, match="count"):
        rollup_anonymous_feedback([{"outcome": "dung", "zi_convention": "early", "count": -1}])
    # Kiểm đồng bộ min_n giữa wilson_95 và sprt
    r_min50 = rollup_anonymous_feedback(
        [{"outcome": "dung", "zi_convention": "early", "count": 30}, {"outcome": "khong_dung", "zi_convention": "early", "count": 5}],
        min_n=50,
    )
    assert r_min50["overall"]["wilson_95"]["status"] == "chua_du_mau"
    assert r_min50["overall"]["sprt"]["decision"] == "chua_du_mau"
    with pytest.raises(ValueError, match="Khóa lạ"):
        rollup_anonymous_feedback([{"outcome": "dung", "zi_convention": "early", "count": 5, "foo": 1}])
    with pytest.raises(ValueError, match="outcome"):
        rollup_anonymous_feedback([{"outcome": "trung_lon", "zi_convention": "early", "count": 5}])


def test_pending_separated_and_small_sample_hides_percentage():
    res = rollup_anonymous_feedback(
        [
            {"outcome": "dung", "zi_convention": "early", "count": 12},
            {"outcome": "gan_dung", "zi_convention": "early", "count": 5},
            {"outcome": "khong_dung", "zi_convention": "early", "count": 8},
            {"outcome": "dang_theo_doi", "zi_convention": "early", "count": 40},
        ]
    )
    ov = res["overall"]
    assert res["zero_pii_verified"] is True
    assert ov["n_resolved"] == 25
    assert ov["n_pending_dang_theo_doi"] == 40
    assert ov["wilson_95"]["status"] == "chua_du_mau"
    assert ov["wilson_95"]["rate"] is None
    assert ov["sprt"]["decision"] == "chua_du_mau"


def test_wilson95_and_bonferroni_sprt_decisions():
    # N = 200, 140 đúng (70%) → vượt biên trên hỗ trợ H1
    res_h1 = rollup_anonymous_feedback(
        [
            {"outcome": "dung", "zi_convention": "late", "count": 140},
            {"outcome": "khong_dung", "zi_convention": "late", "count": 60},
            {"outcome": "dang_theo_doi", "zi_convention": "late", "count": 15},
        ]
    )
    ov1 = res_h1["overall"]
    assert ov1["wilson_95"]["status"] == "du_mau"
    assert ov1["wilson_95"]["rate"] == 0.7
    assert ov1["wilson_95"]["low_95"] < 0.7 < ov1["wilson_95"]["high_95"]
    assert ov1["sprt"]["alpha_bonferroni"] == 0.008333
    assert ov1["sprt"]["decision"] == "ung_ho_h1_vuot_nen"

    # N = 200, 100 đúng (50%) → rơi về biên dưới hỗ trợ H0
    d_h0 = wald_sprt_decision(100, 200)
    assert d_h0["decision"] == "ung_ho_h0_khong_vuot_nen"
    assert d_h0["llr"] <= d_h0["lower_bound"]

    # N = 40, 23 đúng (57.5%) → tiếp tục thu thập
    d_mid = wald_sprt_decision(23, 40)
    assert d_mid["decision"] == "tiep_tuc_thu_thap"

    # Kiểm strict_hit_only=False gộp cả gan_dung
    res_soft = rollup_anonymous_feedback(
        [
            {"outcome": "dung", "zi_convention": "early", "count": 15},
            {"outcome": "gan_dung", "zi_convention": "early", "count": 10},
            {"outcome": "khong_dung", "zi_convention": "early", "count": 15},
        ],
        strict_hit_only=False,
    )
    assert res_soft["overall"]["wilson_95"]["hits"] == 25
    assert res_soft["overall"]["wilson_95"]["n"] == 40
    assert wilson_95_interval(25, 40)["rate"] == 0.625
