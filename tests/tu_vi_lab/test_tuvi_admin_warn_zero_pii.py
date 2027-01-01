# -*- coding: utf-8 -*-
"""Zero-PII cho 4 cảnh báo logger.warning còn lại ở api/admin.py (430, 622, 769, 803)."""
from __future__ import annotations

import ast
import logging
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from api.main import app

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "api" / "admin.py"
CANARY = "CANARY_ADMIN_PATH_SECRET_1990-05-15"


def _is_logger_receiver(node: ast.AST) -> bool:
    if isinstance(node, ast.Name):
        return node.id in ("_log", "log", "logger", "logging")
    if isinstance(node, ast.Attribute):
        return node.attr in ("_log", "log", "logger")
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        return node.func.attr == "getLogger"
    return False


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


def test_admin_ast_zero_raw_exc_or_traceback_in_logs() -> None:
    tree = ast.parse(TARGET.read_text(encoding="utf-8"), filename=str(TARGET))
    violations: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "exception" and _is_logger_receiver(node.func.value):
                violations.append(f"api/admin.py:{node.lineno}: .exception()")
            if _is_logger_receiver(node.func.value):
                for kw in node.keywords:
                    if kw.arg in ("exc_info", "stack_info") and not (
                        isinstance(kw.value, ast.Constant) and kw.value.value in (False, None, 0)
                    ):
                        violations.append(f"api/admin.py:{node.lineno}: {kw.arg}={ast.unparse(kw.value)}")
        if isinstance(node, ast.ExceptHandler) and node.name:
            exc_name = node.name
            for sub in ast.walk(node):
                if not (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and _is_logger_receiver(sub.func.value)
                ):
                    continue
                for arg in list(sub.args) + [kw.value for kw in sub.keywords]:
                    if _is_safe_type_name(arg, exc_name):
                        continue
                    for inner in ast.walk(arg):
                        if isinstance(inner, ast.Name) and inner.id == exc_name:
                            violations.append(f"api/admin.py:{sub.lineno}: raw exc '{exc_name}'")
    assert violations == [], violations


def test_admin_create_promo_logs_only_type_name(caplog) -> None:
    client = TestClient(app)
    owner = {"user_id": 1, "role": "owner", "email": "owner@example.com"}
    with (
        caplog.at_level(logging.WARNING, logger="api.admin"),
        patch("api.auth.require_owner", return_value=owner),
        patch("api.admin.require_owner", return_value=owner),
        patch("engine.promo_codes.create_code", side_effect=ValueError(CANARY)),
    ):
        resp = client.post("/api/admin/promo/codes", json={"code": "TESTPII", "xu": 10})
    assert resp.status_code == 400
    assert CANARY not in resp.text
    recs = [r for r in caplog.records if r.name == "api.admin"]
    assert len(recs) == 1
    assert "ValueError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None


def test_admin_clear_cache_logs_only_type_name(caplog, tmp_path: Path) -> None:
    client = TestClient(app)
    owner = {"user_id": 1, "role": "owner", "email": "owner@example.com"}
    user_dir = tmp_path / "u42"
    user_dir.mkdir()
    fake_db = MagicMock()
    fake_db.execute.return_value.fetchone.return_value = ("u@example.com",)
    with (
        caplog.at_level(logging.WARNING, logger="api.admin"),
        patch("api.auth.require_owner", return_value=owner),
        patch("api.admin.require_owner", return_value=owner),
        patch("api.admin.CACHE_ROOT", tmp_path),
        patch("api.admin._connect", return_value=fake_db),
        patch("api.admin._record_audit"),
        patch("shutil.rmtree", side_effect=OSError(CANARY)),
    ):
        resp = client.delete("/api/admin/users/42/cache")
    assert resp.status_code == 200
    recs = [r for r in caplog.records if r.name == "api.admin"]
    assert len(recs) == 1
    assert "OSError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert str(tmp_path) not in recs[0].getMessage()
    assert recs[0].exc_info is None
