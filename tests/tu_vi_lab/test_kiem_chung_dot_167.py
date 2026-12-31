"""Kiểm thử khóa hồi quy Đợt 167 (Chuyên khảo 71):
`hoa_linh_phai.py`, `chu_de.py`, `loi_han.py`, `doc_sau_nen.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_167 as k167

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-167-hoa-linh-chu-de-loi-han-doc-sau.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 167
    assert data["chuyen_khao"] == 71


def test_hoa_linh_phai_288_to_hop() -> None:
    live = k167.audit_hoa_linh_phai()
    assert live == _snap()["hoa_linh_phai"]
    assert live["total_combinations"] == 288
    assert live["hoa_agreement"]["tc_vn"]["count"] == 168
    assert live["linh_agreement"]["tc_vn"]["count"] == 168
    assert live["both_agreement"]["tc_vn"]["count"] == 48
    assert live["both_agreement"]["all3"]["count"] == 24
    assert live["tc_vn_both_hours"] == {"Ngọ": 24, "Tý": 24}
    assert live["all3_both_hours"] == {"Tý": 24}


def test_chu_de_hinh_hoc_va_set_khong_thu_tu() -> None:
    snap = _snap()["chu_de"]
    # Ảnh chụp lịch sử Đợt 167 ghi nhận duyệt set trực tiếp trước Đợt 170
    assert snap["iterates_tru_chinh_directly"] is True
    assert snap["iterates_gia_vi_directly"] is True

    live = k167.audit_chu_de()
    assert live["topic_count"] == 5
    assert live["misaligned_with_true_chom_count"] == 5
    assert live["tru_chinh_is_unordered_set"] is True
    assert live["gia_vi_is_unordered_set"] is True
    assert live["iterates_tru_chinh_directly"] is False
    assert live["iterates_gia_vi_directly"] is False


def test_loi_han_va_doc_sau_nen() -> None:
    snap_lh = _snap()["loi_han"]
    # Ảnh chụp lịch sử Đợt 167 ghi nhận lỗi ValueError trước Đợt 170
    assert snap_lh["four_digit_birth_error"] == "ValueError: Invalid isoformat string: '1990'"

    lh = k167.audit_loi_han()
    assert lh["ham_so_han_total_rows"] == 122
    assert lh["unique_stars"] == 43
    assert lh["nang_counts"] == {"": 77, "benh_nang": 44, "loi_che": 1}
    assert lh["self_harm_hits_count"] == 0
    assert lh["four_digit_birth_error"] is None

    ds = k167.audit_doc_sau_nen()
    assert ds == _snap()["doc_sau_nen"]
    assert ds["nhip_sec"] == 20
    assert ds["mat_nhip_sec"] == 150
    assert ds["cho_lau_sec"] == 1800
    assert ds["uses_flock_lock"] is True
    assert ds["uses_atomic_os_replace"] is True
    assert ds["uses_idempotent_spend"] is True
    assert ds["deserializes_person_with_splat"] is True
