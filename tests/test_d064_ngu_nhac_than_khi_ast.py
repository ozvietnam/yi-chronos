# -*- coding: utf-8 -*-
"""Kiểm thử gói 12 thẻ AST cổ thư Ngũ Nhạc đa góc & Thần khí động (Ma Y Thần Tướng · Băng Giám)."""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from api.nhan_tuong_routes import router as nhan_tuong_router
from engine.nhan_tuong import NhanTuongRequest, phan_tich_nhan_tuong
from engine.nhan_tuong.cross_ref import evaluate_strata12_cards
from engine.nhan_tuong.schemas import DemeanorInput, FaceInput, MultiAngleScanInput
from engine.yi_wiki.strata12 import evaluate_rule_ast, init_strata12_schema
from engine.yi_wiki.strata12_packs import (
    get_merged_monographs,
    load_all_published_cards,
    sync_all_to_sqlite,
)
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_da_goc_than_khi_ast.json"
_VERIFIED_HOSTS = (
    "https://zh.wikisource.org/",
    "https://github.com/youngzs/xuanxue/",
)
_FORBIDDEN_PROSE_RE = re.compile(
    r"\bt_now\b|\bt_0\b|Iron Rule|Zero-Storage|\bPII\b|ADR-|PUBLIC-DOMAIN|TIER_|"
    r"\bFACS\b|Cheirognomy|Cheiromancy|Wikimedia|card-nt-|\*|\.(?:py|json|md)\b",
    re.IGNORECASE,
)
_DOOM_RE = re.compile(
    r"đoản thọ|chết sớm|mệnh yểu|nghèo suốt đời|khổ cả đời|chắc chắn phá sản|vô phương cứu chữa|bất trị",
    re.IGNORECASE,
)
_SNAKE_RE = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+){1,}\b")


def _norm_zh(text: str) -> str:
    return re.sub(r"[\s>`]+", "", text or "")


def _make_client() -> TestClient:
    app = FastAPI()
    app.include_router(nhan_tuong_router)
    return TestClient(app)


def test_pack_da_goc_than_khi_12_the_va_nguon_co_thu_chuan():
    assert PACK_PATH.is_file()
    data = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    assert data["pack_id"] == "pack_nhan_tuong_da_goc_than_khi_ast"
    assert data["axis_id"] == "TRUC_3_HIEN_TRUONG_TNOW"
    assert data["monographs"] == []

    cards = data["rule_cards"]
    assert len(cards) == 12
    nhac_cards = [c for c in cards if c["card_id"].startswith("card-nt-dg-nhac-")]
    than_cards = [c for c in cards if c["card_id"].startswith("card-nt-dg-than-")]
    assert len(nhac_cards) == 6
    assert len(than_cards) == 6
    assert len({c["card_id"] for c in cards}) == 12
    assert len({c["primary_statement_vi"].strip() for c in cards}) == 12
    assert len({c["reversed_statement_vi"].strip() for c in cards}) == 12
    assert len({c["why_root_vi"].strip() for c in cards}) == 12

    known_slugs = {m["slug"] for m in get_merged_monographs()}
    my_norm = _norm_zh((ROOT / "data/restored_books/nhan-tuong-ma-y-toan-bien-thai-thanh/content.md").read_text(encoding="utf-8"))
    bg_norm = _norm_zh((ROOT / "data/restored_books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/content.md").read_text(encoding="utf-8"))

    other_quotes: set[str] = set()
    other_ids: set[str] = set()
    for p in PACK_PATH.parent.glob("*.json"):
        if p == PACK_PATH:
            continue
        other = json.loads(p.read_text(encoding="utf-8"))
        for oc in other.get("rule_cards") or ():
            other_ids.add(oc["card_id"])
            oq = _norm_zh(oc.get("source_quote_zh") or "")
            if oq:
                other_quotes.add(oq)

    seen_quotes: set[str] = set()
    for card in cards:
        cid = card["card_id"]
        assert cid not in other_ids
        assert card["monograph_slug"] in known_slugs, cid
        assert card["school"] == "nhan_tuong_hoc"
        assert card["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert card["exact_span_verified"] is True
        assert card["status"] == "published"
        assert card["primary_source_url"].startswith(_VERIFIED_HOSTS), (cid, card["primary_source_url"])

        qn = _norm_zh(card["source_quote_zh"])
        assert len(qn) >= 12 and qn not in seen_quotes and qn not in other_quotes, cid
        seen_quotes.add(qn)
        assert (qn in my_norm) or (qn in bg_norm), f"Trích Hán văn không khớp bản gốc PD: {cid}"

        assert "Hình < Khí < Thần < Tâm" in cards[0]["primary_statement_vi"]
        for field in ("primary_statement_vi", "reversed_statement_vi", "why_root_vi"):
            val = card[field]
            assert _FORBIDDEN_PROSE_RE.search(val) is None, (cid, field, val)
            assert _DOOM_RE.search(val) is None, (cid, field, val)
            assert _SNAKE_RE.search(val) is None, (cid, field, val)

        assert evaluate_rule_ast(card["when_ast"], {"school_active": True}) is False, cid

        scenarios = card.get("demo_scenarios") or []
        assert len(scenarios) >= 2, cid
        seen_rev = set()
        for sc in scenarios:
            lbl = sc["label_vi"]
            assert _FORBIDDEN_PROSE_RE.search(lbl) is None, (cid, lbl)
            assert _DOOM_RE.search(lbl) is None, (cid, lbl)
            assert _SNAKE_RE.search(lbl) is None, (cid, lbl)
            assert evaluate_rule_ast(card["when_ast"], sc["facts"]) is True, (cid, sc["id"])
            rev = evaluate_rule_ast(card["unless_reversal_ast"], sc["facts"])
            assert rev is bool(sc["expect_reversed"]), (cid, sc["id"])
            seen_rev.add(rev)
        assert seen_rev == {False, True}, cid

    published_ids = {c["card_id"] for c in load_all_published_cards(school="nhan_tuong_hoc")}
    assert {c["card_id"] for c in cards} <= published_ids

    report = audit_strata12_packs()
    assert report["ok"] is True, report["violations"]
    assert report["grounded_schools_count"] == 12

    conn = sqlite3.connect(":memory:")
    try:
        init_strata12_schema(conn)
        counts = sync_all_to_sqlite(conn, now=1767300000)
        assert counts["rule_cards"] >= 241
        found = conn.execute(
            "SELECT COUNT(*) FROM compiled_rule_cards WHERE card_id LIKE 'card-nt-dg-%'"
        ).fetchone()[0]
        assert found == 12
    finally:
        conn.close()


def test_phan_tich_nhan_tuong_da_goc_va_dao_chieu_thuc_chien():
    # 1. Mặc định không quét đa góc không kích hoạt thẻ đa góc
    assert not any(c["card_id"].startswith("card-nt-dg-") for c in evaluate_strata12_cards({}))
    rep_plain = phan_tich_nhan_tuong(NhanTuongRequest())
    assert rep_plain.channels["face"]["multi_angle"] is None

    # 2. Quét đủ 4 góc (chuẩn camelCase giống FaceIdGuidedScanner) trong điều kiện ánh sáng sạch
    client = _make_client()
    payload_clean = {
        "face": {
            "mode": "client_geometry",
            "camera_distance_cm": 65,
            "tu_the_vung": True,
            "multi_angle": {
                "anglesCompleted": 4,
                "skippedAngles": [],
                "yawLeft": -0.20,
                "yawRight": 0.22,
                "pitchUp": 0.12,
                "symmetryScore": 85,
                "sharpnessAvg": 650.0,
                "brightnessAvg": 132.0,
                "zeroBytesRetained": True,
            },
        },
        "demeanor": {
            "thanh_am": "trong_vang",
            "than_mat": "dinh_tinh_sang",
            "gio_ngu_dem_qua": 7.5,
        },
    }
    resp = client.post("/api/nhan-tuong/phan-tich", json=payload_clean)
    assert resp.status_code == 200
    body = resp.json()
    ma = body["channels"]["face"]["multi_angle"]
    assert ma["angles_completed"] == 4
    assert ma["symmetry_pct"] == 85.0
    assert body["channels"]["face"]["symmetry_index"] == 0.85
    assert ma["lighting_ok"] is True
    assert ma["sharpness_ok"] is True
    assert ma["zero_bytes_retained"] is True

    dg_cards = {c["card_id"]: c for c in body["strata12_cards_matched"] if c["card_id"].startswith("card-nt-dg-")}
    assert len(dg_cards) == 12
    assert dg_cards["card-nt-dg-nhac-01"]["is_reversed"] is False
    assert dg_cards["card-nt-dg-nhac-03"]["is_reversed"] is False
    assert dg_cards["card-nt-dg-than-01"]["is_reversed"] is False
    assert dg_cards["card-nt-dg-than-04"]["is_reversed"] is False
    assert dg_cards["card-nt-dg-nhac-05"]["is_reversed"] is False
    assert all(c["title_vi"] != "Cổ tịch đối chiếu" for c in dg_cards.values())

    blob = json.dumps(body["portrait_synthesis"], ensure_ascii=False)
    assert "Ngũ Nhạc" in blob and "Nhất Động Nhất Tĩnh" in blob
    assert _FORBIDDEN_PROSE_RE.search(blob) is None
    assert _DOOM_RE.search(blob) is None

    # 3. Cận cảnh < 50 cm + thiếu sáng + bỏ qua 1 góc -> đảo chiều bảo vệ đủ 12/12 thẻ
    rep_reversed = phan_tich_nhan_tuong(
        NhanTuongRequest(
            face=FaceInput(
                mode="client_geometry",
                camera_distance_cm=28,
                thieu_ngu=True,
                multi_angle=MultiAngleScanInput(
                    angles_completed=3,
                    skipped_angles=["up"],
                    yaw_left=-0.18,
                    yaw_right=0.19,
                    pitch_up=0.02,
                    symmetry_score=0.45,
                    sharpness_avg=12.0,
                    brightness_avg=45.0,
                    zero_bytes_retained=True,
                ),
            ),
            demeanor=DemeanorInput(chi_la_thoi_thai=True, tu_the="khom_met"),
        )
    )
    by_id = {c["card_id"]: c for c in rep_reversed.strata12_cards_matched if c["card_id"].startswith("card-nt-dg-")}
    assert len(by_id) == 12
    assert rep_reversed.channels["face"]["anh_sang_kem"] is True
    for cid in (
        "card-nt-dg-nhac-01", "card-nt-dg-nhac-02", "card-nt-dg-nhac-03",
        "card-nt-dg-nhac-04", "card-nt-dg-nhac-05", "card-nt-dg-nhac-06",
        "card-nt-dg-than-01", "card-nt-dg-than-02", "card-nt-dg-than-03",
        "card-nt-dg-than-04", "card-nt-dg-than-05", "card-nt-dg-than-06",
    ):
        assert by_id[cid]["is_reversed"] is True, cid

    # 4. Các ca biên từng từng điều kiện (bỏ qua trái, bỏ qua chính diện, nhòe 12, dải 19, lệch 0.58, ngủ < 6h, thiếu sáng không truyền brightness)
    rep_skip_left = phan_tich_nhan_tuong(
        NhanTuongRequest(
            face=FaceInput(
                multi_angle=MultiAngleScanInput(
                    angles_completed=3,
                    skipped_angles=["left"],
                    yaw_right=0.20,
                    pitch_up=0.11,
                    symmetry_score=0.58,
                    sharpness_avg=19.0,
                    brightness_avg=130.0,
                )
            ),
            demeanor=DemeanorInput(gio_ngu_dem_qua=4.5),
        )
    )
    m_sl = {c["card_id"]: c for c in rep_skip_left.strata12_cards_matched if c["card_id"].startswith("card-nt-dg-")}
    assert rep_skip_left.channels["face"]["multi_angle"]["sharpness_ok"] is True
    assert m_sl["card-nt-dg-nhac-02"]["is_reversed"] is True
    assert m_sl["card-nt-dg-nhac-05"]["is_reversed"] is True
    assert m_sl["card-nt-dg-than-02"]["is_reversed"] is True
    assert m_sl["card-nt-dg-than-05"]["is_reversed"] is True
    assert "ngủ chưa đủ" in rep_skip_left.channels["face"]["multi_angle"]["than_khi_dong_summary_vi"]

    rep_skip_front = phan_tich_nhan_tuong(
        NhanTuongRequest(
            face=FaceInput(
                anh_sang_kem=True,
                multi_angle=MultiAngleScanInput(
                    angles_completed=3,
                    skipped_angles=["front"],
                    yaw_left=-0.18,
                    yaw_right=0.19,
                    pitch_up=0.12,
                    symmetry_score=0.82,
                    sharpness_avg=12.0,
                ),
            ),
        )
    )
    m_sf = {c["card_id"]: c for c in rep_skip_front.strata12_cards_matched if c["card_id"].startswith("card-nt-dg-")}
    assert m_sf["card-nt-dg-nhac-01"]["is_reversed"] is True
    assert m_sf["card-nt-dg-nhac-04"]["is_reversed"] is True
    assert m_sf["card-nt-dg-than-02"]["is_reversed"] is True
    assert m_sf["card-nt-dg-than-06"]["is_reversed"] is True


def test_multi_angle_zero_storage_validation_blocks_biometric_or_unretained_bytes():
    client = _make_client()

    r_unretained = client.post(
        "/api/nhan-tuong/phan-tich",
        json={"face": {"multi_angle": {"anglesCompleted": 4, "zeroBytesRetained": False}}},
    )
    assert r_unretained.status_code == 422

    r_bio = client.post(
        "/api/nhan-tuong/phan-tich",
        json={"face": {"multi_angle": {"anglesCompleted": 4, "landmarks": [1, 2, 3]}}},
    )
    assert r_bio.status_code == 400

    with pytest.raises(ValueError):
        MultiAngleScanInput(angles_completed=4, yaw_left=float("nan"))
    with pytest.raises(ValueError):
        MultiAngleScanInput(angles_completed=4, yaw_right=float("inf"))
    with pytest.raises(ValueError):
        MultiAngleScanInput(angles_completed=4, brightness_avg=float("-inf"))
