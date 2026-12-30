"""Hồi quy Đợt 123: dọn sạch Iron Rule/paradigm/Engine/predict/'anh' trong 4 tệp data/tu_vi/ công khai."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = (
    "data/tu_vi/case_studies.json",
    "data/tu_vi/thien_quan_36_archetypes.json",
    "data/tu_vi/palace_weights.json",
    "data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json",
)
FORBIDDEN = re.compile(
    r"Iron Rule|PARALLEL|\bparadigm\b|\bEngine\b|\bpredict\b|Sage Tử Vi|tâm anh|\busers?\b|match 100%|birth_hour_quiz|click expand|\bpattern\b|per-star|short verdict|page\+line_id",
    re.I,
)


def _walk_values(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_values(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_values(item)


def test_dot123_four_public_json_files_clean() -> None:
    for rel in TARGETS:
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        hits = [s for s in _walk_values(data) if FORBIDDEN.search(s)]
        assert not hits, f"{rel} còn chuỗi rò nội bộ/xưng hô: {hits}"
