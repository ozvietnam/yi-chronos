# -*- coding: utf-8 -*-
"""Zero-PII cho nhật ký engine/email/resend_client.py (bỏ to, resp.text[:300], raw e)."""
from __future__ import annotations

import logging
from unittest.mock import MagicMock

from engine.email import resend_client

EMAIL_CANARY = "CANARY_KHACH@example.com"
BODY_CANARY = "CANARY_RESEND_BODY_SECRET_TO"
EXC_CANARY = "CANARY_CONNECT_RAW_ERROR"


def test_missing_key_does_not_log_recipient_email(caplog, monkeypatch) -> None:
    monkeypatch.delenv("RESEND_API_KEY", raising=False)
    monkeypatch.setattr(resend_client, "_load_keys", lambda: {})
    with caplog.at_level(logging.WARNING, logger="engine.email.resend_client"):
        res = resend_client.send_email(to=EMAIL_CANARY, subject="s", html="h")
    assert res == {"ok": False, "error": "resend_not_configured"}
    recs = [r for r in caplog.records if r.name == "engine.email.resend_client"]
    assert len(recs) == 1
    assert EMAIL_CANARY not in recs[0].getMessage()


def test_http_error_does_not_log_raw_response_body(caplog, monkeypatch) -> None:
    monkeypatch.setenv("RESEND_API_KEY", "test-key-khong-that")
    fake_resp = MagicMock(status_code=422, text=f"{BODY_CANARY} {EMAIL_CANARY}")
    monkeypatch.setattr(resend_client.httpx, "post", lambda *_a, **_kw: fake_resp)
    with caplog.at_level(logging.WARNING, logger="engine.email.resend_client"):
        res = resend_client.send_email(to=EMAIL_CANARY, subject="s", html="h")
    assert res == {"ok": False, "error": "resend_http_422"}
    recs = [r for r in caplog.records if r.name == "engine.email.resend_client"]
    assert len(recs) == 1
    msg = recs[0].getMessage()
    assert "422" in msg
    assert BODY_CANARY not in msg
    assert EMAIL_CANARY not in msg


def test_exception_logs_only_type_name(caplog, monkeypatch) -> None:
    monkeypatch.setenv("RESEND_API_KEY", "test-key-khong-that")

    def boom(*_a, **_kw):
        raise resend_client.httpx.ConnectError(EXC_CANARY)

    monkeypatch.setattr(resend_client.httpx, "post", boom)
    with caplog.at_level(logging.WARNING, logger="engine.email.resend_client"):
        res = resend_client.send_email(to=EMAIL_CANARY, subject="s", html="h")
    assert res["ok"] is False
    recs = [r for r in caplog.records if r.name == "engine.email.resend_client"]
    assert len(recs) == 1
    msg = recs[0].getMessage()
    assert "ConnectError" in msg
    assert EXC_CANARY not in msg
    assert EMAIL_CANARY not in msg
    assert recs[0].exc_info is None
