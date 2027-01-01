# -*- coding: utf-8 -*-
"""Zero-PII: xóa 5 điểm .exception() trong engine/yi_publishing/ (jobs, mai_hoa_thamnhuan, q1_thamnhuan)."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = (
    ROOT / "engine" / "yi_publishing" / "jobs.py",
    ROOT / "engine" / "yi_publishing" / "mai_hoa_thamnhuan.py",
    ROOT / "engine" / "yi_publishing" / "q1_thamnhuan.py",
)


def test_yi_publishing_ast_zero_exception_or_exc_info() -> None:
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
    assert violations == [], violations
