"""Hồi quy Đợt 177 (dọn P2 từ Chuyên khảo 72 & 74):
1. `concept_dict.py`: docstring khớp số mục thực tế (686 thay vì 320).
2. `sua_cung.py` & `luat_van.py`: gỡ import `Path` không dùng.
3. `dang_son_truc.py` & `feedback_store.py`: dọn cụm `"Iron Rule"` / `"Paradigm:"` khỏi docstring.
"""
from __future__ import annotations

import ast
from pathlib import Path

from engine.tu_vi import concept_dict, dang_son_truc, feedback_store, luat_van, sua_cung


def test_concept_dict_docstring_matches_686() -> None:
    doc = concept_dict.__doc__ or ""
    assert "686 thuật ngữ" in doc
    assert "320 thuật ngữ" not in doc
    assert len(concept_dict.load_concepts()) == 686


def test_sua_cung_and_luat_van_no_unused_path_import() -> None:
    for mod in (sua_cung, luat_van):
        src = Path(mod.__file__).read_text(encoding="utf-8")
        tree = ast.parse(src)
        imported = [
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module == "pathlib"
            for alias in node.names
        ]
        assert "Path" not in imported, f"{mod.__name__} còn import Path thừa"


def test_dang_son_truc_and_feedback_store_docstrings_clean() -> None:
    assert "Iron Rule" not in (dang_son_truc.__doc__ or "")
    assert "Paradigm:" not in (dang_son_truc.__doc__ or "")
    assert "Iron Rule" not in (feedback_store.__doc__ or "")
