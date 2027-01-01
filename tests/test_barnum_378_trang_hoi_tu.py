# -*- coding: utf-8 -*-
"""Hồi quy [378-BARNUM-01] & [378-2026-01]: phân hóa Tầng 1 Trang Hội Tụ, số chủ 11/22/33, ngữ pháp & seed ngoài mẫu."""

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


def _check_style(res: dict) -> None:
    ov = res["plain_overview"]
    assert ") (" not in ov["tempo_vi"]
    assert "trụ " not in ov["tempo_vi"]
    assert ov["imagery_vi"].lower().count("tựa ") < 2
    for k in _OV_FIELDS:
        s = ov[k]
        assert s and s[0].isupper(), f"overview.{k} không viết hoa đầu câu: {s}"
        assert "  " not in s and "ADR-" not in s and "máy chủ" not in s.lower() and "Nô Bộc" not in s and "?" not in s
    for dom_key in _DOM_FIELDS:
        s = res["domains"][dom_key]["plain_summary_vi"]
        assert s and s[0].isupper(), f"{dom_key} không viết hoa đầu câu: {s}"
        assert "  " not in s and "ADR-" not in s and "máy chủ" not in s.lower() and "Nô Bộc" not in s and "?" not in s
        assert "; Vận " not in s
        assert ") (" not in s, f"{dom_key} dính ') (': {s}"
        assert "ưu tiên ưu tiên" not in s.lower(), f"{dom_key} lặp 'ưu tiên': {s}"
        assert "gặp chuyên môn" not in s.lower(), f"{dom_key} còn 'gặp chuyên môn': {s}"
        assert "; giữ rà " not in s and "; giữ trao đổi " not in s, f"{dom_key} lỗi '; giữ <động từ>': {s}"


def _sample_charts(seed: int, n: int) -> list[dict]:
    rng = random.Random(seed)
    return [
        attach_plain_tiers(
            build_trang_hoi_tu(
                birth_datetime_local=f"{rng.randint(1965, 2005):04d}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}T{rng.randint(0, 23):02d}:{rng.choice([0, 15, 30, 45]):02d}:00",
                gender=rng.choice(["nam", "nữ"]),
                timezone="Asia/Ho_Chi_Minh",
            )
        )
        for _ in range(n)
    ]


def test_trang_hoi_tu_tier1_non_barnum_same_tempo_pair() -> None:
    p3 = attach_plain_tiers(
        build_trang_hoi_tu(birth_datetime_local="1979-07-12T14:20:00", gender="nữ", timezone="Asia/Ho_Chi_Minh")
    )
    p4 = attach_plain_tiers(
        build_trang_hoi_tu(birth_datetime_local="1968-03-21T00:05:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    )
    _check_style(p3)
    _check_style(p4)
    o3, o4 = p3["plain_overview"], p4["plain_overview"]
    assert _jaccard_4gram(json.dumps(o3, ensure_ascii=False), json.dumps(o4, ensure_ascii=False)) < 0.45
    for k in _OV_FIELDS:
        assert _jaccard_4gram(o3[k], o4[k]) < 0.45
    for dom_key in _DOM_FIELDS:
        assert _jaccard_4gram(p3["domains"][dom_key]["plain_summary_vi"], p4["domains"][dom_key]["plain_summary_vi"]) < 0.45


def test_trang_hoi_tu_tier1_30_charts_seed42_zero_collisions() -> None:
    charts = _sample_charts(42, 30)
    for res in charts:
        _check_style(res)
    for i in range(len(charts)):
        for j in range(i + 1, len(charts)):
            for k in _OV_FIELDS:
                score = _jaccard_4gram(charts[i]["plain_overview"][k], charts[j]["plain_overview"][k])
                assert score < 0.45, f"({i},{j}) overview.{k} Jaccard={score:.4f}"
            for dom_key in _DOM_FIELDS:
                score = _jaccard_4gram(
                    charts[i]["domains"][dom_key]["plain_summary_vi"],
                    charts[j]["domains"][dom_key]["plain_summary_vi"],
                )
                assert score < 0.45, f"({i},{j}) {dom_key} Jaccard={score:.4f}"


def test_trang_hoi_tu_tier1_out_of_sample_100_charts_seed123() -> None:
    charts = _sample_charts(123, 100)
    for res in charts:
        _check_style(res)
    total_checks = 0
    hits = 0
    for i in range(len(charts)):
        for j in range(i + 1, len(charts)):
            for k in _OV_FIELDS:
                total_checks += 1
                if _jaccard_4gram(charts[i]["plain_overview"][k], charts[j]["plain_overview"][k]) >= 0.45:
                    hits += 1
            for dom_key in _DOM_FIELDS:
                total_checks += 1
                if (
                    _jaccard_4gram(
                        charts[i]["domains"][dom_key]["plain_summary_vi"],
                        charts[j]["domains"][dom_key]["plain_summary_vi"],
                    )
                    >= 0.45
                ):
                    hits += 1
    # Với 100 lá số ngẫu nhiên (49.500 phép so), tỷ lệ trùng phải << 0.1%
    assert hits / total_checks < 0.001, f"Seed 123 tỷ lệ trùng cao: {hits}/{total_checks}"


def test_plain_tiers_master_numbers_11_22_33_empty_and_edge_tokens() -> None:
    empty = attach_plain_tiers({"overview": {}, "school_details": {}, "domains": {k: {} for k in _DOM_FIELDS}})
    _check_style(empty)

    # Lá số thật có life_path = 33 (MASTER_NUMBERS)
    lp33 = attach_plain_tiers(
        build_trang_hoi_tu(birth_datetime_local="1950-05-22T10:30:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    )
    _check_style(lp33)
    assert lp33["school_details"]["than_so"]["life_path"] == 33
    assert "đường 33" in lp33["plain_overview"]["tension_vi"]
    assert "Đường 33" in lp33["plain_overview"]["action_now_vi"]
    assert "đường 33" in lp33["domains"]["tinh_cam_gia_dao"]["plain_summary_vi"]

    for lp in (11, 22, 33):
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
        _check_style(sample)
        assert f"Đường {lp}" in sample["plain_overview"]["action_now_vi"]
        assert "2027" in sample["plain_overview"]["headline_vi"]
        assert "True" not in sample["plain_overview"]["headline_vi"]

    for bad_yr in (0, "", None, 1800):
        res = attach_plain_tiers(
            {
                "overview": {"dominant_tempo_vi": "Nhịp tiết giảm"},
                "school_details": {"than_so": {"life_path": 3, "personal_year": 2, "target_year": bad_yr}},
                "domains": {k: {} for k in _DOM_FIELDS},
            }
        )
        _check_style(res)
        assert "2027" in res["plain_overview"]["headline_vi"]
