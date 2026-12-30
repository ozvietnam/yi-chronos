"""Hồi quy Đợt 108 (P0): quét AST đảm bảo lien_cung.py không rò ghi chú cá nhân/nội bộ ra chuỗi hiển thị."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.phu_the.lien_cung import luat_lien_cung

ROOT = Path(__file__).resolve().parents[1]
LIEN_CUNG = ROOT / "engine/tu_vi/phu_the/lien_cung.py"

FORBIDDEN_PAT = re.compile(
    r"founder|confirm|2026-06|xa cha mẹ từ 10 tuổi|2 công ty|thuê nhà chung|"
    r"ai cũng bận|đi xa thôi, không chắc|Q54|Q106|Q107|Refined paradigm|founder case|chân dung anh|lá số anh",
    re.I,
)


def test_lien_cung_ast_no_founder_leaks_in_strings() -> None:
    src = LIEN_CUNG.read_text(encoding="utf-8")
    tree = ast.parse(src)
    doc_nodes = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                doc_nodes.add(id(first.value))

    leaks = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in doc_nodes:
            if FORBIDDEN_PAT.search(node.value):
                leaks.append((node.lineno, node.value[:100]))
    assert not leaks, f"Phát hiện chuỗi hiển thị rò dữ liệu riêng/nội bộ: {leaks}"


def test_lien_cung_runtime_outputs_clean() -> None:
    for m in (1, 4, 7, 10):
        ls = cast_la_so(
            lunar_month=m, lunar_day=15, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam"
        )
        res = luat_lien_cung(ls)
        for key, rule in res["quy_luat_v3"].items():
            msg = str(rule.get("paradigm", ""))
            assert not FORBIDDEN_PAT.search(msg), f"Rule {key} rò nội dung riêng: {msg}"
