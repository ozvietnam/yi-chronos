"""Kiểm thử khóa hồi quy Đợt 171 (Chuyên khảo 73):
`viet_names.py`, `star_aliases.py`, `bo_phu_tinh.py`, `vong_sao.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_171 as k171

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-171-viet-names-aliases-bo-phu-tinh-vong-sao.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 171
    assert data["chuyen_khao"] == 73


def test_viet_names_va_star_aliases() -> None:
    snap = _snap()
    vn_live = k171.audit_viet_names()
    sa_live = k171.audit_star_aliases()
    assert vn_live == snap["viet_names"]
    assert sa_live == snap["star_aliases"]
    assert vn_live["chart_unique_star_names"] == 114
    assert vn_live["in_chart_not_in_star_vi_count"] == 19
    assert vn_live["duplicate_star_vi_values"] == {
        "Liêm Trinh": ["liem_trinh", "lien_trinh"],
        "Đại Hao": ["dai_hao", "dai_hao_nien"],
    }
    assert sa_live["vi_to_canon_not_in_chart"] == ["Tả Phụ"]
    assert sa_live["opens_sqlite_read_write"] is True


def test_bo_phu_tinh_va_vong_sao() -> None:
    snap = _snap()
    bpt_live = k171.audit_bo_phu_tinh()
    vs_live = k171.audit_vong_sao()
    assert bpt_live == snap["bo_phu_tinh"]
    assert vs_live == snap["vong_sao"]
    assert bpt_live["pair_count"] == 14
    assert bpt_live["sample_total"] == 1728
    assert bpt_live["opens_sqlite_read_write"] is True
    assert vs_live["chinh_tinh_filter_count"] == 14
    assert vs_live["uses_raw_file_uri"] is True
    assert vs_live["docstring_mentions_iron_9"] is True
