"""Kiểm tra cổng nạp xu QR Demo + webhook SePay/payOS + gói Vận năm nay (19 xu)."""
from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy import text

from api.main import app
from engine import xu_wallet
from engine.db import session_scope
from engine.payments import topup


def _tao_user(email: str, role: str = "user") -> int:
    with session_scope(service=True) as conn:
        conn.execute(
            text(
                """INSERT INTO users (email, display_name, password_hash, password_salt, role, created_at)
                   VALUES (:e, 'Thu', 'hash', 'salt', :r, 1700000000)"""
            ),
            {"e": email, "r": role},
        )
        return int(conn.execute(text("SELECT user_id FROM users WHERE email=:e"), {"e": email}).fetchone()[0])


def _login_headers(monkeypatch, uid: int, role: str = "user") -> dict:
    from api import auth
    monkeypatch.setattr(
        auth,
        "require_user",
        lambda req: {"user_id": uid, "role": role, "display_name": "Thu", "email": f"{uid}@test.local"},
    )
    return {}


def test_demo_owner_unlimited_va_idempotent(users_db, monkeypatch):
    monkeypatch.setenv("YI_TOPUP_MODE", "demo")
    uid = _tao_user("owner-demo@test.local", role="owner")
    _login_headers(monkeypatch, uid, role="owner")
    c = TestClient(app)

    o = c.post("/api/topup/orders", json={"xu_amount": 100})
    assert o.status_code == 200
    code = o.json()["order_code"]
    assert o.json()["is_demo"] is True and o.json()["amount_vnd"] == 100_000

    cf1 = c.post(f"/api/topup/orders/{code}/demo-confirm")
    assert cf1.status_code == 200 and cf1.json()["balance"] == 100 and cf1.json()["idempotent"] is False
    cf2 = c.post(f"/api/topup/orders/{code}/demo-confirm")
    assert cf2.status_code == 200 and cf2.json()["balance"] == 100 and cf2.json()["idempotent"] is True


def test_demo_khach_thuong_gioi_han_mot_lan_20_xu(users_db, monkeypatch):
    monkeypatch.setenv("YI_TOPUP_MODE", "demo")
    monkeypatch.delenv("YI_ALLOW_PUBLIC_UNLIMITED_DEMO", raising=False)
    uid = _tao_user("khach-demo@test.local", role="user")
    _login_headers(monkeypatch, uid, role="user")
    c = TestClient(app)

    # Gói 100 xu bị chặn chống đốt LLM
    o100 = c.post("/api/topup/orders", json={"xu_amount": 100}).json()["order_code"]
    assert c.post(f"/api/topup/orders/{o100}/demo-confirm").status_code == 403
    assert xu_wallet.get_balance(uid) == 0

    # Gói 20 xu lần đầu thành công
    o20a = c.post("/api/topup/orders", json={"xu_amount": 20}).json()["order_code"]
    r1 = c.post(f"/api/topup/orders/{o20a}/demo-confirm")
    assert r1.status_code == 200 and r1.json()["balance"] == 20

    # Gói 20 xu đơn thứ hai bị chặn
    o20b = c.post("/api/topup/orders", json={"xu_amount": 20}).json()["order_code"]
    assert c.post(f"/api/topup/orders/{o20b}/demo-confirm").status_code == 403
    assert xu_wallet.get_balance(uid) == 20


def test_webhook_sepay_4_ca_bat_buoc(users_db, monkeypatch):
    monkeypatch.setenv("YI_TOPUP_MODE", "sepay")
    monkeypatch.setenv("SEPAY_WEBHOOK_API_KEY", "secret-sepay-test")
    uid = _tao_user("sepay@test.local")
    _login_headers(monkeypatch, uid)
    c = TestClient(app)

    order = c.post("/api/topup/orders", json={"xu_amount": 50}).json()
    code = order["order_code"]

    # 1. Sai/thiếu API key → 401
    assert c.post("/api/webhooks/sepay", json={"transferAmount": 50000, "content": code}).status_code == 401
    assert c.post(
        "/api/webhooks/sepay",
        headers={"Authorization": "Apikey wrong"},
        json={"transferAmount": 50000, "content": code},
    ).status_code == 401
    assert xu_wallet.get_balance(uid) == 0

    hdr = {"Authorization": "Apikey secret-sepay-test"}
    # 2. Mã đơn lạ → đối soát, không cộng xu
    unk = c.post("/api/webhooks/sepay", headers=hdr, json={
        "transferType": "in", "transferAmount": 50000, "content": "CK YI99999999",
    })
    assert unk.status_code == 200 and unk.json()["action"] == "reconcile"
    assert xu_wallet.get_balance(uid) == 0

    # 3. Lệch số tiền → đối soát, không cộng xu
    mis = c.post("/api/webhooks/sepay", headers=hdr, json={
        "transferType": "in", "transferAmount": 10000, "content": f"Thanh toan {code}",
    })
    assert mis.status_code == 200 and mis.json()["reason"] == "amount_mismatch"
    assert xu_wallet.get_balance(uid) == 0

    # 4. Đúng số tiền → cộng 50 xu đúng 1 lần; bắn lại → không cộng trùng
    ok1 = c.post("/api/webhooks/sepay", headers=hdr, json={
        "transferType": "in", "transferAmount": 50000, "content": f"Thanh toan {code}", "referenceCode": "FT1",
    })
    assert ok1.status_code == 200 and ok1.json()["action"] == "credited" and ok1.json()["balance"] == 50
    ok2 = c.post("/api/webhooks/sepay", headers=hdr, json={
        "transferType": "in", "transferAmount": 50000, "content": f"Thanh toan {code}", "referenceCode": "FT1",
    })
    assert ok2.status_code == 200 and ok2.json()["action"] == "already_paid"
    assert xu_wallet.get_balance(uid) == 50


def test_webhook_payos_signature_va_idempotent(users_db, monkeypatch):
    monkeypatch.setenv("YI_TOPUP_MODE", "payos")
    monkeypatch.setenv("PAYOS_CHECKSUM_KEY", "checksum-test-key")
    uid = _tao_user("payos@test.local")
    _login_headers(monkeypatch, uid)
    c = TestClient(app)

    code = c.post("/api/topup/orders", json={"xu_amount": 20}).json()["order_code"]
    data = {"orderCode": 123456, "amount": 20000, "description": code, "reference": "REF1"}
    sig = topup.compute_payos_signature(data, "checksum-test-key")

    # Sai chữ ký → 401
    assert c.post("/api/webhooks/payos", json={"data": data, "signature": "bad"}).status_code == 401
    assert xu_wallet.get_balance(uid) == 0

    # Đúng chữ ký → cộng 1 lần, bắn lại bỏ qua
    r1 = c.post("/api/webhooks/payos", json={"data": data, "signature": sig})
    assert r1.status_code == 200 and r1.json()["balance"] == 20
    r2 = c.post("/api/webhooks/payos", json={"data": data, "signature": sig})
    assert r2.status_code == 200 and r2.json()["action"] == "already_paid"
    assert xu_wallet.get_balance(uid) == 20


def test_mode_tat_tra_503(users_db, monkeypatch):
    monkeypatch.setenv("YI_TOPUP_MODE", "tat")
    uid = _tao_user("tat@test.local")
    _login_headers(monkeypatch, uid)
    c = TestClient(app)
    assert c.get("/api/topup/config").json()["enabled"] is False
    assert c.post("/api/topup/orders", json={"xu_amount": 20}).status_code == 503


def test_van_nam_nhanh_402_roi_mo_khoa_19_xu_va_luu_cache(users_db, monkeypatch):
    uid = _tao_user("vannam@test.local")
    with session_scope(service=True) as conn:
        conn.execute(
            text(
                """INSERT INTO user_persons (user_id, person_key, name, gender, birth_datetime_local, timezone, created_at)
                   VALUES (:u, 'self', 'An', 'nữ', '1990-03-14T08:30:00', 'Asia/Ho_Chi_Minh', 1700000000)"""
            ),
            {"u": uid},
        )
    _login_headers(monkeypatch, uid)
    c = TestClient(app)

    # Chưa có xu → 402 báo rõ số thiếu
    r0 = c.post("/api/hermes/van-nam-nhanh", json={"person_key": "self", "target_year": 2026})
    assert r0.status_code == 402
    assert r0.json()["detail"]["need"] == 19 and r0.json()["detail"]["missing"] == 19

    # Cấp 20 xu → mở thành công còn 1 xu, đủ 12 tháng
    xu_wallet.grant(uid, 20, "topup_demo", ref="TEST:20")
    r1 = c.post("/api/hermes/van-nam-nhanh", json={"person_key": "self", "target_year": 2026})
    assert r1.status_code == 200
    body = r1.json()
    assert len(body["muoi_hai_thang"]) == 12 and body["cached"] is False
    assert xu_wallet.get_balance(uid) == 1

    # Gọi lại cùng năm → lấy cache, không trừ thêm xu
    r2 = c.post("/api/hermes/van-nam-nhanh", json={"person_key": "self", "target_year": 2026})
    assert r2.status_code == 200 and r2.json()["cached"] is True
    assert xu_wallet.get_balance(uid) == 1
