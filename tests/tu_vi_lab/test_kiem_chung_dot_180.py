"""Kiểm thử khóa hồi quy Đợt 180 (Chuyên khảo 77):
`chinh_tinh.py`, `toan_thu_q1.py`, `toan_thu_q3_sau.py`, `tan_bien.py`, `_data_path.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from scripts.tu_vi_lab import kiem_chung_dot_180 as k180

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-180-5-mo-dun-goc-cuoi.json"


def _snap() -> dict:
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_snapshot_sach_duong_dan_noi_bo() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    assert "private/tmp" not in raw
    data = json.loads(raw)
    assert data["dot"] == 180
    assert data["chuyen_khao"] == 77


def test_chinh_tinh_va_data_path() -> None:
    snap = _snap()
    ct = k180.audit_chinh_tinh()
    dp = k180.audit_data_path()
    assert {k: v for k, v in ct.items() if k != "code_hygiene"} == {
        k: v for k, v in snap["chinh_tinh"].items() if k != "code_hygiene"
    }
    # Sau Đợt 185: đã gỡ import pathlib.Path thừa, giữ nguyên các bất biến còn lại
    assert ct["code_hygiene"]["has_path_import"] is False
    assert ct["code_hygiene"]["uses_path_name"] == 0
    assert ct["code_hygiene"]["uses_resolve_tu_vi_data"] is True
    assert ct["code_hygiene"]["docstring_has_adr_token"] == snap["chinh_tinh"]["code_hygiene"]["docstring_has_adr_token"]
    assert dp == snap["data_path"]
    assert ct["stars_count"] == 14
    assert ct["empty_lac_dia_count"] == 12
    assert ct["populated_lac_dia_stars"] == ["Thái Dương", "Thái Âm"]
    assert dp["first_dir"] == "embedded_data"
    assert dp["fallback_dir"] == "data"


def test_toan_thu_q1_q3_sau_va_tan_bien() -> None:
    snap = _snap()
    q1 = k180.audit_toan_thu_q1()
    q3 = k180.audit_toan_thu_q3_sau()
    tb = k180.audit_tan_bien()
    for live, saved in ((q1, snap["toan_thu_q1"]), (q3, snap["toan_thu_q3_sau"]), (tb, snap["tan_bien"])):
        assert {k: v for k, v in live.items() if k != "code_hygiene"} == {
            k: v for k, v in saved.items() if k != "code_hygiene"
        }
        # Sau Đợt 185: gỡ Path thừa và dùng chung resolve_tu_vi_data, giữ nguyên bất biến docstring
        assert live["code_hygiene"]["has_path_import"] is False
        assert live["code_hygiene"]["uses_path_name"] == 0
        assert live["code_hygiene"]["uses_resolve_tu_vi_data"] is True
        assert live["code_hygiene"]["docstring_has_adr_token"] == saved["code_hygiene"]["docstring_has_adr_token"]
    assert q1["y_count"] == 289
    assert q1["has_trich_count"] == 289
    assert q1["self_harm_hits_count"] == 0
    assert q3["the_count"] == 60
    assert q3["nam_count"] == 100
    assert q3["self_harm_hits_the"] == 0
    assert q3["self_harm_hits_nam"] == 0
    assert tb["y_count"] == 767
    assert tb["cung_count"] == 11
    assert tb["has_menh"] is False
    assert tb["self_harm_hits_count"] == 0
