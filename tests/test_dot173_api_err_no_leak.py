"""Hồi quy Đợt 173 (cập nhật theo chuẩn Zero-PII mới): xác nhận các điểm bắt ngoại lệ ở
`api/tu_vi_3layer.py` và `api/tu_vi_routes.py` chỉ ghi tên lớp ngoại lệ (`type(...).__name__`),
không còn `logger.exception(...)` và không trả `{e}` về client.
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
    assert "logger.exception(" not in src
    assert len(re.findall(r"type\([a-zA-Z_]+\)\.__name__", src)) >= 10
    assert "anh thử lại" not in src


def test_tu_vi_routes_cdk_no_raw_exception_return() -> None:
    src = (ROOT / "api" / "tu_vi_routes.py").read_text(encoding="utf-8")
    assert "Lỗi lập lá số CĐK: {e}" not in src
    assert "logger.exception(" not in src
    assert 'logger.warning("cdk nội tâm: lỗi lập lá số CĐK (%s)", type(exc).__name__)' in src
