"""Kiểm thử nối Cặp Hình Tượng Kép cốt lõi (Thiên Can, Ngũ Hành, Thập Thần lộ) vào `/api/bat-tu/holistic` (Đợt 312)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller


def _override_caller() -> dict[str, str]:
    return {"sub": "test-dot312", "role": "user"}


def test_holistic_endpoint_attaches_core_plain_pairs() -> None:
    app.dependency_overrides[require_caller] = _override_caller
    try:
        client = TestClient(app)
        resp = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1990-03-15T08:00",
                "gender": "nam",
                "timezone": "Asia/Ho_Chi_Minh",
            },
        )
        assert resp.status_code == 200, resp.text
        holistic = resp.json()["holistic"]

        # 1990-03-15T08:00 -> Nhật Chủ Kỷ Thổ
        dm = holistic["day_master_plain"]
        assert dm is not None
        assert dm["canonical_name"] == "Kỷ"
        assert dm["plain_label"] and dm["tuong_thien_nhien"] and dm["tuong_doi_song_hien_dai"]

        el = holistic["day_element_plain"]
        assert el is not None
        assert el["element"] == "thổ"
        assert el["plain_role"] and el["when_excess"] and el["when_low"]

        tt = holistic["pillars_thap_than_plain"]
        assert set(tt.keys()) == {"year", "month", "hour"}
        assert tt["year"]["canonical_name"] == "Thương Quan"
        assert tt["month"]["canonical_name"] == "Tỷ Kiên"
        assert tt["hour"]["canonical_name"] == "Kiếp Tài"
        for entry in tt.values():
            assert entry["plain_label"] and entry["tuong_thien_nhien"] and entry["tuong_doi_song_hien_dai"]
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_still_requires_auth_401() -> None:
    app.dependency_overrides.pop(require_caller, None)
    client = TestClient(app)
    resp = client.post(
        "/api/bat-tu/holistic",
        json={
            "birth_datetime_local": "1990-03-15T08:00",
            "gender": "nam",
            "timezone": "Asia/Ho_Chi_Minh",
        },
    )
    assert resp.status_code == 401
