"""Kiểm thử khóa hồi quy Đợt 178 (Chuyên khảo 76):
`cau_sach.py`, `chieu_dom_kinh_an_sao.py`, `cach_cuc_sach.py`, `from_birth.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_178 as k178

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-178-cau-sach-cdk-cach-cuc-from-birth.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 178
    assert data["chuyen_khao"] == 76


def test_cau_sach_va_co_nang() -> None:
    live = k178.audit_cau_sach()
    assert live == _snap()["cau_sach"]
    assert live["brightness_cells_checked"] == 168
    assert live["toan_thu_none_cells_count"] == 7
    assert live["comparable_cells_161"] == 161
    assert live["tan_bien_vs_toan_thu_bucket_diffs_161"] == 56
    assert live["sang_vs_ham_or_bat_dac_inversions_161_count"] == 14
    assert live["tan_bien_vs_toan_thu_nhom_diffs_168_bu"] == 59
    assert live["sang_vs_toi_inversions_168_bu_count"] == 17
    assert live["co_nang_probes"]["plain_tu_sat"] is True
    assert live["co_nang_probes"]["zw_plus_punct_tu_sat"] is True


def test_chieu_dom_kinh_1728_va_19_sao() -> None:
    live = k178.audit_chieu_dom_kinh()
    assert live == _snap()["chieu_dom_kinh_an_sao"]
    assert live["total_combos_checked"] == 1728
    assert live["star_counts_seen"] == [19]
    assert all(live["uniform_144_each"].values())


def test_cach_cuc_sach_va_from_birth() -> None:
    snap = _snap()
    cc_live = k178.audit_cach_cuc_sach()
    fb_live = k178.audit_from_birth()
    assert cc_live == snap["cach_cuc_sach"]
    assert fb_live == snap["from_birth"]
    assert cc_live["rules_count"] == 134
    assert sum(cc_live["loai_distribution"].values()) == 134
    assert cc_live["sample_total"] == 1728
    assert fb_live["hour_branch_uniform_2_each"] is True
    assert fb_live["cast_la_so_has_early_zi"] is True
    assert fb_live["cast_chieu_dom_has_early_zi"] is True
