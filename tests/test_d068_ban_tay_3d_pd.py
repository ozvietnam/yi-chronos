# -*- coding: utf-8 -*-
"""Kiểm định gói cổ thư phạm vi công cộng Bàn Tay 21 Khớp 3D (decisions/0068)."""
from __future__ import annotations

import json
import re
import sqlite3
import unicodedata
from pathlib import Path

from engine.yi_wiki.strata12 import (
    COSMOLOGY_ROOT_SEEDS,
    KHI_VECTORS,
    ROOT_RELATIONS,
    evaluate_rule_ast,
    init_strata12_schema,
)
from engine.yi_wiki.strata12_packs import sync_all_to_sqlite
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs
from scripts.nhan_tuong_lab.sync_ban_tay_3d_handbook import OUT_FILE, build_handbook_bundle

ROOT = Path(__file__).resolve().parents[1]
PACKS_DIR = ROOT / "engine" / "yi_wiki" / "packs"
PACK_PATH = PACKS_DIR / "pack_nhan_tuong_ban_tay_3d_pd.json"

FORBIDDEN_UI_RE = re.compile(
    r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-[\w-]+|card-nt-[\w-]+|PUBLIC-DOMAIN|Cheirognomy|FACS"
    r"|\b(?:AUROC|Bonferroni|SE0|Barnum|Forer|Jaccard|overfitting|holdout|LLM|token|xu|snake_case|tiểu nhân"
    r"|POS-rPPG|rPPG|zeroize|RGB|WASM|MediaPipe|JSON)\b|2D:4D"
    r"|stress|camera|tiêu hóa|thị giác|dung tích|suy nhược|áp lực thần kinh|mệt mỏi thần kinh|thần kinh|tuần hoàn|hệ thống tự hạ trọng số",
    re.I,
)


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s)
    return re.sub(r"[\s\u3000\u3001\u3002\uff0c\uff1b\uff1a\u201c\u201d\u2018\u2019\'\",.;:!?()（）\[\]【】—\-]+", "", s)


def _collect_AST_fields(node: object, out: set[str]) -> None:
    if isinstance(node, dict):
        if "field" in node and isinstance(node["field"], str):
            out.add(node["field"])
        for arg in node.get("args") or ():
            _collect_AST_fields(arg, out)
        if "arg" in node:
            _collect_AST_fields(node["arg"], out)


def test_pack_ban_tay_3d_quotes_and_4_pillars() -> None:
    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    assert pack["monographs"] == []
    pillars = pack["pillars"]
    assert [p["pillar_id"] for p in pillars] == [
        "ban_tay_bat_quai_va_long_ban_tay",
        "ngon_tay_va_khop_21_diem_3d",
        "on_hoa_khong_gian_va_toan_cuc",
        "ranh_gioi_do_3d_va_ty_le_ngon",
    ]
    assert all(p["available_in_single_image"] is True for p in pillars)

    cards = pack["rule_cards"]
    assert len(cards) == 12
    by_pillar: dict[str, int] = {}
    for c in cards:
        by_pillar[c["pillar_id"]] = by_pillar.get(c["pillar_id"], 0) + 1
    assert by_pillar == {
        "ban_tay_bat_quai_va_long_ban_tay": 3,
        "ngon_tay_va_khop_21_diem_3d": 4,
        "on_hoa_khong_gian_va_toan_cuc": 3,
        "ranh_gioi_do_3d_va_ty_le_ngon": 2,
    }

    main_pack = json.loads((PACKS_DIR / "pack_nhan_tuong_hoc.json").read_text(encoding="utf-8"))
    valid_slugs = {m["slug"] for m in main_pack["monographs"]}
    valid_root_ids = {r["root_id"] for r in COSMOLOGY_ROOT_SEEDS}
    assert FORBIDDEN_UI_RE.search(str(pack.get("title_vi") or "")) is None

    my_text = (ROOT / "data" / "restored_books" / "nhan-tuong-ma-y-toan-bien-thai-thanh" / "content.md").read_text(
        encoding="utf-8"
    )
    bg_text = (ROOT / "data" / "restored_books" / "nhan-tuong-bang-giam-tam-tuong-tuan-tu" / "content.md").read_text(
        encoding="utf-8"
    )
    galton_text = (ROOT / "data" / "restored_books" / "nhan-tuong-tay-phuong-cheiro-galton" / "content.md").read_text(
        encoding="utf-8"
    )
    corpus = my_text + "\n" + bg_text + "\n" + galton_text

    other_norm: set[str] = set()
    for p in PACKS_DIR.glob("*.json"):
        if p == PACK_PATH:
            continue
        other = json.loads(p.read_text(encoding="utf-8"))
        for grp in ("monographs", "knowledge_cards", "rule_cards"):
            for item in other.get(grp) or []:
                q = str(item.get("source_quote_zh") or item.get("quote_zh") or "").strip()
                if q:
                    nq = _norm(q)
                    if nq:
                        other_norm.add(nq)

    seen_norms: list[str] = []
    for c in cards:
        cid = c["card_id"]
        assert c["status"] == "published"
        assert c["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert c["exact_span_verified"] is True
        assert c["monograph_slug"] in valid_slugs, cid
        assert c["root_principle_id"] in valid_root_ids, cid
        assert c["root_relation"] in ROOT_RELATIONS, cid
        assert c["khi_vector"] in KHI_VECTORS, cid
        assert FORBIDDEN_UI_RE.search(str(c.get("source_book_vi") or "")) is None, cid

        quote = c["source_quote_zh"].strip()
        assert quote in corpus, f"{cid}: quote missing in restored corpus"
        nq = _norm(quote)
        assert not any(nq in prev or prev in nq for prev in seen_norms), f"{cid}: internal quote overlap"
        assert not any(nq in oq or oq in nq for oq in other_norm if len(oq) > 6), f"{cid}: sibling pack overlap"
        seen_norms.append(nq)

        when_fields: set[str] = set()
        rev_fields: set[str] = set()
        _collect_AST_fields(c["when_ast"], when_fields)
        _collect_AST_fields(c["unless_reversal_ast"], rev_fields)
        allowed_overlap = {"ban_tay_3d.capture_mode"} if cid == "card-nt-tay3d-12" else set()
        overlap_fields = (when_fields & rev_fields) - allowed_overlap
        assert overlap_fields == set(), f"{cid}: unexpected AST field overlap {overlap_fields}"

        for field in (
            "primary_statement_vi",
            "reversed_statement_vi",
            "why_root_vi",
            "bai_duong_ban_tay_60s_vi",
        ):
            assert FORBIDDEN_UI_RE.search(c[field]) is None, f"{cid}.{field}"
        for sc in c["demo_scenarios"]:
            assert FORBIDDEN_UI_RE.search(sc["label_vi"]) is None, f"{cid}.{sc['id']}"

        assert len(c["demo_scenarios"]) >= 2
        assert {s["expect_reversed"] for s in c["demo_scenarios"]} == {False, True}
        for sc in c["demo_scenarios"]:
            assert evaluate_rule_ast(c["when_ast"], sc["facts"]) is True, f"{cid}/{sc['id']}"
            assert (
                evaluate_rule_ast(c["unless_reversal_ast"], sc["facts"]) is sc["expect_reversed"]
            ), f"{cid}/{sc['id']}"

    # Biên liên tục góc nghiêng: 25.0 độ không đảo chiều, 25.1 độ bị khóa phối cảnh
    card_01 = cards[0]
    card_12 = cards[-1]
    facts_25 = {
        "ban_tay_3d": {
            "available": True,
            "palm_aspect_ratio": 1.15,
            "lighting_even": True,
            "finger_tilt_deg": 25.0,
            "capture_mode": "hand_3d_world",
            "has_world_landmarks": True,
            "manual_ruler_used": False,
        },
        "sleepHours": 7.5,
        "stressLevel": 2,
    }
    facts_25_over = {
        **facts_25,
        "ban_tay_3d": {**facts_25["ban_tay_3d"], "finger_tilt_deg": 25.1},
    }
    assert evaluate_rule_ast(card_01["unless_reversal_ast"], facts_25) is False
    assert evaluate_rule_ast(card_01["unless_reversal_ast"], facts_25_over) is True
    assert evaluate_rule_ast(card_12["unless_reversal_ast"], facts_25) is False
    assert evaluate_rule_ast(card_12["unless_reversal_ast"], facts_25_over) is True

    # Cẩm nang 4 cặp đối chiếu sạch & neo trích nguyên văn
    for p in pillars:
        for txt_field in ("title_vi", "classic_axis_vi", "honest_limit_vi", "weight_note_vi"):
            assert FORBIDDEN_UI_RE.search(p[txt_field]) is None, f"{p['pillar_id']}.{txt_field}"
    handbook = pack["cam_nang_ban_tay_3d_chong_doan_kien"]
    for txt_field in ("title_vi", "summary_vi"):
        assert FORBIDDEN_UI_RE.search(handbook[txt_field]) is None
    assert len(handbook["contrast_pairs"]) == 4
    for cp in handbook["contrast_pairs"]:
        anchor = cp["classical_anchor_zh"]
        assert anchor in corpus, cp["pair_id"]
        na = _norm(anchor)
        assert not any(na in prev or prev in na for prev in seen_norms), f"{cp['pair_id']}: anchor overlaps rule quote"
        assert not any(na in oq or oq in na for oq in other_norm if len(oq) > 6), f"{cp['pair_id']}: anchor overlaps sibling pack"
        for txt_field in ("title_vi", "positive_signal_vi", "caution_signal_vi", "source_book_vi"):
            assert FORBIDDEN_UI_RE.search(cp[txt_field]) is None
        for conf in cp.get("confounders_vi") or []:
            assert FORBIDDEN_UI_RE.search(conf) is None

    actual_bundle = json.loads(Path(OUT_FILE).read_text(encoding="utf-8"))
    assert actual_bundle == build_handbook_bundle()
    assert actual_bundle["hand_landmarks_count"] == 21
    assert actual_bundle["tilt_max_deg"] == 25
    assert actual_bundle["self_measure_repeatability_pct"] == 46
    assert len(actual_bundle["rule_cards"]) == 12
    for c in actual_bundle["rule_cards"]:
        assert len(c["primary_statement_vi"]) >= 320, c["card_id"]
        assert len(c["reversed_statement_vi"]) >= 220, c["card_id"]
        assert len(c["why_root_vi"]) >= 200, c["card_id"]


def test_strata12_ratchet_passes_with_ban_tay_3d_pack() -> None:
    report = audit_strata12_packs()
    assert report["ok"] is True, report.get("violations")
    assert report["violations"] == []


def test_sync_all_to_sqlite_accepts_ban_tay_3d_pack() -> None:
    with sqlite3.connect(":memory:") as conn:
        init_strata12_schema(conn)
        counts = sync_all_to_sqlite(conn, now=1766931000)
        assert counts["rule_cards"] >= 737
        rows = conn.execute(
            "SELECT COUNT(*) FROM compiled_rule_cards WHERE card_id LIKE 'card-nt-tay3d-%'"
        ).fetchone()
        assert rows is not None and rows[0] == 12
