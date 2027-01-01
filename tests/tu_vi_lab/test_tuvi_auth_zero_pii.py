# -*- coding: utf-8 -*-
"""Zero-PII cho api/auth.py: xóa biến lỗi thô & person_id khỏi 4 cảnh báo logger.warning."""
from __future__ import annotations

import ast
import logging
from pathlib import Path
from unittest.mock import MagicMock, patch

from api import auth

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "api" / "auth.py"
CANARY = "CANARY_NGUYEN_VAN_A_1990-05-15T10:30"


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


def test_auth_ast_no_raw_exc_or_traceback_in_logs() -> None:
    """Chặn .exception(), exc_info/stack_info truthy, traceback.*, sys.exc_info/exception, và biến lỗi thô."""
    tree = ast.parse(TARGET.read_text(encoding="utf-8"), filename=str(TARGET))
    violations: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module in ("traceback", "sys"):
            for alias in node.names:
                if node.module == "traceback" or alias.name in ("exc_info", "exception"):
                    violations.append(f"api/auth.py:{node.lineno}: import {node.module}.{alias.name}")
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            attr = node.func.attr
            if attr == "exception" and _is_logger_receiver(node.func.value):
                violations.append(f"api/auth.py:{node.lineno}: .exception()")
            if isinstance(node.func.value, ast.Name):
                if node.func.value.id == "traceback":
                    violations.append(f"api/auth.py:{node.lineno}: traceback.{attr}()")
                if node.func.value.id == "sys" and attr in ("exc_info", "exception"):
                    violations.append(f"api/auth.py:{node.lineno}: sys.{attr}()")
            if _is_logger_receiver(node.func.value):
                for kw in node.keywords:
                    if kw.arg in ("exc_info", "stack_info") and not (
                        isinstance(kw.value, ast.Constant) and kw.value.value in (False, None, 0)
                    ):
                        violations.append(f"api/auth.py:{node.lineno}: {kw.arg}={ast.unparse(kw.value)}")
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
                            violations.append(f"api/auth.py:{sub.lineno}: raw exc '{exc_name}'")
    assert violations == [], violations


def test_record_audit_logs_only_type_name(caplog) -> None:
    fake_db = MagicMock()
    fake_db.execute.side_effect = RuntimeError(CANARY)
    with (
        caplog.at_level(logging.WARNING, logger="api.auth"),
        patch.object(auth, "_connect", return_value=fake_db),
    ):
        auth._record_audit("login_test")
    recs = [r for r in caplog.records if r.name == "api.auth"]
    assert len(recs) == 1
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None


def test_load_person_hides_person_id_and_raw_exc(caplog, tmp_path: Path) -> None:
    db_path = tmp_path / "persons.sqlite3"
    db_path.write_bytes(b"")
    fake_db = MagicMock()
    fake_db.execute.side_effect = RuntimeError(CANARY)
    with (
        caplog.at_level(logging.WARNING, logger="api.auth"),
        patch.object(auth, "PERSONS_DB", db_path),
        patch.object(auth.sqlite3, "connect", return_value=fake_db),
    ):
        res = auth._load_person(CANARY)
    assert res is None
    recs = [r for r in caplog.records if r.name == "api.auth"]
    assert len(recs) == 1
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None
