# -*- coding: utf-8 -*-
"""Kiểm thử bộ nạp & khử trùng dữ liệu sách cổ `yi-corpus-w*` (W01 + W02 trở đi)."""
from __future__ import annotations

import json
from pathlib import Path

from engine.yi_lexicon.corpus_waves import (
    _side_schools,
    load_homonym_matrix,
    load_wave_cards,
    load_wave_lexicon,
    load_wave_rules,
    lookup_wave_term,
    wave_summary,
)


def test_real_w01_w02_invariants_and_public_domain_pin():
    summary = wave_summary()
    assert {"W01", "W02"} <= set(summary["waves"])
    assert summary["rawLexiconCount"] >= 180
    assert summary["dedupLexiconCount"] == summary["rawLexiconCount"] - summary["deduplicatedAliasesCount"]
    assert summary["deduplicatedAliasesCount"] >= 1
    assert summary["rulesCount"] >= 90
    assert summary["homonymPairsCount"] >= 10
    assert summary["cardsCount"] >= 72

    lex = load_wave_lexicon(dedup=True)
    assert len(lex) == summary["dedupLexiconCount"]
    assert all(e["licenseSpdx"] == "PUBLIC-DOMAIN" for e in lex)
    assert all(e["hanCo"]["pinStatus"] == "NGUYEN_VAN" for e in lex)

    rules = load_wave_rules()
    assert len(rules) == summary["rulesCount"]
    assert all(r["pinStatus"] == "NGUYEN_VAN" for r in rules)

    pairs = load_homonym_matrix()
    assert len(pairs) == summary["homonymPairsCount"]
    assert all(
        p["leftSchool"]["pinStatus"] == "NGUYEN_VAN" and p["rightSchool"]["pinStatus"] == "NGUYEN_VAN"
        for p in pairs
    )


def test_w01_source_id_dedup_preserves_alias_and_waves():
    hits = lookup_wave_term("luc-hao-phan-ngam-tsbd")
    assert len(hits) == 1
    entry = hits[0]
    assert entry["id"] == "luc-hao-phan-ngam"
    assert "luc-hao-phan-ngam-tsbd" in entry["aliases"]
    assert {"W01", "W02"} <= set(entry["waves"])

    raw_hits = load_wave_lexicon(dedup=False)
    ids = {e["id"] for e in raw_hits}
    assert {"luc-hao-phan-ngam", "luc-hao-phan-ngam-tsbd"} <= ids


def test_lookup_by_han_viet_and_simplified_glyph_and_school_isolation():
    all_phuc_ngam = lookup_wave_term("伏吟")
    assert len(all_phuc_ngam) >= 2
    schools = {tag for e in all_phuc_ngam for tag in e["schoolTags"]}
    assert len(schools) >= 2

    only_ky_mon = lookup_wave_term("伏吟", school="ky_mon")
    assert only_ky_mon
    assert all("ky_mon" in e["schoolTags"] for e in only_ky_mon)

    by_han_viet = lookup_wave_term("phục ngâm", school="ky_mon")
    assert by_han_viet and all("ky_mon" in e["schoolTags"] for e in by_han_viet)

    by_simplified = lookup_wave_term("得垣", school="tu_vi")
    assert by_simplified and by_simplified[0]["id"] == "tu-vi-dac-vien"

    all_pairs = load_homonym_matrix()
    ky_mon_pairs = load_homonym_matrix(school="ky_mon")
    assert 0 < len(ky_mon_pairs) < len(all_pairs)
    assert all(
        "ky_mon"
        in {
            *(p["leftSchool"].get("schoolTags") or []),
            *(p["rightSchool"].get("schoolTags") or []),
        }
        for p in ky_mon_pairs
    )


def test_deepcopy_isolation_and_missing_or_empty_inputs(tmp_path: Path):
    missing = tmp_path / "does-not-exist"
    assert wave_summary(corpus_dir=str(missing))["waves"] == []
    assert load_wave_lexicon(corpus_dir=missing) == []
    assert lookup_wave_term(None) == []
    assert lookup_wave_term("") == []
    assert lookup_wave_term("   ") == []

    first = load_wave_lexicon(school="tu_vi")
    orig_id = first[0]["id"]
    first[0]["id"] = "mutated-id"
    first[0]["schoolTags"].append("fake_school")
    second = load_wave_lexicon(school="tu_vi")
    assert second[0]["id"] == orig_id
    assert "fake_school" not in second[0]["schoolTags"]

    assert _side_schools("bat_tu") == {"bat_tu"}
    assert _side_schools({"schoolTags": ["   ", None, "luc_hao"]}) == {"luc_hao"}


def test_verified_only_fail_closed_and_positive_case(tmp_path: Path):
    cards_doc = {
        "cards": [
            {"id": "no-audit", "group": "tai_chinh", "pinStatus": "NGUYEN_VAN"},
            {"id": "empty-audit", "group": "tai_chinh", "pinStatus": "NGUYEN_VAN", "audit": {}},
            {
                "id": "failed-audit",
                "group": "tai_chinh",
                "pinStatus": "NGUYEN_VAN",
                "audit": {"ok": False, "crossFamilyPendingExternalJudge": False, "checks": {"crossFamilyOk": True}},
            },
            {
                "id": "pending-true",
                "group": "tai_chinh",
                "pinStatus": "NGUYEN_VAN",
                "audit": {"ok": True, "crossFamilyPendingExternalJudge": True, "checks": {"crossFamilyOk": True}},
            },
            {
                "id": "checks-false",
                "group": "tai_chinh",
                "pinStatus": "NGUYEN_VAN",
                "audit": {"ok": True, "crossFamilyPendingExternalJudge": False, "checks": {"crossFamilyOk": False}},
            },
            {
                "id": "verified-ok",
                "group": "tai_chinh",
                "pinStatus": "NGUYEN_VAN",
                "audit": {"ok": True, "crossFamilyPendingExternalJudge": False, "checks": {"crossFamilyOk": True}},
            },
            {
                "id": "verified-unpinned",
                "group": "suc_khoe",
                "pinStatus": "TAM_THOI",
                "audit": {"ok": True, "crossFamilyPendingExternalJudge": False, "checks": {"crossFamilyOk": True}},
            },
        ]
    }
    (tmp_path / "yi-corpus-w03-4-tang-cards.json").write_text(json.dumps(cards_doc), encoding="utf-8")

    # Waves vẫn lấy được khi thư mục chỉ có cards.
    summary = wave_summary(corpus_dir=tmp_path)
    assert summary["waves"] == ["W03"]
    assert summary["cardsVerifiedExternalCount"] == 2  # tính cả unpinned vì summary dùng nguyen_van_only=False

    verified = load_wave_cards(verified_only=True, corpus_dir=tmp_path)
    assert [c["id"] for c in verified] == ["verified-ok"]

    # Group toàn khoảng trắng không được khớp bẩn; group thật lọc chính xác.
    assert len(load_wave_cards(group="   ", nguyen_van_only=False, corpus_dir=tmp_path)) == 7
    assert [c["id"] for c in load_wave_cards(group="suc_khoe", nguyen_van_only=False, corpus_dir=tmp_path)] == [
        "verified-unpinned"
    ]

    # Xác nhận bộ đệm tự cập nhật khi thêm tệp mới vào cùng thư mục.
    rules_doc = {
        "rules": [
            {"id": "r-ok", "schoolTags": ["ky_mon"], "pinStatus": "NGUYEN_VAN"},
            {"id": "r-tmp", "schoolTags": ["ky_mon"], "pinStatus": "TAM_THOI"},
            {"id": "r-other", "schoolTags": ["bat_tu"], "pinStatus": "NGUYEN_VAN"},
        ],
        "crossSchoolHomonymMatrix": [
            {
                "pairId": "p-ok",
                "leftSchool": {"schoolTags": ["ky_mon"], "pinStatus": "NGUYEN_VAN"},
                "rightSchool": {"schoolTags": ["luc_hao"], "pinStatus": "NGUYEN_VAN"},
            },
            {
                "pairId": "p-tmp",
                "leftSchool": {"schoolTags": ["ky_mon"], "pinStatus": "TAM_THOI"},
                "rightSchool": {"schoolTags": ["luc_hao"], "pinStatus": "NGUYEN_VAN"},
            },
        ],
    }
    (tmp_path / "yi-corpus-w04-nguyen-ly-va-dong-danh.json").write_text(json.dumps(rules_doc), encoding="utf-8")
    assert wave_summary(corpus_dir=tmp_path)["waves"] == ["W03", "W04"]
    assert [r["id"] for r in load_wave_rules(school="ky_mon", corpus_dir=tmp_path)] == ["r-ok"]
    assert {r["id"] for r in load_wave_rules(school="ky_mon", nguyen_van_only=False, corpus_dir=tmp_path)} == {
        "r-ok",
        "r-tmp",
    }
    assert [p["pairId"] for p in load_homonym_matrix(school="ky_mon", corpus_dir=tmp_path)] == ["p-ok"]
    assert {p["pairId"] for p in load_homonym_matrix(school="ky_mon", nguyen_van_only=False, corpus_dir=tmp_path)} == {
        "p-ok",
        "p-tmp",
    }


def test_cross_school_dedup_refused_and_null_safe(tmp_path: Path):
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
                "id": "term-null",
                "schoolTags": None,
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {"glyphTraditional": "丙", "glyphSimplified": "丙", "pinStatus": "NGUYEN_VAN"},
                "viet": {"hanViet": "Bính"},
            },
        ]
    }
    w03 = {
        "entries": [
            {
                "id": "term-a-same-school",
                "schoolTags": ["chu_dich"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {
                    "glyphTraditional": "甲",
                    "glyphSimplified": "甲",
                    "pinStatus": "NGUYEN_VAN",
                    "w01SourceId": "term-a",
                },
                "viet": {"hanViet": "Giáp"},
            },
            {
                "id": "term-a-cross-school",
                "schoolTags": ["luc_hao"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {
                    "glyphTraditional": "甲",
                    "glyphSimplified": "甲",
                    "pinStatus": "NGUYEN_VAN",
                    "w01SourceId": "term-a",
                },
                "viet": {"hanViet": "Giáp"},
            },
            {
                "id": "term-a",
                "schoolTags": ["chu_dich"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {"glyphTraditional": "甲", "glyphSimplified": "甲", "pinStatus": "NGUYEN_VAN"},
                "viet": {"hanViet": "Giáp"},
            },
        ]
    }
    (tmp_path / "yi-corpus-w01-lexicon-4-cot.json").write_text(json.dumps(w01), encoding="utf-8")
    (tmp_path / "yi-corpus-w03-lexicon-4-cot.json").write_text(json.dumps(w03), encoding="utf-8")

    # Cùng trường phái được gộp alias + wave; khác trường phái bắt buộc giữ riêng (Iron Rule #3).
    pinned = load_wave_lexicon(corpus_dir=tmp_path)
    assert [e["id"] for e in pinned] == ["term-a", "term-null", "term-a-cross-school"]
    canonical = pinned[0]
    assert canonical["aliases"] == ["term-a-same-school"]
    assert canonical["waves"] == ["W01", "W03"]
    assert canonical["schoolTags"] == ["chu_dich"]

    # school="   " bỏ qua lọc sạch thay vì khớp dữ liệu bẩn.
    assert len(load_wave_lexicon(school="   ", corpus_dir=tmp_path)) == 3
    assert [e["id"] for e in load_wave_lexicon(school="luc_hao", corpus_dir=tmp_path)] == ["term-a-cross-school"]


def test_cross_wave_false_friend_boundaries_for_five_m4_targets():
    """Ràng buộc phân giới chéo trường phái cho 玄武, 三合, 天德, bat-tu-luc-hop, bat-tu-truong-sinh."""
    lex = load_wave_lexicon(dedup=True)
    by_id = {e["id"]: e for e in lex}
    pair_ids = {p["pairId"] for p in load_homonym_matrix()}

    expected_refs = {
        "luc-hao-huyen-vu-cau-tran": ("phong-thuy-son-hoa-huyen-vu",),
        "phong-thuy-son-hoa-huyen-vu": ("luc-hao-huyen-vu-cau-tran",),
        "bat-tu-tam-hop": ("trach-nhat-tam-hop",),
        "trach-nhat-tam-hop": ("bat-tu-tam-hop",),
        "bat-tu-thien-duc": ("trach-nhat-thien-duc",),
        "trach-nhat-thien-duc": ("bat-tu-thien-duc",),
        "bat-tu-luc-hop": (
            "homonym-w04-06-luc-hop",
            "luc-hao-luc-hop",
            "luc-hao-luc-hop-hks",
            "ky-mon-luc-hop",
            "trach-nhat-luc-hop",
        ),
        "bat-tu-truong-sinh": (
            "homonym-w04-05-sinh-vuong-truong-sinh",
            "trach-nhat-truong-sinh",
            "phong-thuy-sinh-vuong",
        ),
    }

    for entry_id, refs in expected_refs.items():
        assert entry_id in by_id, f"thiếu mục từ {entry_id}"
        ff = by_id[entry_id]["vietGiaiNghia"]["falseFriendVi"]
        assert "Phân giới chéo đợt" in ff, f"{entry_id} thiếu chú thích phân giới chéo đợt"
        for ref in refs:
            assert ref in ff, f"{entry_id} thiếu liên kết ID nội bộ {ref}"
            assert ref in by_id or ref in pair_ids, f"liên kết nội bộ gãy: {ref}"

    for glyph in ("玄武", "三合", "天德"):
        hits = lookup_wave_term(glyph)
        assert len(hits) >= 2
        assert all("Phân giới chéo đợt" in h["vietGiaiNghia"]["falseFriendVi"] for h in hits)

    homonyms = {p["pairId"]: p for p in load_homonym_matrix()}
    assert "Tử Vi" in homonyms["homonym-w04-05-sinh-vuong-truong-sinh"]["boundaryRuleVi"]
    assert "bat-tu-luc-hop" in homonyms["homonym-w04-06-luc-hop"]["boundaryRuleVi"]
    assert "Nhị hợp" in homonyms["homonym-w04-06-luc-hop"]["boundaryRuleVi"]

