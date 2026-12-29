# -*- coding: utf-8 -*-
"""Kiểm thử đầu nối thuần `engine/yi_wiki/chart_facts_bat_tu.py` cho 22 thẻ `pack_bat_tu.json`."""
from __future__ import annotations

import json
import math
from pathlib import Path

from engine.bat_tu import cast_bat_tu
from engine.yi_wiki.chart_facts_bat_tu import BAT_TU_FIELD_MAPPING, extract_bat_tu_facts
from engine.yi_wiki.strata12 import _eval_ast, route_progressive_reading
from engine.yi_wiki.strata12_packs import load_all_published_cards

PACK_PATH = Path(__file__).resolve().parents[1] / "engine" / "yi_wiki" / "packs" / "pack_bat_tu.json"


def _load_pack_cards() -> list[dict]:
    return json.loads(PACK_PATH.read_text(encoding="utf-8"))["rule_cards"]


def test_mapping_table_covers_all_45_ast_fields():
    cards = _load_pack_cards()
    expected_fields = {"self_party_pct"}
    for c in cards:
        expected_fields.add(c["when_ast"]["field"])
        expected_fields.add(c["unless_reversal_ast"]["field"])
    mapped_fields = {row["ast_field"] for row in BAT_TU_FIELD_MAPPING}
    assert mapped_fields == expected_fields
    assert len(expected_fields) == 45


def test_fail_closed_on_empty_and_malformed_inputs():
    assert extract_bat_tu_facts(None) == {}
    assert extract_bat_tu_facts({}) == {}
    assert extract_bat_tu_facts({"bat_tu": "not-a-dict"}) == {}
    assert extract_bat_tu_facts({"self_party_pct": float("nan")}) == {}
    assert extract_bat_tu_facts({"self_party_pct": float("inf")}) == {}
    assert extract_bat_tu_facts({"self_party_pct": True}) == {}
    # Chỉ truyền self_party_pct hữu hạn vẫn trả sạch
    assert extract_bat_tu_facts({"self_party_pct": 84.5}) == {"self_party_pct": 84.5}


def test_raw_and_wrapped_cast_bat_tu_produce_identical_facts():
    chart = cast_bat_tu(birth_datetime_local="1990-05-15T10:30", gender="nam")
    f_raw = extract_bat_tu_facts(chart)
    f_wrap = extract_bat_tu_facts({"bat_tu": chart})
    assert f_raw == f_wrap
    assert f_raw["audit_tn1_tn11_context"] is True
    assert f_raw["birth_tz_1943_1975_south_or_shift_2h"] is False
    assert isinstance(f_raw["self_party_pct"], float) and math.isfinite(f_raw["self_party_pct"])
    # Hai cờ hành vi không được tự bịa khi caller không truyền
    assert "dai_van_used_as_fatalism" not in f_raw
    assert "mvp_deadline_enforced" not in f_raw


def test_historical_south_1943_1975_triggers_tn_reversal():
    chart_1965 = cast_bat_tu(birth_datetime_local="1965-06-15T12:30", gender="nam", birth_mien="nam")
    facts_1965 = extract_bat_tu_facts({"bat_tu": chart_1965})
    assert facts_1965["birth_tz_1943_1975_south_or_shift_2h"] is True

    tn_card = [c for c in _load_pack_cards() if c["card_id"] == "card-bat-tu-thuc-chung-tn1-tn11"]
    routed = route_progressive_reading("bat_tu", facts_1965, tn_card, is_paid_reading=True)
    assert routed["tier"] == "TIER_1_12STRATA"
    assert routed["tier1_cards"][0]["is_reversed"] is True
    assert "KHÔNG tự ý đổi dụng thần" in routed["tier1_cards"][0]["active_statement_vi"]


def test_all_22_cards_evaluate_without_none_across_100_synthetic_dates():
    cards = _load_pack_cards()
    hit_when: dict[str, int] = {c["card_id"]: 0 for c in cards}
    hit_rev: dict[str, int] = {c["card_id"]: 0 for c in cards}
    for i in range(100):
        yr = 1950 + (i % 70)
        mo = 1 + (i % 12)
        day = 1 + (i % 28)
        hr = (i * 5) % 24
        gender = "nam" if i % 2 == 0 else "nữ"
        chart = cast_bat_tu(birth_datetime_local=f"{yr:04d}-{mo:02d}-{day:02d}T{hr:02d}:30", gender=gender)
        facts = extract_bat_tu_facts({"bat_tu": chart})
        assert facts
        for c in cards:
            w = _eval_ast(c["when_ast"], facts)
            r = _eval_ast(c["unless_reversal_ast"], facts)
            assert w is not None, (c["card_id"], w)
            assert r is not None, (c["card_id"], r)
            if w is True:
                hit_when[c["card_id"]] += 1
                if r is True:
                    hit_rev[c["card_id"]] += 1

    # Mọi thẻ Bát Tự đều phải kích hoạt được ít nhất 1 lần trong 100 lá ngẫu nhiên
    zero_when = [cid for cid, cnt in hit_when.items() if cnt == 0]
    assert zero_when == [], f"Các thẻ chưa bao giờ kích hoạt trên 100 lá: {zero_when}"


def test_explicit_caller_behavioral_flags_pass_through():
    chart = cast_bat_tu(birth_datetime_local="1995-08-20T08:15", gender="nữ")
    facts = extract_bat_tu_facts(
        {
            "bat_tu": chart,
            "dai_van_used_as_fatalism": True,
            "mvp_deadline_enforced": True,
            "shift_2h_suspect": True,
        }
    )
    assert facts["dai_van_used_as_fatalism"] is True
    assert facts["mvp_deadline_enforced"] is True
    assert facts["birth_tz_1943_1975_south_or_shift_2h"] is True


def test_so_doi_song_replaces_legacy_atom_ids_are_real():
    from engine.bat_tu.so_doi_song import SO

    valid_mas = {x.ma for x in SO}
    cards = load_all_published_cards(school="bat_tu")
    sds_refs = [
        aid
        for c in cards
        for aid in (c.get("replaces_legacy_atom_ids") or ())
        if isinstance(aid, str) and aid.startswith("so_doi_song:")
    ]
    assert len(sds_refs) >= 8
    for ref in sds_refs:
        ma = ref.split(":", 1)[1]
        assert ma in valid_mas, f"Mã so_doi_song không tồn tại: {ref}"


def test_mau_thin_mau_tuat_and_month_vault_edge_cases():
    # Kiểm chứng đồng trụ Mậu Thìn – Mậu Tuất (cùng can Mậu, cùng hành Thổ)
    fake_earth_clash = {
        "tu_tru": {
            "pillars": {
                "year": {"stem": "Mậu", "branch": "Thìn", "stem_thap_than": "Tỷ Kiên", "hidden_stems_with_thap_than": [{"stem": "Mậu", "thap_than": "Tỷ Kiên"}]},
                "month": {"stem": "Mậu", "branch": "Tuất", "stem_thap_than": "Tỷ Kiên", "hidden_stems_with_thap_than": [{"stem": "Tân", "thap_than": "Thương Quan"}]},
                "day": {"stem": "Mậu", "branch": "Tý", "stem_thap_than": "", "hidden_stems_with_thap_than": []},
                "hour": {"stem": "Bính", "branch": "Thìn", "stem_thap_than": "Thiên Ấn", "hidden_stems_with_thap_than": []},
            }
        }
    }
    facts = extract_bat_tu_facts(fake_earth_clash)
    assert facts["has_branch_clash_pair"] is True
    assert facts["clash_same_pillar_root"] is True
    assert facts["has_tap_khi_vault"] is True
    # Tuất bị Thìn lục xung mở kho => vault_overwhelmed_unfiltered là False
    assert facts["vault_overwhelmed_unfiltered"] is False
