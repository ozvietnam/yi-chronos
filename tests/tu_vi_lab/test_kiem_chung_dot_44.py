"""Khóa tái lập Đợt 44: cây phả hệ 5 bảng Độ Sáng & đối chiếu `han_viet.json` ↔ Lục Thư."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = ROOT / "scripts" / "tu_vi_lab" / "kiem_chung_dot_44_5_bang_do_sang_va_han_viet.py"
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-44-5-bang-do-sang-va-han-viet.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "23-CAY-PHA-HE-5-BANG-DO-SANG-VA-DOI-CHIEU-HAN-VIET.md"


def _load_mod():
    spec = importlib.util.spec_from_file_location("kiem_chung_dot_44", SCRIPT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_dot44_json_matches_live_recompute() -> None:
    mod = _load_mod()
    fresh = mod.build_report()
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert fresh == saved


def test_dot44_key_findings_and_doc_sync() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["table_sizes"] == {"TT_Q2": 161, "TT_Q3": 130, "TB": 168, "TC": 168, "LGCT": 147}
    assert len(data["pairwise_10"]) == 10
    assert data["all_5_present_cells"] == 109
    assert data["unanimous_exact_cells"] == 32
    assert data["unanimous_polarity_cells"] == 80
    assert data["polarity_loi_binh_sensitivity"]["unanimous_polarity_cells"] == 74
    assert len(data["polarity_loi_binh_sensitivity"]["changed_pairs"]) == 7
    assert data["lgct_missing_by_star"] == {"Thái Âm": 9, "Vũ Khúc": 12}
    assert data["tt_q2_lech_hinh_thai_am_dan"] == [{"sao": "Thái Âm", "chi": "dan", "loi": "miếu", "trang_in": 98}]

    pairs = {(r["a"], r["b"]): r for r in data["pairwise_10"]}
    assert pairs[("TB", "LGCT")]["exact_same"] == 146
    assert pairs[("TB", "LGCT")]["overlap"] == 147
    assert pairs[("TT_Q2", "TT_Q3")]["exact_same"] == 105
    assert pairs[("TT_Q3", "TC")]["exact_same"] == 103
    assert pairs[("TT_Q2", "TC")]["exact_same"] == 102

    assert data["thai_am_dan_dau_tuat_hoi"]["Dần"]["LGCT"] == "mieu"
    assert data["thai_am_dan_dau_tuat_hoi"]["Dần"]["TB"] == "ham"
    assert data["thai_am_dan_dau_tuat_hoi"]["Dậu"]["LGCT"] is None
    assert data["thai_am_dan_dau_tuat_hoi"]["Dậu"]["TB"] == "mieu"
    assert data["thai_am_lgct_quote_dan"]["trang_tep"] == 20
    assert data["thai_am_lgct_quote_dan"]["cau"] == "Miếu địa: Dần, Tuất, Hợi"

    hv = data["han_viet_vs_luc_thu"]
    assert hv["total_chars_in_han_viet"] == 109
    assert hv["matched_in_luc_thu"] == 101
    assert hv["missing_in_luc_thu"] == []
    assert hv["han_viet_cap_summary"] == {
        "total_cap": 386,
        "tu_kiem": {"am_khop": 259, "it_doi_chung": 68, "am_lech": 59},
        "so_tu_chac": 128,
    }
    phieu_map = {d["char"]: d["phieu"] for d in hv["diffs"]}
    assert phieu_map == {
        "为": {"là": 64}, "之": {"tính": 14}, "性": {"chất": 14},
        "凤": {"phượng": 20}, "台": {"thai": 22}, "喜": {"hỉ": 36},
        "宿": {"tú": 24}, "辰": {"thần": 24},
    }

    doc = DOC_PATH.read_text(encoding="utf-8")
    for token in (
        "146", "99,32%", "105", "85,37%", "103", "79,23%", "101 / 109", "92,66%",
        "Miếu địa: Dần, Tuất, Hợi", "trang in `98`", "386", "15,28%", "74",
        "9/12", "12/12", "`4` đầu sách",
    ):
        assert token in doc, f"Missing {token!r} in monograph 23"
