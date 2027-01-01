"""Kiểm thử gắn Cặp Hình Tượng Kép vào `engine/bat_tu/compatibility.py` (Đợt 343)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller
from engine.bat_tu import cast_bat_tu
from engine.bat_tu.compatibility import analyze_compatibility


def _override_caller() -> dict[str, str]:
    return {"sub": "test-dot343", "role": "user"}


def _compat_payload() -> dict[str, object]:
    return {
        "person_a_birth": "1990-03-15T08:00",
        "person_a_gender": "nam",
        "person_b_birth": "1991-06-10T09:00",
        "person_b_gender": "nữ",
        "timezone": "Asia/Ho_Chi_Minh",
        "relationship_type": "partner",
    }


def test_analyze_compatibility_attaches_additive_plain_dual() -> None:
    chart_a = cast_bat_tu(
        birth_datetime_local="1990-03-15T08:00",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    chart_b = cast_bat_tu(
        birth_datetime_local="1992-08-20T14:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nữ",
    )
    res = analyze_compatibility(chart_a, chart_b, "hôn nhân")
    nap_am = res["nap_am"]
    assert nap_am["a"]["plain_dual"]["plain_label"]
    assert nap_am["b"]["plain_dual"]["plain_label"]
    assert nap_am["a"]["plain_dual"]["tuong_doi_song_hien_dai"]
    assert nap_am["b"]["plain_dual"]["tuong_doi_song_hien_dai"]
    assert "relation_plain" in nap_am

    dm = res["day_master_compat"]
    assert dm["a_plain"]["tuong_doi_song_hien_dai"]
    assert dm["b_plain"]["tuong_doi_song_hien_dai"]
    assert "relation_plain" in dm

    # Khóa chiều nghịch B sinh A / B khắc A (đóng P3 #1656):
    # Đổi thứ tự (chart_b, chart_a) vẫn giữ nguyên relation_plain khác None khi khác hành.
    rev = analyze_compatibility(chart_b, chart_a, "hôn nhân")
    if nap_am["a"]["element"] != nap_am["b"]["element"]:
        assert nap_am["relation_plain"] is not None
        assert rev["nap_am"]["relation_plain"] == nap_am["relation_plain"]
    if chart_a["tu_tru"]["day_master"]["element"] != chart_b["tu_tru"]["day_master"]["element"]:
        assert dm["relation_plain"] is not None
        assert rev["day_master_compat"]["relation_plain"] == dm["relation_plain"]


def test_compatibility_api_keeps_401_and_exposes_plain_dual() -> None:
    app.dependency_overrides.pop(require_caller, None)
    assert TestClient(app).post("/api/bat-tu/compatibility", json=_compat_payload()).status_code == 401

    app.dependency_overrides[require_caller] = _override_caller
    try:
        resp = TestClient(app).post("/api/bat-tu/compatibility", json=_compat_payload())
        assert resp.status_code == 200, resp.text
        body = resp.json()
        compat = body.get("compatibility") or body
        assert compat["nap_am"]["a"]["plain_dual"]["plain_label"]
        assert compat["nap_am"]["b"]["plain_dual"]["plain_label"]
        assert compat["day_master_compat"]["a_plain"]["plain_label"]
        assert compat["day_master_compat"]["b_plain"]["plain_label"]
    finally:
        app.dependency_overrides.pop(require_caller, None)
