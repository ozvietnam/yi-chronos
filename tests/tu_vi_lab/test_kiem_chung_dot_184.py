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
    assert hy == snap["source_hygiene"]
    assert tc == snap["toan_canh_1728"]
    assert hy["files_count"] == 7
    assert hy["total_self_harm_hits"] == 0
    assert hy["pair_combo_map_len"] == 24
    assert hy["pair_combo_map_shared_identity"] is True
    assert hy["pair_combo_map_def_count_nen"] == 1
    assert hy["pair_combo_map_def_count_trong_cung"] == 0
    assert tc["sample_total"] == 1728
    assert tc["total_rules_evaluated_seen"] == [56]
    assert sum(tc["overall_distribution"].values()) == 1728
    assert tc["rule_keys_counts"] == {"v2": 9, "v3": 34, "v4": 13}
    assert tc["tu_tham_count"] == 0
    mp = tc["multi_day_probe"]
    assert mp["sample_total"] == 3360
    assert mp["tu_tham_count"] == 32
    assert mp["de_ngoai_tinh_fired_count"] == 11
    assert "dễ ngoại tình" in mp["repro_case_ket_luan"]
