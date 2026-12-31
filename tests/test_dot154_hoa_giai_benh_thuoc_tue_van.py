# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 154: làm sạch lỗi chuỗi f-string và rò từ nội bộ / tiếng Anh
trên `hoa_giai.py`, `benh_thuoc_detector.py` và `tue_van_paradigm.py`.
"""
from __future__ import annotations

from engine.bat_tu.benh_thuoc_detector import detect_benh_thuoc, render_benh_thuoc_markdown
from engine.bat_tu.hoa_giai import luan_hoa_giai
from engine.bat_tu.tue_van_paradigm import classify_van_tue


def test_hoa_giai_formats_thai_tue_branch_and_clean_copy() -> None:
    res = luan_hoa_giai(
        {"ngu_hanh": {"counts": {"mộc": 2, "hỏa": 1, "thổ": 2, "kim": 2, "thủy": 1}}, "dung_than": {"dung_than_element": "kim"}},
        current_luu_nien_chi="Mùi",
    )
    thai_tue = next(x for x in res["phuong_vi_tranh"] if x["type"] == "thai_tue")
    assert "{current_luu_nien_chi}" not in thai_tue["narrative"]
    assert "xung với Mùi" in thai_tue["narrative"]
    blob = " ".join([
        thai_tue["narrative"],
        " ".join(res["duong_sinh"]),
        res["phong_sinh"],
        res["paradigm_guard"],
    ]).lower()
    for bad in ("sleep 7-8h", "10pm", "stress", "cardio", "paradigm", "iron rule", "chính anh"):
        assert bad not in blob, bad


def test_benh_thuoc_render_has_no_internal_leaks() -> None:
    from engine.bat_tu.constants import BRANCH_ELEMENT, BRANCH_HIDDEN_STEMS, STEM_ELEMENT

    def _p(s: str, b: str) -> dict:
        return {
            "stem": s, "branch": b,
            "stem_element": STEM_ELEMENT[s],
            "branch_element": BRANCH_ELEMENT[b].lower(),
            "hidden_stems": list(BRANCH_HIDDEN_STEMS[b]),
        }

    tu_tru = {"pillars": {"year": _p("Mậu", "Thìn"), "month": _p("Kỷ", "Mùi"), "day": _p("Giáp", "Tuất"), "hour": _p("Bính", "Ngọ")}}
    md = render_benh_thuoc_markdown(detect_benh_thuoc(tu_tru))
    for bad in ("Iron Rule", "paradigm", "Day Master", "Element dẫn mạch", "của anh"):
        assert bad not in md, bad


def test_tue_van_paradigm_clean_vietnamese_and_nguhop_fix() -> None:
    res = classify_van_tue("Đinh", "Mùi", "Nhâm", "Tý")
    blob = res["paradigm_guard"] + " " + " ".join(r["narrative"] for r in res["all_relations"])
    for bad in ("hỉ Kim cát", "DỘNG LỰC", "predict tĩnh", "Thiên Hóa"):
        assert bad not in blob, bad
    assert "hợp hóa thành Hỉ thần thì cát" in blob
    assert "ĐỘNG LỰC KHÍ" in res["paradigm_guard"]
