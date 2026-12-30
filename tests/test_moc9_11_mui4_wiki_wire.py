# -*- coding: utf-8 -*-
"""Kiểm thử đấu nối OZV-810 Mũi 4 Wiki Wire (#222 char_etymology, #224 labels, #227 Wilson 95%).

Kiểm cả hai trạng thái để CI luôn xanh độc lập trước lẫn sau khi PR #222/#224/#227 gộp:
1. Chưa có mô-đun `char_etymology` / tệp `base_rate_empirical.json`.
2. Có dữ liệu mô phỏng đúng lược đồ `char_etymology` (#222) và `base_rate_empirical.json` (#227).
"""
from __future__ import annotations

import json
import sys
import types
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_wiki import adr0002_polyphonic as A
from engine.yi_wiki import strata12_research as R


def test_extra_school_labels_tam_thuc():
    assert R._school_label_vi("dai_luc_nham") == "Đại Lục Nhâm (Tam Thức)"
    assert R._school_label_vi("thai_at") == "Thái Ất Thần Số (Tam Thức)"
    assert R._school_label_vi("than_so") == "Thần Số (Cổ học số lý)"
    assert R._school_label_vi("trach_nhat") == "Trạch Nhật (Chọn ngày)"


def test_missing_pr222_and_pr227_fails_soft(monkeypatch, tmp_path: Path):
    # Giả lập thiếu PR #222
    monkeypatch.setattr(R, "_load_char_etymology_module", lambda: None)
    assert R.lookup_char_etymology_safe("煞墓空") == []
    assert R.extract_particles_safe("凡苟雖") == []

    # Giả lập thiếu PR #227
    missing_json = tmp_path / "does_not_exist_base_rate.json"
    monkeypatch.setattr(A, "EMPIRICAL_BASE_RATE_PATH", missing_json)
    mono = {"slug": "unit-test-unmeasured", "school": "tu_vi", "rule_cards": []}
    assert A._estimate_monograph_base_rate_pct(mono) is None
    ctx = A.build_adr0002_context_for_monograph(mono)
    assert ctx["base_rate"]["band"] == "chua_do"
    assert ctx["base_rate"]["measured"] is False

    client = TestClient(app)
    r_lex = client.get("/api/wiki-12-tang/lexicon/search?q=%E7%85%9E&limit=5")
    assert r_lex.status_code == 200
    body = r_lex.json()
    assert body["char_etymology_matches"] == []
    assert body["classical_particles"] == []


def test_present_pr222_mock_wires_into_search_and_api(monkeypatch):
    fake = types.ModuleType("engine.yi_wiki.char_etymology")
    fake.LUC_THU_LABELS_VI = {"HINH_THANH": "Hình thanh"}
    fake.lookup_character_etymology = lambda ch: (
        {
            "char": "煞",
            "simplifiedChar": "煞",
            "hanViet": "sát",
            "radical": "灬",
            "lucThu": "HINH_THANH",
            "etymologySource": "Khang Hi Tự Điển (灬部)",
            "ancientCoreSenseVi": "Dòng lực gắt cần đề phòng và hóa giải.",
            "eraOrSchoolShifts": ["Bát Tự: thất sát", "Tử Vi: lục sát tinh"],
            "modernFalseFriendVi": "Không đồng nghĩa tai họa chắc chắn.",
            "sourceUrl": "https://zh.wikisource.org/wiki/%E5%BA%B7%E7%86%99%E5%AD%97%E5%85%B8",
            "sourceLicenseSpdx": "PUBLIC-DOMAIN",
        }
        if ch == "煞"
        else None
    )
    fake.extract_classical_particle_operators = lambda txt: (
        [{"token": "凡", "index": 0, "operator": "UNIVERSAL_SCOPE", "hanViet": "phàm", "glossVi": "mọi trường hợp"}]
        if "凡" in txt
        else []
    )
    fake.to_lexicon_4col_rows = lambda _p=None: [
        {
            "id": "luc-thu:煞",
            "han_co": "煞",
            "han_co_gian": "煞",
            "han_thuong": "煞",
            "viet_han_viet": "sát",
            "thuan_viet_ngan": "Hình thanh · Bộ 灬",
            "viet_giai_nghia": "Dòng lực gắt cần đề phòng và hóa giải.",
            "false_friend_vi": "Không đồng nghĩa tai họa chắc chắn.",
            "modern_bridge_vi": "Bát Tự: thất sát",
            "school": "dai_luc_nham",
            "schools": ["dai_luc_nham"],
            "luc_thu": "HINH_THANH",
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_origin": "Khang Hi Tự Điển",
        }
    ]
    monkeypatch.setattr(R, "_load_char_etymology_module", lambda: fake)
    # Kiểm hợp nhất _build_lexicon_index
    entries, schools = R._build_lexicon_index(
        wave_entries=[],
        monographs=[],
        etymology_rows=fake.to_lexicon_4col_rows(),
    )
    assert len(entries) == 1
    assert entries[0]["school_label_vi"] == "Đại Lục Nhâm (Tam Thức)"
    assert entries[0]["luc_thu_label_vi"] == "Hình thanh"
    assert schools[0]["label_vi"] == "Đại Lục Nhâm (Tam Thức)"

    # Kiểm fail-closed nếu non-PUBLIC-DOMAIN lọt vào
    bad_entries, _ = R._build_lexicon_index(
        wave_entries=[],
        monographs=[],
        etymology_rows=[{"han_co": "X", "viet_han_viet": "x", "source_license_spdx": "CC-BY-NC-4.0"}],
    )
    assert bad_entries == []

    # Kiểm endpoint API
    client = TestClient(app)
    r_lex = client.get("/api/wiki-12-tang/lexicon/search?q=%E5%87%A1%E7%85%9E&limit=5")
    assert r_lex.status_code == 200
    body = r_lex.json()
    assert len(body["char_etymology_matches"]) == 1
    assert body["char_etymology_matches"][0]["lucThuLabelVi"] == "Hình thanh"
    assert body["char_etymology_matches"][0]["modernFalseFriendVi"] == "Không đồng nghĩa tai họa chắc chắn."
    assert body["classical_particles"][0]["token"] == "凡"

    # Kiểm endpoint monograph detail
    ov = client.get("/api/wiki-12-tang/overview").json()
    slug = ov["monographs"][0]["slug"]
    det = client.get(f"/api/wiki-12-tang/monographs/{slug}").json()
    assert isinstance(det["char_etymology_chars"], list)
    assert isinstance(det["classical_particles"], list)


def test_present_pr227_empirical_json_wires_wilson95_fail_closed(monkeypatch, tmp_path: Path):
    emp_file = tmp_path / "base_rate_empirical.json"
    emp_file.write_text(
        json.dumps(
            {
                "monographs": {
                    "mono-ok": {
                        "ok": True,
                        "sample_space_id": "SP_BAT_TU_STRATIFIED_720",
                        "hit_count": 273,
                        "sample_size": 720,
                        "base_rate_pct": 37.92,
                        "wilson95_low_pct": 34.45,
                        "wilson95_high_pct": 41.52,
                    },
                    "mono-small": {
                        "ok": False,
                        "error": "SAMPLE_SIZE_TOO_SMALL",
                        "sample_size": 12,
                        "base_rate_pct": 50.0,
                    },
                },
                "cards": {
                    "card-ok": {
                        "ok": True,
                        "sample_space_id": "SP_TEST_100",
                        "hit_count": 15,
                        "sample_size": 100,
                        "base_rate_pct": 15.0,
                        "wilson95_low_pct": 9.31,
                        "wilson95_high_pct": 23.28,
                    }
                },
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(A, "EMPIRICAL_BASE_RATE_PATH", emp_file)
    A._load_empirical_base_rate_index.cache_clear()

    # Trường hợp ok=True trực tiếp qua slug
    ctx_ok = A.build_adr0002_context_for_monograph({"slug": "mono-ok", "school": "bat_tu", "rule_cards": []})
    br_ok = ctx_ok["base_rate"]
    assert br_ok["measured"] is True
    assert br_ok["base_rate_pct"] == 37.92
    assert br_ok["wilson95_low_pct"] == 34.45
    assert br_ok["wilson95_high_pct"] == 41.52
    assert br_ok["sample_space_id"] == "SP_BAT_TU_STRATIFIED_720"
    assert br_ok["sample_size"] == 720
    assert br_ok["hit_count"] == 273
    assert br_ok["band"] == "pho_bien_nen"

    # Trường hợp fail-closed (ok=False) phải trả về None / chua_do dù có base_rate_pct giả
    ctx_bad = A.build_adr0002_context_for_monograph({"slug": "mono-small", "school": "bat_tu", "rule_cards": []})
    assert ctx_bad["base_rate"]["base_rate_pct"] is None
    assert ctx_bad["base_rate"]["band"] == "chua_do"
    assert ctx_bad["base_rate"]["measured"] is False

    # Trường hợp fallback qua cards[card_id]
    ctx_card = A.build_adr0002_context_for_monograph(
        {"slug": "unknown-slug", "school": "tu_vi", "rule_cards": [{"card_id": "card-ok"}]}
    )
    assert ctx_card["base_rate"]["measured"] is True
    assert ctx_card["base_rate"]["base_rate_pct"] == 15.0
    assert ctx_card["base_rate"]["band"] == "thuong_gap"
    assert ctx_card["base_rate"]["wilson95_low_pct"] == 9.31
    assert ctx_card["base_rate"]["wilson95_high_pct"] == 23.28
