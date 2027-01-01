# -*- coding: utf-8 -*-
"""Zero-PII cho engine/yi_hermes/chat.py:564 (không in nguyên chuỗi ProviderError)."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "engine" / "yi_hermes" / "chat.py"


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


def test_hermes_chat_ast_logs_only_type_name() -> None:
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
                and sub.func.value.id in ("logger", "logging")
            ):
                continue
            for arg in list(sub.args) + [kw.value for kw in sub.keywords]:
                if _is_safe_type_name(arg, exc_name):
                    continue
                for inner in ast.walk(arg):
                    assert not (isinstance(inner, ast.Name) and inner.id == exc_name), (
                        f"raw exc '{exc_name}' at line {sub.lineno}"
                    )
