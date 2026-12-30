"""Khóa vệ sinh docstring OpenAPI cho `api/cross_paradigm.py` và `/api/yi-publishing/wiki/all-tuvi` (Đợt 80)."""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = re.compile(
    r"#55|#56|Iron #|sage narrate|0-LLM|TTL|PDPL|cache|image_b64|ID 3818|TermHighlighter|client|\buser\b|LLM",
    re.IGNORECASE,
)


def _route_docs(rel: str, only_names: set[str] | None = None) -> list[tuple[str, str]]:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    out: list[tuple[str, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.decorator_list:
            if only_names is not None and node.name not in only_names:
                continue
            decs = [ast.unparse(d) for d in node.decorator_list]
            if any((".get(" in d or ".post(" in d) for d in decs):
                out.append((node.name, ast.get_docstring(node) or ""))
    return out


def test_dot80_cross_paradigm_and_all_tuvi_docstrings_clean() -> None:
    docs = _route_docs("api/cross_paradigm.py") + _route_docs("api/main.py", {"yi_publishing_wiki_all_tuvi"})
    assert len(docs) >= 8, f"Unexpectedly few routes: {len(docs)}"
    leaks = []
    for name, doc in docs:
        hits = sorted(set(FORBIDDEN.findall(doc)))
        if hits:
            leaks.append((name, hits))
        assert len(doc.strip()) >= 20, f"Empty/short docstring on {name}"
    assert not leaks, f"Found leaks: {leaks}"
