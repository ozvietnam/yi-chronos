"""Kiểm thử hồi quy Ca 383:
- [383-UI-CB-01]: CSS toàn cục loại trừ checkbox/radio khỏi width:100% / min-height:38px.
- [383-GD-FAM-01]: FamilySystemPanel dùng 'chia 8 lấy dư' / 'chia 6 lấy dư' thay 'mod 8' / 'mod 6'.
- [383-MONO-01]: pack_tu_vi.json (Chuyên khảo #112/#115) không còn TF-IDF / LOOCV / Barnum tĩnh.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_global_css_excludes_checkbox_and_radio() -> None:
    css = (ROOT / "client/webapp/src/styles/main.css").read_text(encoding="utf-8")
    assert 'input:where(:not([type="checkbox"]):not([type="radio"]))' in css
    assert 'input[type="checkbox"]' in css
    assert 'input[type="radio"]' in css
    assert "min-height: 0;" in css


def test_family_system_panel_uses_plain_remainder_copy() -> None:
    vue = (ROOT / "client/webapp/src/components/FamilySystemPanel.vue").read_text(encoding="utf-8")
    assert "mod 8" not in vue
    assert "mod 6" not in vue
    assert "chia 8 lấy dư" in vue
    assert "chia 6 lấy dư" in vue


def test_pack_tu_vi_monographs_have_no_ml_jargon() -> None:
    raw = (ROOT / "engine/yi_wiki/packs/pack_tu_vi.json").read_text(encoding="utf-8")
    data = json.loads(raw)
    assert data
    for bad in ("TF-IDF", "LOOCV", "Barnum tĩnh"):
        assert bad not in raw, bad
