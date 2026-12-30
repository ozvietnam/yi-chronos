"""Đợt 68 — Khóa vệ sinh UI & OpenAPI còn sót sau Ca 301 / Đợt 61–64."""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_vue_no_wiki_or_dead_telemetry_meta() -> None:
    cdk = (ROOT / "client/webapp/src/components/ChieuDomKinhPanel.vue").read_text(encoding="utf-8")
    assert "tự lưu wiki" not in cdk
    assert "Đã lưu wiki" not in cdk

    pm = (ROOT / "client/webapp/src/components/laso/PheMenhNgan.vue").read_text(encoding="utf-8")
    assert ".pm-meta" not in pm

    lv = (ROOT / "client/webapp/src/components/wiki/LuuVanDashboard.vue").read_text(encoding="utf-8")
    assert "d.provider" not in lv
    assert "d.tokens_used" not in lv
    assert ".llm-meta b" not in lv


def test_api_tu_vi_routes_docstrings_clean() -> None:
    src = (ROOT / "api/tu_vi_routes.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    bad = re.compile(r"\b(SAGE|Iron\s*#?\d*|per-cung|VIP|Paradigm|schema|owner)\b", re.I)
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            doc = ast.get_docstring(node) or ""
            m = bad.search(doc)
            if m:
                # Skip internal `_founder` helper note if not a route? Check decorators!
                if node.decorator_list:
                    hits.append((node.name, m.group(0)))
    assert not hits, f"Public OpenAPI docstrings leaked terms: {hits}"
