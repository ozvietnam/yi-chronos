"""Cổng chặn CI toàn kho (api/, engine/, core/): 0 .exception()/exc_info/stack_info & 0 traceback.*."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCAN_DIRS = ("api", "engine", "core")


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
