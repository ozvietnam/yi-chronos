"""Khóa AST Zero-PII cho engine/yi_publishing/ (0 biến lỗi thô trong logger)."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUB_DIR = ROOT / "engine/yi_publishing"
LOG_METHODS = {"debug", "info", "warning", "warn", "error", "critical", "fatal", "exception", "log"}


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


def _contains_unsafe_exc_ref(node: ast.AST, exc_name: str) -> bool:
    if _is_safe_type_name(node, exc_name):
        return False
    if isinstance(node, ast.Name) and node.id == exc_name:
        return True
    return any(_contains_unsafe_exc_ref(child, exc_name) for child in ast.iter_child_nodes(node))


def test_publishing_zero_raw_exception_in_logger_calls() -> None:
    offenders: list[str] = []
    for fp in sorted(PUB_DIR.rglob("*.py")):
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
                if any(_contains_unsafe_exc_ref(e, exc_name) for e in exprs):
                    offenders.append(f"{fp.relative_to(ROOT)}:{sub.lineno} ({sub.func.attr}, {exc_name})")

    assert not offenders, f"Raw exception vars leaked to logger: {offenders}"
    # Also ensure vision parser never logs raw LLM text[:200]
    ldv = (PUB_DIR / "layout_detector_vision.py").read_text(encoding="utf-8")
    assert "text[:200]" not in ldv
