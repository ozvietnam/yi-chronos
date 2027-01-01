# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 434 (v3-roadmap #22 & #24 cho Liên Hoa × Bát Tự):
- `dai_van_cross.ta_vs_dung_than.rationale_vi` nêu rõ cả hành Quẻ Chủ & Dụng Thần.
- `branch_interactions.khong_vong` tái dùng `khong_vong_cua_ngay`.
- `branch_interactions.day_pillar_shift_note` cảnh báo ranh giờ Tý (23:00–00:59).
"""
from __future__ import annotations

from engine.bat_tu import cast_bat_tu
from engine.lien_hoa import cast_lien_hoa
from engine.lien_hoa.cross import cross_check_lien_hoa_bat_tu


def test_dot434_lien_hoa_cross_rationale_khong_vong_and_ty_shift() -> None:
    spread = cast_lien_hoa(number_right_hand=15, number_left_hand=22, question_text="Mẫu", gender="nam")
    chart = cast_bat_tu(birth_datetime_local="1990-03-15T08:00", timezone="Asia/Ho_Chi_Minh", gender="nam")

    mid = cross_check_lien_hoa_bat_tu(
        spread, chart, cast_datetime_local="2027-02-07T14:00:00", timezone="Asia/Ho_Chi_Minh"
    )
    rat = mid["dai_van_cross"]["ta_vs_dung_than"]["rationale_vi"]
    ta_el = mid["dai_van_cross"]["ta_element"].title()
    dt_el = mid["dai_van_cross"]["dung_than_element"].title()
    assert ta_el in rat and dt_el in rat
    kv = mid["branch_interactions"]["khong_vong"]
    assert kv is not None and len(kv["void_branches"]) == 2
    assert isinstance(kv["hour_in_void"], bool)
    assert mid["branch_interactions"]["day_pillar_shift_note"] is None

    late = cross_check_lien_hoa_bat_tu(
        spread, chart, cast_datetime_local="2027-02-06T23:30:00", timezone="Asia/Ho_Chi_Minh"
    )
    early = cross_check_lien_hoa_bat_tu(
        spread, chart, cast_datetime_local="2027-02-07T00:15:00", timezone="Asia/Ho_Chi_Minh"
    )
    utc_is_ty = cross_check_lien_hoa_bat_tu(
        spread, chart, cast_datetime_local="2027-02-06T16:30:00Z", timezone="Asia/Ho_Chi_Minh"
    )
    utc_not_ty = cross_check_lien_hoa_bat_tu(
        spread, chart, cast_datetime_local="2027-02-06T23:30:00Z", timezone="Asia/Ho_Chi_Minh"
    )
    assert late["branch_interactions"]["day_pillar_shift_note"] and "23:00" in late["branch_interactions"]["day_pillar_shift_note"]
    assert early["branch_interactions"]["day_pillar_shift_note"] and "00:00" in early["branch_interactions"]["day_pillar_shift_note"]
    assert utc_is_ty["branch_interactions"]["day_pillar_shift_note"] is not None
    assert utc_not_ty["branch_interactions"]["day_pillar_shift_note"] is None

    # Không có cast_datetime_local → khong_vong & day_pillar_shift_note đều None
    no_cast = cross_check_lien_hoa_bat_tu(spread, chart)
    assert no_cast["branch_interactions"]["khong_vong"] is None
    assert no_cast["branch_interactions"]["day_pillar_shift_note"] is None
