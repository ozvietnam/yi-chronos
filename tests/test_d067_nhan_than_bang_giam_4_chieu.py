# -*- coding: utf-8 -*-
"""Kiểm định gói cổ thư PUBLIC-DOMAIN 4 trụ Nhãn Thần & Cẩm nang Băng Giám Quán Nhãn (decisions/0067)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.yi_wiki.strata12 import evaluate_rule_ast
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs
from scripts.nhan_tuong_lab.sync_nhan_than_handbook import OUT_FILE, build_handbook_bundle

ROOT = Path(__file__).resolve().parents[1]
PACKS_DIR = ROOT / "engine" / "yi_wiki" / "packs"
PACK_PATH = PACKS_DIR / "pack_nhan_tuong_nhan_than_4_chieu.json"

FORBIDDEN_UI_RE = re.compile(
    r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-[\w-]+|card-nt-[\w-]+|PUBLIC-DOMAIN|Cheirognomy|FACS"
    r"|\b(?:AUROC|Bonferroni|SE0|Barnum|Forer|Jaccard|overfitting|holdout|LLM|token|xu|snake_case|tiểu nhân)\b"
    r"|stress|camera|tiêu hóa|thị giác|dung tích|suy nhược|áp lực thần kinh|mệt mỏi thần kinh|thần kinh|tuần hoàn|hệ thống tự hạ trọng số",
    re.I,
)


def test_pack_nhan_than_4_chieu_quotes_and_4_pillars() -> None:
    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    assert pack["monographs"] == []
    pillars = pack["pillars"]
    assert [p["pillar_id"] for p in pillars] == [
        "dinh_quang",
        "tang_than",
        "thanh_minh_thuy_quang",
        "hoa_khi_chan_thanh",
    ]
    assert pillars[0]["available_in_single_image"] is False
    assert all(p["available_in_single_image"] is True for p in pillars[1:])

    cards = pack["rule_cards"]
    assert len(cards) == 16
    by_pillar: dict[str, int] = {}
    for c in cards:
        by_pillar[c["pillar_id"]] = by_pillar.get(c["pillar_id"], 0) + 1
    assert by_pillar == {
        "dinh_quang": 4,
        "tang_than": 4,
        "thanh_minh_thuy_quang": 4,
        "hoa_khi_chan_thanh": 4,
    }

    main_pack = json.loads((PACKS_DIR / "pack_nhan_tuong_hoc.json").read_text(encoding="utf-8"))
    valid_slugs = {m["slug"] for m in main_pack["monographs"]}

    my_text = (
        ROOT / "data" / "restored_books" / "nhan-tuong-ma-y-toan-bien-thai-thanh" / "content.md"
    ).read_text(encoding="utf-8")
    bg_text = (
        ROOT / "data" / "restored_books" / "nhan-tuong-bang-giam-tam-tuong-tuan-tu" / "content.md"
    ).read_text(encoding="utf-8")
    corpus = my_text + "\n" + bg_text

    other_quotes: set[str] = set()
    for p in PACKS_DIR.glob("*.json"):
        if p == PACK_PATH:
            continue
        other = json.loads(p.read_text(encoding="utf-8"))
        for grp in ("monographs", "knowledge_cards", "rule_cards"):
            for item in other.get(grp) or []:
                q = str(item.get("source_quote_zh") or item.get("quote_zh") or "").strip()
                if q:
                    other_quotes.add(q)

    seen_quotes: set[str] = set()
    for c in cards:
        cid = c["card_id"]
        assert c["status"] == "published"
        assert c["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert c["exact_span_verified"] is True
        assert c["monograph_slug"] in valid_slugs, cid

        quote = c["source_quote_zh"].strip()
        assert quote in corpus, f"{cid}: quote missing in restored corpus"
        assert quote not in seen_quotes, f"{cid}: duplicate quote"
        assert quote not in other_quotes, f"{cid}: overlaps sibling pack"
        seen_quotes.add(quote)

        for field in (
            "primary_statement_vi",
            "reversed_statement_vi",
            "why_root_vi",
            "bai_duong_than_mat_60s_vi",
        ):
            assert FORBIDDEN_UI_RE.search(c[field]) is None, f"{cid}.{field}"

        assert len(c["demo_scenarios"]) >= 2
        assert {s["expect_reversed"] for s in c["demo_scenarios"]} == {False, True}
        for sc in c["demo_scenarios"]:
            assert evaluate_rule_ast(c["when_ast"], sc["facts"]) is True, f"{cid}/{sc['id']}"
            assert (
                evaluate_rule_ast(c["unless_reversal_ast"], sc["facts"]) is sc["expect_reversed"]
            ), f"{cid}/{sc['id']}"

    # 1 ảnh tĩnh: 3 thẻ Định Quang động phải khóa, chỉ thẻ ranh giới 04 mở
    static_facts = {"eye_shen": {"capture_mode": "single_image_static", "available": True}}
    for c in cards[:3]:
        assert evaluate_rule_ast(c["when_ast"], static_facts) is False
    assert evaluate_rule_ast(cards[3]["when_ast"], static_facts) is True

    # Cẩm nang chống đoạn kiến, trụ & JSON client đồng bộ 1 nguồn
    for p in pillars:
        for txt_field in ("title_vi", "classic_axis_vi", "honest_limit_vi", "weight_note_vi"):
            if p.get(txt_field):
                assert FORBIDDEN_UI_RE.search(p[txt_field]) is None, f"{p['pillar_id']}.{txt_field}"
    for c in cards:
        for sc in c.get("demo_scenarios") or []:
            assert FORBIDDEN_UI_RE.search(sc["label_vi"]) is None, f"{c['card_id']}.{sc['id']}"
    handbook = pack["cam_nang_bang_giam_quan_nhan"]
    for txt_field in ("title_vi", "summary_vi"):
        if handbook.get(txt_field):
            assert FORBIDDEN_UI_RE.search(handbook[txt_field]) is None
    assert len(handbook["contrast_pairs"]) == 4
    for cp in handbook["contrast_pairs"]:
        assert cp["classical_anchor_zh"] in corpus
        for txt_field in ("title_vi", "positive_signal_vi", "caution_signal_vi"):
            assert FORBIDDEN_UI_RE.search(cp[txt_field]) is None
        for conf in cp.get("confounders_vi") or []:
            assert FORBIDDEN_UI_RE.search(conf) is None, f"{cp['pair_id']}.confounders_vi"

    actual_bundle = json.loads(Path(OUT_FILE).read_text(encoding="utf-8"))
    assert actual_bundle == build_handbook_bundle()
    assert actual_bundle["static_mode_cap_pct"] == 65
    assert actual_bundle["dynamic_mode_cap_pct"] == 100
    for c in actual_bundle["rule_cards"]:
        assert len(c["primary_statement_vi"]) >= 320, c["card_id"]
        assert len(c["reversed_statement_vi"]) >= 220, c["card_id"]
        assert len(c["why_root_vi"]) >= 200, c["card_id"]


def test_strata12_ratchet_passes_with_nhan_than_pack() -> None:
    report = audit_strata12_packs()
    assert report["ok"] is True
    assert report["diamond_monographs_count"] == report["monographs_total"] == 339
