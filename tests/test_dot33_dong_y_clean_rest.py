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
from engine.dong_y.kinh_lac_overview import (
    TANG_TO_KINH,
    render_kinh_lac_markdown,
    tra_kinh_lac,
)
from engine.dong_y.lieu_phap_tuong_so import render_tuong_so_markdown, tim_tuong_so
from engine.dong_y.ngu_van_luc_khi import (
    compute_ngu_van_luc_khi,
    render_ngu_van_luc_khi_markdown,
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


def test_ca400_p1_dong_y_json_prose_no_raw_markdown_bold() -> None:
    """Ca 400 Wave 54 [P1-Health]: 3 trường văn xuôi JSON Đông Y sạch dấu `**` thô,
    nhưng các hàm `render_*_markdown` vẫn giữ định dạng markdown."""
    for tang in sorted(TANG_TO_KINH):
        kl = tra_kinh_lac(tang)
        assert kl is not None, tang
        assert "**" not in kl.narrative, (tang, kl.narrative)
        assert "**" not in kl.to_dict()["narrative"], tang
        assert f"Kinh {kl.kinh_chinh}" in kl.narrative
        assert render_kinh_lac_markdown(kl).startswith("## ")

    ts = tim_tuong_so("đau đầu")
    assert "**" not in ts.huong_dan_doc, ts.huong_dan_doc
    assert "**" not in ts.to_dict()["huong_dan_doc"]
    assert ts.primary_formula["tuong_so"] in ts.huong_dan_doc
    assert "**Ý nghĩa:**" in render_tuong_so_markdown(ts)

    nv = compute_ngu_van_luc_khi("Giáp", "Ngọ", 2026, day_master_element="mộc")
    assert "**" not in nv.paradigm_y_nghia, nv.paradigm_y_nghia
    assert "**" not in nv.to_dict()["paradigm_y_nghia"]
    assert nv.trung_van_hanh in nv.paradigm_y_nghia
    assert nv.luc_khi_name in nv.paradigm_y_nghia
    assert "- **Năm:**" in render_ngu_van_luc_khi_markdown(nv)
