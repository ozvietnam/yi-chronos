# -*- coding: utf-8 -*-
"""Hồi quy [378-BARNUM-01] & [378-2026-01]: phân hóa Tầng 1 Trang Hội Tụ (4-gram Jaccard < 0.45)."""

from __future__ import annotations

import json
import random

from engine.cross_paradigm.plain_tiers import attach_plain_tiers
from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu

_OV_FIELDS = ("headline_vi", "imagery_vi", "tempo_vi", "tension_vi", "action_now_vi")
_DOM_FIELDS = ("su_nghiep", "tai_chinh", "tinh_cam_gia_dao", "suc_khoe", "thoi_diem_phuong_vi")


def _jaccard_4gram(a: str, b: str) -> float:
    ta, tb = a.lower().split(), b.lower().split()
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def test_trang_hoi_tu_tier1_non_barnum_same_tempo_pair() -> None:
    p3 = attach_plain_tiers(
        build_trang_hoi_tu(birth_datetime_local="1979-07-12T14:20:00", gender="nữ", timezone="Asia/Ho_Chi_Minh")
    )
    p4 = attach_plain_tiers(
        build_trang_hoi_tu(birth_datetime_local="1968-03-21T00:05:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    )
    o3, o4 = p3["plain_overview"], p4["plain_overview"]
    assert _jaccard_4gram(json.dumps(o3, ensure_ascii=False), json.dumps(o4, ensure_ascii=False)) < 0.45
    for k in _OV_FIELDS:
        j = _jaccard_4gram(o3[k], o4[k])
        assert j < 0.45, f"overview.{k} Jaccard quá cao: {j:.4f}"
    for dom_key in _DOM_FIELDS:
        j = _jaccard_4gram(p3["domains"][dom_key]["plain_summary_vi"], p4["domains"][dom_key]["plain_summary_vi"])
        assert j < 0.45, f"{dom_key} Jaccard quá cao: {j:.4f}"


def test_trang_hoi_tu_tier1_30_charts_all_pairs_under_045() -> None:
    rng = random.Random(42)
    charts = []
    for _ in range(30):
        y = rng.randint(1965, 2005)
        m = rng.randint(1, 12)
        d = rng.randint(1, 28)
        hh = rng.randint(0, 23)
        mm = rng.choice([0, 15, 30, 45])
        gender = rng.choice(["nam", "nữ"])
        res = attach_plain_tiers(
            build_trang_hoi_tu(
                birth_datetime_local=f"{y:04d}-{m:02d}-{d:02d}T{hh:02d}:{mm:02d}:00",
                gender=gender,
                timezone="Asia/Ho_Chi_Minh",
            )
        )
        charts.append(res)

    for i in range(len(charts)):
        ov_i = charts[i]["plain_overview"]
        for k in _OV_FIELDS:
            s = ov_i[k]
            assert "  " not in s and "ADR-" not in s and "máy chủ" not in s.lower() and "Nô Bộc" not in s and "?" not in s
        for dom_key in _DOM_FIELDS:
            s = charts[i]["domains"][dom_key]["plain_summary_vi"]
            assert "  " not in s and "ADR-" not in s and "máy chủ" not in s.lower() and "Nô Bộc" not in s and "?" not in s
        for j in range(i + 1, len(charts)):
            for k in _OV_FIELDS:
                score = _jaccard_4gram(ov_i[k], charts[j]["plain_overview"][k])
                assert score < 0.45, f"({i},{j}) overview.{k} Jaccard={score:.4f}"
            for dom_key in _DOM_FIELDS:
                score = _jaccard_4gram(
                    charts[i]["domains"][dom_key]["plain_summary_vi"],
                    charts[j]["domains"][dom_key]["plain_summary_vi"],
                )
                assert score < 0.45, f"({i},{j}) {dom_key} Jaccard={score:.4f}"


def test_plain_tiers_master_numbers_empty_and_edge_tokens() -> None:
    empty = attach_plain_tiers({"overview": {}, "school_details": {}, "domains": {k: {} for k in _DOM_FIELDS}})
    for k in _OV_FIELDS:
        assert empty["plain_overview"][k].strip()
    for dom_key in _DOM_FIELDS:
        assert empty["domains"][dom_key]["plain_summary_vi"].strip()

    for lp in (11, 22):
        sample = attach_plain_tiers(
            {
                "overview": {"dominant_tempo_vi": "Nhịp cân bằng"},
                "school_details": {
                    "bat_tu": {"day_pillar": "Giáp Tý", "hour_pillar": "Bính Dần", "dm_element": "Mộc", "dung_than_element": "Hỏa"},
                    "tu_vi": {"menh_branch": "?", "cuc_element": "Thủy"},
                    "than_so": {"life_path": lp, "personal_year": 5, "target_year": True},
                    "phong_thuy": {"cung_phi": "Khảm"},
                },
                "domains": {k: {} for k in _DOM_FIELDS},
            }
        )
        assert f"Đường {lp}" in sample["plain_overview"]["action_now_vi"]
        assert "2027" in sample["plain_overview"]["headline_vi"]
        assert "?" not in sample["plain_overview"]["action_now_vi"]
        assert "True" not in sample["plain_overview"]["headline_vi"]

    for bad_yr in (0, "", None, 1800):
        res = attach_plain_tiers(
            {
                "overview": {"dominant_tempo_vi": "Nhịp tiết giảm"},
                "school_details": {"than_so": {"life_path": 3, "personal_year": 2, "target_year": bad_yr}},
                "domains": {k: {} for k in _DOM_FIELDS},
            }
        )
        assert "2027" in res["plain_overview"]["headline_vi"]
