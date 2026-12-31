"""Kiểm thử khóa hồi quy Đợt 174 (Chuyên khảo 75):
`hoa_ky.py`, `mieu_vuong_ham.py`, `deep_reading_pdf.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_174 as k174

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-174-hoa-ky-mieu-vuong-ham-deep-pdf.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 174
    assert data["chuyen_khao"] == 75


def test_hoa_ky_vs_books_va_mieu_vuong_ham() -> None:
    snap = _snap()
    hk = k174.audit_hoa_ky_vs_books()
    mvh = k174.audit_mieu_vuong_ham()
    assert hk == snap["hoa_ky_vs_books"]
    # Ảnh chụp lịch sử Đợt 174 ghi nhận chuỗi CLI chứa 'Founder' trước Đợt 190
    assert snap["mieu_vuong_ham"]["cli_mentions_founder"] is True
    assert mvh["cli_mentions_founder"] is False
    assert {k: v for k, v in mvh.items() if k != "cli_mentions_founder"} == {
        k: v for k, v in snap["mieu_vuong_ham"].items() if k != "cli_mentions_founder"
    }
    assert hk["total_cells"] == 168
    assert hk["o_van_han_both_mieu_count"] == 22
    assert hk["o_van_han_tan_bien_only_mieu_count"] == 18
    assert hk["o_van_han_toan_thu_only_mieu_count"] == 26
    assert hk["o_van_han_mismatch_total"] == 44
    assert len(hk["o_la_goc_ham_diffs"]) == 4
    assert mvh["hai_sach_giong_nhau"] == [54, 161]
    assert mvh["palace_weight_unique_palaces"] == 12


def test_deep_reading_pdf_xss_escape() -> None:
    live = k174.audit_deep_reading_pdf()
    assert live == _snap()["deep_reading_pdf"]
    assert live["escapes_script_tag"] is True
    assert live["escapes_img_tag"] is True
    assert live["renders_safe_strong"] is True
    assert live["docstring_mentions_iron_rules"] is True
