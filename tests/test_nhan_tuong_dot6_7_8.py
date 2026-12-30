"""Kiểm thử 3 đợt nghiên cứu Đợt 6, 7, 8 (`decisions/0051` — Zero-PII, sạch mã máy)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_RE = re.compile(r"t_now|Iron Rule|Zero-Storage|\bPII\b|ADR-|card-nt-|TIER_")


def test_dot6_ngu_nhac_invariance_matrix_passes_gates():
    path = ROOT / "data" / "nhan_tuong" / "dot6_ngu_nhac_invariance.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["zero_pii"] is True
    assert data["summary"]["total_cases"] == 20
    assert data["summary"]["near_selfie_gate_recall"] == "10/10"
    assert data["summary"]["far_portrait_false_positive"] == "0/10"
    assert data["summary"]["bad_lighting_gate_recall"] == "16/16"
    assert data["summary"]["daylight_even_false_positive"] == "0/4"


def test_dot7_24_tiet_khi_khi_sac_complete_and_clean():
    path = ROOT / "data" / "nhan_tuong" / "dot7_24_tiet_khi_khi_sac.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["count"] == 24
    terms = data["terms"]
    assert len(terms) == 24
    lons = [t["solar_longitude_deg"] for t in terms]
    assert len(set(lons)) == 24
    for t in terms:
        blob = f"{t['term_vi']} {t['classical_tint_vi']} {t['seasonal_habit_vi']} {t['caution_vi']}"
        assert not FORBIDDEN_RE.search(blob), f"Rò mã máy tại {t['term_vi']}: {blob}"


def test_dot8_eval_n12_trang_hoi_tu_thresholds():
    path = ROOT / "data" / "nhan_tuong" / "dot8_eval_n12_report.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    s = data["summary"]
    assert data["zero_pii"] is True
    assert s["n_personas"] == 12
    assert s["n_pairs"] == 66
    assert s["barnum_jaccard_mean"] < 0.45, s
    assert s["latency_p95_ms"] < 500.0, s
    assert s["nt_jargon_leaks"] == 0, data["jargon_leaks_detail"]
