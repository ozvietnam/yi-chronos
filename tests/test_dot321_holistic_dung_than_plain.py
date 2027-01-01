"""Kiểm thử nối Cặp Hình Tượng Kép Dụng/Hỉ/Kỵ thần vào `/api/bat-tu/holistic` (Đợt 321)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller


def _override_caller() -> dict[str, str]:
    return {"sub": "test-dot321", "role": "user"}


def test_holistic_endpoint_attaches_dung_than_plain() -> None:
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
        dtp = resp.json()["holistic"]["dung_than_plain"]
        assert set(dtp.keys()) == {"dung", "hy", "ky"}
        assert dtp["dung"]["element"] == "mộc"
        assert dtp["hy"]["element"] == "thủy"
        assert dtp["ky"]["element"] == "kim"
        assert "không phải xui xẻo" in dtp["ky"]["role"]["dieu_tiet"].lower()
        for entry in dtp.values():
            assert entry["role"]["tuong_thien_nhien"] and entry["role"]["tuong_doi_song_hien_dai"]
            assert entry["element_plain"]["plain_role"]
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_still_returns_401_without_caller() -> None:
    app.dependency_overrides.pop(require_caller, None)
    resp = TestClient(app).post(
        "/api/bat-tu/holistic",
        json={
            "birth_datetime_local": "1990-03-15T08:00",
            "gender": "nam",
            "timezone": "Asia/Ho_Chi_Minh",
        },
    )
    assert resp.status_code == 401
