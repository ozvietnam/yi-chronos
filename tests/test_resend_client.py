"""Gửi email đặt lại mật khẩu qua Resend.

Rà 2026-12-04: file này từng `import requests` — thư viện KHÔNG có trong requirements.lock —
nên trên máy chủ thật /api/auth/forgot-password trả 500 với tài khoản có thật. Đã đổi sang
httpx (có sẵn trong lock). Test không gọi mạng: `httpx.post` được thay bằng hàm giả.
"""
from __future__ import annotations

import ast
from pathlib import Path

import pytest

from engine.email import resend_client


class _FakeResp:
    def __init__(self, status_code: int, text: str = "") -> None:
        self.status_code = status_code
        self.text = text


@pytest.fixture(autouse=True)
def _isolated_keys(tmp_path, monkeypatch):
    """Không đọc/ghi data/service_keys.json thật, không dính RESEND_API_KEY của máy."""
    monkeypatch.setattr(resend_client, "_KEYS_PATH", tmp_path / "service_keys.json")
    monkeypatch.delenv("RESEND_API_KEY", raising=False)


def test_module_only_imports_packages_available_in_production():
    tree = ast.parse(Path(resend_client.__file__).read_text(encoding="utf-8"))
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            imported.add(node.module.split(".")[0])
    assert "requests" not in imported
    assert "httpx" in imported


def test_without_key_does_not_call_network(monkeypatch):
    def boom(*_a, **_kw):
        raise AssertionError("không được gọi mạng khi chưa có key")

    monkeypatch.setattr(resend_client.httpx, "post", boom)
    assert resend_client.is_configured() is False
    assert resend_client.send_email(to="a@example.com", subject="s", html="<p>x</p>") == {
        "ok": False,
        "error": "resend_not_configured",
    }


def test_send_email_posts_expected_request(monkeypatch):
    calls = []

    def fake_post(url, **kwargs):
        calls.append((url, kwargs))
        return _FakeResp(200, '{"id": "abc"}')

    monkeypatch.setenv("RESEND_API_KEY", "test-key-khong-that")
    monkeypatch.setattr(resend_client.httpx, "post", fake_post)

    result = resend_client.send_email(to="a@example.com", subject="Chào", html="<p>x</p>")

    assert result == {"ok": True, "error": None}
    assert len(calls) == 1
    url, kwargs = calls[0]
    assert url == "https://api.resend.com/emails"
    assert kwargs["headers"]["Authorization"] == "Bearer test-key-khong-that"
    assert kwargs["json"] == {
        "from": resend_client.DEFAULT_FROM,
        "to": ["a@example.com"],
        "subject": "Chào",
        "html": "<p>x</p>",
    }
    assert kwargs["timeout"] == 10


def test_http_error_is_reported_not_raised(monkeypatch):
    monkeypatch.setenv("RESEND_API_KEY", "test-key-khong-that")
    monkeypatch.setattr(resend_client.httpx, "post", lambda *_a, **_kw: _FakeResp(422, "domain chưa verify"))
    assert resend_client.send_email(to="a@example.com", subject="s", html="h") == {
        "ok": False,
        "error": "resend_http_422",
    }


@pytest.mark.parametrize("status", [301, 302, 307, 308])
def test_a_redirect_is_not_counted_as_sent(monkeypatch, status):
    """httpx không tự đi theo chuyển hướng: 3xx nghĩa là thư CHƯA được gửi."""
    monkeypatch.setenv("RESEND_API_KEY", "test-key-khong-that")
    monkeypatch.setattr(resend_client.httpx, "post", lambda *_a, **_kw: _FakeResp(status, ""))
    assert resend_client.send_email(to="a@example.com", subject="s", html="h") == {
        "ok": False,
        "error": f"resend_http_{status}",
    }


@pytest.mark.parametrize("status", [200, 201, 202])
def test_any_2xx_counts_as_sent(monkeypatch, status):
    monkeypatch.setenv("RESEND_API_KEY", "test-key-khong-that")
    monkeypatch.setattr(resend_client.httpx, "post", lambda *_a, **_kw: _FakeResp(status, "{}"))
    assert resend_client.send_email(to="a@example.com", subject="s", html="h") == {"ok": True, "error": None}


def test_network_exception_is_reported_not_raised(monkeypatch):
    def fake_post(*_a, **_kw):
        raise resend_client.httpx.ConnectError("mất mạng")

    monkeypatch.setenv("RESEND_API_KEY", "test-key-khong-that")
    monkeypatch.setattr(resend_client.httpx, "post", fake_post)
    result = resend_client.send_email(to="a@example.com", subject="s", html="h")
    assert result["ok"] is False and "mất mạng" in result["error"]


def test_key_saved_from_settings_is_used_and_can_be_wiped():
    assert resend_client.get_api_key() is None
    resend_client.set_api_key("test-key-tu-giao-dien")
    assert resend_client.get_api_key() == "test-key-tu-giao-dien"
    assert resend_client.is_configured() is True
    resend_client.set_api_key("")
    assert resend_client.get_api_key() is None


@pytest.fixture()
def sent(monkeypatch):
    """Bắt thư thay vì gửi: trả về dict chứa to/subject/html của thư cuối."""
    box = {}

    def fake_send_email(*, to, subject, html, from_email=None):
        box.update(to=to, subject=subject, html=html)
        return {"ok": True, "error": None}

    monkeypatch.setattr(resend_client, "send_email", fake_send_email)
    return box


def test_password_reset_email_contains_reset_link(sent):
    result = resend_client.send_password_reset_email(
        to_email="a@example.com", display_name="Anh A", token="tok123"
    )
    assert result == {"ok": True, "error": None}
    assert sent["to"] == "a@example.com"
    assert sent["subject"] == "Đặt lại mật khẩu YI-CHRONOS"
    link = f"{resend_client.PUBLIC_BASE_URL}/?reset_token=tok123"
    assert sent["html"].count(f'href="{link}"') == 2      # nút bấm + đường dẫn dự phòng


# Đăng ký không cần xác thực email → "tên hiển thị" của một tài khoản mang địa chỉ nạn nhân là
# chữ do kẻ tấn công tự đặt. Thư đặt lại mật khẩu không được mang chữ đó đi (rà 2026-12-04).
@pytest.mark.parametrize(
    "attacker_name",
    [
        '</p><h1>Tài khoản bị khoá</h1><a href="https://evil.example/login">Bấm vào đây</a><p>',
        "<!--",
        "Tài khoản của bạn bị khoá, gọi ngay 0900 000 000",
        "<img src=x onerror=alert(1)>",
    ],
)
def test_password_reset_email_never_carries_the_display_name(sent, attacker_name):
    resend_client.send_password_reset_email(
        to_email="nan-nhan@example.com", display_name=attacker_name, token="tok123"
    )
    html = sent["html"]
    assert attacker_name not in html
    for fragment in ("evil.example", "<h1>", "<!--", "<img", "0900 000 000", "bị khoá"):
        assert fragment not in html
    assert "Chào Anh/Chị," in html
    link = f"{resend_client.PUBLIC_BASE_URL}/?reset_token=tok123"
    assert html.count(f'href="{link}"') == 2              # liên kết thật vẫn nguyên vẹn


# Địa chỉ người nhận cũng là chữ do người ngoài đặt (đăng ký không xác thực email): phần trước
# @ và phần `+tag` chứa được cả một câu kiểu `nan-nhan+tai.khoan.bi.khoa.vao.evil.example@…`.
# Thân thư vì thế không in địa chỉ — người nhận biết mình đang đọc hộp thư nào.
@pytest.mark.parametrize(
    "address",
    [
        "nan-nhan+tai.khoan.bi.khoa.vao.evil.example@example.com",
        '"><img src=x>@evil.example',
        "nan-nhan@example.com",
    ],
)
def test_password_reset_email_body_never_carries_the_recipient_address(sent, address):
    resend_client.send_password_reset_email(to_email=address, display_name="", token="tok123")
    html = sent["html"]
    assert sent["to"] == address                          # vẫn gửi tới đúng địa chỉ đó
    assert address not in html
    for fragment in ("evil.example", "nan-nhan", "<img", "&lt;img", "bi.khoa"):
        assert fragment not in html
    link = f"{resend_client.PUBLIC_BASE_URL}/?reset_token=tok123"
    assert html.count(f'href="{link}"') == 2


def test_password_reset_link_cannot_break_out_of_its_attribute(sent, monkeypatch):
    """Token do máy sinh (url-safe), nhưng đường dẫn vẫn được escape — phòng khi cấu hình
    YI_CHRONOS_PUBLIC_URL có ký tự lạ."""
    monkeypatch.setattr(resend_client, "PUBLIC_BASE_URL", 'https://kinhdich.online/"><b>x</b>')
    resend_client.send_password_reset_email(to_email="a@example.com", token="tok123")
    assert "<b>x</b>" not in sent["html"]
    assert "&quot;&gt;&lt;b&gt;x&lt;/b&gt;/?reset_token=tok123" in sent["html"]
