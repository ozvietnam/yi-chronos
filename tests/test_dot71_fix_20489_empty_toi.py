"""Đợt 71 — Sửa lỗi rỗng đối số duy nhất toàn kho: `#20489` (`tan_bien_cung.json`, `khi: "toi"` → `"toi:thai_am"`).

Trước khi sửa: `doc_dieu_kien("toi")` tạo `ds = []` khiến `len(thay) == len(ds)` luôn đúng (`0 == 0`),
làm `#20489` ("Đau phổi.") bật nhầm trên `26.208 / 43.200` (`60,67%`) lá có `Thái Âm` sáng/trung tính ở `Tật Ách`.
Đồng thời khóa cổng `doc_dieu_kien()` ném `ValueError` khi toán tử đòi đối số bị bỏ trống.
"""
from __future__ import annotations

import json

import pytest

from engine.tu_vi import an_sao as an
from engine.tu_vi import tan_bien as T
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.viet_names import vi_chi
from engine.tu_vi.khop_la import IDX_TO_CHI


def test_tan_bien_20489_fixed_and_tuan_triet_untouched() -> None:
    rows = json.loads(T.TEP.read_text(encoding="utf-8"))["y"]
    r20489 = next(r for r in rows if r["ma"] == 20489)
    assert r20489["khi"] == "toi:thai_am"
    assert sum(1 for r in rows if r["sao"] in ("tuan_khong", "triet_khong")) == 26


def test_doc_dieu_kien_rejects_empty_required_args() -> None:
    for bad in ("toi", "sang", "co", "mot:", "hoi:", "chi:", "gioi:", "menh.toi"):
        with pytest.raises(ValueError, match="thiếu đối số"):
            doc_dieu_kien(bad)
    # No-arg operators remain valid
    assert doc_dieu_kien("vcd don than luon cochinh hai") == [
        ("", op, []) for op in ("vcd", "don", "than", "luon", "cochinh", "hai")
    ]


def test_20489_only_fires_when_thai_am_is_dark_in_tat_ach() -> None:
    seen_bright_blocked = False
    seen_dark_fired = False
    for d in range(1, 31):
        for m in range(1, 13):
            ls = an.cast_la_so(lunar_month=m, lunar_day=d, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam")
            la = La(build_la_so_input(ls, "nam", birth_year=1984, age_mu=42))
            la.sach_sang = "tan_bien"
            ci = la.cung["tat_ach"]
            if "thai_am" not in la.cho[ci]:
                continue
            lv = nhom_sang("Thái Âm", vi_chi(IDX_TO_CHI[ci]), "tan_bien")
            fired = any(
                s == "thai_am" and "đau phổi" in y.get("source_quote", "").lower()
                for s, y in T.y_cung(la, "tat_ach")
            )
            if lv == "toi":
                assert fired is True
                seen_dark_fired = True
            else:
                assert fired is False
                seen_bright_blocked = True
            if seen_bright_blocked and seen_dark_fired:
                return
    assert seen_bright_blocked and seen_dark_fired
