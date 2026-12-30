"""Khóa vệ sinh toàn bộ docstring OpenAPI nhánh Tử Vi sau Đợt 78 (chỉ sửa mô tả, giữ nguyên mã chạy)."""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = re.compile(
    r"ADR-|SAGE|Iron #|GROUNDED|founder_verified|per-cung|0-LLM|Anti-predict|chua_co_nguon|"
    r"Paradigm|VIP|schema|owner|concept_index|atom store|DeepSeek|LLM|Q2|Q3|AppChat|"
    r"2026-06|cache|frontend|Anh duyệt|Anh chốt|re-use|gated|yêu cầu #|school="
)


def _route_docstrings(rel: str, filter_tu_vi: bool = False) -> list[tuple[str, str]]:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    out: list[tuple[str, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.decorator_list:
            decs = [ast.unparse(d) for d in node.decorator_list]
            if filter_tu_vi and not any(("tu-vi" in d or "hop-hon" in d or "danh-muc-sach" in d) for d in decs):
                continue
            if any((".get(" in d or ".post(" in d or ".put(" in d or ".delete(" in d) for d in decs):
                out.append((node.name, ast.get_docstring(node) or ""))
    return out


def test_dot78_all_tu_vi_and_glossary_docstrings_clean() -> None:
    targets = [
        ("api/tu_vi_routes.py", False),
        ("api/tu_vi_3layer.py", False),
        ("api/sync.py", True),
        ("api/main.py", True),
    ]
    leaks: list[tuple[str, str, list[str]]] = []
    checked = 0
    for rel, filt in targets:
        for name, doc in _route_docstrings(rel, filter_tu_vi=filt):
            checked += 1
            found = sorted(set(FORBIDDEN.findall(doc)))
            if found:
                leaks.append((f"{rel}:{name}", doc[:120], found))
    assert checked >= 50, f"Unexpectedly few routes checked: {checked}"
    assert not leaks, f"Found forbidden OpenAPI docstring tokens: {leaks}"


def test_dot78_cleaned_functions_still_have_meaningful_vietnamese_docstrings() -> None:
    expected = {
        "api/sync.py": ["sync_tu_vi_per_cung"],
        "api/tu_vi_3layer.py": [
            "render_from_birth", "narrative_from_birth", "chu_de_from_birth",
            "save_user_feedback", "cung_sau_endpoint", "duyen_tho",
        ],
        "api/tu_vi_routes.py": ["tu_vi_do_hinh_co", "tu_vi_star_profiles"],
        "api/main.py": ["yi_wiki_glossary_tuvi_full"],
    }
    for rel, names in expected.items():
        docs = dict(_route_docstrings(rel, filter_tu_vi=False))
        for fn in names:
            assert len(docs.get(fn, "").strip()) >= 20, f"Missing/empty docstring on {rel}:{fn}"
