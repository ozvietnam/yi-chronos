"""Hồi quy: không rò nhãn nội bộ 'Iron Rule' / 'kept_all' trong chuỗi runtime của engine/tinh_duyen/."""

from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TINH_DUYEN_DIR = ROOT / "engine/tinh_duyen"


def test_tinh_duyen_runtime_strings_have_no_iron_rule_or_kept_all() -> None:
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
                assert "Iron Rule" not in node.value, f"{py.name}:L{node.lineno} rò Iron Rule: {node.value[:100]!r}"
                assert "kept_all" not in node.value, f"{py.name}:L{node.lineno} rò kept_all: {node.value[:100]!r}"


def test_batu_hon_nhan_van_hanh_has_no_iron_rule() -> None:
    raw = (TINH_DUYEN_DIR / "knowledge/batu_hon_nhan.json").read_text(encoding="utf-8")
    data = json.loads(raw)

    def walk(obj: object, path: str) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k.startswith("_"):
                    continue
                if k == "van_hanh" and isinstance(v, str):
                    assert "Iron Rule" not in v, f"{path}.{k} rò Iron Rule: {v[:100]!r}"
                walk(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, it in enumerate(obj):
                walk(it, f"{path}[{i}]")

    walk(data, "batu_hon_nhan")
