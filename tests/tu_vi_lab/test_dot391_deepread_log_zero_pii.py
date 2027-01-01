"""Đợt 391 — Khóa Zero-PII nhật ký hermes_deep_reading_enqueue (api/main.py:4152)."""
from __future__ import annotations

import logging

from fastapi import HTTPException
import pytest

from api import main as M

CANARY = "CANARY_SECRET_BROKER_URI_PII"


def test_hermes_deep_reading_enqueue_zero_pii(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.setattr("api.auth.require_user", lambda _req: {"user_id": 1})
    monkeypatch.setattr("engine.deep_reading.precheck", lambda **_kw: {"ok": True})
    monkeypatch.setattr(M, "_enqueue_owned_celery_job", lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError(CANARY)))
    req = M.DeepReadingWebRequest(person_key="self")
    with caplog.at_level(logging.WARNING):
        with pytest.raises(HTTPException) as exc_info:
            M.hermes_deep_reading_enqueue(req, http_request=None)  # type: ignore[arg-type]
    assert exc_info.value.status_code == 503
    assert CANARY not in str(exc_info.value.detail)
    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert "(RuntimeError)" in joined
    assert all(r.exc_info is None for r in caplog.records)
