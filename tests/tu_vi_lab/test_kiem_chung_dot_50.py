"""Khóa tái lập Đợt 50: đối chiếu `alias_mining_report.json` ↔ `star_aliases.json`."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_50_doi_chieu_alias.py"
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-50-doi-chieu-alias.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "28-DOI-CHIEU-85-BIET-DANH-CO-TICH-VA-STAR-ALIASES.md"


def _load_mod():
    spec = importlib.util.spec_from_file_location("kiem_chung_dot_50", SCRIPT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_dot50_json_matches_live_recompute() -> None:
    fresh = _load_mod().build_report()
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert fresh == saved


def test_dot50_counts_and_doc_sync() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    sa, am = data["star_aliases"], data["alias_mining_report"]
    assert sa["alias_count"] == 66
    assert sa["unique_casefold_count"] == 64
    assert sa["casefold_dups"] == 2
    assert [p["norm"] for p in sa["casefold_dup_pairs"]] == ["huyết tinh", "khố tinh"]
    assert sa["empty_targets"] == []
    assert sa["palace_alias_groups"] == 12
    assert sa["palace_alias_phrases"] == 44
    assert sa["bad_palace_keys"] == []

    assert am["total_found"] == 85
    assert am["type_counts"] == {"concept": 63, "palace": 4, "star": 18}
    assert am["star_matched_count"] == 15
    assert am["star_missing_count"] == 3
    assert am["zero_count_items"] == []
    assert am["missing_atom_id"] == []

    doc = DOC_PATH.read_text(encoding="utf-8")
    for tok in ("66", "64", "Khố tinh", "Huyết tinh", "15 / 18", "83,33%", "Không Vong", "Nam Đẩu chủ tinh"):
        assert tok in doc, f"Missing {tok!r} in monograph 28"
