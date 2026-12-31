# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 153 (khắc phục lỗi phát hiện ở Chuyên khảo 37):
1. `phu_uc_route.py`:
   - Khử trùng lặp `dung_than_elements` / `ky_than_elements` (trước đây lặp trên 114.858/518.400 = 22,16% bộ).
   - Fallback khi Nhật chủ nhược nhưng Tài/Quan ≤ 2.0, Thực ≤ 1.5 trả `NHƯỢC_THIẾU_TRỢ_CHUNG`
     thay vì gán nhầm nhãn 'Tài tinh trùng điệp' (34.662 bộ, gồm 3.211 bộ Tài = 0).
2. `nguyen_luu_trace.py`:
   - Docstring không còn 4 trụ gắn nhãn cá nhân (`founder`).
   - `render_nguyen_luu_markdown` ghi rõ tỷ lệ nền 69,43% và kiểm định trung tính trên Trích Thiên Tủy.
"""
from __future__ import annotations

from pathlib import Path

from engine.bat_tu import nguyen_luu_trace
from engine.bat_tu.phu_uc_route import route_phu_uc


def _pillars(ys: str, yb: str, ms: str, mb: str, ds: str, db: str, hs: str, hb: str) -> dict:
    from engine.bat_tu.constants import BRANCH_ELEMENT, BRANCH_HIDDEN_STEMS, STEM_ELEMENT

    def _p(s: str, b: str) -> dict:
        return {
            "stem": s,
            "branch": b,
            "stem_element": STEM_ELEMENT[s],
            "branch_element": BRANCH_ELEMENT[b].lower(),
            "hidden_stems": list(BRANCH_HIDDEN_STEMS[b]),
        }

    return {"pillars": {"year": _p(ys, yb), "month": _p(ms, mb), "day": _p(ds, db), "hour": _p(hs, hb)}}


def test_phu_uc_dedups_elements_and_uses_honest_fallback() -> None:
    # Nhật chủ Giáp (Mộc), vô căn, Tài(Thổ) = 0, Quan(Kim) = 1.4 (Thân, Dậu), Thực(Hỏa) = 1.0 (Bính), Ấn(Thủy) = 3.4 (Nhâm, Quý, Tý, Tý)
    # => nhược do thong_can == 0; Tài = 0, Quan <= 2.0, Thực <= 1.5 -> phải vào NHƯỢC_THIẾU_TRỢ_CHUNG!
    chart_zero_tai = _pillars("Nhâm", "Thân", "Quý", "Dậu", "Giáp", "Tý", "Bính", "Tý")
    res = route_phu_uc(chart_zero_tai)
    assert res.strength_tag == "nhược"
    assert res.path_id == "NHƯỢC_THIẾU_TRỢ_CHUNG"
    assert "Tài tinh trùng điệp" not in res.ly_do_sach
    assert res.dung_than_elements == ["mộc"]
    assert len(res.dung_than_elements) == len(set(res.dung_than_elements))
    assert len(res.ky_than_elements) == len(set(res.ky_than_elements))

    # Nhánh NHƯỢC_TÀI_TRÙNG_ĐIỆP_ẤN_BỊ_KHẮC thật (Tài > 2.0, Ấn < 1.0) vẫn giữ nguyên nhãn và khử trùng hành.
    chart_real_tai = _pillars("Mậu", "Thìn", "Kỷ", "Mùi", "Giáp", "Tuất", "Mậu", "Thân")
    res2 = route_phu_uc(chart_real_tai)
    assert res2.dung_than_elements == list(dict.fromkeys(res2.dung_than_elements))
    assert res2.ky_than_elements == list(dict.fromkeys(res2.ky_than_elements))


def test_nguyen_luu_docstring_clean_and_markdown_has_base_rate() -> None:
    doc = nguyen_luu_trace.__doc__ or ""
    assert "founder" not in doc.lower()
    raw_src = Path(nguyen_luu_trace.__file__).read_text(encoding="utf-8")
    assert "founder" not in raw_src.lower()

    chart = _pillars("Nhâm", "Thân", "Quý", "Dậu", "Giáp", "Tý", "Bính", "Ngọ")
    nl = nguyen_luu_trace.trace_nguyen_luu(chart)
    md = nguyen_luu_trace.render_nguyen_luu_markdown(nl)
    assert "69,43%" in md
    assert "518.400" in md
    assert "p = 0,99" in md
