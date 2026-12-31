# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 254: dọn cụm `KHÔNG predict` trong đầu ra Hôn Nhân Song Phái."""
from __future__ import annotations

import json

import engine.cross_paradigm.hon_nhan_song_phai as hnsp


def test_dot254_hon_nhan_song_phai_no_predict_copy_leak() -> None:
    out = hnsp.luan_hon_nhan_song_phai(bat_tu_state={"tu_tru": {}}, la_so={})
    assert out["method_id"] == "hon_nhan_song_phai_v1"
    paradigm_txt = out["paradigm"]
    assert "không đoán định số phận" in paradigm_txt.lower()
    assert "predict" not in paradigm_txt.lower()
    assert "iron rule" not in json.dumps(out, ensure_ascii=False).lower()
    assert "adr-" not in json.dumps(out, ensure_ascii=False).lower()
