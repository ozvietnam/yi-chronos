"""Cổng chặn CI toàn kho (api/, engine/, core/): 0 .exception()/exc_info/stack_info, 0 traceback.*, 0 biến ngoại lệ thô trong logger."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN_DIRS = ("api", "engine", "core")
LOG_METHODS = frozenset({"debug", "info", "warning", "warn", "error", "critical", "fatal", "exception", "log"})


def _is_safe_type_name(node: ast.AST, exc_name: str) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "__name__"
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "type"
        and len(node.value.args) == 1
        and not node.value.keywords
        and isinstance(node.value.args[0], ast.Name)
        and node.value.args[0].id == exc_name
    )


def _contains_unsafe_exc_ref(node: ast.AST, exc_name: str) -> bool:
    if _is_safe_type_name(node, exc_name):
        return False
    if isinstance(node, ast.Name) and node.id == exc_name:
        return True
    return any(_contains_unsafe_exc_ref(child, exc_name) for child in ast.iter_child_nodes(node))


def _iter_py_files():
    for rel in SCAN_DIRS:
        base = ROOT / rel
        assert base.is_dir(), f"Missing scan directory: {rel}"
        files = sorted(base.rglob("*.py"))
        assert files, f"No Python files found in: {rel}"
        yield from files


def test_repo_zero_exception_and_exc_info_logging() -> None:
    offenders: list[str] = []
    for fp in _iter_py_files():
        tree = ast.parse(fp.read_text(encoding="utf-8"), str(fp))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            if isinstance(node.func, ast.Attribute) and node.func.attr == "exception":
                offenders.append(f"{fp.relative_to(ROOT)}:{node.lineno} (.exception)")
            for kw in node.keywords:
                if kw.arg in ("exc_info", "stack_info") and not (
                    isinstance(kw.value, ast.Constant) and kw.value.value in (False, None, 0)
                ):
                    offenders.append(f"{fp.relative_to(ROOT)}:{node.lineno} ({kw.arg}=truthy)")
    assert not offenders, f"Found forbidden exception/traceback logging: {offenders}"


def test_repo_zero_traceback_calls() -> None:
    offenders: list[str] = []
    for fp in _iter_py_files():
        tree = ast.parse(fp.read_text(encoding="utf-8"), str(fp))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "traceback" or alias.name.startswith("traceback."):
                        offenders.append(f"{fp.relative_to(ROOT)}:{node.lineno} (import {alias.name})")
            elif isinstance(node, ast.ImportFrom) and node.module and (
                node.module == "traceback" or node.module.startswith("traceback.")
            ):
                offenders.append(f"{fp.relative_to(ROOT)}:{node.lineno} (from {node.module} import ...)")
            elif (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "traceback"
            ):
                offenders.append(f"{fp.relative_to(ROOT)}:{node.lineno} (traceback.{node.func.attr}())")
    assert not offenders, f"Found forbidden traceback usage: {offenders}"


def test_repo_zero_raw_exception_in_logger_calls_recursive() -> None:
    offenders: list[str] = []
    scanned = 0
    for fp in _iter_py_files():
        scanned += 1
        tree = ast.parse(fp.read_text(encoding="utf-8"), str(fp))
        for node in ast.walk(tree):
            if not (isinstance(node, ast.ExceptHandler) and node.name):
                continue
            exc_name = node.name
            for sub in ast.walk(node):
                if not (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr in LOG_METHODS
                ):
                    continue
                exprs = list(sub.args) + [kw.value for kw in sub.keywords]
                if any(_contains_unsafe_exc_ref(expr, exc_name) for expr in exprs):
                    offenders.append(f"{fp.relative_to(ROOT)}:{sub.lineno} ({sub.func.attr}, {exc_name})")

    assert scanned >= 600, scanned
    assert not offenders, f"Found raw exception vars in logger calls: {offenders}"
