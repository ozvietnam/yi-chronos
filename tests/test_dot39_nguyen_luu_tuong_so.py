# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 39: Việt hóa sạch `nguyen_luu_trace` và `lieu_phap_tuong_so`."""
from __future__ import annotations

from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.nguyen_luu_trace import (
    _interpret_pattern,
    render_nguyen_luu_markdown,
    trace_nguyen_luu,
)
from engine.dong_y.lieu_phap_tuong_so import render_tuong_so_markdown, tim_tuong_so


def test_nguyen_luu_trace_clean_vietnamese() -> None:
    bt = cast_bat_tu(birth_datetime_local="1990-03-15T08:20:00", gender="nữ", timezone="Asia/Ho_Chi_Minh")
    res = trace_nguyen_luu(bt["tu_tru"], hi_than_elements=["thủy", "mộc"])
    md = render_nguyen_luu_markdown(res)
    for txt in (res.narrative, res.y_nghia, md):
        low = txt.lower()
        for bad in ("day master", "score cát-hung", "trace", "pattern", "paradigm", "iron rule", "predict"):
            assert bad not in low, (bad, txt)
    for pat in ("khởi_ấn_kết_dm", "khởi_tỷ_kiếp_kết_tài", "khởi_tài_kết_tỷ_kiếp", "khởi_khác"):
        interp = _interpret_pattern(pat, True).lower()
        for bad in ("day master", "pattern", "paradigm"):
            assert bad not in interp, (pat, bad, interp)


def test_lieu_phap_tuong_so_clean_vietnamese() -> None:
    res = tim_tuong_so("đau đầu")
    assert res.matched_formulas
    md = render_tuong_so_markdown(res)
    low = md.lower()
    for bad in ("paradigm", "em không khuyến nghị", "- case:", "iron rule"):
        assert bad not in low, bad
    assert "không tự ý bỏ thuốc Tây y hoặc Đông y chính thống" in res.iron_rule_warning
