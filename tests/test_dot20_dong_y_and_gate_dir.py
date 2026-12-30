# -*- coding: utf-8 -*-
"""Đợt 20 — regression tests: zero duplicated element label in Đông Y & directional ADR-0042 gate."""
from __future__ import annotations

import re

from engine.dong_y.ngu_van_luc_khi import compute_ngu_van_luc_khi

_STUTTER_RE = re.compile(r"\b(Hỏa|Thủy|Mộc|Thổ|Kim)\s*\(\1\)", re.IGNORECASE)


def test_dong_y_cross_dm_no_duplicate_element_parenthetical() -> None:
    for chi, yr in (("Tý", 1996), ("Sửu", 1997), ("Dần", 1998), ("Mão", 1999), ("Thìn", 2000), ("Tỵ", 2001)):
        for el in ("mộc", "hỏa", "thổ", "kim", "thủy"):
            res = compute_ngu_van_luc_khi("Giáp", chi, yr, day_master_element=el)
            assert _STUTTER_RE.search(res.cross_dm_element) is None, (chi, el, res.cross_dm_element)


def test_phan_bien_layer1_enforces_directional_note_tokens() -> None:
    from engine.bat_tu.cast import cast_bat_tu
    from engine.cross_paradigm.phan_bien_ket_qua_user import critique_layer_1_math

    bt_weak = cast_bat_tu(birth_datetime_local="1995-08-20T14:30:00", gender="nữ", timezone="Asia/Ho_Chi_Minh")
    pct = ((bt_weak.get("ngu_hanh") or {}).get("day_master_assessment") or {}).get("ty_le_phe_minh")
    assert isinstance(pct, (int, float)) and pct < 40.0, pct
    l1_wrong = critique_layer_1_math({
        "birth_datetime_local": "1995-08-20T14:30:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nữ",
        "bat_tu_state": bt_weak,
        "payload": {"schema_version": "2.0.0", "adr0042_note": "Lưu ý biên cực vượng (>=80%)"},
    })
    assert "L1_ADR0042_NOTE_MISSING" in {e["code"] for e in l1_wrong["errors"]}

    l1_ok = critique_layer_1_math({
        "birth_datetime_local": "1995-08-20T14:30:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nữ",
        "bat_tu_state": bt_weak,
        "payload": {"schema_version": "2.0.0", "adr0042_note": "Lưu ý vùng lá yếu (<40%)"},
    })
    assert "L1_ADR0042_NOTE_MISSING" not in {e["code"] for e in l1_ok["errors"]}
