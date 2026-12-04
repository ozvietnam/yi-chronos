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


def test_password_reset_email_contains_reset_link(monkeypatch):
    sent = {}

    def fake_send_email(*, to, subject, html, from_email=None):
        sent.update(to=to, subject=subject, html=html)
        return {"ok": True, "error": None}

    monkeypatch.setattr(resend_client, "send_email", fake_send_email)
    result = resend_client.send_password_reset_email(
        to_email="a@example.com", display_name="Anh A", token="tok123"
    )
    assert result == {"ok": True, "error": None}
    assert sent["to"] == "a@example.com"
    assert f"{resend_client.PUBLIC_BASE_URL}/?reset_token=tok123" in sent["html"]
    assert "Anh A" in sent["html"]
