"""Hồi quy Đợt 122 (QA Ca 303): dọn rò 'Iron Rule', 'paradigm', 'PARALLEL', 'Engine' ở Phu Thê & Tử Vi Q4."""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_PAT = re.compile(
    r"Iron Rule|PARALLEL|\bparadigm\b|\bEngine\b|mỗ'\s*pattern|\bpredict\b|namespace|render special|\bkey\b|\bcondition\w*\b|\bpass\b|short verdict",
    re.I,
)


def _walk_values(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_values(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_values(item)


def test_ca303_q4_json_files_clean() -> None:
    for rel in (
        "data/tu_vi/chieu_dom_kinh_18_phi_tinh.json",
        "data/tu_vi/chieu_dom_kinh_cach_cuc.json",
        "data/tu_vi/nhap_cot_tien_kinh_tong_doan.json",
    ):
        data = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        hits = [s for s in _walk_values(data) if FORBIDDEN_PAT.search(s)]
        assert not hits, f"{rel} còn chuỗi rò nội bộ: {hits}"


def test_ca303_py_display_strings_clean() -> None:
    for rel in (
        "engine/tu_vi/phu_the/dieu_kien.py",
        "engine/tu_vi/chieu_dom_kinh_an_sao.py",
    ):
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        skip_ids: set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
                first = node.body[0]
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                    skip_ids.add(id(first.value))
            if isinstance(node, ast.Dict):
                for k in node.keys:
                    if isinstance(k, ast.Constant) and isinstance(k.value, str):
                        skip_ids.add(id(k))
        hits = [
            (node.lineno, node.value[:100])
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant)
            and isinstance(node.value, str)
            and id(node) not in skip_ids
            and FORBIDDEN_PAT.search(node.value)
        ]
        assert not hits, f"{rel} còn chuỗi hiển thị rò nội bộ: {hits}"
