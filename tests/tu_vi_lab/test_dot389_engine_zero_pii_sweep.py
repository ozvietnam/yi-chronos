"""Đợt 389 — Khóa Zero-PII (bỏ str(e)) & UTF-8 ở 5 mô-đun engine/tu_vi/."""
from __future__ import annotations

import ast
import logging
from pathlib import Path

import pytest

from engine.tu_vi import cdk_cach_cuc_matcher as cm
from engine.tu_vi import concept_dict as cd
from engine.tu_vi import deep_cung as dc
from engine.tu_vi import van_han as vh
from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.phu_the import nen as pt_nen

ROOT = Path(__file__).resolve().parents[2]
CANARY = "CANARY_1990_05_15_SECRET_PII"
TARGETS = [
    "engine/tu_vi/deep_cung.py",
    "engine/tu_vi/phu_the/nen.py",
    "engine/tu_vi/van_han.py",
    "engine/tu_vi/concept_dict.py",
]


def _is_type_name_of(node: ast.AST, var_name: str) -> bool:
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


def _walk_forbidden(root: ast.AST, var_name: str) -> list[int]:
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


@pytest.mark.parametrize("rel", TARGETS)
def test_ast_zero_raw_exception_uses(rel: str) -> None:
    tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.name:
            assert not _walk_forbidden(node, node.name), f"{rel}: rò biến {node.name!r}"


def test_cdk_cach_cuc_matcher_uses_utf8() -> None:
    src = (ROOT / "engine/tu_vi/cdk_cach_cuc_matcher.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "open":
            assert any(kw.arg == "encoding" for kw in node.keywords), f"open() thiếu encoding tại dòng {node.lineno}"
    assert isinstance(cm._load_cach_cuc_dict(), dict)


def test_runtime_zero_pii_canaries(monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, tmp_path: Path) -> None:
    def _boom(*_a, **_kw):
        raise RuntimeError(CANARY)

    # concept_dict
    bad_json = tmp_path / "bad.json"
    bad_json.write_text("{invalid", encoding="utf-8")
    cd.load_concepts.cache_clear()
    monkeypatch.setattr(cd, "_resolve_dict_path", lambda: bad_json)
    with caplog.at_level(logging.ERROR):
        assert cd.load_concepts() == {}
    cd.load_concepts.cache_clear()
    assert CANARY not in "\n".join(r.getMessage() for r in caplog.records)
    assert "(JSONDecodeError)" in "\n".join(r.getMessage() for r in caplog.records)

    # deep_cung._grounded_block, _cau_in_san & deep_cung_reading refund branch
    caplog.clear()
    monkeypatch.setattr(dc, "_doc_cung", _boom)
    monkeypatch.setattr(dc, "_cached", lambda *_a, **_kw: None)
    monkeypatch.setattr(dc, "_generate", _boom)
    monkeypatch.setattr("engine.xu_wallet.spend", lambda *_a, **_kw: {"ok": True})
    monkeypatch.setattr("engine.xu_wallet.grant", lambda *_a, **_kw: {"ok": True})
    with caplog.at_level(logging.INFO):
        assert dc._grounded_block("1990-05-15T10:30", "nam", "menh") == ("", 0)
        assert dc._cau_in_san("1990-05-15T10:30", "nam", "menh") == []
        assert dc.deep_cung_reading(1, {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"}, "menh") == {"error": "generation_failed"}
    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined and "(RuntimeError)" in joined

    # phu_the/nen _error
    ls = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Tý", year_stem="Canh", year_branch="Ngọ", gender="nam")
    monkeypatch.setattr("engine.tu_vi.phu_the.dieu_kien.personalize_vi_tri_paradigm", _boom)
    res_pt = pt_nen.chiem_phu_the(ls, gender="nam")
    assert CANARY not in str(res_pt)

    # van_han luan_error
    monkeypatch.setattr(vh, "build_block", lambda *_a, **_kw: {"available": True, "vi_tri": "Tý", "chua_co_nguon": False})
    monkeypatch.setattr(vh, "_wire_layers", lambda *_a, **_kw: None)
    monkeypatch.setattr("engine.tu_vi.loi_han.cho_khoi", lambda *_a, **_kw: {})
    monkeypatch.setattr(vh, "block_to_source_text", lambda *_a, **_kw: "src")
    monkeypatch.setattr(vh, "_luan_llm", _boom)
    res_vh = vh.van_han_luan(
        {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"},
        "dai_van",
        want_llm=True,
    )
    assert res_vh["luan_error"] == "RuntimeError"
    assert CANARY not in str(res_vh)
