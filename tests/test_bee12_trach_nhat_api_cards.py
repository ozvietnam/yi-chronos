# -*- coding: utf-8 -*-
"""Kiểm thử Bee 12 (Wave 3 `decisions/0058`): nối 36 thẻ AST Hiệp Kỷ vào `GET /api/phong-thuy/trach-nhat`."""
from __future__ import annotations

import json
import re
import time
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import phong_thuy_routes
from engine.phong_thuy import scan_trach_nhat_range

_app = FastAPI()
_app.include_router(phong_thuy_routes.router)
_client = TestClient(_app)

_CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
_PACK_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine"
    / "yi_wiki"
    / "packs"
    / "pack_trach_nhat_hiep_ky_mo_rong.json"
)
_LEGACY_TOP_KEYS = frozenset({
    "status",
    "start_date",
    "days",
    "hoang_dao_count",
    "flagged_ky_count",
    "hoang_dao_rate",
    "flagged_ky_rate",
    "items",
    "epistemic_note",
})
_LEGACY_ITEM_KEYS = frozenset({
    "date",
    "weekday",
    "lunar",
    "can_chi",
    "tiet_khi",
    "truc",
    "hoang_hac",
    "nhi_thap_bat_tu",
    "flags_ky",
    "owner_compatibility",
    "summary_score",
    "summary_label",
    "base_rate_note",
})
_CARD_KEYS = frozenset({
    "card_id",
    "monograph_slug",
    "statement_vi",
    "why_root_vi",
    "is_reversed",
    "source_license_label",
})


def test_loader_caches_36_trach_nhat_cards() -> None:
    cards, slug_by_id = phong_thuy_routes._get_hiep_ky_cards()
    assert len(cards) == 36
    assert len(slug_by_id) == 36
    assert all(c["school"] == "phong_thuy" and c["sub_school"] == "trach_nhat" for c in cards)
    assert all(slug_by_id.values())


def test_trach_nhat_2027_enriches_all_6_key_truc_cleanly() -> None:
    pack = json.loads(_PACK_PATH.read_text(encoding="utf-8"))
    pack_by_id = {c["card_id"]: c for c in pack["rule_cards"]}

    r = _client.get("/api/phong-thuy/trach-nhat", params={"start_date": "2027-02-04", "days": 14})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert _LEGACY_TOP_KEYS.issubset(body.keys())
    assert len(body["items"]) == 14

    seen_truc: set[str] = set()
    saw_tue_pha_day = False
    for item in body["items"]:
        assert _LEGACY_ITEM_KEYS.issubset(item.keys())
        seen_truc.add(item["truc"]["ten"])

        sig = item["hiep_ky_signals"]
        cards = item["hiep_ky_cards"]
        assert isinstance(sig, dict) and sig
        assert isinstance(cards, list) and len(cards) >= 1

        # Không rò chuỗi giấy phép thô `PUBLIC-DOMAIN` trong phần mở rộng Hiệp Kỷ.
        assert "PUBLIC-DOMAIN" not in json.dumps(sig, ensure_ascii=False)
        assert "PUBLIC-DOMAIN" not in json.dumps(cards, ensure_ascii=False)

        for card in cards:
            assert set(card.keys()) == _CARD_KEYS
            assert card["card_id"] in pack_by_id
            assert card["monograph_slug"] == pack_by_id[card["card_id"]]["monograph_slug"]
            assert isinstance(card["is_reversed"], bool)
            assert card["source_license_label"] == "cổ thư phạm vi công cộng"
            assert card["statement_vi"]
            assert not _CJK_RE.search(card["statement_vi"])
            assert not _CJK_RE.search(card["why_root_vi"])
            expected_stmt = (
                pack_by_id[card["card_id"]]["reversed_statement_vi"]
                if card["is_reversed"]
                else pack_by_id[card["card_id"]]["primary_statement_vi"]
            )
            assert card["statement_vi"] == expected_stmt

        if item["date"] == "2027-02-15":
            assert sig["flags"]["trach_nhat_gap_tue_pha"] is True
            saw_tue_pha_day = True

    assert {"Khai", "Bế", "Kiến", "Phá", "Thành", "Chấp"}.issubset(seen_truc)
    assert saw_tue_pha_day is True

    # Nhánh đảo do Tuế Phá (năm dương can Bính Ngọ, ngày Tý: 2027-01-09 Mậu Tý).
    r_tp = _client.get("/api/phong-thuy/trach-nhat", params={"start_date": "2027-01-09", "days": 1})
    assert r_tp.status_code == 200
    tp_item = r_tp.json()["items"][0]
    assert tp_item["hiep_ky_signals"]["flags"]["trach_nhat_gap_tue_pha"] is True
    tp_card = next(
        c for c in tp_item["hiep_ky_cards"] if c["card_id"] == "card-trach-nhat-tue-duc-can-duong-tu-dac"
    )
    assert tp_card["is_reversed"] is True
    assert tp_card["statement_vi"] == pack_by_id[tp_card["card_id"]]["reversed_statement_vi"]
    assert not _CJK_RE.search(tp_card["statement_vi"])


def test_trach_nhat_single_day_and_zero_birth_year_leak() -> None:
    pack = json.loads(_PACK_PATH.read_text(encoding="utf-8"))
    pack_by_id = {c["card_id"]: c for c in pack["rule_cards"]}

    r = _client.get(
        "/api/phong-thuy/trach-nhat",
        params={"start_date": "2027-02-09", "days": 1, "birth_year": 1990},
    )
    assert r.status_code == 200
    body = r.json()
    assert len(body["items"]) == 1
    item = body["items"][0]
    assert item["truc"]["ten"] == "Chấp"
    assert item["hiep_ky_signals"]["flags"]["trach_nhat_co_tieu_hao"] is True
    assert item["hiep_ky_signals"]["flags"]["trach_nhat_nhat_xung"] is False
    assert item["hiep_ky_cards"]
    assert "1990" not in json.dumps(item["hiep_ky_signals"], ensure_ascii=False)
    assert "birth_year" not in json.dumps(item["hiep_ky_signals"], ensure_ascii=False)
    assert "1990" not in json.dumps(item["hiep_ky_cards"], ensure_ascii=False)
    assert "birth_year" not in json.dumps(item["hiep_ky_cards"], ensure_ascii=False)
    assert "PUBLIC-DOMAIN" not in json.dumps(item["hiep_ky_cards"], ensure_ascii=False)

    # Ngày Giáp Tý 2027-02-14 xung tuổi 1990 (Canh Ngọ): đảo thẻ năm âm can nhưng vẫn Zero-PII.
    r_xung = _client.get(
        "/api/phong-thuy/trach-nhat",
        params={"start_date": "2027-02-14", "days": 1, "birth_year": 1990},
    )
    assert r_xung.status_code == 200
    xung_item = r_xung.json()["items"][0]
    assert xung_item["hiep_ky_signals"]["flags"]["trach_nhat_nhat_xung"] is True
    rev_card = next(
        c for c in xung_item["hiep_ky_cards"] if c["card_id"] == "card-trach-nhat-tue-duc-can-am-tong-hop"
    )
    assert rev_card["is_reversed"] is True
    assert rev_card["statement_vi"] == pack_by_id[rev_card["card_id"]]["reversed_statement_vi"]
    assert "1990" not in json.dumps(xung_item["hiep_ky_signals"], ensure_ascii=False)
    assert "1990" not in json.dumps(xung_item["hiep_ky_cards"], ensure_ascii=False)
    assert "birth_year" not in json.dumps(xung_item["hiep_ky_cards"], ensure_ascii=False)


def test_trach_nhat_31_day_enrichment_under_15ms() -> None:
    # Warm cache rồi đo riêng chi phí làm giàu 31 ngày.
    phong_thuy_routes._get_hiep_ky_cards()
    raw = scan_trach_nhat_range("2027-02-04", 31)
    t0 = time.perf_counter()
    enriched = phong_thuy_routes._enrich_trach_nhat_items(raw["items"])
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert len(enriched) == 31
    assert all(it["hiep_ky_signals"] and it["hiep_ky_cards"] for it in enriched)
    assert elapsed_ms < 15.0, f"Làm giàu 31 ngày quá chậm: {elapsed_ms:.2f} ms"

    r = _client.get("/api/phong-thuy/trach-nhat", params={"start_date": "2027-02-04", "days": 31})
    assert r.status_code == 200
    assert len(r.json()["items"]) == 31


def test_trach_nhat_fail_safe_when_pack_missing_or_corrupt(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    missing_path = tmp_path / "does_not_exist.json"
    monkeypatch.setattr(phong_thuy_routes, "_HIEP_KY_PACK_PATH", missing_path)
    r_missing = _client.get("/api/phong-thuy/trach-nhat", params={"start_date": "2027-02-04", "days": 2})
    assert r_missing.status_code == 200
    for item in r_missing.json()["items"]:
        assert _LEGACY_ITEM_KEYS.issubset(item.keys())
        assert item["hiep_ky_signals"]
        assert item["hiep_ky_cards"] == []

    bad_path = tmp_path / "corrupt.json"
    bad_path.write_text("{not-valid-json", encoding="utf-8")
    monkeypatch.setattr(phong_thuy_routes, "_HIEP_KY_PACK_PATH", bad_path)
    r_bad = _client.get("/api/phong-thuy/trach-nhat", params={"start_date": "2027-02-04", "days": 2})
    assert r_bad.status_code == 200
    for item in r_bad.json()["items"]:
        assert _LEGACY_ITEM_KEYS.issubset(item.keys())
        assert item["hiep_ky_signals"]
        assert item["hiep_ky_cards"] == []


@pytest.mark.parametrize(
    "params",
    [
        {"start_date": "2027/02/04"},
        {"start_date": "2026-02-29"},
        {"start_date": "khong-phai-ngay"},
        {"start_date": "2027-02-04", "start": "2027-02-05"},
        {"start_date": "2027-02-04", "timezone": "Mars/Olympus"},
    ],
)
def test_trach_nhat_invalid_params_still_return_422(params: dict[str, str]) -> None:
    r = _client.get("/api/phong-thuy/trach-nhat", params=params)
    assert r.status_code == 422
