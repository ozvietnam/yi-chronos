# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy bảo mật Đợt 99 & 105 — ẩn chi tiết ngoại lệ ở toàn bộ api/thiet_ban.py."""
from __future__ import annotations

import logging
from unittest.mock import patch
from zoneinfo import ZoneInfoNotFoundError

from fastapi.testclient import TestClient

from api.main import app


def test_thiet_ban_luan_dieu_van_hides_exception_details(caplog) -> None:
    client = TestClient(app)
    caplog.set_level(logging.WARNING, logger="api.thiet_ban")
    with (
        patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "user"}),
        patch(
            "engine.thiet_ban.luan_dieu_van.luan_dieu_van",
            side_effect=RuntimeError("/Users/secret/boom.py"),
        ),
    ):
        resp = client.post(
            "/api/thiet-ban/luan-dieu-van",
            json={"items": [{"so": 1001, "zh": "天干地支"}]},
        )
    assert resp.status_code == 500, (resp.status_code, resp.text)
    assert "/Users/" not in resp.text
    assert "boom" not in resp.text
    assert resp.json().get("detail") == "Không thể luận điều văn lúc này."
    assert any("Lỗi luận điều văn Thiết Bản (1 mục, RuntimeError)" in r.getMessage() for r in caplog.records)
    assert all(r.exc_info is None for r in caplog.records)


def test_thiet_ban_helper_splits_400_validation_vs_500_hidden(caplog) -> None:
    client = TestClient(app)
    caplog.set_level(logging.WARNING, logger="api.thiet_ban")
    with patch(
        "engine.thiet_ban.bat_quai_gia_tac.truoc_sau_que",
        side_effect=ValueError("/Users/secret/bad-input.py"),
    ):
        r400 = client.post("/api/thiet-ban/truoc-sau-que", json={"birth_datetime_local": "bad"})
    assert r400.status_code == 400
    assert "/Users/" not in r400.text
    assert r400.json().get("detail") == "Tham số không hợp lệ cho Tiền hậu quái."

    with patch(
        "engine.thiet_ban.bat_quai_gia_tac.truoc_sau_que",
        side_effect=ZoneInfoNotFoundError("Bad/Zone"),
    ):
        rtz = client.post("/api/thiet-ban/truoc-sau-que", json={"birth_datetime_local": "1990-01-01T08:00", "timezone": "Bad/Zone"})
    assert rtz.status_code == 400
    assert "Bad/Zone" not in rtz.text

    with patch(
        "engine.thiet_ban.bat_quai_gia_tac.truoc_sau_que",
        side_effect=RuntimeError("/Users/secret/internal.py"),
    ):
        r500 = client.post("/api/thiet-ban/truoc-sau-que", json={"birth_datetime_local": "1990-01-01T08:00"})
    assert r500.status_code == 500
    assert "/Users/" not in r500.text
    assert "internal" not in r500.text
    assert r500.json().get("detail") == "Không thể tính Tiền hậu quái lúc này."
    assert any("Lỗi nội bộ Thiết Bản (Tiền hậu quái, RuntimeError)" in r.getMessage() for r in caplog.records)
    assert all(r.exc_info is None for r in caplog.records)
