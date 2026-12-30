# -*- coding: utf-8 -*-
"""Kiểm thử tách riêng cung Tử Vi (`Quan Lộc`, `Tài Bạch`, `Phu Thê`) cho 3 miền Trang Hội Tụ."""
from __future__ import annotations

import re

from engine.cross_paradigm.trang_hoi_tu import _palace_summary_vi, build_trang_hoi_tu

PROFILES = [
    {"case_label": "a", "birth_datetime_local": "1990-05-15T08:30:00", "gender": "nam", "birth_province": "Hà Nội", "zi_convention": "auto", "as_of_datetime_local": "2027-02-06T08:00:00"},
    {"case_label": "b", "birth_datetime_local": "2000-02-04T23:30:00", "gender": "nữ", "birth_province": "TP. Hồ Chí Minh", "zi_convention": "late", "as_of_datetime_local": "2027-02-06T08:00:00"},
    {"case_label": "c", "birth_datetime_local": "1987-12-22T14:15:00", "gender": "nam", "birth_province": "Đà Nẵng", "zi_convention": "auto", "as_of_datetime_local": "2027-02-06T08:00:00"},
]


def _tok(s: str) -> set[str]:
    return set(re.findall(r"[^\W_]+", (s or "").lower()))


def _jaccard(a: str, b: str) -> float:
    ta, tb = _tok(a), _tok(b)
    return len(ta & tb) / len(ta | tb) if (ta | tb) else 0.0


def test_domains_use_distinct_tu_vi_palaces_and_lower_jaccard():
    outs = [build_trang_hoi_tu(**p) for p in PROFILES]
    for out in outs:
        doms = out["domains"]
        assert "Cung Quan Lộc (" in doms["su_nghiep"]["summary_vi"]
        assert "Cung Tài Bạch (" in doms["tai_chinh"]["summary_vi"]
        assert "Cung Phu Thê (" in doms["tinh_cam_gia_dao"]["summary_vi"]
        assert doms["tai_chinh"]["summary_vi"] != doms["tinh_cam_gia_dao"]["summary_vi"]
        assert "ADR-" not in doms["tai_chinh"]["summary_vi"]

    for dom_id in ("tai_chinh", "tinh_cam_gia_dao"):
        pairs = [_jaccard(outs[i]["domains"][dom_id]["summary_vi"], outs[j]["domains"][dom_id]["summary_vi"]) for i in range(3) for j in range(i + 1, 3)]
        avg = sum(pairs) / len(pairs)
        assert avg < 0.45, f"{dom_id} summary Jaccard TB={avg:.4f} >= 0.45: {pairs}"


def test_palace_summary_handles_vcd_loc_ton_and_tuan_triet():
    fake_la = {
        "palaces": [
            {"name": "Tài Bạch", "branch_index": 2, "branch": "Dần"},
            {"name": "Phúc Đức", "branch_index": 8, "branch": "Thân"},
        ],
        "chinh_tinh": {"Thiên Cơ": 8, "Cự Môn": 8},
        "tu_hoa": {"Lộc": "Thiên Cơ"},
        "sat_tinh": {"Lộc Tồn": 2, "Kình Dương": 2},
        "tuan": [2],
        "triet": [2],
    }
    txt = _palace_summary_vi(fake_la, "Tài Bạch")
    assert txt is not None
    assert "Vô Chính Diệu (xung chiếu Thiên Cơ (Hóa Lộc), Cự Môn ở Thân)" in txt
    assert "có Lộc Tồn" in txt
    assert "gặp Kình Dương" in txt
    assert "Lộc Tồn" not in txt.split("gặp ")[-1]
    assert "đồng Tuần–Triệt" in txt
