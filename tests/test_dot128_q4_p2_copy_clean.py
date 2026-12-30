"""Hồi quy Đợt 128: dọn nốt ghi chú nội bộ/tiếng Anh còn sót (P2 #545) và 10_buoc_luan.json."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = (
    "data/tu_vi/10_buoc_luan.json",
    "data/tu_vi/thien_quan_36_archetypes.json",
    "data/tu_vi/case_studies.json",
    "data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json",
    "data/tu_vi/palace_weights.json",
)
FORBIDDEN = re.compile(
    r"Sage Tử Vi|ad-hoc|Phase A|Phase B|ZH OCR|verbatim|variant 2|p0269 r006 header|cần đọc thêm|Query API|GET /api/|tự bịa|with rule khác",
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


def test_dot128_five_json_files_no_internal_p2_notes() -> None:
    for rel in TARGETS:
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        hits = [s for s in _walk_values(data) if FORBIDDEN.search(s)]
        assert not hits, f"{rel} còn ghi chú nội bộ/tiếng Anh cũ: {hits}"
    cs = json.loads((ROOT / "data/tu_vi/case_studies.json").read_text(encoding="utf-8"))
    tu_lo = next(p for p in cs["patterns"] if p["id"] == "tu_lo_dung_manh")
    assert "loạn Vệ" in tu_lo["warning"]
