"""Khóa số liệu Đợt 36: 150/150 ô an Tử Vi, đối chiếu độ sáng Q2↔Q3 và 114 lá mẫu Q4."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts/tu_vi_lab/kiem_chung_dot_36_q4_la_mau_q3_do_sang.py"
OUT = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-36-q4-la-mau-q3-do-sang.json"


def test_dot36_reproducible_numbers() -> None:
    res = subprocess.run([sys.executable, str(SCRIPT)], cwd=ROOT, capture_output=True, text=True, check=False)
    assert res.returncode == 0, res.stderr
    d = json.loads(OUT.read_text(encoding="utf-8"))

    assert d["table_150_tu_vi"]["matched"] == 150
    assert d["table_150_tu_vi"]["mismatches"] == []

    b = d["brightness_q2_vs_q3"]
    assert b["q3_chinh_tinh_cells"] == 130
    assert b["q2_vs_q3_same"] == 106
    assert b["q2_vs_q3_overlap"] == 124
    assert len(b["q2_vs_q3_diffs"]) == 18
    assert len(b["q2_missing_filled_by_q3"]) == 6
    assert b["q2_ambiguous_double_print"] == ["Phá Quân@Mùi"]
    assert b["q2_vs_q3_diff_tally"]["q3_eq_tc"] == 12
    assert b["q2_vs_q3_diff_tally"]["q2_eq_tc"] == 4
    assert b["q2_vs_q3_diff_tally"]["q3_eq_tb"] == 12
    assert b["q2_vs_q3_diff_tally"]["q2_eq_tb"] == 2
    assert b["toi_cells_q3"]["Vũ Khúc"] == []
    assert b["toi_cells_q3"]["Thất Sát"] == []

    c = d["sample_charts_114_q4"]
    assert c["total_charts"] == 114
    assert c["evaluated"] == 113
    assert c["skipped"] == 1
    assert c["cuc_match"] == 100
    assert c["cuc_diff"] == 13
    assert c["menh_match"] == 107 and c["menh_diff"] == 3
    assert c["tu_vi_match"] == 97 and c["tu_vi_diff"] == 9
    assert c["box12_charts_exact"] == 95 and c["box12_charts_checked"] == 113
    assert c["box12_star_matches"] == 1011 and c["box12_star_total"] == 1149
