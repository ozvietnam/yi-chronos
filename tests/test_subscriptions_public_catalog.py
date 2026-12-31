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
