"""Đợt 73 — Khóa sạch 100% docstring OpenAPI của mọi đường dẫn `/tu-vi` trên cả 3 tệp route."""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BAD = re.compile(
    r"\b(SAGE|Iron\s*#?\d*|per-cung|VIP|Paradigm|schema|owner|GROUNDED|founder_verified|0-LLM|Anti-predict|chua_co_nguon|ADR-?\d*|prvchat)\b|PR\s*#\d+",
    re.I,
)


def _check_file(rel: str, *, only_tu_vi_path: bool = False) -> list[tuple[str, str, str]]:
    src = (ROOT / rel).read_text(encoding="utf-8")
    tree = ast.parse(src)
    hits = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        matched_tu_vi = False
        is_route = False
        for dec in node.decorator_list:
            if (
                isinstance(dec, ast.Call)
                and isinstance(dec.func, ast.Attribute)
                and isinstance(dec.func.value, ast.Name)
                and dec.func.value.id == "router"
            ):
                is_route = True
                if dec.args and isinstance(dec.args[0], ast.Constant) and isinstance(dec.args[0].value, str):
                    if "tu-vi" in dec.args[0].value:
                        matched_tu_vi = True
        if not is_route or (only_tu_vi_path and not matched_tu_vi):
            continue
        doc = ast.get_docstring(node) or ""
        m = BAD.search(doc)
        if m:
            hits.append((rel, node.name, m.group(0)))
    return hits


def test_all_tu_vi_route_docstrings_clean() -> None:
    hits = (
        _check_file("api/tu_vi_routes.py")
        + _check_file("api/tu_vi_3layer.py")
        + _check_file("api/sync.py", only_tu_vi_path=True)
    )
    assert not hits, f"OpenAPI docstrings leaked terms: {hits}"
