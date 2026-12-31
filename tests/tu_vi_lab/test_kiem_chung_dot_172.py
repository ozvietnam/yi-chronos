"""Kiểm thử khóa hồi quy Đợt 172 (Chuyên khảo 74):
`sua_cung.py`, `luat_van.py`, `concept_dict.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_172 as k172

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-172-sua-cung-luat-van-concept-dict.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 172
    assert data["chuyen_khao"] == 74


def test_sua_cung_va_luat_van() -> None:
    snap = _snap()
    sc_live = k172.audit_sua_cung()
    lv_live = k172.audit_luat_van()
    assert sc_live == snap["sua_cung"]
    assert lv_live == snap["luat_van"]
    assert sc_live["dong_count"] == 7
    assert sc_live["dong_reassigned"] + sc_live["dong_cleared"] == 7
    assert sc_live["y_count"] == 13
    assert lv_live["rows_count"] == 54
    assert lv_live["unique_ma_count"] == 54
    assert lv_live["missing_tu_hoa_stars"] == []
    assert lv_live["self_harm_hits_count"] == 0
    assert lv_live["sample_total"] == 144


def test_concept_dict_686_va_tu_tu_con_nuoi() -> None:
    cd_live = k172.audit_concept_dict()
    assert cd_live == _snap()["concept_dict"]
    assert cd_live["docstring_claims_320"] is True
    assert cd_live["actual_total"] == 686
    assert cd_live["self_harm_regex_keys"] == ["Tự tử"]
    assert "Con nuôi" in cd_live["tu_tu_definition"]
    assert cd_live["dev_token_keys_count"] == 0
