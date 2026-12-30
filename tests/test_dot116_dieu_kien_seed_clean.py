"""Hồi quy Đợt 116: bỏ khóa chết case_founder ở dieu_kien.py và làm mềm 9 câu định mệnh còn lại ở seed Phu Thê."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIEU_KIEN = ROOT / "engine/tu_vi/phu_the/dieu_kien.py"
SEED = ROOT / "data/seeds/tuvi_cung_phu_the_trung_chau.json"

FORBIDDEN_VAL = re.compile(r"sinh ly|bất lợi nghiêm trọng|ngoại tình|tử biệt|góa bụa|bất hạnh", re.I)


def _walk_values(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_values(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_values(item)


def test_dieu_kien_no_case_founder_literal() -> None:
    src = DIEU_KIEN.read_text(encoding="utf-8")
    assert "case_founder" not in src


def test_seed_phu_the_no_remaining_harsh_phrases() -> None:
    data = json.loads(SEED.read_text(encoding="utf-8"))
    hits = [s for s in _walk_values(data) if FORBIDDEN_VAL.search(s)]
    assert not hits, f"Còn câu nặng nề trong seed Phu Thê: {hits}"
    assert "case_founder" not in json.dumps(data, ensure_ascii=False)
