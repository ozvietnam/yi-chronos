"""Kiểm thử Đợt 61 (QA Ca 301 & V6): chặn rò từ tiếng Anh/nội bộ trên giao diện và API Tử Vi (dùng AST cho Python)."""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

VUE_FILES = [
    "client/webapp/src/components/laso/GhiChuLaSo.vue",
    "client/webapp/src/components/laso/NetGiongLichSu.vue",
    "client/webapp/src/components/VongSaoLibraryPanel.vue",
    "client/webapp/src/components/TuViVsCDKCompare.vue",
    "client/webapp/src/components/CungPhuTheBacPhaiPanel.vue",
    "client/webapp/src/components/ChieuDomKinhPanel.vue",
]

PY_FILES = [
    "api/tu_vi_routes.py",
    "engine/tu_vi/thien_quan_typology.py",
    "engine/tu_vi/vong_sao.py",
]

FORBIDDEN_RE = re.compile(
    r"Iron Rule|Iron #\d|[Pp]aradigm\s+(?:tension|CHUNG|Bắc phái|note|kết quyển)|"
    r"Cảnh báo paradigm|match score|roster đầy đủ|archetype CHUNG|KHÔNG predict|"
    r"cùng birth|chi raw|convention âm-dương|an sao formula|DeepSeek|"
    r"verbatim Q4|verdict Q4|Verdict:|Chưa có verdict|Archetype Thiên Quán|"
    r"Cung archetype:|Chi tiết archetype|Q4 p0\d{3}|Q3 p0\d{3}|Q2 p0\d{3}|"
    r"URL share|No archetype for|quote có trong sách|từ cache|prompt \+|"
    r"Engine đã (?:có|tính|match|kiểm tra)|pattern Q3\+Q4|figure lịch sử",
    re.I,
)


def _strip_html_comments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def _python_docstring_nodes(tree: ast.AST) -> set[int]:
    ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
                if isinstance(node.body[0].value.value, str):
                    ids.add(id(node.body[0].value))
    return ids


def test_ca301_vue_templates_clean() -> None:
    hits = []
    for rel in VUE_FILES:
        src = (ROOT / rel).read_text(encoding="utf-8")
        m = re.search(r"<template[^>]*>(.*)</template>", src, re.S)
        assert m, f"No <template> in {rel}"
        tpl = _strip_html_comments(m.group(1))
        for lineno, line in enumerate(tpl.splitlines(), 1):
            found = FORBIDDEN_RE.search(line)
            if found:
                hits.append((rel, lineno, found.group(0)))
        # Also verify script fallback strings (`verdictSummary`, `compareRows`)
        sm = re.search(r"<script[^>]*>(.*)</script>", src, re.S)
        if sm:
            sc = re.sub(r"/\*.*?\*/", "", sm.group(1), flags=re.S)
            for lineno, line in enumerate(sc.splitlines(), 1):
                if line.strip().startswith("//"):
                    continue
                found = FORBIDDEN_RE.search(line)
                if found:
                    hits.append((rel, f"script:{lineno}", found.group(0)))
    assert hits == [], f"Remaining Vue leaks: {hits}"


def test_ca301_python_runtime_and_route_docstrings_clean() -> None:
    hits = []
    for rel in PY_FILES:
        src = (ROOT / rel).read_text(encoding="utf-8")
        tree = ast.parse(src, filename=rel)
        doc_ids = _python_docstring_nodes(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                # Check all runtime strings and FastAPI route docstrings in api/tu_vi_routes.py
                is_doc = id(node) in doc_ids
                if is_doc and rel != "api/tu_vi_routes.py":
                    continue
                found = FORBIDDEN_RE.search(node.value)
                if found:
                    hits.append((rel, getattr(node, "lineno", 0), found.group(0)))
    assert hits == [], f"Remaining Python leaks: {hits}"
