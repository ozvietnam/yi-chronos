"""Kiểm thử chặn bool/nan/inf/None trong `ban_hoi_tu_1_trang` (Đợt 261)."""
from __future__ import annotations

import math

import pytest

from engine.cross_paradigm._common import CONCORD_MOT
from engine.cross_paradigm.ban_hoi_tu_1_trang import (
    _extract_bat_tu_summary,
    build_ban_hoi_tu_1_trang,
)


@pytest.mark.parametrize("bad_pct", [None, True, False, math.nan, math.inf, -math.inf])
def test_extract_bat_tu_summary_rejects_invalid_pct(bad_pct) -> None:
    bt_state = {
        "tu_tru": {"day_master": {"element": "thủy"}},
        "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": bad_pct}},
        "dung_than": {"dung_than_element": "mộc"},
    }
    res = _extract_bat_tu_summary(bt_state)
    assert res is not None
    assert res["self_party_pct"] is None
    assert res["direction"] is None
    assert "nan" not in res["detail"].lower()
    assert "inf" not in res["detail"].lower()


def test_build_ban_hoi_tu_marks_missing_bt_pct_as_mot_phia() -> None:
    bt_state = {
        "tu_tru": {"day_master": {"element": "thủy"}},
        "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": None}},
        "dung_than": {"dung_than_element": "mộc"},
    }
    la_so = {
        "palaces": [{"name": "Mệnh"}],
        "menh_index": 0,
        "menh_branch": "Tý",
        "cuc_name": "Thủy Nhị Cục",
        "chinh_tinh": {"Thiên Phủ": 0},
        "sat_tinh": {},
    }
    out = build_ban_hoi_tu_1_trang(bat_tu_state=bt_state, la_so=la_so)
    assert out["paradigm_ok"] is True
    nhip = next(
        x for x in out["khac_biet_va_ly_do"]
        if x["chu_de"] == "Nhịp năng lượng nền (Bát Tự ↔ Tử Vi)"
    )
    assert nhip["muc_do"] == CONCORD_MOT
    assert all(
        x["chu_de"] != "Nhịp năng lượng nền (Bát Tự ↔ Tử Vi)"
        for x in out["diem_dong_thuan"]
    )
