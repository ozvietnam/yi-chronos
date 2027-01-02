# -*- coding: utf-8 -*-
"""Kiểm thử gói Mũi 3 (`pack_tam_thuc_thiet_ban_than_so.json`): Tam Thức, Thiết Bản & Thần Số."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from engine.yi_wiki.strata12 import init_strata12_schema, route_progressive_reading
from engine.yi_wiki.strata12_packs import get_merged_monographs, sync_all_to_sqlite
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs
from engine.yi_wiki.strata12_research import build_debate_graph, search_lexicon_4col
from scripts.check_campbell_1931_gate import evaluate_campbell_gate

REPO_ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = REPO_ROOT / "engine" / "yi_wiki" / "packs" / "pack_tam_thuc_thiet_ban_than_so.json"

_FORBIDDEN_PURPLE = ("#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd")
_TRAP_URLS = (
    # PR #156 trap URLs
    "%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/%E5%8D%B7%E4%B8%80",
    "%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/%E5%8D%B701",
    "%E7%B6%93%E5%82%B3%E9%87%8B%E8%A9%9E/%E5%8D%B7%E4%B8%80",
    "%E5%8A%A9%E5%AD%97%E8%BE%A8%E7%95%A5",
    "github.com/cjkvi/cjkvi-ids",
    "github.com/skishore/makemeahanzi",
    # PR #155 trap URLs
    "gutenberg.org/ebooks/22467",
    "%E9%BA%BB%E8%A1%A3%E7%A5%9E%E7%9B%B8",
    "%E7%A5%9E%E7%9B%B8%E5%85%A8%E7%B7%A8",
    "ctext.org",
)


def test_pack_mui3_structure_counts_and_diamond_complete():
    assert PACK_PATH.exists()
    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    assert pack["pack_id"] == "pack_tam_thuc_thiet_ban_than_so"
    assert len(pack["rule_cards"]) >= 60
    assert len(pack["monographs"]) == 29

    seen_card_ids: set[str] = set()
    for card in pack["rule_cards"]:
        cid = card["card_id"]
        assert cid not in seen_card_ids
        seen_card_ids.add(cid)
        assert card["source_license_spdx"] == "PUBLIC-DOMAIN", cid
        assert card["exact_span_verified"] is True, cid
        assert card["status"] == "published", cid
        assert card["when_ast"] != {"op": "HAS_KEY", "field": "school_active"}, cid
        for sc in card["demo_scenarios"]:
            routed = route_progressive_reading(card["school"], sc["facts"], [card], is_paid_reading=True)
            assert routed["tier"] == "TIER_1_12STRATA", (cid, sc["id"])
            assert bool(routed["tier1_cards"][0]["is_reversed"]) == bool(sc["expect_reversed"]), (cid, sc["id"])

    # Kiểm số lượng hợp nhất từ điển 4 cột theo đúng chỉ tiêu Đợt 2 (31/12 21:00)
    assert search_lexicon_4col(query="", school="dai_luc_nham", limit=100)["total"] >= 30
    assert search_lexicon_4col(query="", school="thai_at", limit=100)["total"] >= 30
    assert search_lexicon_4col(query="", school="thiet_ban", limit=100)["total"] >= 30
    assert search_lexicon_4col(query="", school="than_so", limit=100)["total"] >= 25

    # Kiểm tìm kiếm thật bằng chữ Hán, Hán-Việt không dấu và nghĩa Việt
    assert search_lexicon_4col(query="天地盤", school="dai_luc_nham", limit=10)["total"] >= 1
    assert search_lexicon_4col(query="that thap nhi cuc", school="thai_at", limit=10)["total"] >= 1
    assert search_lexicon_4col(query="thai huyen", school="thiet_ban", limit=10)["total"] >= 1
    assert search_lexicon_4col(query="chaldean", school="than_so", limit=10)["total"] >= 1

    # Kiểm số lượng chuyên khảo Kim Cương theo đúng 4 trường phái
    monos = get_merged_monographs()
    by_school: dict[str, list[dict]] = {}
    for m in monos:
        by_school.setdefault(m.get("school", ""), []).append(m)

    assert len(by_school["dai_luc_nham"]) >= 8
    assert len(by_school["thai_at"]) >= 8
    assert len(by_school["thiet_ban"]) >= 12
    assert len(by_school["than_so"]) >= 4

    pack_slugs = {m["slug"] for m in pack["monographs"]}
    for m in monos:
        if m["slug"] not in pack_slugs:
            continue
        assert m["is_diamond_complete"] is True, m["slug"]
        assert m["source_license_spdx"] == "PUBLIC-DOMAIN", m["slug"]
        svg = m.get("rendered_svg") or ""
        assert svg.lstrip().startswith("<svg"), m["slug"]
        low_svg = svg.lower()
        for bad_hex in _FORBIDDEN_PURPLE:
            assert bad_hex not in low_svg, f"{m['slug']} contains forbidden color {bad_hex}"
        graph = build_debate_graph(m["slug"])
        assert graph is not None and len(graph["claims"]) >= 5 and len(graph["edges"]) >= 4, m["slug"]
        assert not graph["inferred_edges"], f"{m['slug']} should have explicit edges"


def test_pack_mui3_campbell_1931_lock_and_zero_trap_urls():
    raw_text = PACK_PATH.read_text(encoding="utf-8")
    low = raw_text.lower()
    assert "campbell" not in low
    assert "your-days-are-numbered" not in low
    for trap in _TRAP_URLS:
        assert trap.lower() not in low, f"Trap URL detected: {trap}"

    gate = evaluate_campbell_gate(REPO_ROOT, as_of="2027-01-01T00:00:00Z")
    assert gate["status"] == "allowed"
    assert gate["violations"] == []


def test_pack_mui3_ratchet_strict_and_sqlite_idempotent():
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["grounded_schools_count"] == 12
    assert len(report["work_packages"]) == 5

    conn = sqlite3.connect(":memory:")
    try:
        init_strata12_schema(conn)
        c1 = sync_all_to_sqlite(conn, now=1767100000)
        c2 = sync_all_to_sqlite(conn, now=1767100001)
        assert c1 == c2
        assert c1["monographs"] >= 187
    finally:
        conn.close()
