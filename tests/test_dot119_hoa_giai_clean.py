# -*- coding: utf-8 -*-
"""Khóa hồi quy Đợt 119: hoa_giai.py không rò placeholder Python, mã nhóm cục hay tiếng Anh thô."""
from __future__ import annotations

from engine.bat_tu.hoa_giai import luan_hoa_giai


def test_hoa_giai_renders_branch_and_clean_vietnamese() -> None:
    state = {"ngu_hanh": {"counts": {"kim": 0}}, "dung_than": {"dung_than_element": "kim"}}
    res = luan_hoa_giai(state, current_luu_nien_chi="Mùi")

    tam_sat = next(x for x in res["phuong_vi_tranh"] if x["type"] == "tam_sat")
    thai_tue = next(x for x in res["phuong_vi_tranh"] if x["type"] == "thai_tue")

    assert "Mộc cục" in tam_sat["narrative"]
    assert "moc_cuc" not in tam_sat["narrative"]
    assert "{" not in thai_tue["narrative"]
    assert "chi xung với Mùi không" in thai_tue["narrative"]
    assert "Sleep 7-8h" not in " ".join(res["duong_sinh"])
    assert "Ngủ đủ 7–8 giờ" in " ".join(res["duong_sinh"])
    assert "**" not in res["phong_sinh"]
    assert "paradigm_guard" in res


def test_hoa_giai_all_five_elements_clean_vietnamese() -> None:
    banned = ("10pm", "cardio", "stress", "Sleep", "Yoga", "moc_cuc", "hoa_cuc", "kim_cuc", "thuy_cuc")
    for el in ("mộc", "hỏa", "thổ", "kim", "thủy"):
        res = luan_hoa_giai({"dung_than": {"dung_than_element": el}}, current_luu_nien_chi="Ngọ")
        blob = " ".join(res["duong_sinh"]) + " " + " ".join(x["narrative"] for x in res["phuong_vi_tranh"])
        for tok in banned:
            assert tok not in blob, (el, tok, blob)
