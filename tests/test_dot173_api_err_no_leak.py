"""Hồi quy Đợt 173: xác nhận 11 điểm bắt ngoại lệ ở `api/tu_vi_3layer.py` (10)
và `api/tu_vi_routes.py` (1) ghi `logger.exception(...)` phía máy chủ và không trả `{e}` về client.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_RETURN_ERR_E = re.compile(r'return\s+\{[^}]*(?:\{e\}|str\(e\))[^}]*\}')


def test_tu_vi_3layer_zero_raw_exception_return() -> None:
    src = (ROOT / "api" / "tu_vi_3layer.py").read_text(encoding="utf-8")
    hits = _RETURN_ERR_E.findall(src)
    assert hits == [], f"Vẫn còn trả ngoại lệ gốc ở api/tu_vi_3layer.py: {hits}"
    assert src.count("logger.exception(") >= 10
    assert "anh thử lại" not in src


def test_tu_vi_routes_cdk_no_raw_exception_return() -> None:
    src = (ROOT / "api" / "tu_vi_routes.py").read_text(encoding="utf-8")
    assert "Lỗi lập lá số CĐK: {e}" not in src
    assert 'logger.exception("cdk nội tâm: lỗi lập lá số CĐK")' in src
