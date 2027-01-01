"""Kiểm thử gắn `thong_quan` (`bridge`) hoàn tất 5/5 phép cân bằng Dụng Thần (Đợt 348)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller


def _override_caller() -> dict[str, str]:
    return {"sub": "test-dot348", "role": "user"}


def test_holistic_attaches_thong_quan_bridge_when_clashing(monkeypatch) -> None:
    import engine.bat_tu.holistic_verifier as hv

    orig = hv.verify_holistic_bat_tu

    def _with_clash(*args, **kwargs):
        out = orig(*args, **kwargs)
        out["combo_checks"] = {
            **(out.get("combo_checks") or {}),
            "adjacent_clashes": [],
            "non_adjacent_clashes": [],
            "thien_can_xung": [{"pair": "Giáp–Canh"}],
        }
        return out

    monkeypatch.setattr(hv, "verify_holistic_bat_tu", _with_clash)
    app.dependency_overrides[require_caller] = _override_caller
    try:
        resp = TestClient(app).post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1990-03-15T08:00",
                "gender": "nam",
                "timezone": "Asia/Ho_Chi_Minh",
            },
        )
        assert resp.status_code == 200, resp.text
        bridge = resp.json()["holistic"]["dung_than_method_plain"]["bridge"]
        assert bridge["code"] == "thong_quan"
        assert bridge["plain_label"] == "Mở cầu nối giữa hai lực đối đầu"
        assert bridge["tuong_doi_song_hien_dai"]
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_bridge_is_none_without_clashes(monkeypatch) -> None:
    import engine.bat_tu.holistic_verifier as hv

    orig = hv.verify_holistic_bat_tu

    def _calm(*args, **kwargs):
        out = orig(*args, **kwargs)
        out["combo_checks"] = {
            **(out.get("combo_checks") or {}),
            "adjacent_clashes": [],
            "non_adjacent_clashes": [],
            "thien_can_xung": [],
        }
        return out

    monkeypatch.setattr(hv, "verify_holistic_bat_tu", _calm)
    app.dependency_overrides[require_caller] = _override_caller
    try:
        resp = TestClient(app).post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1990-03-15T08:00",
                "gender": "nam",
                "timezone": "Asia/Ho_Chi_Minh",
            },
        )
        assert resp.status_code == 200, resp.text
        assert resp.json()["holistic"]["dung_than_method_plain"]["bridge"] is None
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_still_returns_401() -> None:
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
