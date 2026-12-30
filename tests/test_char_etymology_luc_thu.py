# -*- coding: utf-8 -*-
"""Kiểm thử Tự điển Lục Thư (>=300 chữ đơn) & 36 Hư từ cổ văn AST (OZV-810 Mũi 1 Đợt 3).

Tuân thủ chặt Kit PR #156 @ c3dd7eb (`ozvietnam/oz-deep-research`):
- 3 nguồn `PUBLIC-DOMAIN` HTTP 200 (Thuyết Văn `/01../15`, Kinh Truyện Thích Từ, Khang Hi).
- Tuyệt đối không chứa URL bẫy (`/卷一`, `/卷01`, `助字辨略`, `cjkvi-ids`, `makemeahanzi`, `campbell`).
- Rào chống khớp nhầm ký tự đơn (`如`, `夫`, `第`, `特`, `使`, `故`, `即`, `設`) trong từ ghép.
- Không phá cổng giữ đích Tháp 12 Tầng (`strata12_ratchet`).
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.yi_wiki.char_etymology import (
    DEFAULT_CHAR_ETYMOLOGY_PACK_PATH,
    YI_CHARACTER_ETYMOLOGY_PD_SOURCES,
    YI_CHARACTER_TRAP_URLS,
    YI_CLASSICAL_PARTICLE_AST_GRAMMAR,
    YI_LUC_THU_CATEGORIES,
    extract_classical_particle_operators,
    load_char_etymology_pack,
    lookup_character_etymology,
    search_character_etymology,
    to_lexicon_4col_rows,
    validate_character_etymology_entry,
)
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

EXPECTED_DIAMOND_SEED_LUC_THU = {
    "氣": "TUONG_HINH",
    "神": "HINH_THANH",
    "體": "HINH_THANH",
    "用": "TUONG_HINH",
    "命": "HOI_Y",
    "運": "HINH_THANH",
    "象": "TUONG_HINH",
    "數": "HINH_THANH",
    "理": "HINH_THANH",
    "勢": "HINH_THANH",
    "德": "HOI_Y",
    "煞": "HINH_THANH",
    "空": "HINH_THANH",
    "亡": "CHI_SU",
    "墓": "HINH_THANH",
    "絕": "HOI_Y",
    "生": "CHI_SU",
    "克": "TUONG_HINH",
    "制": "HINH_THANH",
    "化": "HOI_Y",
}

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


def test_pd_sources_and_trap_urls_separated():
    assert len(YI_CHARACTER_ETYMOLOGY_PD_SOURCES) == 3
    trap_urls = {t["url"] for t in YI_CHARACTER_TRAP_URLS}
    assert len(YI_CHARACTER_TRAP_URLS) == 6
    for src in YI_CHARACTER_ETYMOLOGY_PD_SOURCES:
        assert src["httpStatus"] == 200
        assert src["licenseSpdx"] == "PUBLIC-DOMAIN"
        assert src["url"].startswith("https://zh.wikisource.org/wiki/")
        assert src["url"] not in trap_urls
    raw_text = Path(DEFAULT_CHAR_ETYMOLOGY_PACK_PATH).read_text(encoding="utf-8")
    low = raw_text.lower()
    for bad in FORBIDDEN_PACK_SUBSTRINGS:
        assert bad.lower() not in low, f"Phát hiện chuỗi bẫy/cấm trong gói JSON: {bad}"


def test_pack_has_at_least_300_unique_chars_all_6_luc_thu_and_20_seeds():
    from engine.yi_wiki.strata12 import SCHOOL_PROJECTION_REGISTRY

    pack = load_char_etymology_pack()
    chars = pack["characters"]
    assert len(chars) >= 300, f"Cần >= 300 chữ đơn, hiện có {len(chars)}"
    seen: set[str] = set()
    luc_thu_seen: set[str] = set()
    schools_seen: set[str] = set()
    by_char = {}
    for entry in chars:
        ch = entry["char"]
        assert ch not in seen, f"Trùng chữ đơn: {ch}"
        seen.add(ch)
        by_char[ch] = entry
        luc_thu_seen.add(entry["lucThu"])
        schools_seen.update(entry.get("schools") or ())
        res = validate_character_etymology_entry(entry)
        assert res["ok"] is True, f"{ch}: {res['errors']}"

    assert luc_thu_seen == set(YI_LUC_THU_CATEGORIES)
    assert set(SCHOOL_PROJECTION_REGISTRY.keys()) <= schools_seen
    assert len(EXPECTED_DIAMOND_SEED_LUC_THU) == 20
    for ch, expected_lt in EXPECTED_DIAMOND_SEED_LUC_THU.items():
        assert ch in by_char, f"Thiếu chữ hạt giống {ch}"
        assert by_char[ch]["lucThu"] == expected_lt, f"Sai lucThu cho {ch}"


def test_validate_character_etymology_rejects_bad_inputs():
    sample = load_char_etymology_pack()["characters"][0]
    assert validate_character_etymology_entry({**sample, "char": "氣機"})["ok"] is False
    assert validate_character_etymology_entry({**sample, "sourceLicenseSpdx": "CC-BY-NC"})["ok"] is False
    assert validate_character_etymology_entry({**sample, "lucThu": "UNKNOWN"})["ok"] is False
    assert validate_character_etymology_entry({**sample, "hanViet": ""})["ok"] is False
    assert validate_character_etymology_entry({**sample, "eraOrSchoolShifts": []})["ok"] is False
    assert validate_character_etymology_entry("bad")["ok"] is False


def test_lookup_search_and_lexicon_4col_bridge():
    # Hỗ trợ cả Phồn thể và Giản thể
    assert lookup_character_etymology("氣")["hanViet"] == "khí"
    assert lookup_character_etymology("气")["char"] == "氣"
    assert lookup_character_etymology("體")["hanViet"] == "thể"
    assert lookup_character_etymology("体")["char"] == "體"
    assert lookup_character_etymology("運")["hanViet"] == "vận"
    assert lookup_character_etymology("运")["char"] == "運"
    assert lookup_character_etymology("𠀀") is None

    # Tìm kiếm Hán-Việt không dấu
    hits = search_character_etymology("duong")
    assert any(h["char"] == "陽" for h in hits)
    school_hits = search_character_etymology("", school="nhan_tuong_hoc", limit=200)
    assert len(school_hits) >= 5

    rows = to_lexicon_4col_rows()
    assert len(rows) >= 300
    for r in rows[:5]:
        assert r["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert r["han_co"] and r["viet_han_viet"] and r["viet_giai_nghia"]


def test_36_classical_particles_and_canonical_kit_sentences():
    assert len(YI_CLASSICAL_PARTICLE_AST_GRAMMAR) == 36
    by_op: dict[str, int] = {}
    for p in YI_CLASSICAL_PARTICLE_AST_GRAMMAR:
        by_op[p["operator"]] = by_op.get(p["operator"], 0) + 1
    assert len(by_op) == 6
    assert all(cnt == 6 for cnt in by_op.values())

    hits1 = extract_classical_particle_operators("凡遇卦化克者，不論用神之衰旺皆以凶推。")
    assert [(h["token"], h["operator"]) for h in hits1] == [
        ("凡", "UNIVERSAL_SCOPE"),
        ("不論", "INVARIANT_OVERRIDE"),
        ("皆", "UNIVERSAL_SCOPE"),
    ]

    hits2 = extract_classical_particle_operators("雖逢空亡，惟得日辰衝起，則是以轉生。")
    assert [(h["token"], h["operator"]) for h in hits2] == [
        ("雖", "CONCESSIVE_PIVOT"),
        ("惟", "UNLESS_REVERSAL"),
        ("則", "CAUSAL_INFERENCE"),
        ("是以", "CAUSAL_INFERENCE"),
    ]


def test_compound_word_masking_guard_for_single_char_particles():
    # Câu chứa toàn từ ghép danh từ/động từ hiện đại & cổ điển — phải trả rỗng
    false_pos_sentence = "夫婦居宅第第一，使者特別自如，不如故人立即陳設。"
    assert extract_classical_particle_operators(false_pos_sentence) == []

    # Từ ghép nhượng bộ `即使` / `縱使`: chỉ bắt chữ đầu (CONCESSIVE_PIVOT), không bắt nhầm `使`
    hits_ji_shi = extract_classical_particle_operators("即使逢煞")
    assert [(h["token"], h["operator"]) for h in hits_ji_shi] == [("即", "CONCESSIVE_PIVOT")]
    hits_zong_shi = extract_classical_particle_operators("縱使逢煞")
    assert [(h["token"], h["operator"]) for h in hits_zong_shi] == [("縱", "CONCESSIVE_PIVOT")]

    # Thuật ngữ mệnh lý chứa `夫` và `無論如何` không bị dương tính giả
    assert extract_classical_particle_operators("克夫旺夫夫宮夫星夫位亡夫") == []
    assert [(h["token"], h["operator"]) for h in extract_classical_particle_operators("無論如何")] == [
        ("無論", "INVARIANT_OVERRIDE")
    ]
    # Không che quá tay các từ nối điều kiện/phổ quát thật
    assert [(h["token"], h["operator"]) for h in extract_classical_particle_operators("假如逢吉")] == [
        ("如", "WHEN_CONDITION")
    ]
    assert [(h["token"], h["operator"]) for h in extract_classical_particle_operators("假設遇空亡")] == [
        ("設", "WHEN_CONDITION")
    ]
    assert [(h["token"], h["operator"]) for h in extract_classical_particle_operators("但凡遇克")] == [
        ("但", "UNLESS_REVERSAL"),
        ("凡", "UNIVERSAL_SCOPE"),
    ]

    # Câu cổ văn thật — phải bắt đủ cả 6 toán tử
    classical_clause = "夫觀人之道，如得神清氣定，第察其心，特患無恆，使氣從神則吉。"
    hits_real = extract_classical_particle_operators(classical_clause)
    assert [(h["token"], h["operator"]) for h in hits_real] == [
        ("夫", "CAUSAL_INFERENCE"),
        ("如", "WHEN_CONDITION"),
        ("第", "UNLESS_REVERSAL"),
        ("特", "UNLESS_REVERSAL"),
        ("使", "WHEN_CONDITION"),
        ("則", "CAUSAL_INFERENCE"),
    ]


def test_pack_keeps_strata12_ratchet_green():
    raw = json.loads(Path(DEFAULT_CHAR_ETYMOLOGY_PACK_PATH).read_text(encoding="utf-8"))
    assert raw.get("monographs") == []
    assert raw.get("rule_cards") == []
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["current_metrics"]["pinned_coverage_pct"] == 100.0
    assert report["current_metrics"]["unpinned_leak_pct"] == 0.0
    assert report["current_metrics"]["cross_school_leak_pct"] == 0.0
