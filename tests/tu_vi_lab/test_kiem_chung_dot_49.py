"""Khóa tái lập Đợt 49: kiểm toán `goc_khi`, `nhan_cau_sach` và `dong_dang`."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_49_goc_khi_nhan_cau_dong_dang.py"
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-49-goc-khi-nhan-cau-dong-dang.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "27-KIEM-TOAN-CAU-TRUC-GOC-KHI-NHAN-CAU-DONG-DANG.md"


def _load_mod():
    spec = importlib.util.spec_from_file_location("kiem_chung_dot_49", SCRIPT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_dot49_json_matches_live_recompute() -> None:
    fresh = _load_mod().build_report()
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert fresh == saved


def test_dot49_integrity_and_doc_sync() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    g, n, d, c = data["goc_khi"], data["nhan_cau_sach"], data["dong_dang"], data["cross_check"]

    assert g["total_stars"] == 32
    assert g["hoa_khi_true"] == 12 and g["hoa_khi_false"] == 20
    assert g["dan_total_links"] == 465 and g["dan_unique_pairs"] == 91
    assert g["dan_zero_stars"] == [] and g["dan_bad_cung"] == []
    assert g["khong_dan_actual_len"] == 97
    assert g["khong_dan_reasons"] == {"chua_ro": 35, "di_kem": 11, "nguoc": 32, "so_dem": 19}
    assert g["y_it_sach_count"] == 3

    assert n["total_rows"] == 3047 and n["unique_van_hashes"] == 3047
    assert n["dup_van_hash_groups"] == 0
    assert n["ve_counts"] == {"nghe": 163, "nguoi": 2758, "phu": 126}

    assert d["total_clauses"] == 1008 and d["unique_clauses"] == 899
    assert d["dup_clause_texts"] == 96 and d["dup_clause_extra_rows"] == 109
    assert d["exact_triple_dups"] == 0 and d["unique_cung_y_pairs"] == 97
    assert d["bad_cung"] == []
    assert d["by_cung"]["phu_the"] == 227 and d["by_cung"]["huynh_de"] == 23
    assert d["max_min_palace_ratio"] == 9.87

    assert c["dong_dang_only_pairs"] == [] and c["goc_khi_only_pairs"] == []

    doc = DOC_PATH.read_text(encoding="utf-8")
    for tok in ("465", "97", "3.047", "1.008", "899", "96", "109", "9,87×", "227", "23", "70,04%"):
        assert tok in doc, f"Missing {tok!r} in monograph 27"
