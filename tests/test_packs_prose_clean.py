# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy: phần văn đọc khách của 4 gói JSON đã sạch thuật ngữ nội bộ, mã PR, đợt biên soạn và thuật ngữ học máy."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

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
        "why_root_vi",
        "reversed_statement_vi",
        "primary_statement_vi",
        "viet_giai_nghia",
    }
)
FORBIDDEN_PROSE_RE = re.compile(
    r"PR\s*#\d+|\bĐợt\s+\d+|\byi-bat-tu\b|so-lieu-dot-|\bpytest\b|EXIT=0"
    r"|\b(?:compatibility|hop_hon|kao_khac)\.py\b|\btabular_verses\b"
    r"|\b(?:AUROC|Bonferroni|SE0|Barnum|Forer|Jaccard|overfitting|holdout)\b",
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
        m = FORBIDDEN_PROSE_RE.search(text)
        if m:
            violations.append(f"{field_path}: {m.group(0)!r}")
    assert violations == [], f"{pack_name} còn sót thuật ngữ nội bộ/ML: {violations}"


def test_tu_vi_tet_keeps_slug_id_and_uses_plain_vietnamese_phrase() -> None:
    data = json.loads((PACKS_DIR / "pack_tu_vi_tet_ast.json").read_text(encoding="utf-8"))
    slugs = {m["slug"] for m in data["monographs"]}
    assert "tu-vi-tet-luu-nguyet-jaccard-chong-barnum" in slugs
    mono = next(m for m in data["monographs"] if m["slug"] == "tu-vi-tet-luu-nguyet-jaccard-chong-barnum")
    assert "mức trùng lặp từ vựng" in mono["title_vi"].lower()
    assert "mức trùng lặp từ vựng" in mono["summary_vi"].lower()
