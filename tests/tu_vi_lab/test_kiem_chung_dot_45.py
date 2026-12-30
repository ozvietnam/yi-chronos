"""Khóa tái lập Đợt 45: kiểm toán `thuat_ngu_chi_muc.json` và xóa sạch `孔尼仲` ở tài liệu thiết kế Q4."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_45_thuat_ngu_chi_muc.py"
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-45-thuat-ngu-chi-muc.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "24-KIEM-TOAN-THUAT-NGU-CHI-MUC-670-MUC-106-SACH.md"


def _load_mod():
    spec = importlib.util.spec_from_file_location("kiem_chung_dot_45", SCRIPT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_dot45_json_matches_live_recompute() -> None:
    fresh = _load_mod().build_report()
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert fresh == saved


def test_dot45_counts_and_q4_design_typos_fixed() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["total_books"] == 106
    assert data["total_terms"] == 670
    assert data["total_hits"] == 1_405_840
    assert data["one_word_terms"] == 74
    assert data["one_word_hits"] == 893_832
    assert data["multi_word_terms"] == 596
    assert data["multi_word_hits"] == 512_008
    assert data["zero_def_terms"] == 270
    assert data["with_def_terms"] == 400
    assert data["def_types"] == {"cau_la": 394, "muc_tu": 947}
    assert data["bad_top_books"] == []
    assert data["bad_def_books"] == []
    assert data["leaks"] == []
    assert data["bad_khong_tu"] == []
    assert data["top_20_overall"][0]["term"] == "Không"
    assert data["top_20_overall"][0]["so_lan"] == 122_688

    for rel in ("docs/design/tu-vi-q4-batch-1.md", "docs/design/tu-vi-q4-batch-2.md"):
        txt = (ROOT / rel).read_text(encoding="utf-8")
        assert "孔尼仲" not in txt, f"Found stale typo in {rel}"
        assert "孔仲尼" in txt, f"Missing corrected name in {rel}"

    doc = DOC_PATH.read_text(encoding="utf-8")
    for tok in ("1.405.840", "63,58%", "122.688", "270", "947", "394", "孔仲尼"):
        assert tok in doc, f"Missing {tok!r} in monograph 24"
