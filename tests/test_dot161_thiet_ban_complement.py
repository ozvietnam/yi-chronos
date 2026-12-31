# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 161 — Sửa lỗi rơi ngược quẻ ở `正刻|700` & đối xứng 12 tịch quái Thiết Bản."""
from __future__ import annotations

import json

from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.bat_tu.lay_cung import cung_menh, nap_am
from engine.thiet_ban.lap_so import (
    CHI,
    NAP_AM,
    VI2CAN,
    VI2CHI,
    _TABLES_PATH,
    _TICH_QUAI_DOI,
    _resolve_tich_quai,
    _tien_thien_menh_so,
)


def test_all_749_pairs_are_exact_complements_and_700_is_fixed() -> None:
    tables = json.loads(_TABLES_PATH.read_text(encoding="utf-8"))
    by_khac = tables["hex_by_khac_banmenh"]
    simple = tables["hex_simple_by_banmenh"]

    bms = sorted({
        ((am * 5 + dl + tl) - (1 if dl + tl <= 6 else 6)) * 30 + lday
        for am in range(1, 6)
        for dl in range(1, 6)
        for tl in range(1, 6)
        for lday in range(1, 31)
    })
    assert len(bms) == 750

    checked = 0
    for bm in bms:
        a, b = by_khac.get(f"初刻|{bm}"), by_khac.get(f"正刻|{bm}")
        if a and b:
            assert _TICH_QUAI_DOI[a] == b, (bm, a, b)
            checked += 1
    assert checked == 749

    # Bằng chứng trước -> sau cho lỗ hổng duy nhất (正刻, 700):
    assert by_khac.get("正刻|700") is None
    assert by_khac.get("初刻|700") == "临"
    assert simple.get("700") == "临"  # trước đây lap_so.py rơi về '临' (sai cực!)
    assert _resolve_tich_quai(tables, "初刻", 700) == "临"
    assert _resolve_tich_quai(tables, "正刻", 700) == "遁"


def test_thiet_ban_nap_am_60_parity_and_cung_menh_0_of_144_theorem() -> None:
    el_zh = {"kim": "金", "mộc": "木", "thủy": "水", "hỏa": "火", "thổ": "土"}
    for i in range(60):
        s, b = HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12]
        assert NAP_AM[VI2CAN[s] + VI2CHI[b]] == el_zh[nap_am(s, b)["hanh"]]

    # Thiết Bản Tiên Thiên Mệnh Số đếm thuận từ Dần, Bát Tự Cung Mệnh đếm ngược từ Tý -> hiệu (2m-3) luôn lẻ.
    thang_chi = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")
    agree = sum(
        1
        for m in range(1, 13)
        for h in range(12)
        if _tien_thien_menh_so(m, CHI[h]) == EARTHLY_BRANCHES.index(cung_menh(thang_chi[m - 1], EARTHLY_BRANCHES[h], "Giáp")[1]) + 1
    )
    assert agree == 0
