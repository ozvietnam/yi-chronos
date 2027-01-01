# -*- coding: utf-8 -*-
"""Zero-PII cho 6 điểm nhật ký khách hàng ở api/main.py (4064, 4075, 4197, 6874, 6915, 6921)."""
from __future__ import annotations

import logging
from unittest.mock import MagicMock, patch

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

import api.main as M

CANARY = "CANARY_NGUYEN_VAN_A_1990-05-15T10:30"
VALID_JOB_ID = "12345678-1234-1234-1234-1234567890ab"


def test_check_celery_job_owner_logs_only_type_name(caplog) -> None:
    fake_celery = MagicMock()
    fake_celery.backend.client.get.side_effect = RuntimeError(CANARY)
    with (
        caplog.at_level(logging.WARNING, logger="api.main"),
        patch("engine.tasks.celery_app.celery_app", fake_celery),
    ):
        with pytest.raises(HTTPException) as ei:
            M._check_celery_job_owner(VALID_JOB_ID, 7)
    assert ei.value.status_code == 503
    assert "RuntimeError" in caplog.text
    assert CANARY not in caplog.text

    caplog.clear()
    fake_celery.backend.client.get.side_effect = None
    fake_celery.backend.client.get.return_value = b"7"
    fake_celery.AsyncResult.side_effect = KeyError(CANARY)
    with (
        caplog.at_level(logging.WARNING, logger="api.main"),
        patch("engine.tasks.celery_app.celery_app", fake_celery),
    ):
        with pytest.raises(HTTPException) as ei2:
            M._check_celery_job_owner(VALID_JOB_ID, 7)
    assert ei2.value.status_code == 503
    assert "KeyError" in caplog.text
    assert CANARY not in caplog.text


def test_chan_dung_invalid_tu_hoa_phai_hides_input_and_raw_exc(caplog) -> None:
    client = TestClient(M.app)
    with (
        caplog.at_level(logging.WARNING, logger="api.main"),
        patch("api.auth.require_user", return_value={"user_id": 7, "role": "user"}),
        patch("engine.hermes_service._resolve_entry", return_value=(7, {"birth_datetime_local": "1990-05-15T10:30"})),
        patch("engine.tu_vi.tu_hoa_phai.chuan_phai", side_effect=ValueError(CANARY)),
    ):
        resp = client.get(f"/api/chan-dung?person_key=self&tu_hoa_phai={CANARY}")
    assert resp.status_code == 422
    assert CANARY not in resp.text
    assert "ValueError" in caplog.text
    assert CANARY not in caplog.text


def test_auspicious_day_and_life_overview_logs_only_type_name(caplog) -> None:
    client = TestClient(M.app)
    with (
        caplog.at_level(logging.WARNING, logger="yi.auspicious_day"),
        patch("engine.yi_wiki.auspicious_day.analyze_full", side_effect=ValueError(CANARY)),
    ):
        resp = client.post(
            "/api/yi-wiki/auspicious-day",
            json={"birth_iso": "1990-05-15T10:30", "target_year": 2027, "target_month": 2},
        )
    assert resp.status_code == 422
    assert CANARY not in resp.text
    assert "ValueError" in caplog.text
    assert CANARY not in caplog.text

    caplog.clear()
    with (
        caplog.at_level(logging.WARNING, logger="yi.life_overview"),
        patch("engine.yi_wiki.life_overview.generate_life_overview", side_effect=ValueError(CANARY)),
    ):
        resp2 = client.post("/api/yi-wiki/life-overview", json={"birth_iso": "1990-05-15T10:30", "gender": "nam"})
    assert resp2.status_code == 422
    assert "ValueError" in caplog.text
    assert CANARY not in caplog.text

    caplog.clear()
    with (
        caplog.at_level(logging.WARNING, logger="yi.life_overview"),
        patch("engine.yi_wiki.life_overview.generate_life_overview", side_effect=RuntimeError(CANARY)),
    ):
        resp3 = client.post("/api/yi-wiki/life-overview", json={"birth_iso": "1990-05-15T10:30", "gender": "nam"})
    assert resp3.status_code == 500
    assert "RuntimeError" in caplog.text
    assert CANARY not in caplog.text
    assert all(r.exc_info is None for r in caplog.records if r.name == "yi.life_overview")
