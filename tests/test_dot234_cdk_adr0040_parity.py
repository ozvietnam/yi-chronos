# -*- coding: utf-8 -*-
"""Đo kiểm thực tế ADR-0040 (1943–1975) & sửa lỗi P1 khách HTTP 401 khi gửi kèm person_key trên CDK."""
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
        assert la_hcm["menh_branch"] == "Tỵ"
        assert la_hcm["than_branch"] == "Mùi"
        assert la_gmt8["menh_branch"] == "Ngọ"
        assert la_gmt8["than_branch"] == "Ngọ"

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


def test_guest_cdk_cast_and_eval_401_on_person_key_only_vs_200_with_birth_and_person_key() -> None:
    client = TestClient(app)
    old_payload = {"person_key": "t1"}
    new_payload = {
        "person_key": "t1",
        "birth_datetime_local": "1970-06-15T01:30",
        "gender": "nam",
        "timezone": "Etc/GMT-8",
        "name": "Khách",
    }
    for ep in ("/api/tu-vi/q4/chieu-dom-kinh/cast", "/api/tu-vi/q4/cdk/eval-cach-cuc"):
        r_old = client.post(ep, json=old_payload)
        assert r_old.status_code == 401, (ep, r_old.status_code, r_old.text)
        r_new = client.post(ep, json=new_payload)
        assert r_new.status_code == 200, (ep, r_new.status_code, r_new.text)
        data = r_new.json()
        assert data["menh_branch"] == "Thân", (ep, data)
        if ep.endswith("/cast"):
            assert data["hour_branch"] == "Tý", data
        else:
            assert data["birth_hour_branch"] == "Tý", data
