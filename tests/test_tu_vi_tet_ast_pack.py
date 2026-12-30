# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 4 Chiến dịch Tết: 12 chuyên khảo Kim Cương & 12 thẻ AST sạch thực chứng."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from engine.yi_wiki.chart_facts_tu_vi import TU_VI_TET_AST_FIELDS, TU_VI_TET_FIELD_SOURCE, extract_tu_vi_facts
from engine.yi_wiki.strata12 import init_strata12_schema, render_image_schema_svg, route_progressive_reading
from engine.yi_wiki.strata12_packs import load_all_published_cards, sync_all_to_sqlite
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

PACK_PATH = Path("engine/yi_wiki/packs/pack_tu_vi_tet_ast.json")


def test_tet_ast_pack_integrity_uniqueness_and_provenance():
    raw = PACK_PATH.read_text(encoding="utf-8")
    assert "campbell" not in raw.lower()
    assert "legacy-tuvi-tet-" not in raw
    assert "春节流年" not in raw
    assert "54/162" not in raw
    assert "mean_jaccard ~5,86%" not in raw

    pack = json.loads(raw)
    monos = pack["monographs"]
    cards = pack["rule_cards"]
    assert len(monos) == 12
    assert len(cards) == 12

    # Đảm bảo tính đa dạng thật — không rập khuôn boilerplate hay cắt cụt tiêu đề
    assert len({m["author_context"]["authors_vi"] for m in monos}) == 12
    assert len({m["epistemic_stop_boundary_vi"] for m in monos}) == 12
    assert len({m["source_note_vi"] for m in monos}) == 12
    assert len({c["why_root_vi"] for c in cards}) == 12
    assert len({m["image_schema"]["title_vi"] for m in monos}) == 12
    assert len({m["image_schema"]["schema_type"] for m in monos}) >= 4

    lex_terms: set[str] = set()
    for m in monos:
        assert m["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert m["cts_urn"].startswith("urn:yi:repo:")
        _rel, _lr = m["cts_urn"].removeprefix("urn:yi:repo:").split(":", 1)
        _fp = Path(_rel)
        assert _fp.exists(), f"Thiếu tệp nguồn thật: {_fp}"
        _a, _b = (int(x.lstrip("L")) for x in _lr.split("-"))
        assert 1 <= _a <= _b <= len(_fp.read_text(encoding="utf-8").splitlines())
        assert m["source_quote_zh"] == ""
        assert len(m["lexicon_4col"]) == 3
        for row in m["lexicon_4col"]:
            lex_terms.add(row["han_co"])
        title = m["image_schema"]["title_vi"]
        assert len(title) <= 46 and not title.endswith(" ")
        svg = render_image_schema_svg(m["image_schema"])
        assert title in svg
    assert len(lex_terms) == 36

    for c in cards:
        assert c["replaces_legacy_atom_ids"] == []
        assert c["exact_span_verified"] is True
        assert c["source_license_spdx"] == "PUBLIC-DOMAIN"


def test_tet_ast_fields_wired_and_reach_both_branches():
    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    found = {c["unless_reversal_ast"]["field"] for c in pack["rule_cards"]}
    assert found == set(TU_VI_TET_AST_FIELDS)
    assert set(TU_VI_TET_FIELD_SOURCE.keys()) == found

    cards = load_all_published_cards(school="tu_vi")
    tet_ids = {c["card_id"] for c in pack["rule_cards"]}

    # Kiểm qua extract_tu_vi_facts(): cả nhánh chính (False) lẫn đảo chiều (True) đều chạy thật
    for field in TU_VI_TET_AST_FIELDS:
        f_off = extract_tu_vi_facts({"tu_vi": {field: False}})
        f_on = extract_tu_vi_facts({"tu_vi": {field: True}})
        r_off = route_progressive_reading("tu_vi", f_off, cards, is_paid_reading=True)
        r_on = route_progressive_reading("tu_vi", f_on, cards, is_paid_reading=True)
        hit_off = {c["card_id"]: c["is_reversed"] for c in r_off["tier1_cards"] if c["card_id"] in tet_ids}
        hit_on = {c["card_id"]: c["is_reversed"] for c in r_on["tier1_cards"] if c["card_id"] in tet_ids}
        target_cid = next(c["card_id"] for c in pack["rule_cards"] if c["unless_reversal_ast"]["field"] == field)
        assert hit_off[target_cid] is False
        assert hit_on[target_cid] is True

    # Kiểm suy diễn tự động từ dữ liệu lịch/can thật
    assert extract_tu_vi_facts({"tu_vi": {"year_stem": "Canh"}})["bat_dong_mau_canh_nham"] is True
    assert extract_tu_vi_facts({"tu_vi": {"year_stem": "Đinh"}})["bat_dong_mau_canh_nham"] is False
    assert extract_tu_vi_facts({"tu_vi": {"is_leap_month": True, "lunar_day": 18}})["thang_nhuan_tu_nua_sau"] is True
    assert extract_tu_vi_facts({"tu_vi": {"hour_branch": "Tý", "lunar_month": 12, "lunar_day": 30}})["giao_thua_23h"] is True
    assert extract_tu_vi_facts({"tu_vi": {"hour_branch": "Tý", "lunar_month": 1, "lunar_day": 1}})["giao_thua_23h"] is True
    assert extract_tu_vi_facts({"tu_vi": {"hour_branch": "Tý", "lunar_month": 12, "lunar_day": 1}})["giao_thua_23h"] is False
    assert extract_tu_vi_facts({"tu_vi": {"hour_branch": "Tý", "lunar_month": 1, "lunar_day": 29}})["giao_thua_23h"] is False
    assert extract_tu_vi_facts({"tu_vi": {"hour_branch": "Tý", "lunar_month": 1, "lunar_day": 30}})["giao_thua_23h"] is False
    assert extract_tu_vi_facts({"tu_vi": {"jaccard_score": 0.22}})["jaccard_vuot_nguong"] is True


def test_tet_ast_sqlite_sync_and_ratchet_green():
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["current_metrics"]["pinned_coverage_pct"] == 100.0
    assert report["current_metrics"]["unpinned_leak_pct"] == 0.0
    assert report["current_metrics"]["cross_school_leak_pct"] == 0.0

    con = sqlite3.connect(":memory:")
    try:
        con.execute("PRAGMA foreign_keys = ON")
        init_strata12_schema(con)
        counts = sync_all_to_sqlite(con)
        assert counts["monographs"] >= 229
        assert counts["rule_cards"] >= 262
    finally:
        con.close()
