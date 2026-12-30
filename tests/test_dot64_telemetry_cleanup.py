"""Kiểm thử Đợt 64: bỏ nốt rò `Provider:`/`Mô hình:`/`Từ mã:` ở `ChieuDomKinhPanel.vue` & `LuuVanDashboard.vue`."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dot64_no_provider_model_token_leaks() -> None:
    cdk = (ROOT / "client/webapp/src/components/ChieuDomKinhPanel.vue").read_text(encoding="utf-8")
    assert "Provider: {{ getDeepInterpSlot" not in cdk
    assert "Đã lưu wiki ✓" not in cdk

    lvd = (ROOT / "client/webapp/src/components/wiki/LuuVanDashboard.vue").read_text(encoding="utf-8")
    assert "llmMeta.provider" not in lvd
    assert "llmMeta.model" not in lvd
    assert "llmMeta.tokens" not in lvd
