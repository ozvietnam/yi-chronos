"""Kiểm thử nối động 63 Định Lý Gốc Trung Đạo vào `/api/bat-tu/holistic` (Đợt 416)."""

from __future__ import annotations

import re

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller

_HAN_RE = re.compile(r"[\u4e00-\u9fff]+")


def _override_caller() -> dict[str, str]:
    return {"sub": "test-dot416", "role": "user"}


def _payload(dt: str = "1990-03-15T08:00") -> dict[str, str]:
    return {
        "birth_datetime_local": dt,
        "gender": "nam",
        "timezone": "Asia/Ho_Chi_Minh",
    }


def test_holistic_attaches_dinh_ly_van_hanh_balanced_and_extreme() -> None:
    app.dependency_overrides[require_caller] = _override_caller
    try:
        client = TestClient(app)

        # 1990-03-15T08:00: ty_le_phe_minh ~50.3% (can_bang) -> bat_tu_dieu_hau
        resp_bal = client.post("/api/bat-tu/holistic", json=_payload("1990-03-15T08:00"))
        assert resp_bal.status_code == 200, resp_bal.text
        dls_bal = resp_bal.json()["holistic"]["dinh_ly_van_hanh"]
        assert isinstance(dls_bal, list) and 2 <= len(dls_bal) <= 3
        assert dls_bal[0]["id"] == "bat_tu_dieu_hau"
        assert dls_bal[0]["mon"] == "Bát Tự"
        assert not _HAN_RE.search(str(dls_bal))

        # 1980-10-15T08:00: ty_le_phe_minh ~88.6% (adr0042_extreme >= 80%) -> bat_tu_thap_than_can_bang
        resp_ext = client.post("/api/bat-tu/holistic", json=_payload("1980-10-15T08:00"))
        assert resp_ext.status_code == 200, resp_ext.text
        dls_ext = resp_ext.json()["holistic"]["dinh_ly_van_hanh"]
        assert isinstance(dls_ext, list) and 2 <= len(dls_ext) <= 3
        assert dls_ext[0]["id"] == "bat_tu_thap_than_can_bang"
        assert dls_ext[0]["ten"] and dls_ext[0]["ly_do_khop"]
        assert "1980-10-15" not in str(dls_ext)
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_dinh_ly_weak_zone_and_bad_dma_guards(monkeypatch) -> None:
    import engine.bat_tu as bat_tu_mod

    orig_cast = bat_tu_mod.cast_bat_tu

    def _fake_weak(**kwargs):
        chart = orig_cast(**kwargs)
        chart["ngu_hanh"] = {
            **chart["ngu_hanh"],
            "day_master_assessment": {"ty_le_phe_minh": 31.5},
        }
        return chart

    monkeypatch.setattr(bat_tu_mod, "cast_bat_tu", _fake_weak)
    app.dependency_overrides[require_caller] = _override_caller
    try:
        resp_weak = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
        assert resp_weak.status_code == 200, resp_weak.text
        dls_weak = resp_weak.json()["holistic"]["dinh_ly_van_hanh"]
        assert dls_weak[0]["id"] == "bat_tu_dung_than"

        for bad_val in (True, float("nan"), float("inf"), "bad", None):
            def _fake_bad(_v=bad_val, **kwargs):
                chart = orig_cast(**kwargs)
                chart["ngu_hanh"] = {
                    **chart["ngu_hanh"],
                    "day_master_assessment": {"ty_le_phe_minh": _v},
                }
                return chart

            monkeypatch.setattr(bat_tu_mod, "cast_bat_tu", _fake_bad)
            resp_bad = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
            assert resp_bad.status_code == 200, resp_bad.text
            dls_bad = resp_bad.json()["holistic"]["dinh_ly_van_hanh"]
            assert isinstance(dls_bad, list) and len(dls_bad) >= 2
            assert dls_bad[0]["id"] == "bat_tu_dieu_hau"
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_dinh_ly_fallback_empty_on_matcher_error(monkeypatch) -> None:
    import engine.tinh_hoa.dinh_ly_matcher as matcher_mod

    def _boom(*_args, **_kwargs):
        raise RuntimeError("secret-internal-detail")

    monkeypatch.setattr(matcher_mod, "chon_dinh_ly_van_hanh", _boom)
    app.dependency_overrides[require_caller] = _override_caller
    try:
        resp = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
        assert resp.status_code == 200, resp.text
        assert resp.json()["holistic"]["dinh_ly_van_hanh"] == []
        assert "secret-internal-detail" not in resp.text
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_dinh_ly_keeps_401_without_caller() -> None:
    app.dependency_overrides.pop(require_caller, None)
    resp = TestClient(app).post("/api/bat-tu/holistic", json=_payload())
    assert resp.status_code == 401
