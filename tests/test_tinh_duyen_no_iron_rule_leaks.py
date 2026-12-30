"""Hồi quy: không rò nhãn nội bộ (Iron Rule / Iron # / CLAUDE.md / kept_all / QUY ƯỚC ENGINE) ra runtime & UI engine/tinh_duyen."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

from engine.tinh_duyen.display import build_display
from engine.tinh_duyen.reading import read_tinh_duyen

ROOT = Path(__file__).resolve().parents[1]
TINH_DUYEN_DIR = ROOT / "engine/tinh_duyen"

FORBIDDEN = re.compile(
    r"Iron\s*(?:Rule\s*)?#?\d*|CLAUDE\.md|kept_all|honnhan_numenh_sources|QUY ƯỚC ENGINE",
    re.I,
)


def _walk_assert_clean(obj: object, path: str) -> None:
    if isinstance(obj, str):
        assert not FORBIDDEN.search(obj), f"{path} rò nhãn nội bộ: {obj[:140]!r}"
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _walk_assert_clean(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, it in enumerate(obj):
            _walk_assert_clean(it, f"{path}[{i}]")


def test_tinh_duyen_runtime_strings_have_no_internal_labels() -> None:
    for py in sorted(TINH_DUYEN_DIR.glob("*.py")):
        tree = ast.parse(py.read_text(encoding="utf-8"))
        doc_nodes: set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
                first = node.body[0]
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                    doc_nodes.add(id(first.value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc_nodes:
                assert not FORBIDDEN.search(node.value), (
                    f"{py.name}:L{node.lineno} rò nhãn nội bộ: {node.value[:120]!r}"
                )


def test_tinh_duyen_knowledge_json_has_no_internal_labels() -> None:
    for jp in sorted((TINH_DUYEN_DIR / "knowledge").glob("*.json")):
        _walk_assert_clean(json.loads(jp.read_text(encoding="utf-8")), jp.name)


def test_read_tinh_duyen_and_build_display_have_no_internal_labels() -> None:
    for dt, gender in (("1992-07-15T10:00", "nữ"), ("1990-03-20T06:00", "nữ"), ("1988-11-05T18:00", "nam")):
        ro = read_tinh_duyen(dt, gender=gender, as_of_year=2026)
        _walk_assert_clean(ro, f"read_tinh_duyen({dt},{gender})")
        disp = build_display(ro)
        _walk_assert_clean(disp, f"build_display({dt},{gender})")
