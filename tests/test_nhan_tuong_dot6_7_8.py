"""Kiểm thử 3 đợt nghiên cứu Đợt 6, 7, 8 (`decisions/0051` — Zero-PII, sạch mã máy)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_RE = re.compile(r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-|card-nt-|TIER_|PUBLIC-DOMAIN")


def test_dot6_ngu_nhac_invariance_matrix_passes_gates():
    path = ROOT / "data" / "nhan_tuong" / "dot6_ngu_nhac_invariance.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["zero_pii"] is True
    assert data["synthetic"] is True
    assert data["metadata_only_selfie_gate"] is True
    assert data["summary"]["total_cases"] == 20
    assert data["summary"]["near_selfie_gate_recall"] == "10/10"
    assert data["summary"]["near_selfie_gate_recall_image_only"] == "0/10"
    assert data["summary"]["far_portrait_false_positive"] == "0/10"
    assert data["summary"]["bad_lighting_gate_recall"] == "16/16"
    assert data["summary"]["daylight_even_false_positive"] == "0/4"
    md = (ROOT / "docs" / "nghien-cuu-nhan-tuong" / "08-DOT6-BAT-BIEN-ANH-SANG-CU-LY.md").read_text(encoding="utf-8")
    assert "+-" not in md
    assert "metadata" in md
    assert "hiệu chuẩn 1 điểm" in md
    assert "0/10" in md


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
    audit = data["full_payload_audit"]
    assert data["zero_pii"] is True
    assert data["synthetic"] is True
    assert s["n_personas"] == 12
    assert s["n_pairs"] == 66
    assert s["barnum_jaccard_mean"] < 0.45, s
    assert s["barnum_jaccard_pairs_gt_045_count"] == len(data["barnum_jaccard_pairs_gt_045"])
    assert s["latency_p95_ms"] < 500.0, s
    assert s["latency_cold_start_p01_ms"] > 0
    assert s["nt_jargon_leaks"] == 0, data["jargon_leaks_detail"]
    assert audit["scan_scope"] == "full_payload"
    assert audit["total_hits"] == audit["user_facing_hits"] + audit["technical_enum_hits"]
    assert audit["total_hits"] > 0
    md = (ROOT / "docs" / "nghien-cuu-nhan-tuong" / "10-DOT8-DANH-GIA-N12-TRANG-HOI-TU.md").read_text(encoding="utf-8")
    assert "cold-start" in md
    assert "Trường hiển thị người dùng" in md
    assert "Trường kỹ thuật / enum cấu trúc" in md
    assert "PUBLIC-DOMAIN" in md and "t_0" in md
