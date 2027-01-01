"""Đợt 390 — Khóa Zero-PII toàn bộ nhật ký trong api/sync.py (bỏ e thô và logger.exception)."""
from __future__ import annotations

import ast
import asyncio
import logging
from pathlib import Path

from fastapi import HTTPException
import pytest

from api import sync as S

TARGET = Path(__file__).resolve().parents[2] / "api" / "sync.py"
CANARY = "CANARY_1990_05_15_SYNC_SECRET_PII"


def _is_type_name_of(node: ast.AST, var_name: str) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "__name__"
        and isinstance(node.value, ast.Call)
        and not node.value.keywords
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


def test_sync_ast_zero_pii_logging() -> None:
    tree = ast.parse(TARGET.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Name) and node.func.value.id in ("logger", "logging"):
                assert node.func.attr != "exception", f"api/sync.py:{node.lineno} dùng .exception()"
                assert all(kw.arg != "exc_info" for kw in node.keywords), f"api/sync.py:{node.lineno} dùng exc_info="
            if isinstance(node.func.value, ast.Call) and isinstance(node.func.value.func, ast.Attribute):
                if node.func.value.func.attr == "getLogger":
                    assert node.func.attr != "exception", f"api/sync.py:{node.lineno} dùng getLogger().exception()"
        if isinstance(node, ast.ExceptHandler) and node.name:
            bad = _walk_forbidden(node, node.name)
            assert not bad, f"api/sync.py: biến ngoại lệ {node.name!r} bị dùng trực tiếp ở dòng {bad}"


def test_sync_van_han_luan_error_zero_pii(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    from contextlib import nullcontext

    monkeypatch.setattr(S, "_require_service_key", lambda *_a, **_kw: None)
    monkeypatch.setattr(S, "_ensure_schema", lambda: None)
    monkeypatch.setattr(S, "session_scope", lambda **_kw: nullcontext(None))
    monkeypatch.setattr(S, "_user_id_for_uid", lambda *_a, **_kw: 1)
    monkeypatch.setattr("engine.hermes_service._person_of", lambda *_a, **_kw: {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"})
    monkeypatch.setattr("engine.tu_vi.van_han.van_han_luan", lambda *_a, **_kw: (_ for _ in ()).throw(ValueError(CANARY)))
    req = S.VanHanSyncRequest(firebase_uid="u1", tang="dai_van", cycle_index=1)
    with caplog.at_level(logging.WARNING):
        with pytest.raises(HTTPException) as exc_info:
            S.sync_tu_vi_van_han(req, x_api_key="k")
    assert exc_info.value.status_code == 400
    assert CANARY not in str(exc_info.value.detail)
    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert "(ValueError)" in joined
    assert all(r.exc_info is None for r in caplog.records)


def test_sync_duyen_tho_error_zero_pii(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    async def _fake_duyen(_inp):
        return {"ok": True}

    monkeypatch.setattr(S, "_require_service_key", lambda *_a, **_kw: None)
    monkeypatch.setattr(S, "_synced_person", lambda *_a, **_kw: (1, {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"}))
    monkeypatch.setattr("api.tu_vi_3layer.duyen_ca_nhan_endpoint", _fake_duyen)
    monkeypatch.setattr("engine.atomization.narrative_gen.generate_duyen_narrative", lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError(CANARY)))
    with caplog.at_level(logging.WARNING):
        res = asyncio.run(S.duyen_tho_bridge(S.DuyenSyncRequest(firebase_uid="u1", person_key="self"), x_api_key="k"))
    assert "error" in res and CANARY not in res["error"]
    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert "(RuntimeError)" in joined
    assert all(r.exc_info is None for r in caplog.records)
