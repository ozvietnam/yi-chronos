# -*- coding: utf-8 -*-
"""Kiểm thử Wave 2: 44 chuyên khảo Kim Cương cổ tịch + từ điển 4 cột >= 4.100 mục + đo Wilson 95% đủ 280/280."""
from __future__ import annotations

import json
import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_wiki.strata12 import route_progressive_reading
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs
from engine.yi_wiki.strata12_research import search_lexicon_4col

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_FORBIDDEN_DEV_TOKENS = ("t_now", "Iron Rule", "Zero-Storage", "PUBLIC-DOMAIN", "ADR-", "PII")

_PACK_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine"
    / "yi_wiki"
    / "packs"
    / "pack_co_tich_nen_12_mon_ozv.json"
)
_BASE_RATE_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine"
    / "yi_wiki"
    / "base_rate_empirical.json"
)


def test_pack_co_tich_nen_structure_and_clean_prose():
    assert _PACK_PATH.is_file()
    doc = json.loads(_PACK_PATH.read_text(encoding="utf-8"))
    monographs = doc.get("monographs") or []
    assert len(monographs) == 44

    for mono in monographs:
        assert mono["kind"] == "PRINCIPLE"
        assert mono["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert mono["source_quote_zh"]
        assert mono["cts_urn"].startswith("urn:yi:")
        claims = {c["claim_type"]: c for c in mono["discourse_claims"]}
        assert {"EVIDENCE", "CLAIM", "CONTEXT", "COUNTER", "REVERSAL_BOUNDARY"} <= set(claims)
        assert len(mono["lexicon_4col"]) >= 6
        for lx in mono["lexicon_4col"]:
            assert lx["han_co"] and lx["han_thuong"]
            assert lx["viet_han_viet"] and not _CJK_RE.search(lx["viet_han_viet"]), lx
            assert lx["viet_giai_nghia"] and not _CJK_RE.search(lx["viet_giai_nghia"]), lx

        # Kiểm không lộ Campbell hay thuật ngữ kỹ thuật nội bộ trong văn bản hiển thị khách
        prose_chunks = [
            mono.get("title_vi", ""),
            mono.get("summary_vi", ""),
            mono.get("source_note_vi", ""),
            mono.get("epistemic_stop_boundary_vi", ""),
        ] + [c.get("statement_vi", "") for c in mono["discourse_claims"]]
        joined = "\n".join(prose_chunks)
        assert not _CAMPBELL_RE.search(joined)
        for bad in _FORBIDDEN_DEV_TOKENS:
            assert bad not in joined, f"{mono['slug']} rò token {bad}"

    rule_cards = doc.get("rule_cards") or []
    assert len(rule_cards) >= 60
    seen_card_ids: set[str] = set()
    for card in rule_cards:
        cid = card["card_id"]
        assert cid not in seen_card_ids
        seen_card_ids.add(cid)
        assert card["source_license_spdx"] == "PUBLIC-DOMAIN", cid
        assert card["exact_span_verified"] is True, cid
        assert card["status"] == "published", cid
        assert card["when_ast"] != {"op": "HAS_KEY", "field": "school_active"}, cid
        prose = "\n".join(
            [
                card.get("primary_statement_vi", ""),
                card.get("reversed_statement_vi", ""),
                card.get("why_root_vi", ""),
            ]
        )
        assert not _CJK_RE.search(prose), f"{cid} lẫn chữ Hán trong lời Việt"
        assert not _CAMPBELL_RE.search(prose), cid
        for bad in _FORBIDDEN_DEV_TOKENS:
            assert bad not in prose, f"{cid} rò token {bad}"
        for sc in card["demo_scenarios"]:
            routed = route_progressive_reading(card["school"], sc["facts"], [card], is_paid_reading=True)
            assert routed["tier"] == "TIER_1_12STRATA", (cid, sc["id"])
            assert bool(routed["tier1_cards"][0]["is_reversed"]) == bool(sc["expect_reversed"]), (cid, sc["id"])


def test_lexicon_4col_exceeds_4100_and_all_16_schools_at_least_100():
    res = search_lexicon_4col(limit=20)
    assert res["total_corpus"] >= 4100
    schools = {s["id"]: s["count"] for s in res["schools"]}
    assert len(schools) == 16
    for sc, cnt in schools.items():
        assert cnt >= 100, f"Phái {sc} mới có {cnt} < 100 mục từ điển 4 cột"


def test_base_rates_and_ratchet_280_diamond_zero_unmeasured():
    br = json.loads(_BASE_RATE_PATH.read_text(encoding="utf-8"))
    summary = br["summary"]
    assert summary["total_monographs"] >= 280
    assert summary["fail_closed_monographs"] == 0
    assert summary["by_band"].get("chua_do", -1) == 0

    rat = audit_strata12_packs()
    assert rat["ok"] is True
    assert rat["monographs_total"] >= 280
    assert rat["diamond_monographs_count"] == rat["monographs_total"]
    assert rat["grounded_schools_count"] == 12

    client = TestClient(app)
    resp = client.get("/api/wiki-12-tang/overview")
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["monographs"]) >= 280
    assert body["metrics"]["diamond_monographs_count"] == len(body["monographs"])
