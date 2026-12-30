"""Kiểm thử hồi quy Đợt 145:
1. POST /api/tu-vi/safety-check lọc theo danh sách trường công khai (allowlist),
   không lộ source_quote_hv/zh, paradigm_alert, raw_concern, ceo_directive_*, trigger,
   và làm sạch Iron Rule / paradigm / predict trong chuỗi văn bản trả ra API.
2. Toàn bộ 8 cổng Tử Vi từng trả HTTP 500 với chuỗi thời gian 'bad' phải trả HTTP 422
   kèm thông báo tiếng Việt thân thiện.
"""
from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.tu_vi_routes import _public_safety_pattern
from engine.tu_vi.psychological_safety import SAFETY_PATTERNS

ALLOWED_KEYS = {
    "id",
    "title",
    "source",
    "gentle_message",
    "self_care_tips",
    "which_dai_van",
    "key_phrase_hv",
    "key_phrase_zh",
}
FORBIDDEN_KEYS = {
    "source_quote_hv",
    "source_quote_zh",
    "paradigm_alert",
    "raw_concern",
    "ceo_directive_2026_05_20",
    "trigger",
}
FORBIDDEN_TEXT_RE = re.compile(r"Iron\s*Rule|paradigm|\bpredict\b", re.I)

BAD_DATETIME_CASES = [
    ("GET", "/api/tu-vi/luu-nguyet?at=bad", {}),
    ("GET", "/api/tu-vi/luu-nguyet?birth_datetime_local=bad&at=bad", {}),
    ("POST", "/api/tu-vi/cung-phu-the/bac-phai", {"json": {"birth_datetime_local": "bad", "gender": "nam"}}),
    ("POST", "/api/tu-vi/q4/cdk/eval-cach-cuc", {"json": {"birth_datetime_local": "bad", "gender": "nam"}}),
    ("POST", "/api/tu-vi/safety-check", {"json": {"birth_datetime_local": "bad", "gender": "nam"}}),
    ("POST", "/api/tu-vi/chart-strength", {"json": {"birth_datetime_local": "bad", "gender": "nam"}}),
    ("POST", "/api/tu-vi/dau-quan", {"json": {"birth_datetime_local": "bad", "gender": "nam"}}),
    ("POST", "/api/tu-vi/case-studies/match", {"json": {"birth_datetime_local": "bad", "gender": "nam"}}),
    ("POST", "/api/tu-vi/3-layer/from-birth", {"json": {"birth_datetime_local": "bad", "gender": "nam"}}),
]


@pytest.mark.parametrize(("method", "url", "kwargs"), BAD_DATETIME_CASES)
def test_bad_datetime_returns_422_vietnamese(method: str, url: str, kwargs: dict) -> None:
    client = TestClient(app, raise_server_exceptions=False)
    resp = client.request(method, url, **kwargs)
    assert resp.status_code == 422, f"{method} {url} -> {resp.status_code}: {resp.text}"
    detail = str(resp.json().get("detail", ""))
    assert "ISO 8601" in detail and "không đúng định dạng" in detail


def test_public_safety_pattern_allowlist_and_clean_text() -> None:
    assert len(SAFETY_PATTERNS) >= 3
    for raw in SAFETY_PATTERNS:
        clean = _public_safety_pattern({**raw, "which_dai_van": ["DV 3 tại Thìn (tuổi 25-34)"]})
        assert set(clean.keys()) <= ALLOWED_KEYS
        assert not (set(clean.keys()) & FORBIDDEN_KEYS)
        for field in ("title", "source", "gentle_message"):
            if field in clean:
                assert not FORBIDDEN_TEXT_RE.search(clean[field]), f"{raw['id']}.{field}: {clean[field]}"
        for tip in clean.get("self_care_tips", []):
            assert not FORBIDDEN_TEXT_RE.search(tip), f"{raw['id']}.tip: {tip}"


def test_safety_check_endpoint_filters_triggered_patterns(monkeypatch: pytest.MonkeyPatch) -> None:
    import engine.tu_vi.psychological_safety as ps

    fake_triggered = [
        {**SAFETY_PATTERNS[0], "which_dai_van": []},
        {**SAFETY_PATTERNS[1], "which_dai_van": ["DV 3 tại Thìn (tuổi 25-34)"]},
    ]
    monkeypatch.setattr(ps, "detect_safety_patterns", lambda la_so, year_stem: fake_triggered)

    client = TestClient(app, raise_server_exceptions=False)
    resp = client.post(
        "/api/tu-vi/safety-check",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert len(body["patterns_triggered"]) == 2
    for item in body["patterns_triggered"]:
        assert set(item.keys()) <= ALLOWED_KEYS
        assert not (set(item.keys()) & FORBIDDEN_KEYS)
        assert not FORBIDDEN_TEXT_RE.search(item.get("gentle_message", ""))
    # Giữ nguyên key_phrase_hv / key_phrase_zh cho mẫu 2 (GhiChuLaSo.vue <details>)
    assert body["patterns_triggered"][1]["key_phrase_hv"] == SAFETY_PATTERNS[1]["key_phrase_hv"]
    assert body["patterns_triggered"][1]["key_phrase_zh"] == SAFETY_PATTERNS[1]["key_phrase_zh"]


@pytest.mark.parametrize("padded_dt", [" 1990-05-15T10:30:00 ", " 1945-06-15T10:30:00 "])
@pytest.mark.parametrize(
    "endpoint",
    [
        "/api/tu-vi/safety-check",
        "/api/tu-vi/cung-phu-the/bac-phai",
        "/api/tu-vi/q4/cdk/eval-cach-cuc",
        "/api/tu-vi/chart-strength",
        "/api/tu-vi/dau-quan",
        "/api/tu-vi/case-studies/match",
    ],
)
def test_padded_whitespace_datetime_does_not_500(endpoint: str, padded_dt: str) -> None:
    client = TestClient(app, raise_server_exceptions=False)
    resp = client.post(endpoint, json={"birth_datetime_local": padded_dt, "gender": "nam"})
    assert resp.status_code == 200, f"{endpoint} {padded_dt!r} -> {resp.status_code}: {resp.text}"


def test_tu_vi_cast_padded_da_ty_keeps_song_la_da_ty() -> None:
    from api.schemas import TuViCastRequest
    from api.tu_vi_routes import tu_vi_cast

    out = tu_vi_cast(
        TuViCastRequest(birth_datetime_local=" 1990-05-15T23:30:00 ", gender="nam"),
        caller={"user_id": "test", "role": "owner"},
    )
    assert out.get("song_la_da_ty") is not None
