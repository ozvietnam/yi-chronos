"""Kiểm thử gói chuyên khảo 12 tầng Tử Vi Đẩu Số Toàn Thư (bản La Hồng Tiên 1550, PUBLIC-DOMAIN)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.yi_wiki.strata12 import evaluate_rule_ast
from engine.yi_wiki.strata12_packs import get_merged_monographs, load_all_published_cards
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[2]
PACK_PATH = ROOT / "engine/yi_wiki/packs/pack_tu_vi_la_hong_tien_pd.json"
SRC_PATH = ROOT / "data/restored_books/tu-vi-dau-so-toan-thu-la-hong-tien-pd/content.md"

_LEAK_RE = re.compile(r"0-LLM|ADR-\d+|PR\s*#\d+|W0[1-9]\b|Iron Rule|Nô Bộc|#7c3aed|#534ab7", re.I)


def test_lht_1550_pack_diamond_complete_clean_and_grounded() -> None:
    pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    assert pack["pack_id"] == "pack_tu_vi_la_hong_tien_pd"
    assert len(pack["monographs"]) == 5
    assert len(pack["rule_cards"]) == 5
    assert not _LEAK_RE.search(json.dumps(pack, ensure_ascii=False))

    src_lines = SRC_PATH.read_text(encoding="utf-8").splitlines()
    for m in pack["monographs"]:
        assert m["school"] == "tu_vi"
        assert m["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert m["source_quote_zh"] == ""
        match = re.search(r":L(\d+)-L(\d+)$", m["cts_urn"])
        assert match is not None, m["cts_urn"]
        lo, hi = int(match.group(1)), int(match.group(2))
        assert 1 <= lo <= hi <= len(src_lines)
        assert src_lines[lo - 1].startswith("## Đối Chiếu Nguyên Điển")

    slugs = {m["slug"] for m in pack["monographs"]}
    monos = {m["slug"]: m for m in get_merged_monographs() if m["slug"] in slugs}
    assert set(monos) == slugs
    for slug, mono in monos.items():
        assert mono["is_diamond_complete"] is True, slug
        assert mono["rendered_svg"] and "<svg" in mono["rendered_svg"], slug
        assert mono["rule_cards_count"] == 1, slug

    cards = [c for c in load_all_published_cards() if c.get("pack_id") == "pack_tu_vi_la_hong_tien_pd"]
    assert len(cards) == 5
    for c in cards:
        assert c["exact_span_verified"] is True
        assert len(c["demo_scenarios"]) == 2
        for sc in c["demo_scenarios"]:
            assert evaluate_rule_ast(c["when_ast"], sc["facts"]) is True, sc["id"]
            assert evaluate_rule_ast(c["unless_reversal_ast"], sc["facts"]) is sc["expect_reversed"], sc["id"]

    report = audit_strata12_packs()
    assert report["ok"] is True
    assert report["violations"] == []


def test_lht_1550_base_rates_measured_without_fail_closed() -> None:
    br = json.loads((ROOT / "engine/yi_wiki/base_rate_empirical.json").read_text(encoding="utf-8"))
    assert br["summary"]["fail_closed_monographs"] == 0
    assert br["summary"]["measured_monographs"] == br["summary"]["total_monographs"]
    assert br["summary"]["total_monographs"] >= 291
    by_slug = br["monographs"]
    for slug in (
        "tu-vi-lht-khoi-viet-va-hoa-ky",
        "tu-vi-lht-loc-ton-kinh-da-diet-tinh",
        "tu-vi-lht-tu-tinh-bien-hoa-khong-phi-tinh",
        "tu-vi-lht-tuan-trung-va-triet-lo",
        "tu-vi-lht-tu-phu-doi-cuc-sat-pha-tham",
    ):
        assert slug in by_slug, slug
        assert by_slug[slug]["ok"] is True
        assert by_slug[slug]["base_rate_pct"] is not None
