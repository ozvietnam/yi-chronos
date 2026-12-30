# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 2 Chiến dịch Tết: mở rộng Tự điển Lục Thư từ 342 lên >= 800 chữ đơn."""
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

FORBIDDEN_PACK_SUBSTRINGS = (
    "/卷一",
    "/卷01",
    "%E5%8D%B7%E4%B8%80",
    "%E5%8D%B701",
    "助字辨略",
    "%E5%8A%A9%E5%AD%97%E8%BE%A8%E7%95%A5",
    "cjkvi-ids",
    "makemeahanzi",
    "campbell",
    "your-days-are-numbered",
)


def test_luc_thu_expanded_ge_800_unique_valid_chars():
    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 800, f"Cần >= 800 chữ đơn, hiện có {len(chars)}"
    allowed_urls = {
        s[k] for s in YI_CHARACTER_ETYMOLOGY_PD_SOURCES for k in ("url", "indexUrl") if s.get(k)
    }

    seen: set[str] = set()
    luc_thu_seen: set[str] = set()
    schools_seen: set[str] = set()
    for entry in chars:
        ch = entry["char"]
        assert ch not in seen, f"Trùng chữ đơn: {ch}"
        assert len(ch) == 1
        assert len(entry["simplifiedChar"]) == 1
        assert entry["sourceUrl"].startswith(tuple(allowed_urls)), f"URL ngoài nguồn chuẩn: {ch} {entry['sourceUrl']}"
        seen.add(ch)
        luc_thu_seen.add(entry["lucThu"])
        schools_seen.update(entry.get("schools") or ())
        res = validate_character_etymology_entry(entry)
        assert res["ok"] is True, f"{ch}: {res['errors']}"
        assert entry["ancientCoreSenseVi"].strip() not in ("Trùng", "Trùng.", "Trùng lọc.", "x")

    assert luc_thu_seen == set(YI_LUC_THU_CATEGORIES)
    assert set(SCHOOL_PROJECTION_REGISTRY.keys()) <= schools_seen
    assert EXTRA_PACK_MONOGRAPH_SCHOOLS <= schools_seen

    # Khóa hồi quy 2 lỗi simplifiedChar đã phát hiện qua kiểm toán độc lập
    assert lookup_character_etymology("闰")["char"] == "閏"
    assert lookup_character_etymology("润")["char"] == "潤"
    assert lookup_character_etymology("壹")["simplifiedChar"] == "壹"
    assert lookup_character_etymology("壱") is None


def test_luc_thu_no_forbidden_substrings_and_ratchet_clean():
    raw_text = Path(DEFAULT_CHAR_ETYMOLOGY_PACK_PATH).read_text(encoding="utf-8")
    low = raw_text.lower()
    for bad in FORBIDDEN_PACK_SUBSTRINGS:
        assert bad.lower() not in low, f"Chuỗi cấm xuất hiện trong gói JSON: {bad}"

    raw = json.loads(raw_text)
    assert raw.get("monographs") == []
    assert raw.get("rule_cards") == []
    assert raw.get("source_license_spdx") == "PUBLIC-DOMAIN"

    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["current_metrics"]["pinned_coverage_pct"] == 100.0
    assert report["current_metrics"]["unpinned_leak_pct"] == 0.0
    assert report["current_metrics"]["cross_school_leak_pct"] == 0.0
