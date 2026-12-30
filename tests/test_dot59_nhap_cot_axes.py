"""Kiểm thử Đợt 59: tách hai trục `polarity` & `auspiciousness` (không phá vỡ `category`) trong `nhap_cot_tien_kinh_tong_doan.json`."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_nhap_cot_dual_axes_and_legacy_category_preserved() -> None:
    d = json.loads((ROOT / "data/tu_vi/nhap_cot_tien_kinh_tong_doan.json").read_text(encoding="utf-8"))
    cd18 = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_18_phi_tinh.json").read_text(encoding="utf-8"))
    duong = {x["name_vi"] for x in cd18["phi_tinh_9_duong"]}
    am = {x["name_vi"] for x in cd18["phi_tinh_9_am"]}
    assert len(duong) == 9 and len(am) == 9 and not (duong & am)

    items = d["per_star_tong_doan"]
    assert len(items) == 18
    assert Counter(x["category"] for x in items) == {"hung": 7, "dương": 5, "cát": 3, "âm": 3}
    assert Counter(x["polarity"] for x in items) == {"âm": 9, "dương": 8, "hỗn_hợp": 1}
    assert Counter(x["auspiciousness"] for x in items) == {"cát": 10, "hung": 7, None: 1}

    by_star = {x["star"]: x for x in items}
    expected = {
        "Tử Vi": ("dương", "cát"),
        "Thiên Hư": ("âm", None),
        "Thiên Quý": ("âm", "cát"),
        "Thiên Ấn": ("dương", "cát"),
        "Thiên Thọ": ("dương", "cát"),
        "Hồng Loan": ("âm", "cát"),
        "Khố Quán": ("hỗn_hợp", "cát"),
        "Văn Xương": ("dương", "cát"),
        "Phúc Lộc": ("dương", "cát"),
        "Thiên Trượng": ("dương", "hung"),
        "Mao Đầu": ("âm", "hung"),
        "Thiên Dị": ("âm", "hung"),
        "Thiên Nhận (Kình Dương)": ("âm", "hung"),
        "Thiên Diêu": ("dương", "hung"),
        "Thiên Hình": ("âm", "hung"),
        "Thiên Khốc": ("âm", "hung"),
        "Thiên Khố": ("dương", "cát"),
        "Thiên Quán": ("âm", "cát"),
    }
    assert set(by_star.keys()) == set(expected.keys())
    for star, (exp_pol, exp_ausp) in expected.items():
        assert (by_star[star]["polarity"], by_star[star]["auspiciousness"]) == (exp_pol, exp_ausp), star
