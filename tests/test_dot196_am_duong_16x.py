"""Kiểm thử Đợt 196: tái lập tỷ lệ nền 16x nhiệt/hàn và chẵn-lẻ âm/dương."""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.dong_y_lab.kiem_chung_am_duong_16x import OUT_JSON, run_all

ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = ROOT / "docs" / "nghien-cuu-dong-y-hoang-cuc-than-so" / "04-GIAI-PHAU-AM-DUONG-CAN-BANG-NHIET-HAN-16X.md"


def test_am_duong_16x_json_matches_live_engine() -> None:
    saved = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert saved == live

    assert live["branch_temperature_partition"]["warm_count_of_12"] == 8
    assert live["branch_temperature_partition"]["cool_count_of_12"] == 4
    assert live["branch_temperature_partition"]["includes_moc_in_warm"] is True
    assert live["nhiet_han_20736"]["total_combos"] == 20736
    assert live["nhiet_han_20736"]["counts"]["thiên nhiệt (nóng)"] == 4096
    assert live["nhiet_han_20736"]["counts"]["thiên hàn (lạnh)"] == 256
    assert live["nhiet_han_20736"]["counts"]["cân bằng"] == 16384
    assert live["nhiet_han_20736"]["nhiet_over_han_ratio"] == 16.0
    assert live["nhiet_han_20736"]["ignores_heavenly_stems"] is True
    assert live["am_duong_60_cycle_parity"]["hoa_giap_same_parity_of_60"] == 60
    assert live["am_duong_60_cycle_parity"]["biased_share_pct"] == 62.5
    assert live["am_duong_60_cycle_parity"]["balanced_share_pct"] == 37.5


def test_am_duong_16x_doc_clean_and_links_valid() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    assert "$" not in text
    assert "***" not in text
    assert "dân số" not in text.lower()
    for idx, line in enumerate(text.splitlines(), 1):
        assert line.count("`") % 2 == 0, f"L{idx}: odd backticks"
        assert line.count("**") % 2 == 0, f"L{idx}: odd **"
    for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
        rel = m.group(1)
        if not rel.startswith("http"):
            assert (DOC_PATH.parent / rel).resolve().exists(), f"Broken link: {rel}"
    for m in re.finditer(r"`((?:engine|scripts|tests)/[^`:\s]+)(?::\d+(?:-\d+)?)?`", text):
        assert (ROOT / m.group(1)).exists(), f"Missing path: {m.group(1)}"
