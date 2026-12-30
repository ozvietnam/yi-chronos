"""Kiểm thử Đợt 62: bỏ rò `via ... tokens`, `(Engine v2)`, và `Engine đặt` khỏi giao diện người đọc."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dot62_no_telemetry_or_engine_leaks() -> None:
    pm = (ROOT / "client/webapp/src/components/laso/PheMenhNgan.vue").read_text(encoding="utf-8")
    assert "via {{ pheMenh.provider }}" not in pm
    assert "tokens</small>" not in pm

    pt = (ROOT / "client/webapp/src/components/CungPhuTheBacPhaiPanel.vue").read_text(encoding="utf-8")
    assert "(Engine v2)" not in pt

    cdk = (ROOT / "client/webapp/src/components/ChieuDomKinhPanel.vue").read_text(encoding="utf-8")
    assert "Engine đặt từng Phi Tinh" not in cdk
