# -*- coding: utf-8 -*-
"""Regression tests for [YICHRONOS-306-P1-03]: require_caller + owner scoping on GPS/Luc Hao/feedback routes."""
from __future__ import annotations

from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

import api.auth as auth_mod
from api.main import app
from core.config import runtime_mode_banner
from engine.gps_engine import ACTION_TEMPLATES, compute_gps_day
from engine.gps_storage import (
    PredictionAccessError,
    list_predictions,
    register_predictions,
    submit_feedback,
)
from engine.personal_quai import compute_natal_hexagram

_CLIENT = TestClient(app)


def test_eight_routes_reject_anonymous_with_401() -> None:
    assert _CLIENT.post("/api/gps-pre-register", json={}).status_code == 401
    assert _CLIENT.post("/api/gps-pre-register-with-family", json={}).status_code == 401
    assert _CLIENT.post("/api/gps-prediction-feedback", json={}).status_code == 401
    assert _CLIENT.get("/api/gps-predictions", params={"profile_hash": "000000000000"}).status_code == 401
    assert _CLIENT.get("/api/gps-accuracy", params={"profile_hash": "000000000000"}).status_code == 401
    assert _CLIENT.post("/api/feedback", json={}).status_code == 401
    assert _CLIENT.post("/api/luc-hao/save-case", json={}).status_code == 401
    assert _CLIENT.post("/api/luc-hao/feedback", json={}).status_code == 401


def test_authenticated_bad_date_returns_422(as_owner) -> None:
    r1 = _CLIENT.post(
        "/api/gps-pre-register",
        json={"birth_datetime_local": "1990-05-15T08:30", "target_date": "bad"},
    )
    assert r1.status_code == 422, r1.text
    r2 = _CLIENT.post(
        "/api/gps-pre-register-with-family",
        json={"birth_datetime_local": "1990-05-15T08:30", "target_date": "bad"},
    )
    assert r2.status_code == 422, r2.text


def test_gps_owner_isolation_blocks_idor(monkeypatch) -> None:
    target = (date.today() + timedelta(days=20)).isoformat()
    natal = compute_natal_hexagram("1992-03-11T09:15:00", "Asia/Ho_Chi_Minh")
    gps = compute_gps_day(natal, date.fromisoformat(target), "Asia/Ho_Chi_Minh", min_score_for_trigger=40)
    assert gps.triggers, "Expected at least one trigger"

    user_a = {"user_id": 101, "email": "a@example.test", "role": "user", "display_name": "A"}
    user_b = {"user_id": 202, "email": "b@example.test", "role": "user", "display_name": "B"}
    owner = {"user_id": 1, "email": "owner@example.test", "role": "owner", "display_name": "Owner"}

    # User A registers predictions
    monkeypatch.setattr(auth_mod, "get_current_user", lambda request: user_a)
    reg = _CLIENT.post(
        "/api/gps-pre-register",
        json={"birth_datetime_local": "1992-03-11T09:15:00", "target_date": target, "min_score": 40},
    )
    assert reg.status_code == 200, reg.text
    reg_body = reg.json()
    assert reg_body["status"] == "registered"
    profile_hash = reg_body["profile_hash"]
    pred_id = reg_body["receipts"][0]["prediction_id"]

    # User A sees own predictions
    list_a = _CLIENT.get("/api/gps-predictions", params={"profile_hash": profile_hash})
    assert list_a.status_code == 200
    assert list_a.json()["count"] >= 1

    # Duplicate registration returns clean Vietnamese without hash leak
    dup = _CLIENT.post(
        "/api/gps-pre-register",
        json={"birth_datetime_local": "1992-03-11T09:15:00", "target_date": target, "min_score": 40},
    )
    assert dup.status_code == 200
    assert dup.json()["status"] == "duplicate"
    assert "Trigger already registered" not in dup.json()["message"]

    # User B cannot read User A's predictions or submit feedback on them
    monkeypatch.setattr(auth_mod, "get_current_user", lambda request: user_b)
    list_b = _CLIENT.get("/api/gps-predictions", params={"profile_hash": profile_hash})
    assert list_b.status_code == 200
    assert list_b.json()["count"] == 0

    fb_b = _CLIENT.post(
        "/api/gps-prediction-feedback",
        json={"prediction_id": pred_id, "response_enum": "matched"},
    )
    assert fb_b.status_code == 403

    acc_b = _CLIENT.get("/api/gps-accuracy", params={"profile_hash": profile_hash})
    assert acc_b.status_code == 200
    assert acc_b.json()["total_feedback"] == 0

    # Legacy owner-less record is hidden from non-owner User B but visible to Owner
    legacy_gps = compute_gps_day(
        natal,
        date.today() + timedelta(days=21),
        "Asia/Ho_Chi_Minh",
        min_score_for_trigger=40,
    )
    legacy_receipts = register_predictions(legacy_gps, owner_user_id=None)
    assert legacy_receipts
    assert _CLIENT.get("/api/gps-predictions", params={"profile_hash": profile_hash}).json()["count"] == 0

    monkeypatch.setattr(auth_mod, "get_current_user", lambda request: owner)
    owner_rows = _CLIENT.get("/api/gps-predictions", params={"profile_hash": profile_hash}).json()["predictions"]
    owner_ids = {r["prediction_id"] for r in owner_rows}
    assert pred_id in owner_ids
    assert legacy_receipts[0]["prediction_id"] in owner_ids

    # Direct storage helper enforces non-owner access failure & limit<=0 cleanly
    with pytest.raises(PredictionAccessError):
        submit_feedback(pred_id, "matched", owner_user_id="202", is_owner=False)
    assert list_predictions(profile_hash, limit=0, owner_user_id="101", is_owner=False) == []
    assert list_predictions(profile_hash, limit=-5, owner_user_id="101", is_owner=False) == []

    # Real past prediction with feedback by User A stays invisible to User B in /api/gps-accuracy
    from sqlalchemy import update
    from data.database import engine, gps_prediction

    past_day = (date.today() - timedelta(days=2)).isoformat()
    with engine.begin() as conn:
        conn.execute(
            update(gps_prediction)
            .where(gps_prediction.c.prediction_id == pred_id)
            .values(for_date=past_day)
        )
    monkeypatch.setattr(auth_mod, "get_current_user", lambda request: user_a)
    fb_a = _CLIENT.post(
        "/api/gps-prediction-feedback",
        json={"prediction_id": pred_id, "response_enum": "matched"},
    )
    assert fb_a.status_code == 200 and fb_a.json()["status"] == "stored"
    assert _CLIENT.get("/api/gps-accuracy", params={"profile_hash": profile_hash}).json()["total_feedback"] == 1

    monkeypatch.setattr(auth_mod, "get_current_user", lambda request: user_b)
    assert _CLIENT.get("/api/gps-accuracy", params={"profile_hash": profile_hash}).json()["total_feedback"] == 0

    monkeypatch.setattr(auth_mod, "get_current_user", lambda request: owner)
    assert _CLIENT.get("/api/gps-accuracy", params={"profile_hash": profile_hash}).json()["total_feedback"] == 1


def test_gps_vietnamese_copy_clean() -> None:
    banner = runtime_mode_banner()
    msg = str(banner["message"])
    for bad in ("single-user", "prediction", "pre-registered", "GPS", "Output", "validation"):
        assert bad.lower() not in msg.lower(), (bad, msg)

    bad_terms = (
        "scope",
        "output",
        "chốt deal",
        "cash flow",
        "networking",
        "protocol",
        "diet/exercise",
        "routine",
        "hydrate",
        "massage",
        "caffeine",
        "stress",
        "brainstorm",
        "feedback",
        "outline",
        "morph",
        "workspace",
        "test một",
        "event",
        "idea",
    )
    for domain, bands in ACTION_TEMPLATES.items():
        for band, items in bands.items():
            for text in items:
                low = text.lower()
                for bad in bad_terms:
                    assert bad not in low, (domain, band, bad, text)
    natal = compute_natal_hexagram("1992-03-11T09:15:00", "Asia/Ho_Chi_Minh")
    gps = compute_gps_day(natal, date.today() + timedelta(days=3), "Asia/Ho_Chi_Minh", min_score_for_trigger=40)
    assert "score " not in gps.composed_summary.lower()
