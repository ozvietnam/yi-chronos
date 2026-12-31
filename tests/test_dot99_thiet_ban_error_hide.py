# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy bảo mật Đợt 99 — ẩn chi tiết ngoại lệ ở POST /api/thiet-ban/luan-dieu-van."""
from __future__ import annotations

from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app


def test_thiet_ban_luan_dieu_van_hides_exception_details() -> None:
    client = TestClient(app)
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
