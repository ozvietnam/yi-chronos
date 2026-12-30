"""Khóa tái lập Đợt 46: đối chiếu 3 bản Toàn Thư Tứ Hóa, máy và 8 cặp đa biến thể nội bộ."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_46_tu_hoa_tu_mau_thuan.py"
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-46-tu-hoa-tu-mau-thuan.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "25-SO-SANH-3-BAN-TOAN-THU-TU-HOA-VA-8-CAP-DA-BIEN-THE.md"


def _load_mod():
    spec = importlib.util.spec_from_file_location("kiem_chung_dot_46", SCRIPT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_dot46_json_matches_live_recompute() -> None:
    fresh = _load_mod().build_report()
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert fresh == saved


def test_dot46_editions_and_self_contradictions_doc_sync() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["total_book_slugs"] == 26
    ed = data["engine_vs_4_editions"]
    assert ed["tuvidauso-zh"]["exact"] == 8
    assert [d["can"] for d in ed["tuvidauso-zh"]["diffs"]] == ["Canh", "Nhâm"]
    assert ed["tu-vi-dau-so-toan-thu-2-1"]["exact"] == 9
    assert ed["tuvidausotoanthu-ban-full-dich"]["exact"] == 9
    assert ed["tu-vi-dau-so-tan-bien-phan-1"]["exact"] == 9
    assert [d["can"] for d in ed["tu-vi-dau-so-tan-bien-phan-1"]["diffs"]] == ["Tân"]

    assert [d["can"] for d in data["three_toan_thu_diffs"]] == ["Canh"]
    assert data["self_contradiction_count"] == 8
    assert data["self_contradiction_book_count"] == 5

    pairs = {(x["slug"], x["can"]): x["num_variants"] for x in data["self_contradictions"]}
    assert pairs[("tu-vi-hoan-toan-khoa-hoc-tap-2", "Canh")] == 3
    assert pairs[("tam-hop-phai-quyen-1", "Canh")] == 2
    assert pairs[("tu-vi-tru-me-tin", "Canh")] == 2
    assert pairs[("tu-vi-tru-me-tin", "Nhâm")] == 2

    doc = DOC_PATH.read_text(encoding="utf-8")
    for tok in ("8 / 10", "9 / 10", "庚日武同阴", "庚阳武府同", "tam-hop-phai-quyen-1", "tu-vi-hoan-toan-khoa-hoc-tap-2"):
        assert tok in doc, f"Missing {tok!r} in monograph 25"
