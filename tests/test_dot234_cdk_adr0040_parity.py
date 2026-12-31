# -*- coding: utf-8 -*-
"""Đo kiểm thực tế ADR-0040 (1943–1975) trên cả /api/tu-vi/cast và /api/tu-vi/q4/chieu-dom-kinh/cast."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller


def test_adr0040_tvds_and_cdk_flip_hour_and_menh_branch() -> None:
    client = TestClient(app)
    prev = app.dependency_overrides.get(require_caller)
    app.dependency_overrides[require_caller] = lambda: {"id": 1, "user_id": 1, "role": "user", "tier": "free"}
    try:
        birth = "1970-06-15T01:30"
        tv_hcm = client.post(
            "/api/tu-vi/cast",
            json={"birth_datetime_local": birth, "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"},
        )
        tv_gmt8 = client.post(
            "/api/tu-vi/cast",
            json={"birth_datetime_local": birth, "gender": "nam", "timezone": "Etc/GMT-8"},
        )
        assert tv_hcm.status_code == 200, tv_hcm.text
        assert tv_gmt8.status_code == 200, tv_gmt8.text
        la_hcm = tv_hcm.json()["la_so"]
        la_gmt8 = tv_gmt8.json()["la_so"]
        assert la_hcm["menh_branch"] != la_gmt8["menh_branch"], (
            la_hcm["menh_branch"],
            la_gmt8["menh_branch"],
        )

        cdk_hcm = client.post(
            "/api/tu-vi/q4/chieu-dom-kinh/cast",
            json={"birth_datetime_local": birth, "gender": "nam", "timezone": "Asia/Ho_Chi_Minh", "name": "Test"},
        )
        cdk_gmt8 = client.post(
            "/api/tu-vi/q4/chieu-dom-kinh/cast",
            json={"birth_datetime_local": birth, "gender": "nam", "timezone": "Etc/GMT-8", "name": "Test"},
        )
        assert cdk_hcm.status_code == 200, cdk_hcm.text
        assert cdk_gmt8.status_code == 200, cdk_gmt8.text
        j_hcm = cdk_hcm.json()
        j_gmt8 = cdk_gmt8.json()
        assert j_hcm["hour_branch"] == "Sửu"
        assert j_gmt8["hour_branch"] == "Tý"
        assert j_hcm["menh_branch"] == "Dậu"
        assert j_gmt8["menh_branch"] == "Thân"
    finally:
        if prev is None:
            app.dependency_overrides.pop(require_caller, None)
        else:
            app.dependency_overrides[require_caller] = prev
