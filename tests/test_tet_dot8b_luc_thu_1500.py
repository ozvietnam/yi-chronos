# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 8B: mở rộng Tự điển Lục Thư từ 1.034 lên >= 1.500 chữ đơn Hán Phồn thể sạch."""
from __future__ import annotations

import json
from pathlib import Path

from engine.yi_wiki.char_etymology import (
    DEFAULT_CHAR_ETYMOLOGY_PACK_PATH,
    YI_CHARACTER_ETYMOLOGY_PD_SOURCES,
    YI_LUC_THU_CATEGORIES,
    load_char_etymology_pack,
    lookup_character_etymology,
    validate_character_etymology_entry,
)
from engine.yi_wiki.strata12 import SCHOOL_PROJECTION_REGISTRY
from engine.yi_wiki.strata12_ratchet import EXTRA_PACK_MONOGRAPH_SCHOOLS, audit_strata12_packs

# Chỉ liệt kê chữ Shinjitai thuần Nhật (KHÔNG trùng bảng chữ Hán giản thể chuẩn TQ như 体/国/学/残/断/独)
FORBIDDEN_SHINJITAI_ONLY = frozenset({
    "壱", "徴", "気", "図", "観", "権", "鉄", "悪", "営", "応",
    "駅", "円", "塩", "黒", "歯", "獣", "奨", "畳", "醸", "酔",
    "霊", "齢", "労", "録", "訳", "薬", "転", "広", "価", "仮",
    "変", "伝", "単", "県", "厳",
})


def test_luc_thu_expanded_ge_1500_clean_chars():
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 1500, f"Cần >= 1.500 chữ đơn, hiện có {len(chars)}"
    allowed_exact = {
        s[k] for s in YI_CHARACTER_ETYMOLOGY_PD_SOURCES for k in ("url", "indexUrl") if s.get(k)
    }

    seen: set[str] = set()
    lt_seen: set[str] = set()
    schools_seen: set[str] = set()
    valid_schools = set(SCHOOL_PROJECTION_REGISTRY.keys()) | set(EXTRA_PACK_MONOGRAPH_SCHOOLS)
    for e in chars:
        ch = e["char"]
        simp = e["simplifiedChar"]
        assert ch not in seen, f"Trùng char: {ch}"
        assert len(ch) == 1 and len(simp) == 1
        assert ch not in FORBIDDEN_SHINJITAI_ONLY
        assert simp not in FORBIDDEN_SHINJITAI_ONLY, f"Lẫn Shinjitai Nhật tại {ch}: {simp}"
        url = e["sourceUrl"]
        assert url in allowed_exact or url.startswith(
            "https://zh.wikisource.org/wiki/%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/"
        ), f"URL ngoài chuẩn: {ch} {url}"
        assert set(e["schools"]) <= valid_schools, f"Mã trường phái lạ tại {ch}: {e['schools']}"
        res = validate_character_etymology_entry(e)
        assert res["ok"] is True, f"{ch}: {res['errors']}"
        seen.add(ch)
        lt_seen.add(e["lucThu"])
        schools_seen.update(e["schools"])

    assert lt_seen == set(YI_LUC_THU_CATEGORIES)
    assert valid_schools <= schools_seen
    # Khóa hồi quy các chữ dễ nhầm Phồn/Giản, Shinjitai và 5 ca che khuất tra cứu
    assert lookup_character_etymology("闰")["char"] == "閏"
    assert lookup_character_etymology("润")["char"] == "潤"
    assert lookup_character_etymology("徵")["simplifiedChar"] == "征"
    assert lookup_character_etymology("徴") is None
    assert lookup_character_etymology("松")["char"] == "松"
    assert lookup_character_etymology("鬆")["char"] == "鬆"
    assert lookup_character_etymology("咸")["char"] == "咸"
    assert lookup_character_etymology("鹹")["char"] == "鹹"
    assert lookup_character_etymology("里")["char"] == "里"
    assert lookup_character_etymology("裏")["char"] == "裏"
    assert lookup_character_etymology("璇")["char"] == "璇"
    assert lookup_character_etymology("璿")["char"] == "璿"
    assert lookup_character_etymology("恒")["char"] == "恆"
    assert lookup_character_etymology("樸")["simplifiedChar"] == "朴"
    assert lookup_character_etymology("癡")["simplifiedChar"] == "痴"


def test_luc_thu_1500_ratchet_and_no_forbidden():
    raw_text = Path(DEFAULT_CHAR_ETYMOLOGY_PACK_PATH).read_text(encoding="utf-8")
    low = raw_text.lower()
    for bad in ("/卷一", "/卷01", "助字辨略", "cjkvi-ids", "makemeahanzi", "campbell", "your-days-are-numbered"):
        assert bad.lower() not in low, f"Chuỗi cấm: {bad}"
    raw = json.loads(raw_text)
    assert raw.get("monographs") == []
    assert raw.get("rule_cards") == []
    rep = audit_strata12_packs()
    assert rep["ok"] is True, rep["violations"]
