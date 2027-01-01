# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 429: làm sạch câu ví dụ chấn thương cá nhân khỏi
`HealthPanel.vue` (`presetChanThuong`) và `CONG_THUC_TUONG_SO` trong
`engine/dong_y/lieu_phap_tuong_so.py`, vẫn giữ nguyên công thức phổ quát.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.dong_y.lieu_phap_tuong_so import CONG_THUC_TUONG_SO

_ROOT = Path(__file__).resolve().parent.parent


def test_dot429_health_panel_preset_clean() -> None:
    vue_text = (_ROOT / "client/webapp/src/components/HealthPanel.vue").read_text(encoding="utf-8")
    assert "đứt gân" not in vue_text.lower()
    assert "mổ rồi đang hồi phục" not in vue_text.lower()
    assert "Mỏi gân cơ, đang hồi phục sau vận động" in vue_text


def test_dot429_tuong_so_formulas_clean() -> None:
    raw = json.dumps(CONG_THUC_TUONG_SO, ensure_ascii=False).lower()
    assert "đứt gân" not in raw
    assert "mỏi gân cơ, khớp gối kém linh hoạt" in raw
    assert "mỏi khớp sau chấn thương thể thao đang hồi phục" in raw
    # Công thức phổ quát cổ vai gáy vẫn giữ nguyên
    assert "cổ vai gáy" in raw
