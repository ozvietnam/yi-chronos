# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Chuyên khảo 17 (TN40–TN41) — 3 mục đích Tết & bất đối xứng Hỷ/Tài/Hạc Thần."""
from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_17 import _scan_directions, _scan_purposes

_ROOT = Path(__file__).resolve().parents[2]
_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-17.json"
_DOC = _ROOT / "docs/nghien-cuu-bat-tu/17-TY-LE-NEN-3-MUC-DICH-TET-VA-BAT-DOI-XUNG-8-HUONG-HY-TAI-HAC.md"


def test_dot17_json_reproducible_and_invariants() -> None:
    saved = json.loads(_JSON.read_text(encoding="utf-8"))
    assert saved["zero_pii"] is True
    assert saved["zero_llm"] is True

    p27 = _scan_purposes(date(2027, 2, 6), 354)
    p10 = _scan_purposes(date(2020, 1, 1), 3653)
    d60 = _scan_directions(date(2027, 2, 6), 60)
    d27 = _scan_directions(date(2027, 2, 6), 354)
    assert p27 == saved["tn40_purposes_2027"]
    assert p10 == saved["tn40_purposes_10y"]
    assert d60 == saved["tn41_directions_60d"]
    assert d27 == saved["tn41_directions_2027"]

    # Every purpose has identical can_nhac count (driven by shared 4 traditional flags)
    cn27 = {p["tier_counts"]["can_nhac"] for p in p27["purposes"].values()}
    assert cn27 == {133}
    cn10 = {p["tier_counts"]["can_nhac"] for p in p10["purposes"].values()}
    assert cn10 == {1386}

    # Exact directional support & overlap-warning completeness
    assert len(d60["hy_than_counts"]) == 5
    assert "Chính Bắc" not in d60["hy_than_counts"]
    assert len(d60["tai_than_counts"]) == 7
    assert "Đông Bắc" not in d60["tai_than_counts"]
    assert sum(d60["hac_than_counts"].values()) == 60
    assert d60["overlap_note_present_days"] == d60["overlap_any_days"] == 14
    assert d27["overlap_note_present_days"] == d27["overlap_any_days"] == 83


def test_dot17_doc_matches_json_sha_and_key_figures() -> None:
    doc = _DOC.read_text(encoding="utf-8")
    sha = hashlib.sha256(_JSON.read_bytes()).hexdigest()
    assert sha in doc
    for token in (
        "3.653",
        "23,84%",
        "19,98%",
        "19,60%",
        "81,25%",
        "89,71%",
        "90,68%",
        "37,94%",
        "37,57%",
        "5/8",
        "7/8",
        "26,67%",
        "27,12%",
        "23,33%",
        "23,45%",
        "83/83",
    ):
        assert token in doc, token
