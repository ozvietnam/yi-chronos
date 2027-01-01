"""Kiểm thử nối phương pháp Dụng Thần (`dung_than_method_plain`) vào `/api/bat-tu/holistic` (Đợt 336)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller


def _override_caller() -> dict[str, str]:
    return {"sub": "test-dot336", "role": "user"}


def _payload() -> dict[str, str]:
    return {
        "birth_datetime_local": "1990-03-15T08:00",
        "gender": "nam",
        "timezone": "Asia/Ho_Chi_Minh",
    }


def test_holistic_endpoint_attaches_dung_than_method_plain() -> None:
    app.dependency_overrides[require_caller] = _override_caller
    try:
        resp = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
        assert resp.status_code == 200, resp.text
        body = resp.json()["holistic"]
        assert "dung_than_plain" in body
        mp = body["dung_than_method_plain"]
        assert set(mp.keys()) == {"primary", "climate"}
        assert mp["primary"]["code"] == "phu_uc"
        assert mp["climate"]["code"] == "dieu_hau"
        for item in (mp["primary"], mp["climate"]):
            assert item["tuong_thien_nhien"]
            assert item["tuong_doi_song_hien_dai"]
            assert item["dieu_tiet"]
            assert "không phải bùa chú" in item["epistemic_note_vi"].lower()
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_maps_special_pattern_and_missing_climate(monkeypatch) -> None:
    import engine.bat_tu as bat_tu_mod

    orig_cast = bat_tu_mod.cast_bat_tu

    def _fake_special(**kwargs):
        chart = orig_cast(**kwargs)
        chart["dung_than"] = {
            **chart["dung_than"],
            "phuong_phap": "cách đặc biệt",
            "dieu_hau": None,
        }
        return chart

    monkeypatch.setattr(bat_tu_mod, "cast_bat_tu", _fake_special)
    app.dependency_overrides[require_caller] = _override_caller
    try:
        resp = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
        assert resp.status_code == 200, resp.text
        mp = resp.json()["holistic"]["dung_than_method_plain"]
        assert mp["primary"]["code"] == "chuyen_vuong_tong"
        assert mp["climate"] is None
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_unknown_method_returns_none(monkeypatch) -> None:
    import engine.bat_tu as bat_tu_mod

    orig_cast = bat_tu_mod.cast_bat_tu

    def _fake_unknown(**kwargs):
        chart = orig_cast(**kwargs)
        chart["dung_than"] = {
            **chart["dung_than"],
            "phuong_phap": "chưa_biết",
            "dieu_hau": None,
        }
        return chart

    monkeypatch.setattr(bat_tu_mod, "cast_bat_tu", _fake_unknown)
    app.dependency_overrides[require_caller] = _override_caller
    try:
        resp = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
        assert resp.status_code == 200, resp.text
        mp = resp.json()["holistic"]["dung_than_method_plain"]
        assert mp == {"primary": None, "climate": None}
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_still_returns_401_without_caller() -> None:
    app.dependency_overrides.pop(require_caller, None)
    resp = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
    assert resp.status_code == 401


def test_holistic_guards_unhashable_and_non_dict_dung_than(monkeypatch) -> None:
    import engine.bat_tu as bat_tu_mod

    orig_cast = bat_tu_mod.cast_bat_tu

    for bad_dt in ({"phuong_phap": ["không-hash-được"], "dieu_hau": None}, None, "bad"):
        def _fake(_bad=bad_dt, **kwargs):
            chart = orig_cast(**kwargs)
            chart["dung_than"] = _bad
            return chart

        monkeypatch.setattr(bat_tu_mod, "cast_bat_tu", _fake)
        app.dependency_overrides[require_caller] = _override_caller
        try:
            resp = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
            assert resp.status_code == 200, resp.text
            assert resp.json()["holistic"]["dung_than_method_plain"] == {
                "primary": None,
                "climate": None,
            }
        finally:
            app.dependency_overrides.pop(require_caller, None)
