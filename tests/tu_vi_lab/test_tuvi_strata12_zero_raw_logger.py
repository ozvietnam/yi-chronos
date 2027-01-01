"""Khóa AST Zero-PII cho engine/yi_wiki/strata12_{grounding,research}.py (0 biến lỗi thô trong logger)."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCAN_FILES = (
    "engine/yi_wiki/strata12_grounding.py",
    "engine/yi_wiki/strata12_research.py",
)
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


def test_strata12_zero_raw_exception_in_logger_calls() -> None:
    offenders: list[str] = []
    for rel in SCAN_FILES:
        fp = ROOT / rel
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
                    offenders.append(f"{rel}:{sub.lineno} ({sub.func.attr}, {exc_name})")

    assert not offenders, f"Raw exception vars leaked to logger: {offenders}"
    # Verify zero cache_dir path leaks inside logger calls in strata12_research.py
    sr_fp = ROOT / "engine/yi_wiki/strata12_research.py"
    sr_tree = ast.parse(sr_fp.read_text(encoding="utf-8"), str(sr_fp))
    cache_leaks = [
        sub.lineno
        for sub in ast.walk(sr_tree)
        if isinstance(sub, ast.Call)
        and isinstance(sub.func, ast.Attribute)
        and sub.func.attr in LOG_METHODS
        and any(isinstance(n, ast.Name) and n.id == "cache_dir" for a in sub.args for n in ast.walk(a))
    ]
    assert not cache_leaks, f"cache_dir leaked to logger at lines: {cache_leaks}"


def test_strata12_grounding_supports_cong_su_alias() -> None:
    from engine.yi_wiki.strata12_grounding import build_strata12_grounding_block

    tuvi_ctx = build_strata12_grounding_block("Cung cộng sự của tôi vận hành ra sao?", "tu_vi", {})
    assert len(tuvi_ctx) > 0
    # "cung cộng sự" alone must not leak Tử Vi cards into Bát Tự
    bt_ctx = build_strata12_grounding_block("Cung cộng sự có sao tốt không?", "bat_tu", {})
    assert bt_ctx == ""
