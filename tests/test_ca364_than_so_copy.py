"""Khóa hồi quy Ca 364 ([364-TS-PDF-01]): bỏ cụm tiếng Anh/viết tắt thô trong bản đọc & PDF Thần Số."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_ca364_than_so_meanings_and_disclaimer_clean() -> None:
    meanings_txt = (ROOT / "data/than_so/master/number_meanings.json").read_text(encoding="utf-8")
    data = json.loads(meanings_txt)["numbers"]
    assert data["11"]["archetype_vi"] == "Bậc Trực Giác / Khải Thị (Số Chủ bậc 2)"
    assert data["22"]["archetype_vi"] == "Bậc Kiến Tạo Vĩ Đại (Số Chủ bậc 4)"
    assert data["33"]["archetype_vi"] == "Bậc Thầy Chữa Lành / Đạo Sư (Số Chủ bậc 6)"
    assert "điều mới nhận ra" in data["7"]["practice_vi"]
    for bad in ("Master of 2", "Master of 4", "Master of 6", "1 insight ngắn"):
        assert bad not in meanings_txt

    deep_txt = (ROOT / "engine/than_so/deep_reading.py").read_text(encoding="utf-8")
    assert "YI MƯỢN" not in deep_txt
    assert "Phần Thần số học mượn khung đối chiếu tâm lý" in deep_txt
