# -*- coding: utf-8 -*-
"""Kiểm thử Tam Thức (Đại Lục Nhâm 720/8.640 · Thái Ất 72/360), Thiết Bản & Tháp 12 Tầng."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.thiet_ban_tam_thuc_routes import router
from engine.tam_thuc import (
    audit_720_khoa,
    audit_8640_toan_khong_gian,
    audit_thai_at_360_cycle,
    cast_dai_luc_nham,
    cast_dai_luc_nham_from_datetime,
    tinh_thai_at_nien_gia,
)
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[1]


def _client() -> TestClient:
    app = FastAPI()
    app.include_router(router)
    return TestClient(app)


def test_dai_luc_nham_720_va_8640_invariants():
    r720 = audit_720_khoa("Hợi")
    assert r720["total_khoa"] == 720
    assert r720["tong_mon_distinct"] == 10
    assert sum(r720["tong_mon_counts"].values()) == 720
    assert r720["phuc_ngam_count"] == 60
    assert r720["phan_ngam_count"] == 60

    r8640 = audit_8640_toan_khong_gian()
    assert r8640["total_charts"] == 8640
    assert r8640["unique_4khoa_3truyen_patterns"] == 623
    assert r8640["quy_nhan_direction_counts"] == {"thuận": 4320, "nghịch": 4320}


def test_dai_luc_nham_from_datetime_va_bao_loi_bien():
    r = cast_dai_luc_nham_from_datetime("2026-12-29T20:00", "Asia/Ho_Chi_Minh")
    assert len(r["tu_khoa"]) == 4
    assert len(r["tam_truyen"]) == 3
    assert len(r["ban_12"]) == 12
    assert r["source"]["license_spdx"] == "PUBLIC-DOMAIN"
    assert "is_day" in r["inputs"]

    with pytest.raises(ValueError):
        cast_dai_luc_nham("Giáp", "Sửu", "Tý", "Hợi")


def test_thai_at_360_cycle_va_nam_2026():
    cyc = audit_thai_at_360_cycle(1864)
    assert cyc["total_years"] == 360
    assert cyc["distinct_cuc_72"] == 72
    assert cyc["distinct_hoa_giap_60"] == 60
    assert cyc["center_palace_5_never_visited"] is True
    assert cyc["balanced_45_years_per_palace"] is True
    assert cyc["period_72_exact"] is True
    assert cyc["period_24_exact"] is True
    assert cyc["period_360_sync_with_60_hoa_giap"] is True

    y2026 = tinh_thai_at_nien_gia(2026)
    assert y2026["can_chi_nam"] == "Bính Ngọ"
    assert y2026["tich_nien"] == 10_155_943
    assert y2026["cuc_72"] == 55
    assert y2026["thai_at"]["cung"] == 3
    assert "chỉ số đại số rút gọn" in y2026["toan_so"]["ghi_chu_phap"]
    assert "Vô Thiên / Vô Địa / Vô Nhân" in y2026["toan_so"]["ghi_chu_phap"]
    assert y2026["source"]["license_spdx"] == "PUBLIC-DOMAIN"
    assert tinh_thai_at_nien_gia(1864)["cuc_72"] == 37
    assert tinh_thai_at_nien_gia(2044)["cuc_72"] == 1


def test_standalone_api_router_endpoints():
    client = _client()
    ov = client.get("/api/tam-thuc-thiet-ban/thiet-ban/overview")
    assert ov.status_code == 200
    ov_j = ov.json()
    assert ov_j["khao_khac_frames"]["so_khac_8x12"] == 96
    assert ov_j["khao_khac_frames"]["tieu_khac_10x12"] == 120
    assert isinstance(ov_j["corpus"]["ready"], bool)
    assert isinstance(ov_j["corpus"]["tong_dieu_van"], int)
    assert "db_present" not in ov_j["corpus"]
    assert "table_present" not in ov_j["corpus"]
    assert "chi_tiet_corpus" not in ov_j["corpus"]

    # 3 route Thiết Bản trùng lặp với api/thiet_ban.py đã được gỡ bỏ
    assert client.post("/api/tam-thuc-thiet-ban/thiet-ban/kao-khac", json={"birth_datetime_local": "1984-05-10T08:00"}).status_code == 404

    dln = client.post("/api/tam-thuc-thiet-ban/dai-luc-nham/lap", json={"datetime_local": "2026-12-29T20:00"})
    assert dln.status_code == 200 and len(dln.json()["tam_truyen"]) == 3

    dln_manual = client.post(
        "/api/tam-thuc-thiet-ban/dai-luc-nham/lap",
        json={"day_stem": "Giáp", "day_branch": "Tý", "hour_branch": "Tý", "nguyet_tuong": "Hợi"},
    )
    assert dln_manual.status_code == 200

    bad_empty = client.post("/api/tam-thuc-thiet-ban/dai-luc-nham/lap", json={})
    assert bad_empty.status_code == 400
    bad_tz = client.post(
        "/api/tam-thuc-thiet-ban/dai-luc-nham/lap",
        json={"datetime_local": "2026-12-29T20:00", "timezone": "Invalid/TZ"},
    )
    assert bad_tz.status_code in (400, 422)
    bad_stem = client.post(
        "/api/tam-thuc-thiet-ban/dai-luc-nham/lap",
        json={"day_stem": "SaiCan", "day_branch": "Tý", "hour_branch": "Tý", "nguyet_tuong": "Hợi"},
    )
    assert bad_stem.status_code == 400

    bad_nt = client.get("/api/tam-thuc-thiet-ban/dai-luc-nham/720-summary?nguyet_tuong=Sai")
    assert bad_nt.status_code == 400

    ta = client.post("/api/tam-thuc-thiet-ban/thai-at/tinh", json={"year_ce": 2026})
    assert ta.status_code == 200 and ta.json()["cuc_72"] == 55
    assert "chỉ số đại số rút gọn" in ta.json()["toan_so"]["ghi_chu_phap"]

    ck = client.get("/api/tam-thuc-thiet-ban/thai-at/chu-ky?start_year=1864")
    assert ck.status_code == 200 and ck.json()["period_360_sync_with_60_hoa_giap"] is True

    # Kiểm chứng rate_limit_caller thật trên /dai-luc-nham/720-summary (limit=12/60s)
    statuses = [client.get("/api/tam-thuc-thiet-ban/dai-luc-nham/720-summary?nguyet_tuong=Hợi").status_code for _ in range(13)]
    assert statuses[-1] == 429 and 200 in statuses


def test_so_lieu_tam_thuc_va_thiet_ban_18767():
    data = json.loads((ROOT / "docs/nghien-cuu-tam-thuc/so-lieu-tam-thuc.json").read_text(encoding="utf-8"))
    assert data["thiet_ban"]["khao_khac_60_hoa_giap"]["hien"] == 48
    assert data["thiet_ban"]["khao_khac_60_hoa_giap"]["phuc_than"] == 12
    assert data["thiet_ban"]["khao_khac_60_hoa_giap"]["missing"] == 0
    assert data["thiet_ban"]["corpus_dieu_van"]["tong_dieu_van"] == 18767


def test_strata12_ratchet_strict_and_new_diamond_cards():
    from engine.yi_wiki.strata12 import SCHOOL_PROJECTION_REGISTRY
    from engine.yi_wiki.strata12_packs import get_merged_monographs, load_all_published_cards

    rep = audit_strata12_packs()
    assert rep["ok"] is True, rep["violations"]
    assert rep["grounded_schools_count"] == 12
    assert rep["diamond_monographs_count"] >= 141
    assert rep["published_cards_count"] >= 321
    tv = json.loads((ROOT / "engine/yi_wiki/packs/pack_tu_vi.json").read_text(encoding="utf-8"))
    ms = json.loads((ROOT / "engine/yi_wiki/packs/pack_menh_so_chu_ky.json").read_text(encoding="utf-8"))
    assert len(tv["monographs"]) >= 18 and len(tv["rule_cards"]) >= 18
    assert len(ms["monographs"]) >= 34 and len(ms["rule_cards"]) >= 34

    # Toàn bộ 12 môn lõi phải có ít nhất 1 thẻ AST đã xuất bản gắn vào từng chuyên khảo
    cards_by_slug: dict[str, int] = {}
    for c in load_all_published_cards():
        slug = c.get("monograph_slug")
        if slug:
            cards_by_slug[slug] = cards_by_slug.get(slug, 0) + 1
    uncovered = [
        f"{m['school']}:{m['slug']}"
        for m in get_merged_monographs()
        if m.get("school") in SCHOOL_PROJECTION_REGISTRY and cards_by_slug.get(m["slug"], 0) == 0
    ]
    assert uncovered == [], f"Chuyên khảo lõi chưa có thẻ AST: {uncovered}"
