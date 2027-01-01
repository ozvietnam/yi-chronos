# -*- coding: utf-8 -*-
"""Đợt 398 — Zero-PII cho api/topup.py & api/buoc_di.py + AST gate siết chặt."""
from __future__ import annotations

import ast
import logging
import sqlite3
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app
from engine import buoc_di

ROOT = Path(__file__).resolve().parents[2]
TARGETS = (ROOT / "api" / "topup.py", ROOT / "api" / "buoc_di.py")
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


def test_dot398_ast_no_exception_trace_or_raw_exc_in_logs() -> None:
    """Chặn .exception(), exc_info truthy, sys.exc_info/exception, traceback.*, và biến lỗi thô (trừ type(exc).__name__)."""
    violations: list[str] = []
    for path in TARGETS:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        rel = path.relative_to(ROOT).as_posix()
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                attr = node.func.attr
                if attr == "exception" and _is_logger_receiver(node.func.value):
                    violations.append(f"{rel}:{node.lineno}: .exception()")
                if isinstance(node.func.value, ast.Name):
                    if node.func.value.id == "traceback":
                        violations.append(f"{rel}:{node.lineno}: traceback.{attr}()")
                    if node.func.value.id == "sys" and attr in ("exc_info", "exception"):
                        violations.append(f"{rel}:{node.lineno}: sys.{attr}()")
                if _is_logger_receiver(node.func.value):
                    for kw in node.keywords:
                        if kw.arg == "exc_info" and not (
                            isinstance(kw.value, ast.Constant) and kw.value.value in (False, None, 0)
                        ):
                            violations.append(f"{rel}:{node.lineno}: exc_info={ast.unparse(kw.value)}")
            if isinstance(node, ast.ExceptHandler) and node.name:
                exc_name = node.name
                for sub in ast.walk(node):
                    if not (
                        isinstance(sub, ast.Call)
                        and isinstance(sub.func, ast.Attribute)
                        and _is_logger_receiver(sub.func.value)
                    ):
                        continue
                    for arg in sub.args:
                        if _is_safe_type_name(arg, exc_name):
                            continue
                        for inner in ast.walk(arg):
                            if isinstance(inner, ast.Name) and inner.id == exc_name:
                                violations.append(f"{rel}:{sub.lineno}: raw exc '{exc_name}' in log call")
    assert violations == [], f"Phát hiện rò rỉ traceback/ngoại lệ thô: {violations}"


def test_dot398_van_nam_unlock_logs_only_type_name_and_refunds(caplog) -> None:
    client = TestClient(app)
    with (
        caplog.at_level(logging.WARNING, logger="api.topup"),
        patch("api.auth.require_user", return_value={"user_id": 7, "role": "user", "display_name": "Tester"}),
        patch("api.topup.topup.get_van_nam_unlock", return_value=None),
        patch("engine.deep_reading._resolve", return_value=(None, {"birth_datetime_local": "1990-05-15T10:00"})),
        patch("api.topup.xu_wallet.spend", return_value={"ok": True}),
        patch("api.topup.xu_wallet.grant") as mock_grant,
        patch("api.topup._dung_van_nam_12_thang", side_effect=RuntimeError(CANARY)),
    ):
        resp = client.post("/api/hermes/van-nam-nhanh", json={"person_key": "self", "target_year": 2027})
    assert resp.status_code == 500
    assert CANARY not in resp.text
    mock_grant.assert_called_once()
    recs = [r for r in caplog.records if r.name == "api.topup"]
    assert len(recs) == 1
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None


def test_dot398_deep_reading_pdf_logs_only_type_name(caplog) -> None:
    client = TestClient(app)
    with (
        caplog.at_level(logging.WARNING, logger="api.topup"),
        patch("api.auth.require_user", return_value={"user_id": 7, "role": "user", "display_name": "Tester"}),
        patch("engine.deep_reading.get_latest", return_value={"phe_menh": "ok"}),
        patch("engine.deep_reading._resolve", return_value=(None, {"name": "Tester", "birth_datetime_local": "1990-05-15T10:00"})),
        patch("engine.tu_vi.deep_reading_pdf.render_deep_reading_pdf_bytes", side_effect=RuntimeError(CANARY)),
    ):
        resp = client.get("/api/hermes/deep-reading/pdf?person_key=self")
    assert resp.status_code == 500
    assert CANARY not in resp.text
    recs = [r for r in caplog.records if r.name == "api.topup"]
    assert len(recs) == 1
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None


def test_dot398_buoc_di_logs_only_type_name(caplog, monkeypatch) -> None:
    client = TestClient(app)

    def _boom(*args, **kwargs):
        raise sqlite3.OperationalError(CANARY)

    monkeypatch.setattr(buoc_di, "ghi", _boom)
    with (
        caplog.at_level(logging.WARNING, logger="api.buoc_di"),
        patch("api.buoc_di._con_luot", return_value=True),
    ):
        resp = client.post("/api/buoc", json={"phien": "a1b2c3d4e5f6", "buoc": "mo_trang"})
    assert resp.status_code == 204
    recs = [r for r in caplog.records if r.name == "api.buoc_di"]
    assert len(recs) == 1
    assert "OperationalError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None
