# -*- coding: utf-8 -*-
"""Che str(res.result)[:300] ở 2 endpoint poll job Celery & nâng mức log lỗi 500 life_overview."""
from __future__ import annotations

import logging
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

import api.main as M

CANARY = "CANARY_SQLITE_SECRET_NGUYEN_VAN_A_1990-05-15"
JOB_ID = "12345678-1234-1234-1234-1234567890ab"


def _failed_res() -> MagicMock:
    res = MagicMock()
    res.state = "FAILURE"
    res.successful.return_value = False
    res.failed.return_value = True
    res.result = RuntimeError(CANARY)
    return res


def test_hermes_council_job_masks_raw_failure_result(caplog) -> None:
    client = TestClient(M.app)
    with (
        caplog.at_level(logging.ERROR, logger="api.main"),
        patch("api.auth.require_user", return_value={"user_id": 7, "role": "user"}),
        patch.object(M, "_check_celery_job_owner", return_value=_failed_res()),
    ):
        resp = client.get(f"/api/hermes/council/job/{JOB_ID}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["state"] == "FAILURE"
    assert body["error"] == "Phiên hỏi đáp gặp sự cố tạm thời. Vui lòng thử lại sau."
    assert CANARY not in resp.text
    assert "RuntimeError" in caplog.text
    assert CANARY not in caplog.text


def test_hermes_deep_reading_job_masks_raw_failure_result(caplog) -> None:
    client = TestClient(M.app)
    with (
        caplog.at_level(logging.ERROR, logger="api.main"),
        patch("api.auth.require_user", return_value={"user_id": 7, "role": "user"}),
        patch.object(M, "_check_celery_job_owner", return_value=_failed_res()),
    ):
        resp = client.get(f"/api/hermes/deep-reading/job/{JOB_ID}")
    assert resp.status_code == 200
    body = resp.json()
    assert body["state"] == "FAILURE"
    assert body["error"] == "Quá trình lập bài đọc sâu gặp sự cố tạm thời. Vui lòng thử lại sau."
    assert CANARY not in resp.text
    assert "RuntimeError" in caplog.text
    assert CANARY not in caplog.text


def test_life_overview_500_logs_at_error_level_zero_pii(caplog) -> None:
    client = TestClient(M.app)
    with (
        caplog.at_level(logging.ERROR, logger="yi.life_overview"),
        patch("engine.yi_wiki.life_overview.generate_life_overview", side_effect=RuntimeError(CANARY)),
    ):
        resp = client.post("/api/yi-wiki/life-overview", json={"birth_iso": "1990-05-15T10:30", "gender": "nam"})
    assert resp.status_code == 500
    assert CANARY not in resp.text
    recs = [r for r in caplog.records if r.name == "yi.life_overview"]
    assert len(recs) == 1
    assert recs[0].levelno == logging.ERROR
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None
