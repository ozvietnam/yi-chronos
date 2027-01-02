# -*- coding: utf-8 -*-
"""Hồi quy [387-TV27-PD-01] cho POST /api/ha-lac/luan-giai và POST /api/ha-lac/luan-giai-sau.

Bảo đảm tầng API công khai đổi toàn bộ trích dẫn sách bản quyền hiện đại / nguồn có số trang
(Ngô Tất Tố, «Kinh Dịch trọn bộ», Xuân Cang, Nguyễn Hiến Lê, tr. X, p.X_) sang nguồn phạm vi
công cộng `"Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)"` mà không phá dữ liệu nội bộ
trong `engine/ha_lac/`.
"""
from __future__ import annotations

import json
import re
import time
import unicodedata

import pytest
from fastapi.testclient import TestClient

from api.main import _HALAC_PUBLIC_CHU_DICH_SRC, _sanitize_ha_lac_luan_giai_public, app
from engine.bat_tu.public_sanitize import clean_bat_tu_public_text

_EXPECTED_SRC = "Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)"

_BANNED_SUBSTRINGS = (
    "Ngô Tất Tố",
    "NGO_TAT_TO",
    "Kinh Dịch trọn bộ",
    "tr. ",
    "Xuân Cang",
    "Nguyễn Hiến Lê",
)

_PAGE_REF_RE = re.compile(
    r"(?:^|(?<=[\s(\[,;—–_]))(?:tr\.?[ \t]*\d{1,4}|p\.?[ \t]*\d{1,4})(?=[_)\]\s.,;:]|$)",
    re.IGNORECASE,
)

_PROFILES = (
    {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"},
    {"birth_datetime_local": "1984-04-12T09:15", "gender": "nam"},
    {"birth_datetime_local": "1955-08-26T08:00", "gender": "nam"},  # Hậu thiên quẻ Bĩ, hào 5
    {"birth_datetime_local": "1968-03-10T06:00", "gender": "nữ"},
    {"birth_datetime_local": "1995-08-15T14:00", "gender": "nữ"},
    {"birth_datetime_local": "1972-12-22T03:15", "gender": "nữ"},
)


def _walk(obj, path: str = "$"):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            yield from _walk(item, f"{path}[{i}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(k, str):
                yield f"{path}.<key:{k}>", k
            yield from _walk(v, f"{path}.{k}")


def _assert_clean(data: dict, endpoint: str, profile: dict) -> None:
    raw = unicodedata.normalize("NFC", json.dumps(data, ensure_ascii=False))
    raw_low = raw.lower()
    for term in _BANNED_SUBSTRINGS:
        assert term.lower() not in raw_low, f"{endpoint} {profile} rò {term!r}"

    for path, val in _walk(data):
        norm = unicodedata.normalize("NFC", val)
        assert not _PAGE_REF_RE.search(norm), f"{endpoint} {profile} rò số trang tại {path}: {norm!r}"
        assert clean_bat_tu_public_text(norm) == norm, f"{endpoint} không lũy đẳng tại {path}: {norm!r}"

    for idx, stage in enumerate(data["ha_lac_state"]["decade_trajectory"]):
        lh = stage.get("loi_hao")
        if lh and lh.get("source"):
            assert lh["source"] == _EXPECTED_SRC, (endpoint, profile, idx, lh["source"])

    hc_src = (data["ha_lac_state"].get("hoa_cong_nguyen_khi") or {}).get("source")
    if hc_src is not None:
        assert not hc_src.endswith(","), (endpoint, profile, hc_src)


@pytest.mark.parametrize("profile", _PROFILES)
def test_ha_lac_luan_giai_public_sources_clean(profile: dict) -> None:
    client = TestClient(app)
    r = client.post("/api/ha-lac/luan-giai", json=profile)
    assert r.status_code == 200, (profile, r.status_code, r.text[:200])
    d = r.json()
    _assert_clean(d, "/api/ha-lac/luan-giai", profile)

    tj = d["luan_giai"]["trajectory_luan"]
    for idx, stage in enumerate(tj["stages"]):
        lh = stage.get("loi_hao")
        if lh and lh.get("source"):
            assert lh["source"] == _EXPECTED_SRC, (profile, idx, lh["source"])
    cur = tj.get("current")
    if cur and (cur.get("loi_hao") or {}).get("source"):
        assert cur["loi_hao"]["source"] == _EXPECTED_SRC
    vn = tj.get("van_nam")
    if vn and vn.get("nguon") is not None:
        assert not vn["nguon"].endswith(","), (profile, vn["nguon"])


@pytest.mark.parametrize("profile", _PROFILES)
def test_ha_lac_luan_giai_sau_public_sources_clean(profile: dict) -> None:
    client = TestClient(app)
    r = client.post("/api/ha-lac/luan-giai-sau", json=profile)
    assert r.status_code == 200, (profile, r.status_code, r.text[:200])
    d = r.json()
    _assert_clean(d, "/api/ha-lac/luan-giai-sau", profile)


def test_ha_lac_bi_hao_5_crosslink_and_markdown_page_clean() -> None:
    client = TestClient(app)
    prof = {"birth_datetime_local": "1955-08-26T08:00", "gender": "nam"}
    d1 = client.post("/api/ha-lac/luan-giai", json=prof).json()
    d2 = client.post("/api/ha-lac/luan-giai-sau", json=prof).json()

    ht_data = d1["ha_lac_state"]["thoi_que"]["hau_thien_thoi"]["data"]
    assert "cross_link_NGO_TAT_TO" not in ht_data
    assert "cross_link_doi_chieu_co_truyen" in ht_data
    assert "Ngô Tất Tố" not in ht_data["cross_link_doi_chieu_co_truyen"]

    ht_data2 = d2["ha_lac_state"]["thoi_que"]["hau_thien_thoi"]["data"]
    assert "cross_link_NGO_TAT_TO" not in ht_data2
    assert "cross_link_doi_chieu_co_truyen" in ht_data2

    assert "_Nguồn: hệ quy chiếu Hà Lạc cổ truyền_" in d2["luan_giai_sau"]["hau_thien"]["hao_nguyen_duong"]
    assert "p.132" not in d2["luan_giai_sau"]["hau_thien"]["full_markdown"]


def test_sanitizer_edge_cases_and_linear_time() -> None:
    assert _HALAC_PUBLIC_CHU_DICH_SRC == _EXPECTED_SRC
    sample = {
        "source": "Chu Dịch (chữ Hán cổ) · Ngô Tất Tố, «Kinh Dịch trọn bộ» tr. 379",
        "alt": "Ngô Tất Tố".replace("ô", "o\u0302") + ", «Kinh Dịch trọn bộ»",
        "md": "_Nguồn: hệ quy chiếu Hà Lạc cổ truyền p.132_",
        "nguon": "Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người», tr. 41–46",
        "keep_name": "Tr. Nguyễn Văn A, cấp 10, phần 12",
        "cross_link_NGO_TAT_TO": "Đối chiếu (Ngô Tất Tố và hệ quy chiếu Hà Lạc cổ truyền): linh hoạt.",
    }
    cleaned = _sanitize_ha_lac_luan_giai_public(sample)
    assert cleaned["source"] == _EXPECTED_SRC
    assert cleaned["alt"] == _EXPECTED_SRC
    assert cleaned["md"] == "_Nguồn: hệ quy chiếu Hà Lạc cổ truyền_"
    assert cleaned["nguon"] == "hệ quy chiếu Hà Lạc cổ truyền"
    assert cleaned["keep_name"] == "Tr. Nguyễn Văn A, cấp 10, phần 12"
    assert "cross_link_NGO_TAT_TO" not in cleaned
    assert cleaned["cross_link_doi_chieu_co_truyen"] == (
        "Đối chiếu (Chu Dịch nguyên bản chữ Hán cổ và hệ quy chiếu Hà Lạc cổ truyền): linh hoạt."
    )
    assert _sanitize_ha_lac_luan_giai_public(cleaned) == cleaned

    for big in ("Ngô Tất Tố" + " " * 40000, "p.132_" * 8000, "tr. " + "12, " * 10000):
        t0 = time.perf_counter()
        _sanitize_ha_lac_luan_giai_public({"s": big})
        assert (time.perf_counter() - t0) * 1000 < 250.0


def test_engine_internal_loi_hao_untouched() -> None:
    from engine.ha_lac.loi_hao import loi_hao_for_stage

    rec = loi_hao_for_stage("Càn", 1)
    assert rec is not None
    assert "ngô tất tố" in rec["source"].lower()


def test_ha_lac_cast_sanitizes_bi_hao5_public_sources() -> None:
    from api.main import require_caller

    app.dependency_overrides[require_caller] = lambda: {"id": "test-user", "role": "user"}
    try:
        client = TestClient(app)
        resp = client.post(
            "/api/ha-lac/cast",
            json={"birth_datetime_local": "1955-08-26T08:00", "gender": "nam"},
        )
        assert resp.status_code == 200, resp.text
        blob = json.dumps(resp.json(), ensure_ascii=False).lower()
        for bad in ("ngô tất tố", "ngo_tat_to", "kinh dịch trọn bộ", "xuân cang", "nguyễn hiến lê", "p.132", "tr. "):
            assert bad not in blob, f"Rò {bad!r} trong /api/ha-lac/cast"
    finally:
        app.dependency_overrides.pop(require_caller, None)
