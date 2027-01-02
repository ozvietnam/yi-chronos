# -*- coding: utf-8 -*-
"""Kiểm thử gói chuyên khảo & thẻ AST từ cổ thư W210 Trương Quả Tinh Tông Q.584–585 (PUBLIC-DOMAIN)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.hermes_guard import paradigm_violations
from engine.yi_wiki.chart_facts_tu_vi import (
    TU_VI_FIELD_SOURCE,
    TU_VI_TET_FIELD_SOURCE,
    USER_CONTEXT_ONLY_FIELDS,
)
from engine.yi_wiki.strata12 import evaluate_rule_ast
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[2]
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_tu_vi_w210_truong_qua_q584_585.json"
BASE_RATE_PATH = ROOT / "engine" / "yi_wiki" / "base_rate_empirical.json"
BOOK_ID = "tu-vi-truong-qua-tinh-tong-trinh-do-tinh-an-q584-585-pd"
_URN_RE = re.compile(rf"^urn:yi:repo:(data/restored_books/{re.escape(BOOK_ID)}/content\.md):L(\d+)-L(\d+)$")
_NO_BOC_RE = re.compile(r"nô\s*bộc", re.IGNORECASE)


def _is_content(line: str) -> bool:
    s = line.strip()
    return bool(s) and s != "---" and not (s.startswith("<!--") and s.endswith("-->"))


def _load_pack() -> dict:
    return json.loads(PACK_PATH.read_text(encoding="utf-8"))


def test_w210_pack_counts_uniqueness_and_metadata() -> None:
    pack = _load_pack()
    assert pack["schema_version"] == "strata12.pack.v1"
    assert pack["axis_id"] == "TRUC_1_MENH_LY_T0"
    monos, cards = pack["monographs"], pack["rule_cards"]
    assert len(monos) == 4
    assert len(cards) == 6
    slugs = [m["slug"] for m in monos]
    assert len(set(slugs)) == 4
    assert sorted(c["card_id"] for c in cards) == [f"card-tv-w210-{i:02d}" for i in range(1, 7)]
    claims = [cl["claim_id"] for m in monos for cl in m["discourse_claims"]]
    assert len(claims) == 20 and len(set(claims)) == 20
    slug_set = set(slugs)
    for c in cards:
        assert c["monograph_slug"] in slug_set
        assert c["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert c["replaces_legacy_atom_ids"] == []
        assert c["exact_span_verified"] is True
        assert c["status"] == "published"


def test_w210_urns_hit_real_content_lines() -> None:
    pack = _load_pack()
    content_lines = (ROOT / "data/restored_books" / BOOK_ID / "content.md").read_text(encoding="utf-8").splitlines()

    def check_urn(urn: str) -> None:
        m = _URN_RE.match(urn)
        assert m is not None, f"URN sai khuôn: {urn}"
        start, end = int(m.group(2)), int(m.group(3))
        assert 1 <= start <= end <= len(content_lines), f"Dòng vượt biên: {urn}"
        assert _is_content(content_lines[start - 1]), f"Dòng đầu không phải nội dung: {urn}"
        assert _is_content(content_lines[end - 1]), f"Dòng cuối không phải nội dung: {urn}"
        assert any(_is_content(content_lines[i]) for i in range(start - 1, end))

    for m in pack["monographs"]:
        assert m["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert m["source_quote_zh"] == ""
        check_urn(m["cts_urn"])
        for cl in m["discourse_claims"]:
            if "source_urn" in cl:
                check_urn(cl["source_urn"])
            if "source_quote_zh" in cl:
                assert cl["source_quote_zh"] == ""
    for c in pack["rule_cards"]:
        check_urn(c["cts_urn"])


def test_w210_cards_use_real_tu_vi_fields_and_scenarios() -> None:
    pack = _load_pack()
    all_meta = {**TU_VI_FIELD_SOURCE, **TU_VI_TET_FIELD_SOURCE}
    real_fields = {
        k
        for k, meta in all_meta.items()
        if k not in USER_CONTEXT_ONLY_FIELDS
        and not meta.startswith(("user_context", "audit_context", "editorial_context"))
        and meta != "fixed"
    }
    for c in pack["rule_cards"]:
        when, unless = c["when_ast"], c["unless_reversal_ast"]
        assert when["op"] == "EQ" and when["value"] is True
        assert unless["op"] == "EQ" and unless["value"] is True
        assert when["field"] in real_fields
        assert unless["field"] in real_fields
        assert when["field"] != unless["field"]
        expects = set()
        for sc in c["demo_scenarios"]:
            assert evaluate_rule_ast(when, sc["facts"]) is True
            assert evaluate_rule_ast(unless, sc["facts"]) is sc["expect_reversed"]
            expects.add(sc["expect_reversed"])
        assert expects == {False, True}


def test_w210_prose_ratchet_and_base_rate_summary() -> None:
    raw = PACK_PATH.read_text(encoding="utf-8")
    assert paradigm_violations(raw) == []
    assert _NO_BOC_RE.search(raw) is None
    for m in json.loads(raw)["monographs"]:
        img = m["image_schema"]
        assert " / " not in img.get("title_vi", "")
        assert " / " not in img.get("source_image_vi", "")
        for node in img.get("nodes", []):
            assert " / " not in node.get("label_vi", "")
            assert " / " not in node.get("role", "")

    assert audit_strata12_packs().get("ok") is True
    br = json.loads(BASE_RATE_PATH.read_text(encoding="utf-8"))
    s = br["summary"]
    assert s["total_monographs"] >= 339
    assert s["measured_monographs"] == s["total_monographs"]
    assert s["total_cards"] >= 704
    assert s["measured_cards"] == s["total_cards"]
    assert s["by_band"]["chua_do"] == 0
    assert s["by_school"]["tu_vi"]["total"] >= 83
    for slug in (
        "tu-vi-w210-tq-01-cau-truc-4-tang",
        "tu-vi-w210-tq-02-ngay-dem-va-nhat-nguyet-nghich-the",
        "tu-vi-w210-tq-03-nu-menh-khao-chung-651",
        "tu-vi-w210-tq-04-do-toan-thi-phan-lien-thong-tu-vi",
    ):
        assert slug in br["monographs"], f"Thiếu {slug} trong base_rate_empirical.json"
