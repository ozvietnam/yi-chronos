# -*- coding: utf-8 -*-
"""Cổng chống lệch giữa các gói AST Nhân Tướng (Python) và 2 tệp JSON cục bộ cho trình duyệt."""
from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.nhan_tuong_lab.sync_local_ast_cards import (
    FACE3D_OUT_FILE,
    OUT_FILE,
    build_client_cards,
    build_face3d_cards,
)

FORBIDDEN_RE = re.compile(
    r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-[\w-]+|card-nt-[\w-]+|PUBLIC-DOMAIN|Cheirognomy|FACS",
    re.I,
)


def test_client_ast_json_matches_single_source_packs() -> None:
    expected = build_client_cards()
    actual_doc = json.loads(Path(OUT_FILE).read_text(encoding="utf-8"))
    actual = actual_doc["cards"]

    assert actual_doc["schema_version"] == "1.0.0"
    assert len(expected) == 40
    assert actual == expected

    expected_3d = build_face3d_cards()
    actual_3d_doc = json.loads(Path(FACE3D_OUT_FILE).read_text(encoding="utf-8"))
    actual_3d = actual_3d_doc["cards"]

    assert actual_3d_doc["schema_version"] == "1.0.0"
    assert actual_3d_doc["station"] == "face_3d"
    assert len(expected_3d) == 36
    assert actual_3d == expected_3d
    assert len(actual) + len(actual_3d) == 76

    by_station: dict[str, int] = {}
    for card in actual + actual_3d:
        by_station[card["station"]] = by_station.get(card["station"], 0) + 1
        for field in ("primary_statement_vi", "reversed_statement_vi", "why_root_vi"):
            text = str(card.get(field) or "")
            assert FORBIDDEN_RE.search(text) is None, f"{card['card_id']}.{field}: {text}"

    assert by_station == {"face": 10, "palm": 10, "fp": 10, "voice": 10, "face_3d": 36}
