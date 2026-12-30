"""Hồi quy Đợt 91: bỏ 'Paradigm / KHÔNG predict / section' ở thông điệp hiển thị của Phu Thê."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BAN_RE = re.compile(r"\b(Paradigm|predict|section\s+\d)\b", re.IGNORECASE)


def test_phu_the_disclaimers_pure_vietnamese() -> None:
    nen = (ROOT / "engine/tu_vi/phu_the/nen.py").read_text(encoding="utf-8")
    tc = (ROOT / "engine/tu_vi/phu_the/trong_cung.py").read_text(encoding="utf-8")

    # Kiểm đúng khối iron_rule_disclaimer & iron_rule (giữ nguyên tên khóa JSON).
    m_nen = re.search(r'"iron_rule_disclaimer":\s*\((.*?)\),', nen, re.DOTALL)
    m_tc = re.search(r'"iron_rule":\s*\((.*?)\),', tc, re.DOTALL)
    assert m_nen is not None, "Không tìm thấy iron_rule_disclaimer trong nen.py"
    assert m_tc is not None, "Không tìm thấy iron_rule trong trong_cung.py"

    assert not BAN_RE.search(m_nen.group(1)), f"Còn từ Anh ở nen.py: {m_nen.group(1)}"
    assert not BAN_RE.search(m_tc.group(1)), f"Còn từ Anh ở trong_cung.py: {m_tc.group(1)}"
    assert "Cách đọc Bắc phái Trung Châu là đọc ĐỒNG DẠNG, KHÔNG dự đoán tuyệt đối." in m_nen.group(1)
    assert "Cách đọc Bắc Phái Trung Châu (Vương Đình Chi) là đọc ĐỒNG DẠNG," in m_tc.group(1)
    assert "Sáu quy luật tổng hợp từ mục 5.3 và 3.x trong sách." in m_tc.group(1)
