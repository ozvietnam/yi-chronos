"""Đợt 387 — Khóa toàn bộ 63/63 tiêu đề Tầng 1 Định Lý Gốc sạch ngoặc thuật ngữ cổ."""
from __future__ import annotations

import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data" / "tu_vi" / "dinh_ly_goc_trung_dao.json"


def test_all_63_dinh_ly_t1_titles_plain_vietnamese() -> None:
    d = json.loads(DATA.read_text(encoding="utf-8"))
    items = d["dinh_ly"]
    assert len(items) >= 128
    for item in items:
        ten = item["ten"]
        assert ten == ten.strip() and len(ten) >= 12
        if item["id"] == "tu_hoa_tong_khong":
            suffix = "(tổng bù trừ = 0)"
            assert ten.endswith(suffix)
            prefix = ten[: -len(suffix)]
            assert "(" not in prefix and ")" not in prefix
        else:
            assert "(" not in ten and ")" not in ten, f"{item['id']} còn ngoặc: {ten}"
        if item.get("mon"):
            assert f"{item['mon']} ·" not in ten, f"{item['id']} lặp nhãn môn trong ten: {ten}"
