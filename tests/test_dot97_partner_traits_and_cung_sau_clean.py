"""Hồi quy Đợt 97: bỏ 'paradigm' ở phu_the_partner_traits.py:348 và đồng bộ gọi 'cộng sự/đối tác' ở cung_sau.py."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_partner_traits_and_cung_sau_clean() -> None:
    pt = (ROOT / "engine/tu_vi/phu_the_partner_traits.py").read_text(encoding="utf-8")
    cs = (ROOT / "engine/tu_vi/cung_sau.py").read_text(encoding="utf-8")
    assert "bù paradigm lạc hãm" not in pt
    assert "bù thế sao lạc hãm" in pt
    assert "quan hệ kẻ dưới/đối tác" not in cs
    assert "cổ văn: kẻ dưới/bạn bè" not in cs
    assert "quan hệ cộng sự/đối tác" in cs
    assert "bạn bè/cộng sự dễ bất hòa" in cs
