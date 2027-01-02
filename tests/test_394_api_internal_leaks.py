# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Ca 394 (Đợt 50): sạch 5 điểm rò nhãn/khóa nội bộ API công khai."""
from __future__ import annotations

import json
import re
from urllib.parse import urlparse

from fastapi.testclient import TestClient

from api.main import app

_CLIENT = TestClient(app, raise_server_exceptions=False)
_ALLOWED_PD_HOSTS = frozenset({"zh.wikisource.org", "archive.org", "www.gutenberg.org"})
_ADR_KEY_RE = re.compile(r"\badr\d+_", re.IGNORECASE)
_THE_DUNG_CODES = ("TY_HOA", "DUNG_SINH_THE", "DUNG_KHAC_THE", "THE_KHAC_DUNG", "THE_SINH_DUNG")


def test_simulate_route_hides_tier_enum_from_guest() -> None:
    r_t2 = _CLIENT.post("/api/wiki-12-tang/simulate-route", json={"school": "bat_tu", "facts": {}})
    assert r_t2.status_code == 200, r_t2.text
    b_t2 = r_t2.json()
    assert b_t2["tier"] == "Bậc 2 · Giữ câu sách cũ đã ghim"
    assert "TIER_2_LEGACY_PINNED" not in r_t2.text

    r_t1 = _CLIENT.post(
        "/api/wiki-12-tang/simulate-route",
        json={"school": "bat_tu", "facts": {"school_active": True, "self_party_pct": 52}},
    )
    assert r_t1.status_code == 200, r_t1.text
    assert r_t1.json()["tier"] == "Bậc 1 · Đã đi đủ 12 tầng"
    assert "TIER_1_12STRATA" not in r_t1.text

    r_t3 = _CLIENT.post("/api/wiki-12-tang/simulate-route", json={"school": "ha_lac", "facts": {}})
    assert r_t3.status_code == 200, r_t3.text
    assert r_t3.json()["tier"] == "Bậc 3 · Im lặng trung thực"
    assert "TIER_3_SILENCE" not in r_t3.text


def test_nhan_tuong_doi_chieu_t0_no_adr_key() -> None:
    r = _CLIENT.post(
        "/api/nhan-tuong/doi-chieu-t0",
        json={
            "t0_profile": {"source_school": "bat_tu", "nhat_chu_hanh": "hỏa", "self_party_pct": 85},
            "demeanor": {"gio_ngu_dem_qua": 5.0},
        },
    )
    assert r.status_code == 200, r.text
    assert "adr0042_guard" not in r.text
    assert not _ADR_KEY_RE.search(r.text)
    xref = r.json()["cross_ref_t0_tnow"]
    assert "guard_note_vi" in xref
    assert "phe mình 85.0%" in str(xref["guard_note_vi"])


def test_phong_thuy_tet_que_dau_xuan_plain_vi_and_clean_keys() -> None:
    r = _CLIENT.get(
        "/api/phong-thuy/tet-que-dau-xuan",
        params={"target_date": "2027-02-06", "hour_branch": "Thìn", "topic_vi": "Khai xuân"},
    )
    assert r.status_code == 200, r.text
    assert "adr0002_note_vi" not in r.text
    assert not _ADR_KEY_RE.search(r.text)
    for code in _THE_DUNG_CODES:
        assert code not in r.text, f"Còn rò mã enum {code!r} trong {r.text}"
    body = r.json()
    assert body["the_dung_relation"] == "Nguồn hỗ trợ nuôi dưỡng thế hiện tại"
    assert body["bien_relation"] == "Nguồn hỗ trợ nuôi dưỡng thế hiện tại"
    assert "không phải lời tiên tri chắc chắn" in body["note_vi"]

    # Kiểm nhánh hào động >= 4 cũng sạch mã enum
    r_hi = _CLIENT.get(
        "/api/phong-thuy/tet-que-dau-xuan",
        params={"target_date": "2027-02-06", "hour_branch": "Tỵ"},
    )
    assert r_hi.status_code == 200, r_hi.text
    for code in _THE_DUNG_CODES:
        assert code not in r_hi.text


def test_nhan_tuong_muc_luc_primary_source_url_public_domain_only() -> None:
    r = _CLIENT.get("/api/nhan-tuong/muc-luc-14-sach")
    assert r.status_code == 200, r.text
    chapters = r.json()["chapters"]
    assert len(chapters) == 1493
    non_empty = 0
    for ch in chapters:
        url = str(ch.get("primary_source_url") or "").strip()
        if not url:
            continue
        non_empty += 1
        parsed = urlparse(url)
        assert parsed.scheme == "https", f"Scheme không an toàn: {url}"
        assert parsed.netloc in _ALLOWED_PD_HOSTS, f"Host ngoài danh sách PD công khai: {url}"
        low = url.lower()
        assert "github.com" not in low
        assert "localhost" not in low
        assert "192.168." not in low
    assert non_empty > 1400


def test_tu_vi_case_studies_match_no_cat_chi_thanh_snake_case() -> None:
    r = _CLIENT.post(
        "/api/tu-vi/case-studies/match",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"},
    )
    assert r.status_code == 200, r.text
    raw = json.dumps(r.json(), ensure_ascii=False)
    assert "cát_chí_thánh" not in raw
    matches = r.json()["matches"]
    kt = next((m for m in matches if m["pattern_id"] == "khong_tu_thien_di"), None)
    assert kt is not None
    assert kt["polarity"] == "cát chí thánh"
    assert kt["polarity_label_vi"] == "Chí thánh (tham chiếu tích cực)"
