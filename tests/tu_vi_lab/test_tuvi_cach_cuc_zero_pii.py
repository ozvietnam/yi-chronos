# -*- coding: utf-8 -*-
"""Zero-PII cho điểm .exception() cuối cùng trong engine/tu_vi/: cach_cuc_named.py:301."""
from __future__ import annotations

import ast
import logging
from pathlib import Path
from unittest.mock import patch

from engine.tu_vi import cach_cuc_named

ROOT = Path(__file__).resolve().parents[2]
TARGET = ROOT / "engine" / "tu_vi" / "cach_cuc_named.py"
CANARY = "CANARY_NGUYEN_VAN_A_1990-05-15"


def test_cach_cuc_named_ast_no_exception_or_exc_info() -> None:
    tree = ast.parse(TARGET.read_text(encoding="utf-8"), filename=str(TARGET))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            assert node.func.attr != "exception", f"Found .exception() at line {node.lineno}"
            for kw in node.keywords:
                if kw.arg in ("exc_info", "stack_info"):
                    assert isinstance(kw.value, ast.Constant) and kw.value.value in (False, None, 0)


def test_match_named_cach_cucs_logs_only_type_name(caplog) -> None:
    fake_cc = [{"slug": "demo_cc", "match_rule": [{"op": "bad"}]}]
    with (
        caplog.at_level(logging.WARNING, logger="engine.tu_vi.cach_cuc_named"),
        patch("engine.tu_vi.khop_la.giap_an", return_value=set()),
        patch("engine.tu_vi.khop_la.la_tu_input", return_value={}),
        patch.object(cach_cuc_named, "load_named_cach_cucs", return_value=fake_cc),
        patch.object(cach_cuc_named, "_eval_condition", side_effect=RuntimeError(CANARY)),
    ):
        matched = cach_cuc_named.match_named_cach_cucs({}, sach=[])
    assert matched == []
    recs = [r for r in caplog.records if r.name == "engine.tu_vi.cach_cuc_named"]
    assert len(recs) == 1
    msg = recs[0].getMessage()
    assert "demo_cc" in msg
    assert "RuntimeError" in msg
    assert CANARY not in msg
    assert recs[0].exc_info is None
