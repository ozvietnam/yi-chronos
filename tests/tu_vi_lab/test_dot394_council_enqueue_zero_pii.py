"""Đợt 394 — Khóa Zero-PII nhật ký hermes_council_enqueue (api/main.py:4108)."""
from __future__ import annotations

import logging
from types import SimpleNamespace

from fastapi import HTTPException
import pytest

from api import main as M

CANARY = "CANARY_SECRET_COUNCIL_BROKER_PII"


def test_hermes_council_enqueue_zero_pii(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    monkeypatch.setattr("api.auth.require_user", lambda _req: {"user_id": 1})
    monkeypatch.setattr(
        "engine.hermes_guard.classify_scope",
        lambda _q: SimpleNamespace(verdict="in_scope", reply=""),
    )
    monkeypatch.setattr(M, "_enqueue_owned_celery_job", lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError(CANARY)))
    req = M.HermesCouncilRequest(question="Đọc giúp tôi cách tự quan sát lá số này?", person_key="self")
    with caplog.at_level(logging.WARNING):
        with pytest.raises(HTTPException) as exc_info:
            M.hermes_council_enqueue(req, http_request=None)  # type: ignore[arg-type]
    assert exc_info.value.status_code == 503
    assert CANARY not in str(exc_info.value.detail)
    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert "(RuntimeError)" in joined
    assert all(r.exc_info is None for r in caplog.records)
