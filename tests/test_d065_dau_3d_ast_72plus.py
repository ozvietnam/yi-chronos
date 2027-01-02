# -*- coding: utf-8 -*-
"""Kiểm định gói 36 thẻ AST Nhân Tướng đầu 3D (decisions/0065) nâng tổng Tự Soi 40 -> 76 thẻ."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.yi_wiki.strata12 import evaluate_rule_ast
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[1]
PACKS_DIR = ROOT / "engine" / "yi_wiki" / "packs"
PACK_3D = PACKS_DIR / "pack_nhan_tuong_dau_3d_ast.json"
CLIENT_JSON = ROOT / "client" / "webapp" / "src" / "data" / "nhanTuongTuSoiCards.json"
FACE3D_CLIENT_JSON = ROOT / "client" / "webapp" / "src" / "data" / "nhanTuongFace3dCards.json"

ALLOWED_FIELDS = frozenset(
    {
        "face3d.available",
        "face3d.son_can_depth_ratio",
        "face3d.chuan_dau_protrusion_ratio",
        "face3d.canh_mui_width_ratio",
        "face3d.go_ma_z_prominence_ratio",
        "face3d.thien_dinh_width_ratio",
        "face3d.an_duong_width_ratio",
        "face3d.dien_trach_mean_ratio",
        "face3d.long_may_arch_ratio",
        "face3d.khe_mat_open_ratio",
        "face3d.con_nguoi_gaze_score",
        "face3d.nhan_trung_length_ratio",
        "face3d.moi_fullness_ratio",
        "face3d.cam_dia_cac_length_ratio",
        "face3d.quai_ham_width_ratio",
        "face3d.tam_dinh_spread",
        "face3d.can_xung_score",
        "face3d.co_bieu_cam_available",
        "face3d.co_bieu_cam_tension",
        "face3d.co_bieu_cam_blink_asym",
        "face3d.khi_sac_available",
        "face3d.khi_sac_evenness_score",
        "face3d.khi_sac_low_light",
        "face3d.khi_sac_over_exposed",
        "face3d.khi_sac_uneven_light",
        "sleepHours",
        "stressLevel",
    }
)

FORBIDDEN_UI_RE = re.compile(
    r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-[\w-]+|card-nt-[\w-]+|PUBLIC-DOMAIN|Cheirognomy|FACS"
    r"|\b(?:AUROC|Bonferroni|SE0|Barnum|Forer|Jaccard|overfitting|holdout|LLM|token|xu|snake_case)\b"
    r"|stress|camera|tiêu hóa|thị giác|dung tích|suy nhược|áp lực thần kinh|mệt mỏi thần kinh|thần kinh|tuần hoàn|hệ thống tự hạ trọng số",
    re.I,
)


def _walk_fields(node: object) -> set[str]:
    found: set[str] = set()
    if isinstance(node, dict):
        if isinstance(node.get("field"), str):
            found.add(node["field"])
        for child in node.get("args") or []:
            found |= _walk_fields(child)
    elif isinstance(node, list):
        for child in node:
            found |= _walk_fields(child)
    return found


def test_pack_dau_3d_ast_has_36_calibrated_cards_and_76_total() -> None:
    assert PACK_3D.exists()
    pack = json.loads(PACK_3D.read_text(encoding="utf-8"))
    assert pack["monographs"] == []
    cards = pack["rule_cards"]
    assert len(cards) == 36
    expected_ids = [f"card-nt-ts-mat3d-{i:02d}" for i in range(1, 37)]
    assert [c["card_id"] for c in cards] == expected_ids

    main_pack = json.loads((PACKS_DIR / "pack_nhan_tuong_hoc.json").read_text(encoding="utf-8"))
    valid_slugs = {m["slug"] for m in main_pack["monographs"]}

    my_text = (
        ROOT / "data" / "restored_books" / "nhan-tuong-ma-y-toan-bien-thai-thanh" / "content.md"
    ).read_text(encoding="utf-8")
    bg_text = (
        ROOT / "data" / "restored_books" / "nhan-tuong-bang-giam-tam-tuong-tuan-tu" / "content.md"
    ).read_text(encoding="utf-8")
    corpus_text = my_text + "\n" + bg_text

    other_quotes: set[str] = set()
    for p in PACKS_DIR.glob("*.json"):
        if p == PACK_3D:
            continue
        other = json.loads(p.read_text(encoding="utf-8"))
        for grp in ("monographs", "knowledge_cards", "rule_cards"):
            for item in other.get(grp) or []:
                q = str(item.get("source_quote_zh") or item.get("quote_zh") or "").strip()
                if q:
                    other_quotes.add(q)

    seen_quotes: set[str] = set()
    for card in cards:
        cid = card["card_id"]
        assert card["status"] == "published"
        assert card["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert card["exact_span_verified"] is True
        assert card["monograph_slug"] in valid_slugs, cid

        quote = card["source_quote_zh"].strip()
        assert len(quote) >= 8, cid
        assert quote in corpus_text, f"{cid}: quote not verbatim in restored books"
        assert quote not in seen_quotes, f"{cid}: duplicate quote in 3D pack"
        assert quote not in other_quotes, f"{cid}: quote collides with sibling pack"
        seen_quotes.add(quote)

        fields = _walk_fields(card["when_ast"]) | _walk_fields(card["unless_reversal_ast"])
        assert fields <= ALLOWED_FIELDS, f"{cid}: unmapped fields {fields - ALLOWED_FIELDS}"

        for txt_key in ("primary_statement_vi", "reversed_statement_vi", "why_root_vi"):
            txt = card[txt_key]
            assert FORBIDDEN_UI_RE.search(txt) is None, f"{cid}.{txt_key}: {txt}"

        scenarios = card["demo_scenarios"]
        assert len(scenarios) >= 2, cid
        assert {s["expect_reversed"] for s in scenarios} == {False, True}, cid
        for sc in scenarios:
            if sc.get("label_vi"):
                assert FORBIDDEN_UI_RE.search(sc["label_vi"]) is None, f"{cid}.{sc.get('id')}"
            assert evaluate_rule_ast(card["when_ast"], sc["facts"]) is True, f"{cid}/{sc['id']}"
            assert (
                evaluate_rule_ast(card["unless_reversal_ast"], sc["facts"])
                is sc["expect_reversed"]
            ), f"{cid}/{sc['id']}"

    client_doc = json.loads(CLIENT_JSON.read_text(encoding="utf-8"))
    face3d_doc = json.loads(FACE3D_CLIENT_JSON.read_text(encoding="utf-8"))
    assert len(client_doc["cards"]) == 40
    assert len(face3d_doc["cards"]) == 36
    assert len(client_doc["cards"]) + len(face3d_doc["cards"]) >= 72
    assert len(client_doc["cards"]) + len(face3d_doc["cards"]) == 76
    for c in face3d_doc["cards"]:
        assert len(c["primary_statement_vi"]) >= 300, c["card_id"]
        assert len(c["reversed_statement_vi"]) >= 200, c["card_id"]
        assert len(c["why_root_vi"]) >= 180, c["card_id"]


def test_strata12_ratchet_passes_with_dau_3d_pack() -> None:
    report = audit_strata12_packs()
    assert report["ok"] is True
    assert report["diamond_monographs_count"] == report["monographs_total"] == 339
