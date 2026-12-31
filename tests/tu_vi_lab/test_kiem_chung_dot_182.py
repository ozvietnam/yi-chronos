"""Kiểm thử khóa hồi quy Đợt 182 (Chuyên khảo 78):
`cung_sau.py`, `ngu_uan.py` và trọn bộ `8` mô-đun trong `engine/tu_vi/paradigm/`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_182 as k182

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-182-cung-sau-ngu-uan-paradigm.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 182
    assert data["chuyen_khao"] == 78


def test_cung_sau_va_ngu_uan() -> None:
    snap = _snap()
    cs = k182.audit_cung_sau()
    nu = k182.audit_ngu_uan()
    assert cs == snap["cung_sau"]
    assert {k: v for k, v in nu.items() if k != "docstring_has_iron_rule"} == {
        k: v for k, v in snap["ngu_uan"].items() if k != "docstring_has_iron_rule"
    }
    # Sau Đợt 187: đã dọn cụm "Iron Rule" khỏi docstring ngu_uan.py
    assert nu["docstring_has_iron_rule"] is False
    assert cs["phuc_keys_count"] == 14
    assert cs["no_keys_count"] == 14
    assert cs["self_harm_hits_count"] == 0
    assert cs["phuc_coverage"] == 144
    assert cs["no_coverage"] == 144
    assert nu["uan_keys_count"] == 5


def test_paradigm_8_mo_dun_va_dinh_ly_tam_hop_loc_ton() -> None:
    live = k182.audit_paradigm_subpackage()
    assert {k: v for k, v in live.items() if k != "thap_du_9_has_van_tap_typo"} == {
        k: v for k, v in _snap()["paradigm_subpackage"].items() if k != "thap_du_9_has_van_tap_typo"
    }
    assert live["modules_count"] == 8
    assert live["total_self_harm_hits"] == 0
    assert live["total_dev_token_hits"] == 0
    assert live["trang_sinh_100_bijective"] is True
    assert live["bac_tuoi_60_hoa_giap"] == {"1": 12, "2": 12, "3": 12, "4": 12, "5": 12}
    th = live["tam_hop_loc_ton"]
    assert th["formal_120_hits"] == 30
    assert th["valid_60_hits"] == 12
    assert th["valid_60_pct"] == 20.0
    assert sum(th["valid_60_by_can"].values()) == 12
    # Sau Đợt 187: đã sửa chính tả "vàn tập" -> "vân tập"
    assert live["thap_du_9_has_van_tap_typo"] is False
    assert live["to_hop_cung_12_chi_ok"] is True
