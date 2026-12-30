"""Khóa sửa lỗi đảo chữ tên Khổng Tử trong `data/tu_vi/case_studies.json` (`孔尼仲 → 孔仲尼`, Đợt 41)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_khong_tu_name_zh_is_not_transposed() -> None:
    raw = (ROOT / "data/tu_vi/case_studies.json").read_text(encoding="utf-8")
    assert "孔尼仲" not in raw
    data = json.loads(raw)
    kt = next(p for p in data["patterns"] if p["id"] == "khong_tu_thien_di")
    assert "孔仲尼" in kt["lesson_long"]
    assert kt["historical_figures"][0]["name_zh"] == "孔子 (孔仲尼)"
