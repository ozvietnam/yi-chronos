"""Đợt 388 — Đóng nốt rò str(e) ở phe_menh / _phe_menh_sau_batch_call & siết AST theo ast.ExceptHandler.name."""
from __future__ import annotations

import ast
from pathlib import Path
from types import SimpleNamespace

import pytest

from engine.tu_vi import analyzer as A

ROOT = Path(__file__).resolve().parents[2]
CANARY = "CANARY_1990_05_15_SECRET_LLM_ERR"


def _is_type_name_of(node: ast.AST, var_name: str) -> bool:
    """Cho phép duy nhất biểu thức `type(<var>).__name__`."""
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "__name__"
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "type"
        and len(node.value.args) == 1
        and isinstance(node.value.args[0], ast.Name)
        and node.value.args[0].id == var_name
    )


def _walk_forbidden_var_uses(root: ast.AST, var_name: str) -> list[int]:
    """Trả về dòng có tham chiếu tới biến ngoại lệ nằm ngoài `type(<var>).__name__`."""
    hits: list[int] = []

    def _visit(node: ast.AST) -> None:
        if _is_type_name_of(node, var_name):
            return
        if isinstance(node, ast.Name) and node.id == var_name:
            hits.append(getattr(node, "lineno", 0))
            return
        for child in ast.iter_child_nodes(node):
            _visit(child)

    _visit(root)
    return hits


@pytest.mark.parametrize("rel", ["engine/tu_vi/analyzer.py", "engine/tu_vi/doc_sau_nen.py"])
def test_strict_except_handler_zero_leak_ast(rel: str) -> None:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in ("logger", "logging"):
                assert node.func.attr != "exception", f"{rel}:{node.lineno} dùng .exception()"
                assert all(kw.arg != "exc_info" for kw in node.keywords), f"{rel}:{node.lineno} dùng exc_info="
        if isinstance(node, ast.ExceptHandler) and node.name:
            bad = _walk_forbidden_var_uses(node, node.name)
            assert not bad, f"{rel}: biến ngoại lệ {node.name!r} bị dùng trực tiếp ở dòng {bad}"


def test_phe_menh_batch_call_and_phe_menh_zero_pii_canary(monkeypatch: pytest.MonkeyPatch) -> None:
    def _boom(*_a, **_kw):
        raise RuntimeError(CANARY)

    monkeypatch.setattr(A, "goi_chuoi", _boom)
    monkeypatch.setattr(A, "_cache_load", lambda *_a, **_kw: None)

    inst = object.__new__(A.TuViAnalyzer)
    inst.force = True
    inst.person = SimpleNamespace(gender="nữ", name="Demo")
    inst._la_so = {
        "year_stem": "Canh",
        "year_branch": "Ngọ",
        "cuc": "tho_ngu_cuc",
        "menh_branch": "Tý",
        "than_branch": "Thân",
        "palaces": {},
    }
    monkeypatch.setattr(A.TuViAnalyzer, "chart_summary", property(lambda _s: "tóm tắt"))
    inst._cach_cho_loi_nhac = lambda *_a, **_kw: []
    inst._kho_cau = lambda *_a, **_kw: {"gap_nhau": [], "cau": []}
    inst._van_dang_di = lambda: ""
    inst._sach_theo_cung = lambda: ""
    inst._khung_van = lambda: ""
    inst._du_kien = lambda: None

    res_batch = inst._phe_menh_sau_batch_call(
        batch_name="b1",
        sections=[("khai_de", "Khai đề", "200 từ")],
        base_ctx="CTX",
    )
    assert res_batch == (None, None, 0, 0.0, "RuntimeError")
    assert CANARY not in str(res_batch)

    monkeypatch.setattr("engine.tu_vi.cau_sach.chon", lambda *_a, **_kw: [])
    monkeypatch.setattr("engine.tu_vi.cau_sach.bang_nghia", lambda: "")
    monkeypatch.setattr("engine.tu_vi.cau_sach.cho_loi_nhac", lambda *_a, **_kw: "")
    monkeypatch.setattr("engine.tu_vi.psychological_safety.detect_safety_patterns", lambda *_a, **_kw: [])
    res_pm = inst.phe_menh()
    assert res_pm["status"] == "error"
    assert CANARY not in res_pm["message"]
    assert "RuntimeError" in res_pm["message"]
