# -*- coding: utf-8 -*-
"""Đợt 16 — khóa đồng nhất 60/60 Hoa Giáp Nạp Âm giữa 4 mô-đun Bát Tự / Hà Lạc / Phong Thủy / Wiki."""
from __future__ import annotations

import unicodedata

from engine.bat_tu.compatibility import NAP_AM_MAP, NAP_AM_NAMES
from engine.ha_lac.nien_menh_dac_the import NIEN_MENH_60
from engine.phong_thuy.xong_dat import jiazi_info
from engine.yi_wiki.marriage_compat import NAP_AM


def _norm_tone(s: str) -> str:
    return (
        unicodedata.normalize("NFC", s)
        .replace("Hoả", "Hỏa")
        .replace("Thuỷ", "Thủy")
        .replace("hoả", "hỏa")
        .replace("thuỷ", "thủy")
    )


def test_nap_am_60_exact_parity_across_four_modules() -> None:
    assert len(NAP_AM_MAP) == 60
    assert len(NAP_AM_NAMES) == 60
    assert len(NIEN_MENH_60) == 60
    assert len(NAP_AM) == 60
    for idx in range(60):
        xd = jiazi_info(idx)
        key = (xd["stem"], xd["branch"])
        key_str = xd["can_chi"]
        n_bt = NAP_AM_NAMES[key]
        e_bt = NAP_AM_MAP[key]
        n_hl = NIEN_MENH_60[key_str]["nap_am"]
        e_hl = NIEN_MENH_60[key_str]["hanh"].lower()
        n_mc, e_mc = NAP_AM[key]
        assert _norm_tone(n_bt) == _norm_tone(n_hl) == _norm_tone(n_mc) == _norm_tone(xd["nap_am"]), (
            idx, key_str, n_bt, n_hl, n_mc, xd["nap_am"]
        )
        assert _norm_tone(e_bt) == _norm_tone(e_hl) == _norm_tone(e_mc.lower()) == _norm_tone(xd["element"].lower()), (
            idx, key_str, e_bt, e_hl, e_mc, xd["element"]
        )
