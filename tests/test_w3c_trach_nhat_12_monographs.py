# -*- coding: utf-8 -*-
"""Kiểm thử Wave 3C: mở rộng Trạch Nhật 6 -> 12 chuyên khảo Kim Cương (16/16 phái >= 12, 286/286 đo Wilson 95%)."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_wiki.strata12 import IMAGE_SCHEMA_TYPES, render_image_schema_svg
from engine.yi_wiki.strata12_packs import get_merged_monographs
from engine.yi_wiki.strata12_ratchet import (
    EXTRA_PACK_MONOGRAPH_SCHOOLS,
    SCHOOL_PROJECTION_REGISTRY,
    audit_strata12_packs,
)

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_FORBIDDEN_DEV_TOKENS = ("t_now", "Iron Rule", "Zero-Storage", "PUBLIC-DOMAIN", "ADR-", "PII", "sxtwl")

_PACK_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine"
    / "yi_wiki"
    / "packs"
    / "pack_trach_nhat_hiep_ky_mo_rong.json"
)
_BASE_RATE_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine"
    / "yi_wiki"
    / "base_rate_empirical.json"
)
_EXPECTED_SLUGS = (
    "trach-nhat-tue-duc-va-tue-duc-hop",
    "trach-nhat-thien-y-nguyet-thien-hy",
    "trach-nhat-tieu-hao-nguyet-be-xung",
    "trach-nhat-quan-phu-bach-ho-tam-hop",
    "trach-nhat-khai-be-sinh-tang-doi-luu",
    "trach-nhat-kien-pha-cuc-tri-hai-chieu",
)


def test_pack_trach_nhat_6_new_monographs_schema_and_clean_prose():
    assert _PACK_PATH.is_file()
    doc = json.loads(_PACK_PATH.read_text(encoding="utf-8"))
    monographs = doc.get("monographs") or []
    assert [m["slug"] for m in monographs] == list(_EXPECTED_SLUGS)

    unique_lex_pairs: set[tuple[str, str]] = set()
    for mono in monographs:
        assert mono["school"] == "trach_nhat"
        assert mono["kind"] == "PRINCIPLE"
        assert mono["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert mono["source_quote_zh"]
        assert mono["cts_urn"].startswith("urn:yi:wikisource:hiep-ky-bien-phuong-thu:")
        claims = {c["claim_type"]: c for c in mono["discourse_claims"]}
        assert {"EVIDENCE", "CLAIM", "CONTEXT", "COUNTER", "REVERSAL_BOUNDARY"} <= set(claims)
        assert mono["image_schema"]["schema_type"] in IMAGE_SCHEMA_TYPES
        svg = render_image_schema_svg(mono["image_schema"])
        assert svg.startswith("<svg ")

        assert len(mono["lexicon_4col"]) >= 6
        for lx in mono["lexicon_4col"]:
            assert lx["han_co"] and lx["han_thuong"]
            assert lx["viet_han_viet"] and not _CJK_RE.search(lx["viet_han_viet"]), lx
            assert lx["viet_giai_nghia"] and not _CJK_RE.search(lx["viet_giai_nghia"]), lx
            unique_lex_pairs.add((lx["han_co"], lx["viet_han_viet"]))

        prose_chunks = [
            mono.get("title_vi", ""),
            mono.get("summary_vi", ""),
            mono.get("source_note_vi", ""),
            mono.get("epistemic_stop_boundary_vi", ""),
        ] + [c.get("statement_vi", "") for c in mono["discourse_claims"]]
        joined = "\n".join(prose_chunks)
        assert not _CAMPBELL_RE.search(joined), mono["slug"]
        for bad in _FORBIDDEN_DEV_TOKENS:
            assert bad not in joined, f"{mono['slug']} leaked dev token {bad}"

    assert len(unique_lex_pairs) >= 36


def test_all_16_schools_reach_at_least_12_diamond_monographs_and_286_measured():
    monos = get_merged_monographs()
    counts = Counter(m["school"] for m in monos)
    all_schools = set(SCHOOL_PROJECTION_REGISTRY) | set(EXTRA_PACK_MONOGRAPH_SCHOOLS)
    assert len(all_schools) == 16
    assert counts["trach_nhat"] == 12
    for school in sorted(all_schools):
        assert counts[school] >= 12, f"Phái {school} mới có {counts[school]} < 12 chuyên khảo"

    rat = audit_strata12_packs()
    assert rat["ok"] is True
    total = rat["monographs_total"]
    assert total >= 286
    assert rat["diamond_monographs_count"] == total
    assert rat["grounded_schools_count"] == 12

    br = json.loads(_BASE_RATE_PATH.read_text(encoding="utf-8"))
    summary = br["summary"]
    assert summary["total_monographs"] == total
    assert summary["fail_closed_monographs"] == 0
    assert summary["by_band"].get("chua_do", -1) == 0

    rows_by_slug = br["monographs"]
    for slug in _EXPECTED_SLUGS:
        row = rows_by_slug[slug]
        assert row["school"] == "trach_nhat"
        assert row["sample_size"] == 365
        assert row["band"] in {"hiem", "thuong_gap", "pho_bien_nen"}
        assert row["wilson95_low_pct"] < row["base_rate_pct"] < row["wilson95_high_pct"]

    client = TestClient(app)
    resp = client.get("/api/wiki-12-tang/overview")
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["monographs"]) == total
    assert body["metrics"]["diamond_monographs_count"] == total
