"""Khóa AST Zero-PII cho engine/yi_publishing/ (0 biến lỗi thô trong logger)."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUB_DIR = ROOT / "engine/yi_publishing"
LOG_METHODS = {"debug", "info", "warning", "error", "critical"}


def _is_raw_exc_expr(node: ast.AST, exc_name: str) -> bool:
    if isinstance(node, ast.Name) and node.id == exc_name:
        return True
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in ("str", "repr")
        and node.args
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == exc_name
    ):
        return True
    if isinstance(node, ast.JoinedStr):
        return any(
            isinstance(v, ast.FormattedValue) and _is_raw_exc_expr(v.value, exc_name)
            for v in node.values
        )
    return False


def test_publishing_zero_raw_exception_in_logger_calls() -> None:
    offenders: list[str] = []
    for fp in sorted(PUB_DIR.rglob("*.py")):
        tree = ast.parse(fp.read_text(encoding="utf-8"), str(fp))
        for node in ast.walk(tree):
            if not (isinstance(node, ast.ExceptHandler) and node.name):
                continue
            exc_name = node.name
            for sub in ast.walk(node):
                if (
                    isinstance(sub, ast.Call)
                    and isinstance(sub.func, ast.Attribute)
                    and sub.func.attr in LOG_METHODS
                    and any(_is_raw_exc_expr(a, exc_name) for a in sub.args)
                ):
                    offenders.append(f"{fp.relative_to(ROOT)}:{sub.lineno} ({sub.func.attr}, {exc_name})")

    assert not offenders, f"Raw exception vars leaked to logger: {offenders}"
    # Also ensure vision parser never logs raw LLM text[:200]
    ldv = (PUB_DIR / "layout_detector_vision.py").read_text(encoding="utf-8")
    assert "text[:200]" not in ldv
