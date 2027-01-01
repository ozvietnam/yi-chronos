# -*- coding: utf-8 -*-
"""Che str(res.result)[:300] ở 3 endpoint poll job Celery trong api/sync.py."""
from __future__ import annotations

import logging
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from api.main import app

CANARY = "CANARY_SYNC_SECRET_NGUYEN_VAN_A_1990-05-15"


@pytest.mark.parametrize(
    ("path", "expected_msg"),
    [
        ("/api/sync/deep-reading/job-123", "Quá trình lập bài đọc sâu gặp sự cố tạm thời. Vui lòng thử lại sau."),
        ("/api/sync/hermes-council/job-123", "Phiên hỏi đáp gặp sự cố tạm thời. Vui lòng thử lại sau."),
        ("/api/sync/hermes-quick/job-123", "Quá trình trả lời nhanh gặp sự cố tạm thời. Vui lòng thử lại sau."),
    ],
)
def test_sync_job_status_masks_raw_failure_result(caplog, path: str, expected_msg: str) -> None:
    fake_res = MagicMock()
    fake_res.state = "FAILURE"
    fake_res.successful.return_value = False
    fake_res.failed.return_value = True
    fake_res.result = RuntimeError(CANARY)
    fake_celery = MagicMock()
    fake_celery.AsyncResult.return_value = fake_res

    client = TestClient(app)
    with (
        caplog.at_level(logging.ERROR, logger="api.sync"),
        patch("api.sync._require_service_key"),
        patch("engine.tasks.celery_app.celery_app", fake_celery),
    ):
        resp = client.get(path)
    assert resp.status_code == 200
    body = resp.json()
    assert body["state"] == "FAILURE"
    assert body["error"] == expected_msg
    assert CANARY not in resp.text
    recs = [r for r in caplog.records if r.name == "api.sync"]
    assert len(recs) == 1
    assert recs[0].levelno == logging.ERROR
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None
