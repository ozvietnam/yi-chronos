# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy: phần văn đọc khách của 4 gói JSON đã sạch thuật ngữ nội bộ, mã PR, đợt biên soạn và thuật ngữ học máy."""
from __future__ import annotations

import html
import json
import re
from pathlib import Path

import pytest

from engine.yi_wiki.strata12 import render_image_schema_svg

PACKS_DIR = Path(__file__).resolve().parents[1] / "engine" / "yi_wiki" / "packs"
TARGET_PACKS = (
    "pack_bat_tu.json",
    "pack_tam_thuc_thiet_ban_than_so.json",
    "pack_menh_so_chu_ky.json",
    "pack_tu_vi_tet_ast.json",
)
PROSE_FIELDS = frozenset(
    {
        "title_vi",
        "summary_vi",
        "source_note_vi",
        "authors_vi",
        "foundational_axioms_vi",
        "polemical_target_vi",
        "modern_meaning_vi",
        "epistemic_stop_boundary_vi",
        "statement_vi",
        "source_image_vi",
        "label_vi",
        "ancient",
        "modern",
        "why_root_vi",
        "reversed_statement_vi",
        "primary_statement_vi",
        "viet_giai_nghia",
        "rationale_vi",
        "role",
        "implicit_premise_vi",
    }
)
FORBIDDEN_PROSE_RE = re.compile(
    r"PR\s*#\d+|\bĐợt\s+\d+|\byi-bat-tu\b|so-lieu-dot-|\bpytest\b|EXIT=0"
    r"|\b(?:compatibility|hop_hon|kao_khac|nam_que)\.py\b|\btabular_verses\b"
    r"|\b(?:AUROC|Bonferroni|SE0|Barnum|Forer|Jaccard|overfitting|holdout)\b",
    re.IGNORECASE,
)
# Rào chặt hơn riêng cho các chuyên khảo đã chạm trong PR này
TOUCHED_MONOS: dict[str, tuple[str, ...]] = {
    "pack_bat_tu.json": ("bat-tu-thuc-chung-tn1-tn11",),
    "pack_tam_thuc_thiet_ban_than_so.json": (
        "thiet-ban-ba-cua-luc-than-va-gia-dinh",
        "than-so-chu-ky-9-nam-va-ty-le-nen",
    ),
    "pack_menh_so_chu_ky.json": (
        "thiet-ban-khao-khac-phuc-than-60-hoa-giap",
        "hoang-cuc-nguyen-hoi-van-the-129600",
        "ha-lac-tu-que-bat-kha-thi-va-384-hao",
    ),
    "pack_tu_vi_tet_ast.json": ("tu-vi-tet-luu-nguyet-jaccard-chong-barnum",),
}
TOUCHED_EXTRA_FORBIDDEN_RE = re.compile(
    r"\bADR-0002\b|\bTN1[–-]TN11\b|\byi-chronos\b|\bnam_que\.py\b|\boverfitting\b",
    re.IGNORECASE,
)
SECRET_OR_PATH_RE = re.compile(r"/Users/|192\.168\.\d+\.\d+|\bCEO\b")


def _iter_prose_values(obj: object, path: str = ""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            child = f"{path}.{k}" if path else k
            if isinstance(v, str) and k in PROSE_FIELDS:
                yield child, v
            elif isinstance(v, (dict, list)):
                yield from _iter_prose_values(v, child)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            if isinstance(item, (dict, list)):
                yield from _iter_prose_values(item, f"{path}[{idx}]")


@pytest.mark.parametrize("pack_name", TARGET_PACKS)
def test_target_pack_prose_clean_of_dev_and_ml_jargon(pack_name: str) -> None:
    raw = (PACKS_DIR / pack_name).read_text(encoding="utf-8")
    assert not SECRET_OR_PATH_RE.search(raw), f"Rò đường dẫn/IP/CEO trong {pack_name}"
    data = json.loads(raw)
    violations: list[str] = []
    for field_path, text in _iter_prose_values(data):
        if field_path.endswith(".rationale_vi") and "tu-vi-tet-luu-nguyet-jaccard-chong-barnum" in text:
            continue
        m = FORBIDDEN_PROSE_RE.search(text)
        if m:
            violations.append(f"{field_path}: {m.group(0)!r}")
    assert violations == [], f"{pack_name} còn sót thuật ngữ nội bộ/ML: {violations}"


@pytest.mark.parametrize(("pack_name", "slugs"), tuple(TOUCHED_MONOS.items()))
def test_touched_monographs_clean_and_svg_labels_not_truncated(pack_name: str, slugs: tuple[str, ...]) -> None:
    data = json.loads((PACKS_DIR / pack_name).read_text(encoding="utf-8"))
    by_slug = {m["slug"]: m for m in data["monographs"]}
    for slug in slugs:
        assert slug in by_slug, f"Thiếu slug {slug} trong {pack_name}"
        mono = by_slug[slug]
        for field_path, text in _iter_prose_values(mono, slug):
            if field_path.endswith(".rationale_vi") and "tu-vi-tet-luu-nguyet-jaccard-chong-barnum" in text:
                continue
            m = TOUCHED_EXTRA_FORBIDDEN_RE.search(text)
            assert m is None, f"{pack_name}:{field_path} còn sót {m.group(0)!r}"

        schema = mono.get("image_schema") or {}
        if schema:
            svg = render_image_schema_svg(schema)
            for idx, node in enumerate(schema.get("nodes") or ()):
                label = str(node.get("label_vi") or "")
                role = str(node.get("role") or "")
                assert len(label) <= 18, f"{pack_name}:{slug}.nodes[{idx}].label_vi dài {len(label)} > 18: {label!r}"
                assert len(role) <= 20, f"{pack_name}:{slug}.nodes[{idx}].role dài {len(role)} > 20: {role!r}"
                assert html.escape(label, quote=True) in svg, f"SVG cắt mất nhãn {label!r} ở {slug}"
                if role:
                    assert html.escape(role, quote=True) in svg, f"SVG cắt mất role {role!r} ở {slug}"


def test_tu_vi_tet_keeps_slug_id_and_uses_plain_vietnamese_phrase() -> None:
    data = json.loads((PACKS_DIR / "pack_tu_vi_tet_ast.json").read_text(encoding="utf-8"))
    slugs = {m["slug"] for m in data["monographs"]}
    assert "tu-vi-tet-luu-nguyet-jaccard-chong-barnum" in slugs
    mono = next(m for m in data["monographs"] if m["slug"] == "tu-vi-tet-luu-nguyet-jaccard-chong-barnum")
    assert "mức trùng lặp từ vựng" in mono["title_vi"].lower()
    assert "mức trùng lặp từ vựng" in mono["summary_vi"].lower()
