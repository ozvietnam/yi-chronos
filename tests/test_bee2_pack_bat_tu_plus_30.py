# -*- coding: utf-8 -*-
"""Kiểm thử Bee 2: mở rộng `pack_bat_tu.json` từ 23 -> 53 thẻ AST Public Domain."""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from engine.yi_wiki.chart_facts_bat_tu import BAT_TU_FIELD_MAPPING
from engine.yi_wiki.strata12 import (
    EPISTEMIC_TIERS,
    KHI_VECTORS,
    ROOT_RELATIONS,
    _eval_ast,
    init_strata12_schema,
    route_progressive_reading,
)
from engine.yi_wiki.strata12_packs import sync_all_to_sqlite

ROOT = Path(__file__).resolve().parents[1]
PACKS_DIR = ROOT / "engine" / "yi_wiki" / "packs"
PACK_PATH = PACKS_DIR / "pack_bat_tu.json"
VTT_PATH = ROOT / "engine" / "bat_tu" / "van_trich_thien_tuy.json"
W01_LEX_PATH = ROOT / "docs" / "nghien-cuu" / "du-lieu-thi-diem" / "yi-corpus-w01-lexicon-4-cot.json"
W03_LEX_PATH = ROOT / "docs" / "nghien-cuu" / "du-lieu-thi-diem" / "yi-corpus-w03-lexicon-4-cot.json"

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
_MODERN_AUTHOR_RE = re.compile(
    r"Thiệu Vĩ Hoa|Xuân Cang|Nguyễn Hiến Lê|Trần Viên|Hoàng Tuấn|\bNXB\b|\btr\.\s*\d*",
    re.IGNORECASE,
)
_INTERNAL_LEAK_RE = re.compile(
    r"Day Master|Iron Rule|paradigm|PR\s*#?\d+|UUID|ADR-\d+|TN\d+[a-z]?"
    r"|phe mình|ROOT_[A-Z0-9_]+|\b(?:HOI_TU|PHAT_TAN|XUNG_KICH|KIM_GIU|CHUYEN_HOA)\b"
    r"|\b[a-z]+_[a-z0-9_]+\b|\(\s*[\u4e00-\u9fff]+\s*\)",
    re.IGNORECASE,
)
_FEAR_RE = re.compile(r"đại hung|tuyệt đối|chắc chắn", re.IGNORECASE)


def _load_pack() -> dict:
    return json.loads(PACK_PATH.read_text(encoding="utf-8"))


def _is_new_bee2_card(card: dict) -> bool:
    cid = str(card.get("card_id") or "")
    return cid.startswith(("card-bt-ttt-", "card-bt-ct-"))


def test_pack_bat_tu_has_53_unique_valid_rule_cards() -> None:
    pack = _load_pack()
    monos = pack["monographs"]
    cards = pack["rule_cards"]
    assert len(monos) == 23
    assert len(cards) == 53

    mono_slugs = {m["slug"] for m in monos}
    valid_fields = {row["ast_field"] for row in BAT_TU_FIELD_MAPPING}

    seen_ids: set[str] = set()
    for c in cards:
        cid = c["card_id"]
        assert cid not in seen_ids, f"Trùng card_id: {cid}"
        seen_ids.add(cid)
        assert c["school"] == "bat_tu"
        assert c["monograph_slug"] in mono_slugs, f"Thiếu monograph {c['monograph_slug']} cho {cid}"
        assert c["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert c["exact_span_verified"] is True
        assert c["status"] == "published"
        assert c["root_relation"] in ROOT_RELATIONS
        assert c["khi_vector"] in KHI_VECTORS
        assert c["epistemic_tier"] in EPISTEMIC_TIERS
        assert c["when_ast"]["field"] in valid_fields
        assert c["unless_reversal_ast"]["field"] in valid_fields
        assert "KHÔNG tự ý đổi dụng thần" in str(c.get("reversed_statement_vi") or "")

        scenarios = c.get("demo_scenarios") or []
        assert scenarios, f"{cid} thiếu demo_scenarios"
        for sc in scenarios:
            facts = sc["facts"]
            assert _eval_ast(c["when_ast"], facts) is not None, (cid, sc["id"])
            assert _eval_ast(c["unless_reversal_ast"], facts) is not None, (cid, sc["id"])
            routed = route_progressive_reading("bat_tu", facts, [c], is_paid_reading=True)
            assert routed["tier"] == "TIER_1_12STRATA", (cid, sc["id"])
            assert bool(routed["tier1_cards"][0]["is_reversed"]) == bool(sc["expect_reversed"]), (
                cid,
                sc["id"],
            )

    # Không trùng card_id với các gói JSON khác
    other_ids: set[str] = set()
    for p in PACKS_DIR.glob("*.json"):
        if p.name == PACK_PATH.name:
            continue
        other = json.loads(p.read_text(encoding="utf-8"))
        for oc in other.get("rule_cards") or ():
            other_ids.add(oc.get("card_id"))
    assert seen_ids.isdisjoint(other_ids), f"Trùng card_id chéo gói: {seen_ids & other_ids}"


def test_bee2_30_new_cards_clean_prose_and_verified_pd_quotes() -> None:
    pack = _load_pack()
    all_cards = pack["rule_cards"]
    new_cards = [c for c in all_cards if _is_new_bee2_card(c)]
    assert len(new_cards) == 30

    # Không nhắc tác giả hiện đại / nhà xuất bản / số trang trên toàn bộ 53 thẻ
    for c in all_cards:
        for fn in ("primary_statement_vi", "reversed_statement_vi", "why_root_vi"):
            txt = str(c.get(fn) or "")
            assert _MODERN_AUTHOR_RE.search(txt) is None, (c["card_id"], fn, txt)

    # 30 thẻ mới: sạch từ nội bộ, không hù dọa, không CJK trong phần tiếng Việt, 30 câu trích duy nhất
    vtt_rows = json.loads(VTT_PATH.read_text(encoding="utf-8"))["dong"]
    lex_quotes = {
        (e["hanCo"]["sourceUrn"], e["hanCo"]["sourceQuote"])
        for path in (W01_LEX_PATH, W03_LEX_PATH)
        for e in json.loads(path.read_text(encoding="utf-8"))["entries"]
    }
    seen_quotes: set[str] = set()

    for c in new_cards:
        cid = c["card_id"]
        q = str(c.get("source_quote_zh") or "")
        urn = str(c.get("cts_urn") or "")
        assert q and _CJK_RE.search(q), f"{cid} thiếu trích dẫn chữ Hán cổ"
        assert q not in seen_quotes, f"{cid} lặp trích dẫn {q!r}"
        seen_quotes.add(q)

        if urn.startswith("urn:yi:wikisource:ditiansui-xien-vi:c"):
            m = re.match(r"^urn:yi:wikisource:ditiansui-xien-vi:c(\d+):(\d+)-(\d+)$", urn)
            assert m is not None, f"{cid} sai định dạng URN: {urn}"
            row_idx, start, end = int(m.group(1)), int(m.group(2)), int(m.group(3))
            assert vtt_rows[row_idx - 1][3][start:end] == q, f"{cid} lệch câu trích tại c{row_idx}"
        else:
            assert (urn, q) in lex_quotes, f"{cid} chưa khớp kho trích dẫn PD: {(urn, q)}"

        assert str(c.get("primary_source_url") or "").startswith("https://zh.wikisource.org/wiki/")

        vi_fields = [
            ("primary_statement_vi", c.get("primary_statement_vi") or ""),
            ("reversed_statement_vi", c.get("reversed_statement_vi") or ""),
            ("why_root_vi", c.get("why_root_vi") or ""),
        ] + [
            (f"demo_scenarios[{i}].label_vi", sc.get("label_vi") or "")
            for i, sc in enumerate(c.get("demo_scenarios") or [])
        ]
        for fn, txt in vi_fields:
            assert _CJK_RE.search(txt) is None, (cid, fn, txt)
            assert _MODERN_AUTHOR_RE.search(txt) is None, (cid, fn, txt)
            assert _INTERNAL_LEAK_RE.search(txt) is None, (cid, fn, txt)
            assert _FEAR_RE.search(txt) is None, (cid, fn, txt)


def test_pack_bat_tu_syncs_all_53_cards_to_sqlite() -> None:
    conn = sqlite3.connect(":memory:")
    try:
        init_strata12_schema(conn)
        sync_all_to_sqlite(conn, now=1767100000)
        count = conn.execute(
            "SELECT COUNT(*) FROM compiled_rule_cards WHERE card_id IN ("
            + ",".join("?" for _ in _load_pack()["rule_cards"])
            + ")",
            [c["card_id"] for c in _load_pack()["rule_cards"]],
        ).fetchone()[0]
        assert count == 53
    finally:
        conn.close()
