"""Kiểm thử khóa hồi quy Đợt 184 (Chuyên khảo 79): trọn bộ `engine/tu_vi/phu_the/`."""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_184 as k184

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-184-phu-the-subpackage.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 184
    assert data["chuyen_khao"] == 79


def test_phu_the_hygiene_va_toan_canh_1728() -> None:
    snap = _snap()
    hy = k184.audit_source_hygiene()
    tc = k184.audit_toan_canh_1728()
    for key in (
        "files_count",
        "total_self_harm_hits",
        "pair_combo_map_len",
        "pair_combo_map_shared_identity",
        "pair_combo_map_def_count_nen",
        "pair_combo_map_def_count_trong_cung",
        "dieu_kien_counts",
    ):
        assert hy[key] == snap["source_hygiene"][key]
    # Sau Đợt 187: đã làm mềm "dễ ngoại tình" ở trong_cung.py:172 và dọn "Iron Rule" ở nen.py:10
    assert hy["files"]["trong_cung.py"]["has_de_ngoai_tinh"] is False
    assert hy["files"]["nen.py"]["has_iron_rule_prose"] is False
    assert hy["files_count"] == 7
    assert hy["total_self_harm_hits"] == 0
    assert hy["pair_combo_map_len"] == 24
    assert hy["pair_combo_map_shared_identity"] is True
    assert hy["pair_combo_map_def_count_nen"] == 1
    assert hy["pair_combo_map_def_count_trong_cung"] == 0
    for key in (
        "sample_total",
        "sample_scope",
        "rule_keys_counts",
        "overall_distribution",
        "total_rules_evaluated_seen",
        "avg_rules_detected",
        "avg_score_cat",
        "avg_score_hung",
        "tu_tham_count",
        "de_ngoai_tinh_fired_count",
        "de_ngoai_tinh_fired_pct",
    ):
        assert tc[key] == snap["toan_canh_1728"][key]
    assert tc["sample_total"] == 1728
    assert tc["total_rules_evaluated_seen"] == [56]
    assert sum(tc["overall_distribution"].values()) == 1728
    assert tc["rule_keys_counts"] == {"v2": 9, "v3": 34, "v4": 13}
    assert tc["tu_tham_count"] == 0
    mp = tc["multi_day_probe"]
    assert mp["sample_total"] == 3360
    assert mp["tu_tham_count"] == 32
    assert mp["de_ngoai_tinh_fired_count"] == 0
    assert "dễ ngoại tình" not in mp["repro_case_ket_luan"]
    assert "THIÊN DỤC TÌNH" in mp["repro_case_ket_luan"]
