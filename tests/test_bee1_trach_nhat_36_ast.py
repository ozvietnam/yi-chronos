# -*- coding: utf-8 -*-
"""Kiểm thử Bee 1: lấp đủ 36 thẻ AST Hiệp Kỷ Biện Phương Thư (6 thẻ / 6 chuyên khảo Trạch Nhật)."""
from __future__ import annotations

import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_wiki.strata12 import (
    COSMOLOGY_ROOT_SEEDS,
    EPISTEMIC_TIERS,
    KHI_VECTORS,
    ROOT_RELATIONS,
    SCHOOL_PROJECTION_REGISTRY,
    init_strata12_schema,
    route_progressive_reading,
)
from engine.yi_wiki.strata12_packs import sync_all_to_sqlite
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

_PACKS_DIR = Path(__file__).resolve().parents[1] / "engine" / "yi_wiki" / "packs"
_PACK_PATH = _PACKS_DIR / "pack_trach_nhat_hiep_ky_mo_rong.json"
_EXPECTED_SLUGS = (
    "trach-nhat-tue-duc-va-tue-duc-hop",
    "trach-nhat-thien-y-nguyet-thien-hy",
    "trach-nhat-tieu-hao-nguyet-be-xung",
    "trach-nhat-quan-phu-bach-ho-tam-hop",
    "trach-nhat-khai-be-sinh-tang-doi-luu",
    "trach-nhat-kien-pha-cuc-tri-hai-chieu",
)
_VALID_ROOT_IDS = {r["root_id"] for r in COSMOLOGY_ROOT_SEEDS}
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_UUID_RE = re.compile(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b", re.IGNORECASE)
_PR_RE = re.compile(r"\bPR\s*#\d+|#\d{3,5}\b", re.IGNORECASE)
_INTERNAL_RE = re.compile(
    r"\bADR-\d+|\bCEO\b|/Users/|192\.168\.\d+\.\d+|\bt_now\b|Iron Rule|Zero-Storage|"
    r"PUBLIC-DOMAIN|\bPII\b|\bsxtwl\b|\bpytest\b|EXIT=0|\byi-chronos\b|\bĐợt\s+\d+|"
    r"máy chủ|KHÔNG tự ý đổi dụng thần|\b(?:AUROC|Bonferroni|SE0|Barnum|Forer|Jaccard|overfitting|holdout)\b",
    re.IGNORECASE,
)
_ALARMIST_RE = re.compile(
    r"đại hung|chết chóc|tuyệt đối|tử nạn|diệt vong|án tử|khủng khiếp|bi thảm|tang tóc|chắc chắn tai họa",
    re.IGNORECASE,
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)


def test_bee1_trach_nhat_36_ast_cards_schema_provenance_and_tone() -> None:
    doc = json.loads(_PACK_PATH.read_text(encoding="utf-8"))
    monos = doc["monographs"]
    cards = doc["rule_cards"]

    assert [m["slug"] for m in monos] == list(_EXPECTED_SLUGS)
    assert len(cards) == 36

    monos_by_slug = {m["slug"]: m for m in monos}
    counts = Counter(c["monograph_slug"] for c in cards)
    assert set(counts.keys()) == set(_EXPECTED_SLUGS)
    for slug in _EXPECTED_SLUGS:
        assert counts[slug] == 6, f"{slug} có {counts[slug]} thẻ != 6"

    card_ids = [c["card_id"] for c in cards]
    assert len(set(card_ids)) == 36

    other_ids: set[str] = set()
    for p in _PACKS_DIR.glob("*.json"):
        if p == _PACK_PATH:
            continue
        other = json.loads(p.read_text(encoding="utf-8"))
        for c in other.get("rule_cards") or ():
            if c.get("card_id"):
                other_ids.add(c["card_id"])
    assert not (set(card_ids) & other_ids), f"Trùng card_id với gói khác: {set(card_ids) & other_ids}"

    for card in cards:
        cid = card["card_id"]
        mono = monos_by_slug[card["monograph_slug"]]

        assert card["school"] in SCHOOL_PROJECTION_REGISTRY
        assert card["school"] == "phong_thuy"
        assert card["sub_school"] == "trach_nhat"
        assert card["status"] == "published"
        assert card["exact_span_verified"] is True
        assert card["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert card["cts_urn"] == mono["cts_urn"]
        assert card["primary_source_url"] == mono["primary_source_url"]
        assert card["primary_source_url"].startswith("https://zh.wikisource.org/")
        assert card["source_quote_zh"] == mono["source_quote_zh"]
        assert card["root_principle_id"] in _VALID_ROOT_IDS
        assert card["root_relation"] in ROOT_RELATIONS
        assert card["khi_vector"] in KHI_VECTORS
        assert card["epistemic_tier"] in EPISTEMIC_TIERS
        assert isinstance(card.get("when_ast"), dict) and card["when_ast"].get("op")
        assert isinstance(card.get("unless_reversal_ast"), dict) and card["unless_reversal_ast"].get("op")

        scenarios = card.get("demo_scenarios") or []
        assert len(scenarios) == 2
        assert {bool(s["expect_reversed"]) for s in scenarios} == {False, True}
        for sc in scenarios:
            routed = route_progressive_reading(card["school"], sc["facts"], [card], is_paid_reading=True)
            assert routed["tier"] == "TIER_1_12STRATA", f"{cid}:{sc['id']} không kích hoạt"
            assert bool(routed["tier1_cards"][0]["is_reversed"]) is bool(sc["expect_reversed"])

        # Thiếu school_active thì fail-closed không kích hoạt
        facts_no_active = {k: v for k, v in scenarios[0]["facts"].items() if k != "school_active"}
        routed_off = route_progressive_reading(card["school"], facts_no_active, [card], is_paid_reading=True)
        assert routed_off["tier"] == "TIER_3_SILENCE", f"{cid} không fail-closed khi thiếu school_active"

        prose_parts = [
            card["primary_statement_vi"],
            card["reversed_statement_vi"],
            card["why_root_vi"],
        ] + [s["label_vi"] for s in scenarios]
        for text in prose_parts:
            assert text and text.strip(), f"{cid} có chuỗi rỗng"
            assert not _CJK_RE.search(text), f"{cid} rò chữ Hán trong văn Việt: {text!r}"
            assert not _UUID_RE.search(text), f"{cid} rò UUID: {text!r}"
            assert not _PR_RE.search(text), f"{cid} rò mã PR/issue: {text!r}"
            assert not _INTERNAL_RE.search(text), f"{cid} rò chuỗi nội bộ: {text!r}"
            assert not _ALARMIST_RE.search(text), f"{cid} chứa từ hù dọa: {text!r}"
            assert not _CAMPBELL_RE.search(text), f"{cid} nhắc Campbell: {text!r}"


def test_bee1_ratchet_sqlite_and_api_monographs_show_6_cards() -> None:
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["grounded_schools_count"] == 12
    assert report["current_metrics"]["unpinned_leak_pct"] == 0.0
    assert report["current_metrics"]["cross_school_leak_pct"] == 0.0

    conn = sqlite3.connect(":memory:")
    try:
        init_strata12_schema(conn)
        counts = sync_all_to_sqlite(conn, now=1766931000)
        assert counts["rule_cards"] >= 36
        tn_count = conn.execute(
            "SELECT COUNT(*) FROM compiled_rule_cards WHERE card_id LIKE 'card-trach-nhat-%'"
        ).fetchone()[0]
        assert tn_count == 36
    finally:
        conn.close()

    client = TestClient(app)
    for slug in _EXPECTED_SLUGS:
        resp = client.get(f"/api/wiki-12-tang/monographs/{slug}")
        assert resp.status_code == 200, slug
        body = resp.json()
        assert body["rule_cards_count"] == 6, f"{slug}: rule_cards_count={body['rule_cards_count']}"
