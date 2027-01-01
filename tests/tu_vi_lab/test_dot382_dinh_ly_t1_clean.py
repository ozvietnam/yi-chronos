"""Đợt 382 — Khóa tiêu đề đời thường Tầng 1 (`ten`) của toàn bộ 24 Định Lý Gốc Tử Vi không kèm ngoặc thuật ngữ cổ."""
from __future__ import annotations

from engine.tinh_hoa.dinh_ly_goc import doc_dinh_ly_goc

_PLAIN_MATH_ALLOWED = {"tu_hoa_tong_khong"}


def test_tu_vi_dinh_ly_goc_titles_have_no_classical_parens() -> None:
    ds = doc_dinh_ly_goc()
    tu_vi = [d for d in ds if (d.get("mon") or "Tử Vi") == "Tử Vi"]
    assert len(tu_vi) == 24
    for d in tu_vi:
        if d["id"] in _PLAIN_MATH_ALLOWED:
            assert d["ten"].endswith("(tổng bù trừ = 0)")
            continue
        assert "(" not in d["ten"] and ")" not in d["ten"], f"Còn ngoặc thuật ngữ ở {d['id']}: {d['ten']!r}"
        assert len(d["ten"].strip()) >= 12
