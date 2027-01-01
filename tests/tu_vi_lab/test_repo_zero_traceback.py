# -*- coding: utf-8 -*-
"""Cổng AST toàn kho: 0 traceback.* trong api/, engine/, core/."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_repo_zero_traceback_calls() -> None:
    violations: list[str] = []
    for folder in ("api", "engine", "core"):
        base = ROOT / folder
        if not base.exists():
            continue
        for path in sorted(base.rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            rel = path.relative_to(ROOT).as_posix()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name == "traceback":
                            violations.append(f"{rel}:{node.lineno}: import traceback")
                if isinstance(node, ast.ImportFrom) and node.module == "traceback":
                    violations.append(f"{rel}:{node.lineno}: from traceback import ...")
                if (
                    isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Attribute)
                    and isinstance(node.func.value, ast.Name)
                    and node.func.value.id == "traceback"
                ):
                    violations.append(f"{rel}:{node.lineno}: traceback.{node.func.attr}()")
    assert violations == [], violations
