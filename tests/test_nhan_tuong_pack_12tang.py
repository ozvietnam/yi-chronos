# -*- coding: utf-8 -*-
"""Kiểm thử gói 12 tầng Nhân Tướng Học, 2 bộ sách phục dựng và 4 sơ đồ giải phẫu SVG."""
from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

from engine.yi_wiki.strata12_packs import get_merged_monographs, load_diamond_packs
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_hoc.json"
SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"
BOOKS_ROOT = ROOT / "data" / "restored_books"
FORBIDDEN_PURPLE = ("#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd")


def test_pack_nhan_tuong_12_tang_va_khong_trung_khoa():
    data = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    monos = data["monographs"]
    cards = data["rule_cards"]
    assert data["pack_id"] == "pack_nhan_tuong_hoc"
    assert len(monos) == 19
    assert len(cards) == 19

    my_slugs = {m["slug"] for m in monos}
    my_cards = {c["card_id"] for c in cards}
    assert len(my_slugs) == 19 and len(my_cards) == 19

    # Không để trùng câu đảo chiều hay câu lý giải gốc giữa các thẻ điển tịch
    revs = [c["reversed_statement_vi"] for c in cards if c.get("reversed_statement_vi")]
    assert len(revs) == len(set(revs)), "Còn câu đảo chiều trùng lặp giữa các thẻ Nhân Tướng"
    whys = [c["why_root_vi"] for c in cards if c.get("why_root_vi")]
    assert len(whys) == len(set(whys)), "Còn câu why_root_vi trùng lặp giữa các thẻ Nhân Tướng"

    for pack in load_diamond_packs():
        if pack["_source_file"] == PACK_PATH.name:
            continue
        assert not (my_slugs & {m["slug"] for m in pack.get("monographs", [])})
        assert not (my_cards & {c["card_id"] for c in pack.get("rule_cards", [])})

    for m in monos:
        assert m["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert m["primary_source_url"].startswith("https://")
        blob = json.dumps(m, ensure_ascii=False)
        assert "Hình < Khí < Thần < Tâm" in blob
        assert "PII" in blob or "sinh trắc" in blob
        for field in ("title_vi", "summary_vi", "epistemic_stop_boundary_vi"):
            val = str(m.get(field) or "")
            for bad in ("t_now", "Iron Rule", "Zero-Storage", "PII", "ADR-"):
                assert bad not in val, f"{m['slug']}.{field} còn lọt {bad!r}"

    # Quét đệ quy mọi trường văn bản hiển thị của cả gói (trừ khóa cấu trúc/URN/giấy phép SPDX)
    skip_keys = {
        "source_license_spdx", "primary_source_url", "cts_urn", "source_urn",
        "slug", "card_id", "claim_id", "from_claim_id", "to_claim_id",
        "monograph_slug", "pack_id", "work_package_id", "axis_id",
        "root_principle_id", "root_relation", "school", "kind", "epistemic_tier",
        "khi_vector", "relation", "operator", "rhetoric_operators", "schema_type",
        "field", "op", "status", "id", "claim_type", "when_ast", "unless_reversal_ast",
    }

    def _walk_prose(obj, key=None, path="$"):
        if key in skip_keys:
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                _walk_prose(v, k, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, x in enumerate(obj):
                _walk_prose(x, key, f"{path}[{i}]")
        elif isinstance(obj, str):
            for bad in ("t_now", "Iron Rule", "Zero-Storage", "PII", "ADR-", "PUBLIC-DOMAIN", "TIER_"):
                assert bad not in obj, f"{path} còn lọt {bad!r}: {obj[:80]!r}"
            import re as _re
            m_snake = _re.search(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b", obj)
            assert not m_snake, f"{path} còn lọt snake_case {m_snake.group(0)!r}: {obj[:80]!r}"

    _walk_prose(data)


def test_hai_bo_sach_phuc_dung_day_du():
    import re as _re

    skip_keys = {
        "source_license_spdx", "primary_source_url", "cts_urn", "source_urn",
        "slug", "card_id", "claim_id", "from_claim_id", "to_claim_id",
        "monograph_slug", "pack_id", "school", "kind", "epistemic_tier",
        "khi_vector", "relation", "operator", "rhetoric_operators", "schema_type",
        "field", "op", "status", "id", "claim_type", "book_id", "schema",
    }
    bad_re = _re.compile(r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-|PUBLIC-DOMAIN|CITATION-ONLY|TIER_|card-nt-")
    snake_re = _re.compile(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b")

    def _walk(obj, key=None, path="$"):
        if key in skip_keys:
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                _walk(v, k, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, x in enumerate(obj):
                _walk(x, key, f"{path}[{i}]")
        elif isinstance(obj, str):
            assert not bad_re.search(obj), f"{path} còn lọt mã cấm: {obj[:80]!r}"
            assert not snake_re.search(obj), f"{path} còn lọt snake_case: {obj[:80]!r}"

    for folder in (
        "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
        "nhan-tuong-tay-phuong-cheiro-galton",
        "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu",
        "nhan-tuong-ma-y-toan-bien-thai-thanh",
    ):
        bdir = BOOKS_ROOT / folder
        manifest = json.loads((bdir / "manifest.json").read_text(encoding="utf-8"))
        idx = json.loads((bdir / "index_12_tang.json").read_text(encoding="utf-8"))
        md = (bdir / "content.md").read_text(encoding="utf-8")
        assert manifest["public_domain"] is True
        assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert len(manifest["sources_http_200"]) >= 2
        assert len(idx["monographs"]) >= 2
        assert "Hình < Khí < Thần < Tâm" in md
        _walk(idx, path=folder)


def test_bon_svg_giai_phau_hop_le_va_sach_tim_ai():
    expected = (
        "tam-dinh-ngu-quan.svg",
        "long-ban-tay-cheiro.svg",
        "ba-ho-van-tay-galton.svg",
        "thap-hinh-khi-than-tam.svg",
    )
    for name in expected:
        raw = (SVG_DIR / name).read_text(encoding="utf-8")
        root = ET.fromstring(raw)
        assert root.tag.endswith("svg")
        low = raw.lower()
        for bad in FORBIDDEN_PURPLE:
            assert bad not in low, f"{name} dính màu tím cấm {bad}"
        for bad_tok in ("t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "PUBLIC-DOMAIN"):
            assert bad_tok not in raw, f"{name} còn lọt mã máy {bad_tok!r}"


def test_strata12_ratchet_strict_dat_voi_goi_moi():
    monos = get_merged_monographs()
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["diamond_monographs_count"] == len(monos)
    assert report["monographs_total"] >= 147
    assert report["published_cards_count"] >= 209
    assert report["grounded_schools_count"] == 12
