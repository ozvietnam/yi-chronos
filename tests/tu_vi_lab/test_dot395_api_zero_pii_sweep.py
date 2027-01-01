"""Đợt 395 — Xóa sạch 6 lời gọi logger.exception cuối cùng ở api/admin, hoang_cuc, thiet_ban, wiki_strata12."""
from __future__ import annotations

import ast
import logging
from pathlib import Path

from fastapi import HTTPException
import pytest

from api import thiet_ban as tb

ROOT = Path(__file__).resolve().parents[2]
TARGETS = [
    "api/admin.py",
    "api/hoang_cuc.py",
    "api/thiet_ban.py",
    "api/wiki_strata12.py",
]
CANARY = "CANARY_1990_05_15_API_SECRET_PII"


@pytest.mark.parametrize("rel", TARGETS)
def test_api_zero_logger_exception_or_exc_info(rel: str) -> None:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in ("logger", "logging"):
                assert node.func.attr != "exception", f"{rel}:{node.lineno} dùng .exception()"
                assert all(kw.arg != "exc_info" for kw in node.keywords), f"{rel}:{node.lineno} dùng exc_info="


def test_thiet_ban_run_zero_pii_canary(caplog: pytest.LogCaptureFixture) -> None:
    def _boom():
        raise RuntimeError(CANARY)

    with caplog.at_level(logging.WARNING):
        with pytest.raises(HTTPException) as exc_info:
            tb._run_thiet_ban("lap_so", _boom)
    assert exc_info.value.status_code == 500
    assert CANARY not in str(exc_info.value.detail)
    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert "RuntimeError" in joined
    assert all(r.exc_info is None for r in caplog.records)
