# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 433 (v3-roadmap #14, #21, #24):
- Bổ sung Không Vong (tái dùng `khong_vong_cua_ngay`), Nhị thập bát tú của quẻ (tái dùng `primary_xiu_dict`).
- Bổ sung `the_dung_relation.rationale_vi` nêu rõ cặp hành Thể–Dụng.
- Bổ sung `day_pillar_shift_note` ở ranh giờ Tý (23:00–00:59).
"""
from __future__ import annotations

import re

from engine.bat_tu.than_sat import khong_vong_cua_ngay
from engine.mai_hoa.cast import cast_mai_hoa_day_hours, cast_mai_hoa_hourly


def test_dot433_rationale_xiu_and_khong_vong() -> None:
    rows = cast_mai_hoa_day_hours("2027-02-06", timezone="Asia/Ho_Chi_Minh")
    assert len(rows) == 12
    day_stem, day_branch = rows[0]["ganzhi"]["day"].split()
    expected_void = list(khong_vong_cua_ngay(day_stem, day_branch))
    void_hits = 0
    for row in rows:
        rel = row["the_dung_relation"]
        assert row["the"]["element"].title() in rel["rationale_vi"]
        assert row["dung"]["element"].title() in rel["rationale_vi"]
        assert not re.search(r"\b(hung|cát)\b", rel["rationale_vi"], flags=re.IGNORECASE)

        kv = row["khong_vong"]
        assert kv["void_branches"] == expected_void
        assert kv["hour_in_void"] == (row["hour_branch"] in expected_void)
        assert kv["note_vi"]
        if kv["hour_in_void"]:
            void_hits += 1

        xiu = row["primary_xiu"]
        assert xiu["name_vi"]
        assert xiu["quadrant"] in {"Đông", "Bắc", "Tây", "Nam"}
        assert 0 <= xiu["index"] <= 27

    assert void_hits == 2


def test_dot433_day_pillar_shift_note_only_in_ty_boundary() -> None:
    late = cast_mai_hoa_hourly("2027-02-06T23:15:00", timezone="Asia/Ho_Chi_Minh")
    early = cast_mai_hoa_hourly("2027-02-07T00:30:00", timezone="Asia/Ho_Chi_Minh")
    mid = cast_mai_hoa_hourly("2027-02-07T14:00:00", timezone="Asia/Ho_Chi_Minh")
    before_ty = cast_mai_hoa_hourly("2027-02-06T22:59:00", timezone="Asia/Ho_Chi_Minh")
    after_ty = cast_mai_hoa_hourly("2027-02-07T01:00:00", timezone="Asia/Ho_Chi_Minh")
    # Kiểm chứng chuỗi ISO có Z / +00:00 quy đổi đúng sang giờ Việt Nam (UTC+7)
    utc_is_ty = cast_mai_hoa_hourly("2027-02-06T16:15:00Z", timezone="Asia/Ho_Chi_Minh")
    utc_offset_is_ty = cast_mai_hoa_hourly("2027-02-06T17:30:00+00:00", timezone="Asia/Ho_Chi_Minh")
    utc_not_ty = cast_mai_hoa_hourly("2027-02-06T23:15:00Z", timezone="Asia/Ho_Chi_Minh")
    assert late["day_pillar_shift_note"] and "23:00" in late["day_pillar_shift_note"]
    assert early["day_pillar_shift_note"] and "00:00" in early["day_pillar_shift_note"]
    assert mid["day_pillar_shift_note"] is None
    assert before_ty["day_pillar_shift_note"] is None
    assert after_ty["day_pillar_shift_note"] is None
    assert utc_is_ty["day_pillar_shift_note"] is not None
    assert utc_offset_is_ty["day_pillar_shift_note"] is not None
    assert utc_not_ty["day_pillar_shift_note"] is None
