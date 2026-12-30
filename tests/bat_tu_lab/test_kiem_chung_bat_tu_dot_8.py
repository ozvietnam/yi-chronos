# -*- coding: utf-8 -*-
"""Kiểm chứng nhất quán JSON ↔ báo cáo Đợt 8 (độ nhạy Dạ Tý & 30 ngày tháng Giêng 2027)."""
from __future__ import annotations

import json
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-8.json"
_MD = _ROOT / "docs/nghien-cuu-bat-tu/08-DO-NHAY-DA-TY-VA-THANG-GIENG-2027.md"


def test_dot_8_json_and_report_consistency() -> None:
    data = json.loads(_JSON.read_text(encoding="utf-8"))
    s27 = data["da_ty_sensitivity_23h_1950_2009"]["seed_2027"]
    s42 = data["da_ty_sensitivity_23h_1950_2009"]["seed_42"]
    assert s27["day_pillar_changed_pct"] == 100.0
    assert s42["day_pillar_changed_pct"] == 100.0
    assert abs(s27["compat_label_flip_pct"] - s42["compat_label_flip_pct"]) < 3.0

    m1 = data["lunar_month_1_2027_summary"]
    assert m1["n_days"] == 30
    assert m1["first_day"]["date"] == "2027-02-06"
    assert m1["ram_thang_gieng"]["date"] == "2027-02-20"
    assert m1["ram_thang_gieng"]["lunar"] == "15/01"

    md = _MD.read_text(encoding="utf-8")
    for tok in (
        f"{s27['compat_label_flip_pct']:.2f}".replace(".", ","),
        f"{s27['dung_than_changed_pct']:.2f}".replace(".", ","),
        "2027-02-20",
        "15/01",
    ):
        assert tok in md, tok
