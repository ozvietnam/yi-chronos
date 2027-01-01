# -*- coding: utf-8 -*-
"""Zero-PII cho api/trang_hoi_tu_routes.py:318 (đồng bộ kiểu type(exc).__name__ như dòng 177)."""
from __future__ import annotations

import ast
import logging
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app
from api.trang_hoi_tu_routes import optional_caller

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "api" / "trang_hoi_tu_routes.py"
CANARY = "CANARY_DAU_AN_NGUYEN_VAN_A_1990-05-15"


def _is_safe_type_name(node: ast.AST, exc_name: str) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "__name__"
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "type"
        and len(node.value.args) == 1
        and isinstance(node.value.args[0], ast.Name)
        and node.value.args[0].id == exc_name
    )


def test_trang_hoi_tu_ast_logs_only_type_name() -> None:
    tree = ast.parse(TARGET.read_text(encoding="utf-8"), filename=str(TARGET))
    for node in ast.walk(tree):
        if not (isinstance(node, ast.ExceptHandler) and node.name):
            continue
        exc_name = node.name
        for sub in ast.walk(node):
            if not (
                isinstance(sub, ast.Call)
                and isinstance(sub.func, ast.Attribute)
                and isinstance(sub.func.value, ast.Name)
                and sub.func.value.id == "logger"
            ):
                continue
            for arg in list(sub.args) + [kw.value for kw in sub.keywords]:
                if _is_safe_type_name(arg, exc_name):
                    continue
                for inner in ast.walk(arg):
                    assert not (isinstance(inner, ast.Name) and inner.id == exc_name), (
                        f"raw exc '{exc_name}' at line {sub.lineno}"
                    )


def test_trang_hoi_tu_dau_an_error_logs_only_type_name(caplog, monkeypatch) -> None:
    monkeypatch.setenv("YI_TRANG_HOI_TU_API_ENABLED", "1")
    client = TestClient(app)
    caller = {"source": "session", "user_id": 7, "role": "user"}
    app.dependency_overrides[optional_caller] = lambda: caller
    try:
        with (
            caplog.at_level(logging.WARNING, logger="api.trang_hoi_tu_routes"),
            patch("api.trang_hoi_tu_routes.rate_limit_caller"),
            patch("api.trang_hoi_tu_routes._list_saved", side_effect=RuntimeError(CANARY)),
            patch("api.trang_hoi_tu_routes._try_read_precomputed_cache", return_value={"status": "ok", "source": "cache"}),
        ):
            resp = client.post(
                "/api/cross-paradigm/trang-hoi-tu",
                json={"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"},
            )
    finally:
        app.dependency_overrides.pop(optional_caller, None)
    assert resp.status_code == 200
    assert CANARY not in resp.text
    recs = [r for r in caplog.records if r.name == "api.trang_hoi_tu_routes"]
    assert len(recs) == 1
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None
