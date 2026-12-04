"""Đăng ký công khai (/api/auth/signup): chặn tên hiển thị và email dài bất thường.

Rà 2026-12-04: endpoint này không cần đăng nhập, không xác thực email, và trước đây chỉ kiểm
độ dài TỐI THIỂU — nhận cả "tên hiển thị" dài 200 KB. Các test dưới chỉ đi tới bước kiểm dữ
liệu; `_connect` được thay bằng hàm báo lỗi để không test nào ghi vào DB người dùng thật.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

import api.auth as auth
from api.main import app


class _TouchedUserDb(AssertionError):
    pass


@pytest.fixture()
def client(monkeypatch):
    def no_db(*_a, **_kw):
        raise _TouchedUserDb("đã đi qua bước kiểm dữ liệu và chạm DB người dùng")

    monkeypatch.setattr(auth, "_connect", no_db)
    return TestClient(app)


def _signup(client, **overrides):
    body = {"email": "nguoi-moi@example.com", "display_name": "Người Mới", "password": "mat-khau-123"}
    body.update(overrides)
    return client.post("/api/auth/signup", json=body)


def test_display_name_over_the_limit_is_rejected(client):
    r = _signup(client, display_name="x" * (auth._MAX_DISPLAY_NAME_LEN + 1))
    assert r.status_code == 400
    assert str(auth._MAX_DISPLAY_NAME_LEN) in r.json()["detail"]


def test_huge_display_name_is_rejected(client):
    r = _signup(client, display_name="<h1>" + "A" * 200_000)
    assert r.status_code == 400


def test_email_over_the_limit_is_rejected(client):
    r = _signup(client, email="a" * 250 + "@example.com")
    assert r.status_code == 400
    assert r.json()["detail"] == "Email không hợp lệ"


@pytest.mark.parametrize("name", ["Lã Minh Thắng", "x" * 80])
def test_ordinary_and_limit_length_names_pass_validation(client, name):
    """Tên bình thường và tên dài đúng bằng giới hạn phải QUA bước kiểm (tới được DB)."""
    assert len(name) <= auth._MAX_DISPLAY_NAME_LEN
    with pytest.raises(_TouchedUserDb):
        _signup(client, display_name=name)


@pytest.mark.parametrize(
    "overrides, detail",
    [
        ({"display_name": "x"}, "Tên hiển thị tối thiểu 2 ký tự"),
        ({"email": "khong-phai-email"}, "Email không hợp lệ"),
        ({"password": "12345"}, "Mật khẩu tối thiểu 6 ký tự"),
    ],
)
def test_existing_minimum_checks_are_unchanged(client, overrides, detail):
    r = _signup(client, **overrides)
    assert r.status_code == 400
    assert r.json()["detail"] == detail
