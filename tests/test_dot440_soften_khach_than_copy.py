# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 440: làm dịu ngôn từ `KHACH_THAN_LUC_KINH` và dọn comment
`bệnh HUNG`/`bệnh NHẸ`/`kỳ thần` trong `engine/dong_y/benh_tat_ttt.py`.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.dong_y.benh_tat_ttt import KHACH_THAN_LUC_KINH, analyze_benh_tat_ttt

_ROOT = Path(__file__).resolve().parent.parent


def test_dot440_benh_tat_ttt_soft_copy_and_clean_comments() -> None:
    src = (_ROOT / "engine/dong_y/benh_tat_ttt.py").read_text(encoding="utf-8").lower()
    for bad in ("không may", "có họa", "gặp họa", "bệnh hung", "bệnh nhẹ", "kỳ thần"):
        assert bad not in src, bad

    assert len(KHACH_THAN_LUC_KINH) == 5
    for el, kys in (("mộc", ["kim"]), ("hỏa", ["thủy"]), ("thổ", ["mộc"]), ("kim", ["hỏa"]), ("thủy", ["thổ"])):
        raw = json.dumps(analyze_benh_tat_ttt(el, kys).to_dict(), ensure_ascii=False).lower()
        for bad in ("không may", "có họa", "gặp họa", "bệnh hung", "bệnh nhẹ"):
            assert bad not in raw, (el, bad)
