# -*- coding: utf-8 -*-
"""Zero-PII & chống lộ Bot Token/exception thô ở kanban_council.py & telegram_bridge.py."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = (
    ROOT / "engine" / "ai" / "kanban_council.py",
    ROOT / "engine" / "yi_hermes" / "telegram_bridge.py",
)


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


def test_kanban_and_telegram_ast_zero_exception_or_raw_exc() -> None:
    violations: list[str] = []
    for path in TARGETS:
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
            if isinstance(node, ast.ExceptHandler) and node.name:
                exc_name = node.name
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == "str":
                        if sub.args and isinstance(sub.args[0], ast.Name) and sub.args[0].id == exc_name:
                            violations.append(f"{rel}:{sub.lineno}: str({exc_name})")
                    if (
                        isinstance(sub, ast.Call)
                        and isinstance(sub.func, ast.Attribute)
                        and isinstance(sub.func.value, ast.Name)
                        and sub.func.value.id in ("LOGGER", "logger", "logging")
                    ):
                        for arg in list(sub.args) + [kw.value for kw in sub.keywords]:
                            if _is_safe_type_name(arg, exc_name):
                                continue
                            for inner in ast.walk(arg):
                                if isinstance(inner, ast.Name) and inner.id == exc_name:
                                    violations.append(f"{rel}:{sub.lineno}: raw exc '{exc_name}'")
    assert violations == [], violations


def test_telegram_bridge_chat_error_message_sanitized() -> None:
    txt = (ROOT / "engine" / "yi_hermes" / "telegram_bridge.py").read_text(encoding="utf-8")
    assert "Lỗi nội bộ:" not in txt
    assert "Hiện chưa xử lý được tin nhắn lúc này. Vui lòng thử lại sau." in txt
