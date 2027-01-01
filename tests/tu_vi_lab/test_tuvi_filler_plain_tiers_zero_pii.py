# -*- coding: utf-8 -*-
"""Zero-PII cho output_filler_v2.py (7 .exception()) & plain_tiers.py:336 (exc_info=True)."""
from __future__ import annotations

import ast
import logging
from pathlib import Path
from unittest.mock import patch

from engine.cross_paradigm.plain_tiers import attach_plain_tiers

ROOT = Path(__file__).resolve().parents[2]
TARGETS = (
    ROOT / "engine" / "atomization" / "output_filler_v2.py",
    ROOT / "engine" / "cross_paradigm" / "plain_tiers.py",
)
CANARY = "CANARY_NGUYEN_VAN_A_1990-05-15T10:30"


def test_output_filler_and_plain_tiers_ast_zero_exception_or_exc_info() -> None:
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


def test_plain_tiers_dinh_ly_error_logs_only_type_name(caplog) -> None:
    with (
        caplog.at_level(logging.WARNING, logger="engine.cross_paradigm.plain_tiers"),
        patch("engine.tinh_hoa.dinh_ly_matcher.chon_dinh_ly_van_hanh", side_effect=RuntimeError(CANARY)),
    ):
        out = attach_plain_tiers({})
    assert out.get("dinh_ly_van_hanh") == []
    recs = [r for r in caplog.records if r.name == "engine.cross_paradigm.plain_tiers"]
    assert len(recs) == 1
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None
