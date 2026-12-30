"""Hồi quy Đợt 147 (vá phát hiện từ Chuyên khảo 63):
1. highlights._cung_sang_toi() tái sử dụng bo_phu_tinh.build_all_stars() để đếm đủ `thien_quy` từ `sao_nho`.
2. cung_sao_mapping.build_mapping() mở SQLite ở chế độ chỉ-đọc (?mode=ro, uri=True).
3. case_matcher._check_pattern() dùng đại từ trung tính '(hiện tại ...)' thay cho '(anh tại ...)'.
"""
from __future__ import annotations

import inspect

from engine.tu_vi import case_matcher, cung_sao_mapping, highlights
from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.la_so_input_builder import build_la_so_input


def test_highlights_counts_thien_quy_from_sao_nho() -> None:
    inp = {
        "fn_to_chi": {"menh": "ty", "phu_mau": "suu"},
        "chinh_tinh_per_palace": {},
        "phu_tinh_per_palace": {},
        "vong_sao_per_palace": {"ty": ["an_quang"]},
        "sao_nho": {"thien_quy": 0},  # chỉ số 0 = cung Tý ("ty")
    }
    sang, toi = highlights._cung_sang_toi(inp)
    assert sang == (2, "Mệnh")
    assert toi is None

    # Kiểm tích hợp với lá số thật
    la = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nam")
    real_inp = build_la_so_input(la, "nam")
    assert "thien_quy" in (real_inp.get("sao_nho") or {})


def test_cung_sao_mapping_opens_sqlite_readonly() -> None:
    src = inspect.getsource(cung_sao_mapping.build_mapping)
    assert "mode=ro" in src and "uri=True" in src


def test_case_matcher_uses_neutral_pronoun() -> None:
    la = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nam")
    r1 = case_matcher._check_pattern(la, {"menh_branch": "Dần"})
    r2 = case_matcher._check_pattern(la, {"menh_branch_any": ["Dần", "Ngọ"]})
    for r in (r1, r2):
        assert not r["matched"]
        text = " ".join(r["gaps"])
        assert "(anh tại" not in text
        assert "(hiện tại" in text
