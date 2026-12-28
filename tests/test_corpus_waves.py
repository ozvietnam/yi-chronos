# -*- coding: utf-8 -*-
"""Kiểm thử bộ nạp & khử trùng dữ liệu sách cổ `yi-corpus-w*` (W01 + W02 trở đi)."""
from __future__ import annotations

import json
from pathlib import Path

from engine.yi_lexicon.corpus_waves import (
    load_homonym_matrix,
    load_wave_cards,
    load_wave_lexicon,
    load_wave_rules,
    lookup_wave_term,
    wave_summary,
)


def test_real_w01_w02_counts_and_public_domain_pin():
    summary = wave_summary()
    assert summary["waves"] == ["W01", "W02"]
    assert summary["rawLexiconCount"] == 180
    assert summary["dedupLexiconCount"] == 179
    assert summary["deduplicatedAliasesCount"] == 1
    assert summary["rulesCount"] == 90
    assert summary["homonymPairsCount"] == 10
    assert summary["cardsCount"] == 72

    lex = load_wave_lexicon(dedup=True)
    assert len(lex) == 179
    assert all(e["licenseSpdx"] == "PUBLIC-DOMAIN" for e in lex)
    assert all(e["hanCo"]["pinStatus"] == "NGUYEN_VAN" for e in lex)

    rules = load_wave_rules()
    assert len(rules) == 90
    assert all(r["pinStatus"] == "NGUYEN_VAN" for r in rules)


def test_w01_source_id_dedup_preserves_alias_and_waves():
    hits = lookup_wave_term("luc-hao-phan-ngam-tsbd")
    assert len(hits) == 1
    entry = hits[0]
    assert entry["id"] == "luc-hao-phan-ngam"
    assert "luc-hao-phan-ngam-tsbd" in entry["aliases"]
    assert entry["waves"] == ["W01", "W02"]

    # Khi tắt dedup thì giữ nguyên đủ cả 2 bản ghi riêng biệt.
    raw_hits = load_wave_lexicon(dedup=False)
    ids = {e["id"] for e in raw_hits}
    assert {"luc-hao-phan-ngam", "luc-hao-phan-ngam-tsbd"} <= ids


def test_homonym_lookup_isolates_schools():
    all_phuc_ngam = lookup_wave_term("伏吟")
    assert len(all_phuc_ngam) >= 2
    schools = {tag for e in all_phuc_ngam for tag in e["schoolTags"]}
    assert len(schools) >= 2

    only_ky_mon = lookup_wave_term("伏吟", school="ky_mon")
    assert only_ky_mon
    assert all("ky_mon" in e["schoolTags"] for e in only_ky_mon)

    pairs = load_homonym_matrix(school="ky_mon")
    assert pairs
    assert all(
        "ky_mon"
        in {
            *(p["leftSchool"].get("schoolTags") or []),
            *(p["rightSchool"].get("schoolTags") or []),
        }
        for p in pairs
    )


def test_verified_only_excludes_pending_cross_family_cards():
    all_cards = load_wave_cards(verified_only=False)
    verified_cards = load_wave_cards(verified_only=True)
    assert len(all_cards) == 72
    assert len(verified_cards) < len(all_cards)
    assert all(
        not (c.get("audit") or {}).get("crossFamilyPendingExternalJudge", False)
        for c in verified_cards
    )


def test_forward_compatible_with_w03_and_pin_filtering(tmp_path: Path):
    w01 = {
        "entries": [
            {
                "id": "term-a",
                "schoolTags": ["chu_dich"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {"glyphTraditional": "甲", "glyphSimplified": "甲", "pinStatus": "NGUYEN_VAN"},
                "viet": {"hanViet": "Giáp"},
            },
            {
                "id": "term-unpinned",
                "schoolTags": ["chu_dich"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {"glyphTraditional": "乙", "glyphSimplified": "乙", "pinStatus": "TAM_THOI"},
                "viet": {"hanViet": "Ất"},
            },
        ]
    }
    w03 = {
        "entries": [
            {
                "id": "term-a-dup",
                "schoolTags": ["luc_hao"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {
                    "glyphTraditional": "甲",
                    "glyphSimplified": "甲",
                    "pinStatus": "NGUYEN_VAN",
                    "w01SourceId": "term-a",
                },
                "viet": {"hanViet": "Giáp"},
            }
        ]
    }
    (tmp_path / "yi-corpus-w01-lexicon-4-cot.json").write_text(json.dumps(w01), encoding="utf-8")
    (tmp_path / "yi-corpus-w03-lexicon-4-cot.json").write_text(json.dumps(w03), encoding="utf-8")

    # Mặc định chỉ lấy NGUYEN_VAN và khử trùng qua w01SourceId, giữ cả 2 trường phái.
    pinned = load_wave_lexicon(corpus_dir=tmp_path)
    assert len(pinned) == 1
    assert pinned[0]["id"] == "term-a"
    assert pinned[0]["aliases"] == ["term-a-dup"]
    assert pinned[0]["waves"] == ["W01", "W03"]
    assert set(pinned[0]["schoolTags"]) == {"chu_dich", "luc_hao"}

    # Khi cho phép bản chưa ghim thì thấy cả term-unpinned.
    all_items = load_wave_lexicon(nguyen_van_only=False, corpus_dir=tmp_path)
    assert {e["id"] for e in all_items} == {"term-a", "term-unpinned"}
