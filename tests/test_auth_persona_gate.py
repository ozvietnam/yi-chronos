"""Regression: founder-network endpoints phải OWNER-ONLY.

Lỗ hổng 2026-06-13: /api/auth/persons + /api/auth/switch-person chỉ require_user
→ user thường (kể cả mới đăng ký) thấy toàn bộ persons.sqlite3 (network + DOB của anh)
và có thể switch-person sang '_founder' để xem lá số anh. Đã gate owner-only.

Chạy trên DB người dùng TẠM có sẵn cả hai vai (fixture `users_db`). Trước 2026-12-04 test này mở
thẳng data/yi_users/users.sqlite3 của máy, và chỉ thử nhánh "người dùng thường" nếu DB đó tình cờ
có sẵn một người dùng thường — trên máy kiểm (DB mới tinh, chỉ có tài khoản chủ) nhánh quan trọng
nhất lặng lẽ không chạy.
"""
import sqlite3
import time

import pytest
from fastapi.testclient import TestClient

from api import auth
from api.main import app

client = TestClient(app)


@pytest.fixture()
def tokens(users_db) -> dict[str, str]:
    """Phiên đăng nhập của tài khoản chủ và của một người dùng thường."""
    db = sqlite3.connect(users_db)
    db.execute(
        "INSERT INTO users (email, display_name, password_hash, password_salt, role, created_at)"
        " VALUES ('khach@example.com', 'Khách', 'không-dùng', 'không-dùng', 'user', ?)",
        (int(time.time()),),
    )
    db.commit()
    ids = dict(db.execute("SELECT role, user_id FROM users").fetchall())
    db.close()
    assert set(ids) == {"owner", "user"}
    return {role: auth._create_session(user_id) for role, user_id in ids.items()}


def _as(token: str) -> dict[str, str]:
    return {"X-Session-Token": token}


def test_auth_persons_owner_only(tokens):
    """GET /api/auth/persons: no-auth 401, non-owner 403, owner 200."""
    assert client.get("/api/auth/persons").status_code == 401
    assert client.get("/api/auth/persons", headers=_as(tokens["user"])).status_code == 403
    assert client.get("/api/auth/persons", headers=_as(tokens["owner"])).status_code == 200


def test_switch_person_owner_only(tokens, users_db):
    """POST /api/auth/switch-person: non-owner KHÔNG được impersonate '_founder'."""
    body = {"person_id": "_founder"}
    assert client.post("/api/auth/switch-person", json=body).status_code == 401

    response = client.post("/api/auth/switch-person", json=body, headers=_as(tokens["user"]))
    assert response.status_code == 403, "non-owner phải bị chặn switch sang _founder"

    db = sqlite3.connect(users_db)
    stored = db.execute("SELECT default_person_id FROM users WHERE role='user'").fetchone()[0]
    db.close()
    assert stored is None                  # bị chặn thật: hồ sơ mặc định của người dùng thường không đổi
