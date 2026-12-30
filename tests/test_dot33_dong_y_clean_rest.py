# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 33: dọn nốt `Day Master`, `Iron Rule`, `KHÔNG predict`, `paradigm`, `founder`
trên cả 5 mục `KY_THAN_NGU_TANG`, `benh_tat_ttt` & `weekly_planner` (không phân biệt hoa/thường).
"""
from __future__ import annotations

from engine.dong_y.benh_tat_ttt import (
    KY_THAN_NGU_TANG,
    analyze_benh_tat_ttt,
    render_benh_tat_ttt_markdown,
)
from engine.dong_y.weekly_planner import build_weekly_plan, render_weekly_markdown

_FORBIDDEN_LOW = ("day master", "iron rule", "predict", "paradigm", "founder")


def test_dot33_benh_tat_ttt_and_weekly_planner_clean() -> None:
    assert len(KY_THAN_NGU_TANG) == 5
    for k, entry in KY_THAN_NGU_TANG.items():
        for field in ("ý_nghĩa", "phong_ngừa"):
            val = entry.get(field, "").lower()
            for tok in _FORBIDDEN_LOW:
                assert tok not in val, (k, field, tok, entry.get(field))

    for el, kys in (("mộc", ["kim"]), ("thủy", ["hỏa", "thổ"])):
        res_bt = analyze_benh_tat_ttt(el, kys)
        md_bt = render_benh_tat_ttt_markdown(res_bt)
        for txt in (res_bt.tong_quat, md_bt):
            low = txt.lower()
            for tok in _FORBIDDEN_LOW:
                assert tok not in low, (el, tok, txt[:120])

    wk = build_weekly_plan("1985-03-14T09:30:00", "Asia/Ho_Chi_Minh", start_date="2027-02-06")
    wk_md = render_weekly_markdown(wk)
    for txt in (wk.iron_rule, wk_md):
        low = txt.lower()
        for tok in _FORBIDDEN_LOW:
            assert tok not in low, (tok, txt[:120])
