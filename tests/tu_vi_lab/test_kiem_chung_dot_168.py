"""Kiểm thử khóa hồi quy Đợt 168 (Chuyên khảo 72):
`phu_the_partner_traits.py`, `dang_son_truc.py`, `phu_the_signals.py`, `feedback_store.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_168 as k168

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-168-phu-the-traits-dang-son-truc-feedback.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 168
    assert data["chuyen_khao"] == 72


def test_dang_son_truc_144_cap_thang_gio() -> None:
    live = k168.audit_dang_son_truc()
    assert live == _snap()["dang_son_truc"]
    assert live["total_month_hour_pairs"] == 144
    assert live["year_or_gender_changes_balance"] is False
    assert sum(v["count"] for v in live["balance_distribution"].values()) == 144


def test_partner_traits_va_phu_the_signals() -> None:
    pt_live, ps_live = k168.audit_partner_traits_and_signals()
    snap = _snap()
    pt_snap = snap["phu_the_partner_traits"]
    assert ps_live == snap["phu_the_signals"]
    # Các bất biến kho không đổi khóa theo ảnh chụp lịch sử Đợt 168
    for field in (
        "registries_count",
        "keys_count",
        "trait_dicts_count",
        "missing_or_empty_trait_dicts",
        "missing_or_empty_trait_pct",
        "self_harm_hits_count",
        "sample_total",
        "sample_scope",
        "vcd_count",
    ):
        assert pt_live[field] == pt_snap[field]
    # Sau Đợt 176: *_single chỉ khớp cung độc tọa và Thiên Đồng+Thiên Lương về đúng Dần/Thân (2_8)
    assert pt_live["multi_key_count"] == 0
    assert pt_live["multi_key_pct"] == 0.0
    assert pt_live["single_keys_unique_count"] == 0
    assert pt_live["single_keys_firing_on_two_star_palaces"] == {}
    assert pt_live["empty_non_vcd_count"] == 120
    assert pt_live["empty_traits_count"] == 348
    assert ps_live["sample_total"] == 1728
    assert sum(v["count"] for v in ps_live["dao_hoa_field"].values()) == 1728
    assert sum(v["count"] for v in ps_live["doc_than_risk"].values()) == 1728


def test_feedback_store_hop_dong_rieng_tu() -> None:
    live = k168.audit_feedback_store()
    assert live == _snap()["feedback_store"]
    assert live["answers"] == ["chua", "dung", "khong"]
    assert live["empty_user_id_save_error"] == "ValueError: save_feedback yêu cầu user_id (privacy)"
    assert live["empty_user_id_get_returns"] == []
