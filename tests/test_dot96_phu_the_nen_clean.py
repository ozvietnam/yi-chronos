"""Hồi quy Đợt 96: bỏ 'Cảnh báo paradigm' ở nen.py (chiem_phu_the_summary_text) & sạch ruff F541."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_phu_the_nen_no_canh_bao_paradigm() -> None:
    text = (ROOT / "engine/tu_vi/phu_the/nen.py").read_text(encoding="utf-8")
    assert "Cảnh báo paradigm" not in text
    assert "## ⚠ Lưu ý khi đọc" in text
    assert 'lines.append("**Trường phái**: Bắc phái Trung Châu' in text
