"""Kiểm thử hồi quy bảo mật Ca 397: cookie Secure, khóa role đăng ký, Cache-Control và tắt demo-confirm trên prod."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

import api.auth as auth
from api.main import app
from engine import xu_wallet
from engine.db import session_scope

_PROD_ENV_KEYS = ("YI_ENV", "ENV", "ENVIRONMENT", "APP_ENV")
_COOKIE_ENV_KEYS = ("COOKIE_SECURE", "YI_COOKIE_SECURE")


def _clear_env(monkeypatch) -> None:
    for key in (*_PROD_ENV_KEYS, *_COOKIE_ENV_KEYS, "YI_TOPUP_MODE"):
        monkeypatch.delenv(key, raising=False)


def _create_user(email: str, role: str = "user") -> int:
    pw_hash, salt = auth._hash_password("mat-khau-du-dai-1")
    with session_scope(service=True) as conn:
        conn.execute(
            text(
                """INSERT INTO users (email, display_name, password_hash, password_salt, role, created_at)
                   VALUES (:e, 'Người Thử', :h, :s, :r, 1700000000)"""
            ),
            {"e": email, "h": pw_hash, "s": salt, "r": role},
        )
        return int(
            conn.execute(text("SELECT user_id FROM users WHERE email = :e"), {"e": email}).fetchone()[0]
        )


def test_cookie_secure_tren_https_proxy_va_giu_http_local(users_db, monkeypatch):
    _clear_env(monkeypatch)
    c = TestClient(app)

    # Local HTTP (không env prod, không X-Forwarded-Proto) → không ép Secure để giữ test local
    r_http_signup = c.post(
        "/api/auth/signup",
        json={"email": "http@example.com", "display_name": "Http User", "password": "password123"},
        headers={"X-Forwarded-For": "203.0.113.10"},
    )
    assert r_http_signup.status_code == 200
    sc_http = r_http_signup.headers["set-cookie"]
    assert "httponly" in sc_http.lower()
    assert "samesite=lax" in sc_http.lower()
    assert "secure" not in sc_http.lower()
    assert r_http_signup.headers["cache-control"] == "private, no-store"
    assert r_http_signup.headers["pragma"] == "no-cache"

    # HTTPS qua reverse proxy (X-Forwarded-Proto: https) → bắt buộc Secure
    r_https_signup = c.post(
        "/api/auth/signup",
        json={"email": "https@example.com", "display_name": "Https User", "password": "password123"},
        headers={"X-Forwarded-Proto": "https", "X-Forwarded-For": "203.0.113.11"},
    )
    assert r_https_signup.status_code == 200
    sc_https = r_https_signup.headers["set-cookie"]
    assert "secure" in sc_https.lower()
    assert "httponly" in sc_https.lower()
    assert "samesite=lax" in sc_https.lower()

    # Login qua X-Forwarded-Proto: https → Secure + no-store
    r_login = c.post(
        "/api/auth/login",
        json={"email": "https@example.com", "password": "password123"},
        headers={"X-Forwarded-Proto": "https", "X-Forwarded-For": "203.0.113.12"},
    )
    assert r_login.status_code == 200
    sc_login = r_login.headers["set-cookie"]
    assert "secure" in sc_login.lower()
    assert "httponly" in sc_login.lower()
    assert "samesite=lax" in sc_login.lower()
    assert r_login.headers["cache-control"] == "private, no-store"
    assert r_login.headers["pragma"] == "no-cache"
    tok = r_login.json()["session_token"]

    # Logout qua HTTPS → delete_cookie kèm Secure + HttpOnly + SameSite=lax + no-store
    r_logout = c.post(
        "/api/auth/logout",
        headers={"X-Session-Token": tok, "X-Forwarded-Proto": "https"},
    )
    assert r_logout.status_code == 200
    sc_logout = r_logout.headers["set-cookie"]
    assert "secure" in sc_logout.lower()
    assert "httponly" in sc_logout.lower()
    assert "samesite=lax" in sc_logout.lower()
    assert r_logout.headers["cache-control"] == "private, no-store"


def test_cookie_secure_khi_scheme_https_hoac_env_prod(users_db, monkeypatch):
    _clear_env(monkeypatch)
    _create_user("prod-cookie@example.com")

    # Trực tiếp scheme https (base_url)
    c_https = TestClient(app, base_url="https://testserver")
    r_direct = c_https.post(
        "/api/auth/login",
        json={"email": "prod-cookie@example.com", "password": "mat-khau-du-dai-1"},
        headers={"X-Forwarded-For": "203.0.113.13"},
    )
    assert r_direct.status_code == 200
    assert "secure" in r_direct.headers["set-cookie"].lower()

    # Qua HTTP nhưng env production → vẫn bật Secure
    c_http = TestClient(app)
    for key in _PROD_ENV_KEYS:
        _clear_env(monkeypatch)
        monkeypatch.setenv(key, "production")
        r_prod = c_http.post(
            "/api/auth/login",
            json={"email": "prod-cookie@example.com", "password": "mat-khau-du-dai-1"},
            headers={"X-Forwarded-For": "203.0.113.14"},
        )
        assert r_prod.status_code == 200
        assert "secure" in r_prod.headers["set-cookie"].lower(), key


def test_cookie_secure_theo_co_cookie_secure(users_db, monkeypatch):
    _clear_env(monkeypatch)
    _create_user("flag-cookie@example.com")
    monkeypatch.setenv("COOKIE_SECURE", "1")
    c = TestClient(app)
    r = c.post(
        "/api/auth/login",
        json={"email": "flag-cookie@example.com", "password": "mat-khau-du-dai-1"},
        headers={"X-Forwarded-For": "203.0.113.15"},
    )
    assert r.status_code == 200
    assert "secure" in r.headers["set-cookie"].lower()


def test_register_go_truong_role_va_ep_cung_user(users_db, monkeypatch):
    assert "role" not in auth.RegisterRequest.model_fields
    monkeypatch.setattr(
        auth,
        "require_owner",
        lambda req: {"user_id": 1, "email": "owner@example.com", "role": "owner"},
    )
    c = TestClient(app)

    for idx, bad_role in enumerate(("owner", "admin", "user")):
        email = f"reg-{idx}@example.com"
        r = c.post(
            "/api/auth/register",
            json={
                "email": email,
                "display_name": "Created User",
                "password": "password123",
                "role": bad_role,
            },
        )
        assert r.status_code == 200, r.text
        assert r.json()["user"]["role"] == "user"
        assert r.headers["cache-control"] == "private, no-store"
        with session_scope(service=True) as conn:
            row = conn.execute(text("SELECT role FROM users WHERE email = :e"), {"e": email}).fetchone()
        assert row is not None and row[0] == "user"


def test_auth_me_va_endpoint_nhay_cam_co_cache_control_no_store(users_db, monkeypatch):
    _clear_env(monkeypatch)
    c = TestClient(app)

    # Guest /api/auth/me vẫn không được lưu đệm
    r_guest = c.get("/api/auth/me")
    assert r_guest.status_code == 200
    assert r_guest.json()["status"] == "guest"
    assert r_guest.headers["cache-control"] == "private, no-store"
    assert r_guest.headers["pragma"] == "no-cache"

    # Đã đăng nhập /api/auth/me
    uid = _create_user("owner-cc@example.com", role="owner")
    r_login = c.post(
        "/api/auth/login",
        json={"email": "owner-cc@example.com", "password": "mat-khau-du-dai-1"},
        headers={"X-Forwarded-For": "203.0.113.20"},
    )
    tok = r_login.json()["session_token"]
    hdr = {"X-Session-Token": tok}

    for path in (
        "/api/auth/me",
        "/api/auth/users",
        "/api/auth/persons",
        "/api/auth/my/persons",
        "/api/auth/my/castings",
        "/api/auth/my/favorites",
    ):
        resp = c.get(path, headers=hdr)
        assert resp.status_code == 200, (path, resp.text)
        assert resp.headers["cache-control"] == "private, no-store", path
        assert resp.headers["pragma"] == "no-cache", path
    assert uid > 0


@pytest.mark.parametrize(
    "env_updates",
    [
        {},  # YI_TOPUP_MODE chưa đặt → fail-closed
        {"YI_TOPUP_MODE": "sepay"},
        {"YI_TOPUP_MODE": "payos"},
        {"YI_TOPUP_MODE": "tat"},
        {"YI_ENV": "production", "YI_TOPUP_MODE": "demo"},
        {"ENV": "prod", "YI_TOPUP_MODE": "demo"},
        {"ENVIRONMENT": "production", "YI_TOPUP_MODE": "demo"},
        {"APP_ENV": "prod", "YI_TOPUP_MODE": "demo"},
    ],
)
def test_demo_confirm_bi_khoa_fail_closed_va_tren_production(users_db, monkeypatch, env_updates):
    _clear_env(monkeypatch)
    uid = _create_user("owner-topup@example.com", role="owner")
    monkeypatch.setattr(
        auth,
        "require_user",
        lambda req: {"user_id": uid, "role": "owner", "display_name": "Owner", "email": "owner-topup@example.com"},
    )
    c = TestClient(app)

    # Tạo đơn ở chế độ demo trước khi bật env khóa
    monkeypatch.setenv("YI_TOPUP_MODE", "demo")
    order_code = c.post("/api/topup/orders", json={"xu_amount": 20}).json()["order_code"]

    _clear_env(monkeypatch)
    for key, value in env_updates.items():
        monkeypatch.setenv(key, value)

    resp = c.post(f"/api/topup/orders/{order_code}/demo-confirm")
    assert resp.status_code == 403, (env_updates, resp.text)
    assert "khóa" in resp.json()["detail"].lower()
    assert xu_wallet.get_balance(uid) == 0


def test_demo_confirm_chua_dang_nhap_van_tra_401(users_db, monkeypatch):
    _clear_env(monkeypatch)
    monkeypatch.setenv("YI_ENV", "production")
    monkeypatch.setattr(auth, "get_current_user", lambda req: None)
    c = TestClient(app)
    assert c.post("/api/topup/orders/YI12345678/demo-confirm").status_code == 401
