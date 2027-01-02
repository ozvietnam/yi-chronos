# -*- coding: utf-8 -*-
"""Kiểm thử gói 20 thẻ AST tự soi Nhân Tướng (Trạm 3 Vân Tay & Trạm 4 Thanh Âm)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.yi_wiki.strata12 import (
    _eval_ast,
    evaluate_rule_ast,
    is_commercial_clean_license,
    route_progressive_reading,
)
from engine.yi_wiki.strata12_packs import load_all_published_cards, load_diamond_packs
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_tu_soi_van_thanh_ast.json"
LEGACY_PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_hoc.json"

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
_SNAKE_RE = re.compile(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b")
_FORBIDDEN_DISPLAY_RE = re.compile(
    r"t_now|t_0|t_query|Iron Rule|Zero-Storage|\bPII\b|ADR-|PUBLIC-DOMAIN|CITATION-ONLY|TIER_"
    r"|card-nt-|\bFACS\b|\bCheirognomy\b|\bCheiromancy\b|\bArch\b|\bLoop\b|\bWhorl\b"
    r"|A/L/W|Poincar[eé]|\bvoiceprint\b|PR\s*#\d+|\bĐợt\s+\d+|\bpytest\b|EXIT=0"
    r"|\.py\b|\.json\b|engine/|scripts/|\bHAS_KEY\b"
    r"|\b(?:AUROC|Bonferroni|SE0|Barnum|Forer|Jaccard|overfitting|holdout)\b"
    r"|/Users/|192\.168\.\d+\.\d+|\bCEO\b",
    re.IGNORECASE,
)
_DETERMINISTIC_RE = re.compile(
    r"chắc chắn giàu|chắc chắn nghèo|yểu thọ|định sẵn số phận|số giàu sang|số nghèo hèn|tướng bần tiện|tướng sát phu",
    re.IGNORECASE,
)
_ALLOWED_URN_PREFIXES = (
    "urn:yi:gutenberg:36979:",
    "urn:yi:wikisource:bang-giam:rev2604930:",
    "urn:yi:wikisource:le-ky-nhac-ky:oldid11117417:",
    "urn:yi:wikisource:quan-tu-noi-nghiep:oldid2326052:",
    "urn:yi:wikisource:tuan-tu-tu-than:oldid1761058:",
    "urn:yi:archive:minordialoguesto00seneuoft:",
    "urn:yi:archive:elementsofexperi00scriuoft:",
)
_SKIP_KEYS = frozenset(
    {
        "source_license_spdx",
        "cts_urn",
        "card_id",
        "monograph_slug",
        "pack_id",
        "work_package_id",
        "axis_id",
        "root_principle_id",
        "root_relation",
        "school",
        "epistemic_tier",
        "khi_vector",
        "status",
        "id",
        "when_ast",
        "unless_reversal_ast",
        "facts",
        "replaces_legacy_atom_ids",
    }
)


def _walk_prose(obj: object, key: str | None = None, path: str = "$"):
    if key in _SKIP_KEYS:
        return
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_prose(v, k, f"{path}.{k}")
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            yield from _walk_prose(item, key, f"{path}[{idx}]")
    elif isinstance(obj, str):
        yield path, obj


def test_pack_van_thanh_20_the_duy_nhat_va_dung_nguon() -> None:
    data = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    legacy = json.loads(LEGACY_PACK_PATH.read_text(encoding="utf-8"))
    legacy_slugs = {m["slug"] for m in legacy["monographs"]}

    assert data["pack_id"] == "pack_nhan_tuong_tu_soi_van_thanh_ast"
    assert data["schema_version"] == "1.0.0"
    assert data["monographs"] == []

    cards = data["rule_cards"]
    assert len(cards) == 20

    van_cards = [c for c in cards if c["card_id"].startswith("card-nt-ts-van-")]
    thanh_cards = [c for c in cards if c["card_id"].startswith("card-nt-ts-thanh-")]
    assert len(van_cards) == 10
    assert len(thanh_cards) == 10

    # Duy nhất card_id và 20/20 văn bản không trùng boilerplate
    assert len({c["card_id"] for c in cards}) == 20
    assert len({c["primary_statement_vi"].strip() for c in cards}) == 20
    assert len({c["reversed_statement_vi"].strip() for c in cards}) == 20
    assert len({c["why_root_vi"].strip() for c in cards}) == 20

    # Không đụng/trùng card_id với bất kỳ gói nào khác trong thư mục packs
    for pack in load_diamond_packs():
        if pack["_source_file"] == PACK_PATH.name:
            continue
        other_ids = {c["card_id"] for c in pack.get("rule_cards", [])}
        assert not ({c["card_id"] for c in cards} & other_ids)

    # Kiểm nguồn công cộng, liên kết chuyên khảo thật và sự có mặt của bộ nạp chung
    loaded_ids = {c["card_id"] for c in load_all_published_cards(school="nhan_tuong_hoc")}
    for card in cards:
        assert card["school"] == "nhan_tuong_hoc"
        assert card["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert is_commercial_clean_license(card["source_license_spdx"])
        assert card["exact_span_verified"] is True
        assert card["status"] == "published"
        assert card["monograph_slug"] in legacy_slugs
        assert any(card["cts_urn"].startswith(pref) for pref in _ALLOWED_URN_PREFIXES), card["cts_urn"]
        assert card["card_id"] in loaded_ids


def test_pack_van_thanh_noi_dung_sach_va_phi_dinh_menh() -> None:
    data = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    for path, text in _walk_prose(data):
        m_forb = _FORBIDDEN_DISPLAY_RE.search(text)
        assert m_forb is None, f"{path} dính từ cấm {m_forb.group(0)!r}: {text}"
        m_snake = _SNAKE_RE.search(text)
        assert m_snake is None, f"{path} dính snake_case {m_snake.group(0)!r}: {text}"
        assert _CJK_RE.search(text) is None, f"{path} còn chữ Hán thô: {text}"
        m_det = _DETERMINISTIC_RE.search(text)
        assert m_det is None, f"{path} dính câu định mệnh {m_det.group(0)!r}: {text}"

    # Kiểm các mốc tri thức bắt buộc của Trạm 3 (Galton 1892) & Trạm 4 (Băng Giám, Nhạc Ký, Quản Tử, Tuân Tử, Seneca)
    all_text = "\n".join(text for _, text in _walk_prose(data))
    for marker in (
        "5.000",
        "6,5%",
        "67,5%",
        "26,0%",
        "Hình < Khí < Thần < Tâm",
        "4–4–6",
        "Băng Giám",
        "Nhạc Ký",
        "Quản Tử",
        "Tuân Tử",
        "Seneca",
        "không lưu",
    ):
        assert marker in all_text, f"Thiếu mốc nội dung bắt buộc: {marker!r}"


def test_pack_van_thanh_ast_thuan_va_dao_chieu_cung_chan_ro() -> None:
    data = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    cards = data["rule_cards"]

    for card in cards:
        cid = card["card_id"]
        # Không tự kích hoạt sai khi thiếu cờ kênh vân tay / thanh âm
        assert evaluate_rule_ast(card["when_ast"], {"school_active": True}) is False, cid

        scenarios = card["demo_scenarios"]
        assert len(scenarios) == 2, cid
        seen_reversed: set[bool] = set()
        for sc in scenarios:
            facts = sc["facts"]
            assert _eval_ast(card["when_ast"], facts) is True, (cid, sc["id"])
            rev_val = _eval_ast(card["unless_reversal_ast"], facts)
            assert isinstance(rev_val, bool), (cid, sc["id"])
            assert rev_val is bool(sc["expect_reversed"]), (cid, sc["id"])

            routed = route_progressive_reading("nhan_tuong_hoc", facts, [card], is_paid_reading=True)
            assert routed["tier"] == "TIER_1_12STRATA", (cid, sc["id"])
            hit = routed["tier1_cards"][0]
            assert hit["is_reversed"] is bool(sc["expect_reversed"]), (cid, sc["id"])
            expected_stmt = card["reversed_statement_vi"] if hit["is_reversed"] else card["primary_statement_vi"]
            assert hit["active_statement_vi"] == expected_stmt, (cid, sc["id"])
            seen_reversed.add(hit["is_reversed"])

        assert seen_reversed == {False, True}, f"{cid} chưa phủ đủ cả hai nhánh thuận và đảo chiều"


def test_strata12_ratchet_xanh_khi_them_goi_van_thanh() -> None:
    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["published_cards_count"] >= 229
    assert report["grounded_schools_count"] == 12
