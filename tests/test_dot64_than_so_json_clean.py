# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 64 (đóng phiếu QA `01a2c883`):
- Sạch `predict`, `compiled`, `public-domain`, `map về`, `quan-sát`, `anh nên`,
  `Paradigm thời đại` trong dữ liệu Thần Số `data/than_so/master/*.json` và
  `engine/yi_wiki/tam_nguyen_cuu_van.py`.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_FORBIDDEN_RE = re.compile(
    r"(\bpredict\b|\bcompiled\b|public-domain|map về|quan-sát|anh nên|Paradigm thời đại|"
    r"quan-vật-trace-tính|gần paradigm|lucky charm|money=9)",
    re.IGNORECASE,
)


def _walk_user_strings(obj, path=""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            # Bỏ qua trường chú thích kỹ thuật / khóa nội bộ không trả cho người đọc
            if k in {"doc", "school_boundary_m2", "sources_catalog", "forbid"}:
                continue
            yield from _walk_user_strings(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_user_strings(v, f"{path}[{i}]")


def test_than_so_master_json_user_strings_clean() -> None:
    leaks = []
    for rel in (
        "data/than_so/master/cycles.json",
        "data/than_so/master/chaldean_compound_numbers.json",
        "data/than_so/master/core_numbers.json",
        "data/than_so/master/cross_bind_dong_phuong.json",
        "data/than_so/master/cheiro_birth_numbers.json",
        "data/than_so/master/karmic_debt.json",
        "data/than_so/master/number_meanings.json",
        "data/than_so/master/interpretation_principles.json",
    ):
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        for p, s in _walk_user_strings(data, rel):
            m = _FORBIDDEN_RE.search(s)
            if m:
                leaks.append(f"{p}: {m.group(0)!r} in {s[:80]!r}")
    assert not leaks, "\n".join(leaks)


def test_tam_nguyen_cuu_van_clean_note() -> None:
    from engine.yi_wiki.tam_nguyen_cuu_van import build_context

    out = build_context(2026)
    assert "Paradigm thời đại" not in out
    assert "KHÔNG predict" not in out
    assert "Quy chiếu thời đại, KHÔNG dự đoán cát/hung cá nhân." in out
