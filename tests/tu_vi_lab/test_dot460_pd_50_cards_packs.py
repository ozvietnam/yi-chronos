"""Kiểm thử 2 gói chuyên khảo 12 tầng từ 9 cổ thư PUBLIC-DOMAIN (+32 chuyên khảo, +50 thẻ AST)."""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_wiki.strata12 import evaluate_rule_ast
from engine.yi_wiki.strata12_packs import get_merged_monographs, load_all_published_cards
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[2]
PACK_FILES = (
    ("pack_tu_vi_pd_tinh_menh", ROOT / "engine/yi_wiki/packs/pack_tu_vi_pd_tinh_menh.json", 16, 25),
    ("pack_tu_vi_pd_dai_thanh_chieu_dom", ROOT / "engine/yi_wiki/packs/pack_tu_vi_pd_dai_thanh_chieu_dom.json", 16, 25),
)
_LEAK_RE = re.compile(
    r"0-LLM|ADR-\d+|PR\s*#\d+|Iron Rule|Nô Bộc|#7c3aed|#534ab7"
    r"|yểu chiết|táng mệnh|bại cục|thập sinh cửu tử|tử vong|chết",
    re.I,
)
_WAVE_RE = re.compile(r"\bW\d+\b")


def test_two_pd_packs_32_monographs_50_cards_clean_and_grounded() -> None:
    all_monos = {m["slug"]: m for m in get_merged_monographs()}
    all_cards = load_all_published_cards()
    expected_slugs: list[str] = []

    for pack_id, path, n_monos, n_cards in PACK_FILES:
        data = json.loads(path.read_text(encoding="utf-8"))
        assert data["pack_id"] == pack_id
        assert len(data["monographs"]) == n_monos
        assert len(data["rule_cards"]) == n_cards
        raw = json.dumps(data, ensure_ascii=False)
        assert not _LEAK_RE.search(raw), pack_id
        assert not _WAVE_RE.search(raw), pack_id

        for m in data["monographs"]:
            slug = m["slug"]
            expected_slugs.append(slug)
            assert m["school"] == "tu_vi"
            assert m["source_license_spdx"] == "PUBLIC-DOMAIN"
            assert m["source_quote_zh"] == ""
            match = re.search(r"data/(restored_books/[^:]+):L(\d+)-L(\d+)$", m["cts_urn"])
            assert match is not None, m["cts_urn"]
            src_lines = (ROOT / "data" / match.group(1)).read_text(encoding="utf-8").splitlines()
            lo, hi = int(match.group(2)), int(match.group(3))
            assert 1 <= lo <= hi <= len(src_lines), m["cts_urn"]
            mono = all_monos[slug]
            assert mono["is_diamond_complete"] is True, slug
            assert mono["rendered_svg"], slug
            ET.fromstring(mono["rendered_svg"])
            assert mono["rule_cards_count"] >= 1, slug

        pack_cards = [c for c in all_cards if c.get("pack_id") == pack_id]
        assert len(pack_cards) == n_cards
        for c in pack_cards:
            assert c["exact_span_verified"] is True
            assert c["when_ast"]["op"] == "EQ", c["card_id"]
            assert len(c["demo_scenarios"]) == 2
            for sc in c["demo_scenarios"]:
                assert evaluate_rule_ast(c["when_ast"], sc["facts"]) is True, sc["id"]
                assert evaluate_rule_ast(c["unless_reversal_ast"], sc["facts"]) is sc["expect_reversed"], sc["id"]

    report = audit_strata12_packs()
    assert report["ok"] is True
    assert report["violations"] == []

    br = json.loads((ROOT / "engine/yi_wiki/base_rate_empirical.json").read_text(encoding="utf-8"))
    assert br["summary"]["fail_closed_monographs"] == 0
    assert br["summary"]["measured_monographs"] == br["summary"]["total_monographs"]
    assert br["summary"]["total_monographs"] >= 323
    assert br["summary"]["total_cards"] >= 376
    for slug in expected_slugs:
        assert slug in br["monographs"], slug
        assert br["monographs"][slug]["ok"] is True
        assert br["monographs"][slug]["base_rate_pct"] is not None

    client = TestClient(app)
    for sample_slug in ("tu-vi-tm-dct-tay-vuc-va-36-cam", "tu-vi-dt-chieu-dom-thap-bat-phi-tinh"):
        r = client.get(f"/api/wiki-12-tang/monographs/{sample_slug}")
        assert r.status_code == 200
        body = json.dumps(r.json(), ensure_ascii=False)
        assert not _LEAK_RE.search(body), sample_slug
        assert not _WAVE_RE.search(body), sample_slug
