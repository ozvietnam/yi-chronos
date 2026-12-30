"""Khóa số liệu Đợt 36 (so sánh trong bộ nhớ, không ghi đè tệp JSON đã cam kết)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/tu_vi_lab/kiem_chung_dot_36_q4_la_mau_q3_do_sang.py"
OUT = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-36-q4-la-mau-q3-do-sang.json"


def test_dot36_reproducible_numbers() -> None:
    spec = importlib.util.spec_from_file_location("dot36_mod", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    actual = {
        "batch": "dot_36_q4_la_mau_va_q3_do_sang",
        "table_150_tu_vi": mod.audit_150_cells(),
        "brightness_q2_vs_q3": mod.audit_q3_brightness(),
        "sample_charts_114_q4": mod.audit_114_q4_charts(),
    }
    committed = json.loads(OUT.read_text(encoding="utf-8"))
    assert actual == committed

    assert actual["table_150_tu_vi"]["matched"] == 150
    assert actual["table_150_tu_vi"]["mismatches"] == []

    b = actual["brightness_q2_vs_q3"]
    assert b["q2_chinh_tinh_cells"] == 161
    assert b["q3_chinh_tinh_cells"] == 130
    assert b["q2_vs_q3_same"] == 105
    assert b["q2_vs_q3_overlap"] == 123
    assert len(b["q2_vs_q3_diffs"]) == 18
    assert len(b["q2_missing_cells"]) == 7
    assert len(b["q2_missing_filled_by_q3"]) == 7
    assert b["q2_ambiguous_double_print"] == ["Phá Quân@Mùi"]
    assert b["q2_vs_q3_diff_tally"]["q3_eq_tc"] == 12
    assert b["q2_vs_q3_diff_tally"]["q2_eq_tc"] == 4
    assert b["q2_vs_q3_diff_tally"]["q3_eq_tb"] == 12
    assert b["q2_vs_q3_diff_tally"]["q2_eq_tb"] == 2
    assert b["toi_cells_q3"]["Vũ Khúc"] == []
    assert b["toi_cells_q3"]["Thất Sát"] == []

    c = actual["sample_charts_114_q4"]
    assert c["total_charts"] == 114
    assert c["evaluated"] == 113
    assert c["skipped"] == 1
    assert c["cuc_match"] == 100 and c["cuc_diff"] == 13
    assert c["menh_match"] == 107 and c["menh_diff"] == 3
    assert c["tu_vi_match"] == 97 and c["tu_vi_diff"] == 9
    assert c["box12_charts_exact"] == 95 and c["box12_charts_checked"] == 113
    assert c["box12_star_matches"] == 1011 and c["box12_star_total"] == 1149
