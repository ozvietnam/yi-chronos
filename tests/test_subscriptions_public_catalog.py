"""Kiểm thử danh mục tính năng VIP công khai (ẩn chi phí nội bộ & tên model AI)."""
from __future__ import annotations

from engine.subscriptions import list_features, list_features_public

_FORBIDDEN_PUBLIC_TOKENS = ("deepseek", "section", "chars", "sage", "arbiter", "cost_estimate_usd")


def test_list_features_admin_vs_public() -> None:
    admin_items = list_features()
    public_items = list_features_public()
    assert len(admin_items) == len(public_items) == 3
    for adm, pub in zip(admin_items, public_items):
        assert "cost_estimate_usd" in adm
        assert "cost_estimate_usd" not in pub
        assert adm["feature_id"] == pub["feature_id"]
        blob = f"{pub.get('name_vi', '')} {pub.get('description', '')}".lower()
        for tok in _FORBIDDEN_PUBLIC_TOKENS:
            assert tok not in blob, (pub["feature_id"], tok)


def test_my_vip_features_anonymous_uses_public_catalog() -> None:
    from fastapi.testclient import TestClient
    from api.main import app

    r = TestClient(app).get("/api/user/my-vip-features")
    assert r.status_code == 200
    data = r.json()
    assert data["catalog"] == list_features_public()
    for item in data["catalog"]:
        assert "cost_estimate_usd" not in item


def test_tu_vi_routes_sanitize_value_and_key_errors(monkeypatch) -> None:
    from fastapi.testclient import TestClient
    from api.main import app
    from api.tu_vi_routes import require_caller
    import engine.tu_vi.van_han as vh

    def _boom_key(*_a, **_kw):
        raise KeyError("secret_internal_dict_key")

    def _boom_val(*_a, **_kw):
        raise ValueError("internal_trace_token")

    monkeypatch.setattr(vh, "life_arc", _boom_key)
    monkeypatch.setattr(vh, "van_han_luan", _boom_val)

    app.dependency_overrides[require_caller] = lambda: {"user_id": 1, "role": "user"}
    try:
        c = TestClient(app)
        r1 = c.post("/api/tu-vi/van-han", json={"birth_datetime_local": "1990-05-15T10:30:00", "tang": "life_arc"})
        assert r1.status_code == 200 and r1.json()["status"] == "error"
        assert "secret_internal_dict_key" not in r1.text

        r2 = c.post("/api/tu-vi/van-han", json={"birth_datetime_local": "1990-05-15T10:30:00", "tang": "dai_van", "want_llm": False})
        assert r2.status_code == 200 and r2.json()["status"] == "error"
        assert "internal_trace_token" not in r2.text
    finally:
        app.dependency_overrides.pop(require_caller, None)
