# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [373-MONO-01]: sạch CEO/Đèn Đỏ/snake_code/ROOT_*/HOI_TU/0-LLM SVG trên đủ 286 chuyên khảo."""
from __future__ import annotations

import re

from api.wiki_strata12 import _clean_public_obj, _clean_public_overview_text
from engine.yi_wiki import strata12_research as R
from engine.yi_wiki.strata12_packs import get_merged_monographs, get_monograph_detail

_LEAK_RE = re.compile(
    r"(CEO|Anh Thắng|Đèn Đỏ|đèn đỏ|\bKPI\b|no positive-feedback|"
    r"tuan_khong|triet_khong|chart_facts_tq_tnow|number_pools|cuu_than_dong|bien_khac_the|"
    r"year_stem_idx|toan_thu_q3|\bROOT_[A-Z0-9_]+\b|\bHOI_TU\b|\bTHE_KHAC_DUNG\b|"
    r"CONTAINER_BOUNDARY|0-LLM SVG|W2-07|\bĐợt\s+\d+)"
)
_SKIP_KEYS = {
    "id", "slug", "card_id", "pack_id", "monograph_slug", "claim_id", "from_claim_id",
    "to_claim_id", "edge_id", "rule_id", "source_rule_id", "root_principle_id",
    "root_relation", "cts_urn", "source_urn", "relation", "claim_type", "operator",
    "node_type", "kind", "epistemic_tier", "school", "field",
}


def _collect_leaks(obj, path: str = "") -> list[str]:
    found: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in _SKIP_KEYS:
                continue
            found.extend(_collect_leaks(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            found.extend(_collect_leaks(v, f"{path}[{i}]"))
    elif isinstance(obj, str):
        for m in _LEAK_RE.findall(obj):
            found.append(f"{path}:{m}")
    return found


def test_all_286_monographs_clean_373() -> None:
    leaks: list[str] = []
    for meta in get_merged_monographs():
        slug = meta.get("slug")
        if not slug:
            continue
        detail = get_monograph_detail(slug)
        assert detail is not None
        cleaned = _clean_public_obj(detail)
        for item in _collect_leaks(cleaned, slug):
            leaks.append(item)
    assert leaks == [], f"Còn rò [373-MONO-01]: {leaks[:15]}"


def test_monograph_html_svg_and_author_clean_373() -> None:
    for slug in (
        "tu-vi-khong-vong-hai-chieu-tuan-triet",
        "tu-vi-am-chat-tu-than-doi-chieu-van",
        "dln-bat-chuyen-cu-trung-noi-tai",
    ):
        mono = _clean_public_obj(get_monograph_detail(slug))
        html = R._build_monograph_html(mono, R._build_debate_graph_from_mono(mono))
        for bad in ("CEO", "Anh Thắng", "Đèn Đỏ", "tuan_khong", "triet_khong", "W2-07", "CONTAINER_BOUNDARY", "0-LLM SVG", "hiệu chỉnh hiệu chỉnh"):
            assert bad not in html, f"{slug} còn rò {bad!r}"
        if slug == "tu-vi-am-chat-tu-than-doi-chieu-van":
            assert "sau hiệu chỉnh đa kiểm định &lt; 0.01" in html


def test_raw_monograph_html_cleans_svg_directly_373() -> None:
    raw = get_monograph_detail("tu-vi-khong-vong-hai-chieu-tuan-triet")
    assert raw is not None
    html = R._build_monograph_html(raw, R._build_debate_graph_from_mono(raw))
    assert "CONTAINER_BOUNDARY" not in html
    assert "0-LLM SVG" not in html


def test_word_boundary_no_substring_collision_373() -> None:
    assert _clean_public_overview_text("TRANG_HOI_TU") == "TRANG_HOI_TU"
    assert _clean_public_overview_text("HOI_TU_STATE") == "HOI_TU_STATE"
    assert _clean_public_overview_text("MY_ROOT_CYCLE") == "MY_ROOT_CYCLE"
    assert _clean_public_overview_text("CONTAINER_BOUNDARY_BOX") == "CONTAINER_BOUNDARY_BOX"
    assert _clean_public_overview_text("W2-070") == "W2-070"
    assert _clean_public_overview_text("0-LLM SVGX") == "0-LLM SVGX"
    assert _clean_public_overview_text("đèn đỏ giao thông") == "đèn đỏ giao thông"
    assert _clean_public_overview_text("ROOT_CYCLE") == "chu kỳ"
    assert _clean_public_overview_text("HOI_TU") == "hội tụ"
    assert _clean_public_overview_text("CONTAINER_BOUNDARY") == "ranh giới"
    assert _clean_public_overview_text("W2-07") == "khảo sát lịch sử"
    assert _clean_public_overview_text("0-LLM SVG") == "sơ đồ tự động"
    assert _clean_public_overview_text("nhóm Đèn Đỏ") == "nhóm câu cần rà soát"
