# -*- coding: utf-8 -*-
"""Zero-PII cho 10 điểm startup/research/wiki/auto-register trên api/main.py."""
from __future__ import annotations

import ast
import logging
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import api.main as M

ROOT = Path(__file__).resolve().parents[2]
MAIN_PY = ROOT / "api" / "main.py"
CANARY = "CANARY_WIKI_QUERY_SECRET_1990-05-15"


def test_main_startup_research_wiki_no_exception_calls() -> None:
    tree = ast.parse(MAIN_PY.read_text(encoding="utf-8"), filename=str(MAIN_PY))
    # Cho phép tạm duy nhất nhóm publishing (8040..9500) sẽ xử lý ở PR kế tiếp.
    bad: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.lineno < 8000:
                if node.func.attr == "exception":
                    bad.append(f"api/main.py:{node.lineno}: .exception()")
                for kw in node.keywords:
                    if kw.arg in ("exc_info", "stack_info") and not (
                        isinstance(kw.value, ast.Constant) and kw.value.value in (False, None, 0)
                    ):
                        bad.append(f"api/main.py:{node.lineno}: {kw.arg}={ast.unparse(kw.value)}")
    assert bad == [], bad


def test_yi_wiki_search_error_logs_only_type_name(caplog) -> None:
    client = TestClient(M.app)
    with (
        caplog.at_level(logging.WARNING, logger="api.main"),
        patch("engine.yi_wiki.store.get_store", side_effect=RuntimeError(CANARY)),
    ):
        resp = client.get("/api/yi-wiki/search?q=tu-vi")
    assert resp.status_code == 200
    body = resp.json()
    assert body.get("status") == "error"
    assert CANARY not in resp.text
    recs = [r for r in caplog.records if "yi_wiki_search failed" in r.getMessage()]
    assert len(recs) == 1
    assert "RuntimeError" in recs[0].getMessage()
    assert CANARY not in recs[0].getMessage()
    assert recs[0].exc_info is None
