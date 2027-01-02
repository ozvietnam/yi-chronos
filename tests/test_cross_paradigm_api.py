"""#55/#56 — hồi quy PRIVACY + contract API liên-phái.

Khoá: KHÁCH ẩn danh KHÔNG gọi được endpoint luận (401), service-keyed từ chối thiếu/
sai khoá. Đây là class lỗi đã leak 3 lần (audit 2026-05-27) — gỡ gate là test đỏ.
"""
from __future__ import annotations

import pytest


@pytest.fixture
def client():
    from api.main import app
    from fastapi.testclient import TestClient
    return TestClient(app, raise_server_exceptions=False)


# ── authed-self (web): khách ẩn danh → 401 ───────────────────────────────────

def test_hon_nhan_self_guest_401(client):
    r = client.post("/api/cross-paradigm/hon-nhan", json={"person_key": "self"})
    assert r.status_code == 401, f"khách phải bị chặn, nhận {r.status_code}"


def test_couple_sync_self_guest_401(client):
    r = client.post("/api/couple-sync", json={"person_key": "self"})
    assert r.status_code == 401, f"khách phải bị chặn, nhận {r.status_code}"


# ── service-keyed (AppChat): thiếu/sai khoá KHÔNG bao giờ 200 ─────────────────

def test_hon_nhan_bridge_missing_key_blocked(client):
    r = client.post("/api/sync/hon-nhan-song-phai",
                    json={"firebase_uid": "fb_x", "person_key": "self"})
    assert r.status_code in (401, 503), f"thiếu service key phải bị chặn, nhận {r.status_code}"


def test_couple_sync_bridge_invalid_key_blocked(client, monkeypatch):
    monkeypatch.setenv("YI_SYNC_API_KEY", "secret-correct")
    r = client.post("/api/sync/couple-sync",
                    json={"firebase_uid": "fb_x"},
                    headers={"X-API-Key": "wrong-key"})
    assert r.status_code == 401, f"sai service key phải 401, nhận {r.status_code}"


# ── contract: khoá đúng nhưng uid chưa sync → 404 (gate qua, tới logic) ───────

def test_bridge_valid_key_unsynced_uid_404(client, monkeypatch):
    monkeypatch.setenv("YI_SYNC_API_KEY", "secret-correct")
    r = client.post("/api/sync/hon-nhan-song-phai",
                    json={"firebase_uid": "fb_never_synced_zzz", "person_key": "self"},
                    headers={"X-API-Key": "secret-correct"})
    assert r.status_code == 404, f"uid chưa sync phải 404, nhận {r.status_code}"


def test_trang_hoi_tu_openapi_docstring_clean():
    """OpenAPI route /api/cross-paradigm/trang-hoi-tu không còn nhãn nội bộ 0-LLM/Zero-PII (Ca 408)."""
    from api.main import app

    op = app.openapi()["paths"]["/api/cross-paradigm/trang-hoi-tu"]["post"]
    desc = op.get("description") or ""
    blob = f"{op.get('summary') or ''} {desc}".lower()
    assert desc.strip()
    assert "0-llm" not in blob
    assert "zero-pii" not in blob
    assert "thuần tất định, không dùng mô hình ngôn ngữ, không lưu định danh cá nhân" in desc


def test_public_openapi_docstrings_no_internal_labels():
    """Khóa hồi quy /openapi.json: các route công khai và schema đã dọn không còn nhãn kỹ thuật nội bộ."""
    import re
    from api.main import app

    forbidden = re.compile(
        r"0-LLM|Zero-PII|ADR-\d+|decisions/\d+|PUBLIC-DOMAIN|owner-only|base_rate_pct",
        re.IGNORECASE,
    )
    targets = [
        ("post", "/api/cross-paradigm/tam-su-6-the"),
        ("post", "/api/cross-paradigm/bu-khuyet-tang-7"),
        ("post", "/api/nhan-tuong/phan-tich-anh"),
        ("get", "/api/wiki-12-tang/adr0002/polyphonic"),
        ("get", "/api/wiki-12-tang/cjk-search"),
        ("post", "/api/wiki-12-tang/simulate-route"),
        ("get", "/api/wiki-12-tang/lexicon/search"),
        ("get", "/api/wiki-12-tang/kinh-truyen-160"),
        ("get", "/api/wiki-12-tang/thuyet-van-540"),
        ("get", "/api/wiki-12-tang/monographs/{slug}/export-pdf"),
    ]
    spec = app.openapi()
    leaks = []
    for method, path in targets:
        op = spec["paths"][path][method]
        desc = (op.get("description") or "").strip()
        assert desc, f"Thiếu mô tả OpenAPI cho {method.upper()} {path}"
        hits = forbidden.findall(f"{op.get('summary') or ''} {desc}")
        if hits:
            leaks.append((f"{method.upper()} {path}", hits))

    schema_desc = (spec["components"]["schemas"]["BuKhuyetTang7Request"].get("description") or "").strip()
    assert schema_desc, "Thiếu mô tả OpenAPI cho schema BuKhuyetTang7Request"
    schema_hits = forbidden.findall(schema_desc)
    if schema_hits:
        leaks.append(("schema:BuKhuyetTang7Request", schema_hits))

    assert not leaks, f"Còn nhãn kỹ thuật nội bộ trong OpenAPI: {leaks}"
