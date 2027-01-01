# -*- coding: utf-8 -*-
"""Cổng AST toàn kho: 0 .exception() và 0 exc_info/stack_info truthy trong api/, engine/, core/."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_repo_zero_exception_and_exc_info_logging() -> None:
    violations: list[str] = []
    for folder in ("api", "engine", "core"):
        base = ROOT / folder
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            rel = path.relative_to(ROOT).as_posix()
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    if node.func.attr == "exception":
                        violations.append(f"{rel}:{node.lineno}: .exception()")
                    for kw in node.keywords:
                        if kw.arg in ("exc_info", "stack_info") and not (
                            isinstance(kw.value, ast.Constant) and kw.value.value in (False, None, 0)
                        ):
                            violations.append(f"{rel}:{node.lineno}: {kw.arg}={ast.unparse(kw.value)}")
    assert violations == [], f"Phát hiện rò rỉ traceback trong log: {violations}"
