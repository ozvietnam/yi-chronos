# -*- coding: utf-8 -*-
"""Kiểm thử gói 20 thẻ quy luật tự soi Tướng Mặt (Trạm 1) & Chỉ Tay (Trạm 2)."""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from engine.yi_wiki.strata12 import _eval_ast, init_strata12_schema, route_progressive_reading
from engine.yi_wiki.strata12_packs import get_merged_monographs, load_all_published_cards, sync_all_to_sqlite
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_tu_soi_mat_tay_ast.json"

_FORBIDDEN_PROSE_RE = re.compile(
    r"\bt_now\b|\bt_0\b|\bt_query\b|Iron Rule|Zero-Storage|\bPII\b|ADR-\d*|PR\s*#\d+|\bĐợt\s+\d+"
    r"|PUBLIC-DOMAIN|CITATION-ONLY|TIER_|card-nt-|Cheirognomy|Cheiromancy|\bFACS\b|A/L/W"
    r"|HAS_KEY|\.py\b|\.json\b|engine/|scripts/|\bpytest\b|EXIT=0|yi-bat-tu|so-lieu-dot-"
    r"|\b(?:AUROC|Bonferroni|SE0|Barnum|Forer|Jaccard|overfitting|holdout)\b"
    r"|/Users/|192\.168\.\d+\.\d+|\bCEO\b",
    re.IGNORECASE,
)
_DOOM_RE = re.compile(
    r"đoản thọ|chết sớm|số chết|mệnh yểu|chắc chắn phá sản|vô phương cứu chữa|bất trị|nghèo suốt đời|khổ cả đời",
    re.IGNORECASE,
)
_SNAKE_RE = re.compile(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b")
_VERIFIED_HOSTS = ("https://zh.wikisource.org/", "https://archive.org/", "https://www.gutenberg.org/", "https://github.com/youngzs/xuanxue/")


def _load_pack() -> dict:
    return json.loads(PACK_PATH.read_text(encoding="utf-8"))


def test_pack_has_20_unique_public_domain_cards_split_10_mat_10_tay() -> None:
    data = _load_pack()
    assert data["pack_id"] == "pack_nhan_tuong_tu_soi_mat_tay_ast"
    assert data["monographs"] == []
    cards = data["rule_cards"]
    assert len(cards) == 20

    mat_cards = [c for c in cards if c["card_id"].startswith("card-nt-ts-mat-")]
    tay_cards = [c for c in cards if c["card_id"].startswith("card-nt-ts-tay-")]
    assert len(mat_cards) == 10
    assert len(tay_cards) == 10

    card_ids = [c["card_id"] for c in cards]
    assert len(set(card_ids)) == 20

    primaries = [c["primary_statement_vi"].strip() for c in cards]
    reversals = [c["reversed_statement_vi"].strip() for c in cards]
    whys = [c["why_root_vi"].strip() for c in cards]
    assert len(set(primaries)) == 20, "primary_statement_vi phải duy nhất 20/20"
    assert len(set(reversals)) == 20, "reversed_statement_vi phải duy nhất 20/20"
    assert len(set(whys)) == 20, "why_root_vi phải duy nhất 20/20"

    known_slugs = {m["slug"] for m in get_merged_monographs()}
    for card in cards:
        assert card["school"] == "nhan_tuong_hoc"
        assert card["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert card["exact_span_verified"] is True
        assert card["status"] == "published"
        assert card["monograph_slug"] in known_slugs, card["monograph_slug"]
        assert card["cts_urn"].startswith("urn:yi:")
        assert card["primary_source_url"].startswith(_VERIFIED_HOSTS), card["primary_source_url"]
        assert len(card.get("source_quote_zh", "").strip()) >= 10


def test_prose_clean_non_fatalistic_and_respects_hierarchy() -> None:
    data = _load_pack()
    prose_keys = ("primary_statement_vi", "reversed_statement_vi", "why_root_vi", "source_quote_zh")
    for card in data["rule_cards"]:
        for key in prose_keys:
            val = str(card.get(key) or "")
            m_bad = _FORBIDDEN_PROSE_RE.search(val)
            assert m_bad is None, (card["card_id"], key, m_bad.group(0), val)
            m_doom = _DOOM_RE.search(val)
            assert m_doom is None, (card["card_id"], key, m_doom.group(0), val)
            m_snake = _SNAKE_RE.search(val)
            assert m_snake is None, (card["card_id"], key, m_snake.group(0), val)
        for sc in card["demo_scenarios"]:
            lbl = str(sc.get("label_vi") or "")
            assert _FORBIDDEN_PROSE_RE.search(lbl) is None, (card["card_id"], lbl)
            assert _SNAKE_RE.search(lbl) is None, (card["card_id"], lbl)

    joined_all = json.dumps(data["rule_cards"], ensure_ascii=False)
    assert "Hình < Khí < Thần < Tâm" in joined_all
    assert "29 đến 30" in joined_all
    assert "46 phần trăm" in joined_all
    assert "Galton (1892" in joined_all
    for shape_vi in ("Thực tiễn", "Vuông", "Mái chèo", "Triết lý", "Thon", "Mảnh", "Hỗn hợp"):
        assert shape_vi in joined_all, f"Thiếu dáng tay Cheiro: {shape_vi}"
    for line_vi in ("Tâm đạo", "Trí đạo", "Sinh đạo"):
        assert line_vi in joined_all, f"Thiếu đường chỉ tay: {line_vi}"


def test_every_card_evaluates_forward_and_reversal_and_loads_into_sqlite() -> None:
    data = _load_pack()
    cards = data["rule_cards"]
    for card in cards:
        scenarios = card["demo_scenarios"]
        assert len(scenarios) >= 2
        seen_rev = set()
        for sc in scenarios:
            facts = sc["facts"]
            assert _eval_ast(card["when_ast"], facts) is True, (card["card_id"], sc["id"])
            rev_val = _eval_ast(card["unless_reversal_ast"], facts)
            assert rev_val is not None, (card["card_id"], sc["id"])
            routed = route_progressive_reading("nhan_tuong_hoc", facts, [card], is_paid_reading=True)
            assert routed["tier"] == "TIER_1_12STRATA"
            assert routed["tier1_cards"][0]["is_reversed"] is sc["expect_reversed"]
            seen_rev.add(bool(sc["expect_reversed"]))
        assert seen_rev == {False, True}, f"Thẻ {card['card_id']} phải kiểm đủ cả nhánh thuận lẫn đảo chiều"

    # Không trùng card_id với bất kỳ gói khác và nạp đầy đủ vào bộ nạp + SQLite
    published_ids = {c["card_id"] for c in load_all_published_cards(school="nhan_tuong_hoc")}
    for card in cards:
        assert card["card_id"] in published_ids

    conn = sqlite3.connect(":memory:")
    try:
        init_strata12_schema(conn)
        sync_all_to_sqlite(conn)
        row_count = conn.execute(
            "SELECT COUNT(*) FROM compiled_rule_cards WHERE card_id LIKE 'card-nt-ts-mat-%' OR card_id LIKE 'card-nt-ts-tay-%'"
        ).fetchone()[0]
        assert row_count == 20
    finally:
        conn.close()

    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
