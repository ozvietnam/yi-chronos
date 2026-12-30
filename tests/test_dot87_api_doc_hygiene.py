"""Hồi quy Đợt 87: sạch mã nội bộ ở docstring OpenAPI / HTTP 422-401 và làm rõ can Tân ở tu_hoa_phai."""

from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API_FILES = (
    "api/cross_paradigm.py",
    "api/gio_sinh.py",
    "api/wiki_strata12.py",
    "api/thiet_ban.py",
    "api/sync.py",
)
DEV_TOKEN_RE = re.compile(
    r"(Iron\s*(Rule)?\s*#?\d*|ADR-\d+|\b(t_0|t_now|t_query)\b|\bSAGE\b|\bGROUNDED\b|founder_verified|prvchat)",
    re.IGNORECASE,
)


def _is_route_decorator(dec: ast.expr) -> bool:
    return (
        isinstance(dec, ast.Call)
        and isinstance(dec.func, ast.Attribute)
        and dec.func.attr in {"get", "post", "put", "delete", "patch"}
    )


def _is_http_exception(func: ast.expr) -> bool:
    return (isinstance(func, ast.Name) and func.id == "HTTPException") or (
        isinstance(func, ast.Attribute) and func.attr == "HTTPException"
    )


def test_five_api_files_zero_dev_tokens_in_route_docs_and_http_errors() -> None:
    leaks: list[str] = []
    for rel in API_FILES:
        tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if any(_is_route_decorator(d) for d in node.decorator_list):
                    doc = ast.get_docstring(node) or ""
                    if DEV_TOKEN_RE.search(doc):
                        leaks.append(f"DOC {rel}:{node.lineno} {node.name}")
            if isinstance(node, ast.Call) and _is_http_exception(node.func):
                vals: list[ast.expr] = list(node.args) + [kw.value for kw in node.keywords if kw.arg == "detail"]
                for val in vals:
                    if isinstance(val, ast.Constant) and isinstance(val.value, str) and DEV_TOKEN_RE.search(val.value):
                        leaks.append(f"HTTP {rel}:{node.lineno} {val.value}")
                    elif isinstance(val, ast.JoinedStr):
                        joined = "".join(
                            part.value for part in val.values if isinstance(part, ast.Constant) and isinstance(part.value, str)
                        )
                        if DEV_TOKEN_RE.search(joined):
                            leaks.append(f"HTTP_FSTR {rel}:{node.lineno} {joined}")
    assert not leaks, "Còn sót mã nội bộ:\n" + "\n".join(leaks)


def test_tu_hoa_phai_docstring_matches_tu_hoa_theo_sach() -> None:
    text = (ROOT / "engine/tu_vi/tu_hoa_phai.py").read_text(encoding="utf-8")
    assert "Sáu can Giáp, Ất, Bính, Đinh, Kỷ, Quý" in text
    assert "riêng can Tân có" in text
    assert "5 phái trên máy đều giữ chung một dòng Tân" in text
