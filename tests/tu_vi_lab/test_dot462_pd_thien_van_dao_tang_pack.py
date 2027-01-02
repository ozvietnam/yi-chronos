# -*- coding: utf-8 -*-
"""Kiểm thử gói chuyên khảo & thẻ AST từ 3 cổ thư Tinh Học · Thiên Văn · Đạo Tạng công cộng.

Bao phủ:
- `tu-vi-co-kim-cam-duong-bich-ao-vong-dau-pd` (4 chuyên khảo `tu-vi-tv-cd-*`, 6 thẻ `card-tv-tv-01..06`)
- `tu-vi-su-ky-thien-quan-thu-va-tan-thu-thien-van-chi-tu-kho-pd` (4 chuyên khảo `tu-vi-tv-sk-*`, 6 thẻ `card-tv-tv-07..12`)
- `tu-vi-thong-chiem-dai-tuong-lich-tinh-kinh-pd` (4 chuyên khảo `tu-vi-tv-tc-*`, 6 thẻ `card-tv-tv-13..18`)
- Khắc phục lỗi chính tả URL `星學大書成` -> `星學大成` tại manifest `tu-vi-tinh-hoc-dai-thanh-quyen-11-30-pd`.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import unquote

from engine.hermes_guard import paradigm_violations
from engine.yi_wiki.chart_facts_tu_vi import (
    TU_VI_FIELD_SOURCE,
    TU_VI_TET_FIELD_SOURCE,
    USER_CONTEXT_ONLY_FIELDS,
)
from engine.yi_wiki.strata12 import evaluate_rule_ast
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[2]
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_tu_vi_pd_thien_van_dao_tang.json"
MANIFEST_11_30 = ROOT / "data" / "restored_books" / "tu-vi-tinh-hoc-dai-thanh-quyen-11-30-pd" / "manifest.json"
EXPECTED_BOOKS = (
    "tu-vi-co-kim-cam-duong-bich-ao-vong-dau-pd",
    "tu-vi-su-ky-thien-quan-thu-va-tan-thu-thien-van-chi-tu-kho-pd",
    "tu-vi-thong-chiem-dai-tuong-lich-tinh-kinh-pd",
)
_URN_RE = re.compile(r"^urn:yi:repo:(data/restored_books/[^:]+/content\.md):L(\d+)-L(\d+)$")
_NO_BOC_RE = re.compile(r"nô\s*bộc", re.IGNORECASE)


def _load_pack() -> dict:
    return json.loads(PACK_PATH.read_text(encoding="utf-8"))


def test_pack_structure_counts_and_uniqueness() -> None:
    pack = _load_pack()
    assert pack["schema_version"] == "strata12.pack.v1"
    assert pack["axis_id"] == "TRUC_1_MENH_LY_T0"
    monos = pack["monographs"]
    cards = pack["rule_cards"]
    assert len(monos) == 12
    assert len(cards) == 18

    slugs = [m["slug"] for m in monos]
    assert len(set(slugs)) == 12
    card_ids = [c["card_id"] for c in cards]
    assert len(set(card_ids)) == 18
    assert sorted(card_ids) == [f"card-tv-tv-{i:02d}" for i in range(1, 19)]

    claim_ids = [cl["claim_id"] for m in monos for cl in m["discourse_claims"]]
    assert len(claim_ids) == 60
    assert len(set(claim_ids)) == 60

    slug_set = set(slugs)
    for c in cards:
        assert c["monograph_slug"] in slug_set
        assert c["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert c["replaces_legacy_atom_ids"] == []
        assert c["exact_span_verified"] is True
        assert c["status"] == "published"


def test_all_cts_urns_point_to_real_public_domain_line_ranges() -> None:
    pack = _load_pack()
    covered_books: set[str] = set()
    line_counts: dict[str, int] = {}

    def check_urn(urn: str) -> None:
        match = _URN_RE.match(urn)
        assert match is not None, f"CTS URN sai khuôn: {urn}"
        rel_path, start_s, end_s = match.groups()
        book_id = rel_path.split("/")[2]
        assert book_id in EXPECTED_BOOKS, f"Nguồn ngoài 3 cổ thư: {book_id}"
        covered_books.add(book_id)
        if rel_path not in line_counts:
            p = ROOT / rel_path
            assert p.is_file(), f"Thiếu tệp nguồn: {rel_path}"
            line_counts[rel_path] = p.read_text(encoding="utf-8").splitlines()
        lines = line_counts[rel_path]
        start, end = int(start_s), int(end_s)
        assert 1 <= start <= end <= len(lines), f"Dòng vượt biên ({len(lines)}): {urn}"
        def _is_content(line: str) -> bool:
            s = line.strip()
            return bool(s) and s != "---" and not (s.startswith("<!--") and s.endswith("-->"))
        assert _is_content(lines[start - 1]), f"Dòng đầu URN không phải nội dung: {urn} -> {lines[start - 1]!r}"
        assert _is_content(lines[end - 1]), f"Dòng cuối URN không phải nội dung: {urn} -> {lines[end - 1]!r}"
        assert any(_is_content(lines[i]) for i in range(start - 1, end)), f"URN rỗng nội dung: {urn}"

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

    assert covered_books == set(EXPECTED_BOOKS)


def test_cards_use_real_tu_vi_ast_fields_and_pass_all_36_scenarios() -> None:
    pack = _load_pack()
    all_meta = {**TU_VI_FIELD_SOURCE, **TU_VI_TET_FIELD_SOURCE}
    real_fields = {
        k
        for k, meta in all_meta.items()
        if k not in USER_CONTEXT_ONLY_FIELDS
        and "user_context" not in meta
        and "audit_context" not in meta
        and "editorial_context" not in meta
        and meta != "fixed"
    }
    for c in pack["rule_cards"]:
        when = c["when_ast"]
        unless = c["unless_reversal_ast"]
        assert when["op"] == "EQ" and when["value"] is True
        assert unless["op"] == "EQ" and unless["value"] is True
        assert when["field"] in real_fields, f"Khóa khi không hợp lệ: {when['field']}"
        assert unless["field"] in real_fields, f"Khóa đảo chiều không hợp lệ: {unless['field']}"
        assert when["field"] != unless["field"]
        assert len(c["demo_scenarios"]) == 2
        expects = set()
        for sc in c["demo_scenarios"]:
            assert evaluate_rule_ast(when, sc["facts"]) is True
            assert evaluate_rule_ast(unless, sc["facts"]) is sc["expect_reversed"]
            expects.add(sc["expect_reversed"])
        assert expects == {False, True}


def test_pack_prose_clean_and_ratchet_passes() -> None:
    raw = PACK_PATH.read_text(encoding="utf-8")
    assert paradigm_violations(raw) == []
    assert _NO_BOC_RE.search(raw) is None
    pack = json.loads(raw)
    for m in pack["monographs"]:
        img = m["image_schema"]
        assert " / " not in img.get("title_vi", "")
        assert " / " not in img.get("source_image_vi", "")
        for node in img.get("nodes", []):
            assert " / " not in node.get("label_vi", "")
            assert " / " not in node.get("role", "")

    audit = audit_strata12_packs()
    assert audit.get("ok") is True, audit


def test_manifest_11_30_wikisource_url_typo_fixed() -> None:
    manifest = json.loads(MANIFEST_11_30.read_text(encoding="utf-8"))
    for key in ("source_of_record", "source_url"):
        decoded = unquote(manifest[key])
        assert "星學大書成" not in decoded
        assert decoded == "https://zh.wikisource.org/wiki/星學大成_(四庫全書本)"
