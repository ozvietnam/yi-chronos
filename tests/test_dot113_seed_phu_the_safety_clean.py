"""Hồi quy Đợt 113: bỏ khóa ví dụ cá nhân và lời phán định mệnh quá gắt trong seed Phu Thê."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED_PATH = ROOT / "data/seeds/tuvi_cung_phu_the_trung_chau.json"

FORBIDDEN = re.compile(
    r"founder|tử vong|quả phụ|sinh ly tử biệt|tử biệt|bệnh thần kinh|cực kỳ bất lợi|cực kỳ kỵ|cực kỳ ngại|ngon hơn",
    re.I,
)


def test_phu_the_seed_valid_json_and_non_fatalistic() -> None:
    raw = SEED_PATH.read_text(encoding="utf-8")
    data = json.loads(raw)
    assert isinstance(data, dict)
    assert "case_founder" not in raw
    hits = FORBIDDEN.findall(raw)
    assert not hits, f"Còn cụm từ định mệnh/riêng tư trong seed Phu Thê: {hits}"
    assert "sách Trung Châu lưu ý nhiều trở lực" in raw
