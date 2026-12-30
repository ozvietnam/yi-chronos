# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 62: khóa sạch những cụm tiếng Anh nội bộ và lỗi chính tả `quan-sát`
cuối cùng trong chuỗi thực thi của Kỳ Môn (`wiki.py`, `tasks.py`), Đông Y
(`ngu_van_luc_khi.py`), và Thần Số (`deep_reading.py`, `interpretation.py`).
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

_TARGETS = (
    "engine/ky_mon/wiki.py",
    "engine/ky_mon/tasks.py",
    "engine/dong_y/ngu_van_luc_khi.py",
    "engine/than_so/deep_reading.py",
    "engine/than_so/interpretation.py",
)

_FORBIDDEN_RE = re.compile(
    r"(giữ paradigm|ngoại lệ paradigm|Paradigm Hoàng Đế Nội Kinh|verified Lê Văn Sửu|"
    r"quan-sát khí|quan-sát cân bằng|quan-sát chữ cái|quan-sát và luyện|để quan-sát|"
    r"Quan-sát 7 ngày|Quan-sát chủ đề)",
    re.IGNORECASE,
)


def test_final_copy_sweep_clean() -> None:
    hits = []
    for rel in _TARGETS:
        src = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src, rel)
        doc_ids = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)) and node.body:
                first = node.body[0]
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                    doc_ids.add(id(first.value))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc_ids:
                m = _FORBIDDEN_RE.search(node.value)
                if m:
                    hits.append(f"{rel}:{node.lineno}: {m.group(0)!r}")
    assert not hits, "\n".join(hits)
