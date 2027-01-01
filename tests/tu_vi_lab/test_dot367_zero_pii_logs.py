"""Đợt 367 — Chặn rò `str(exc)` thô trong toàn bộ `logger.warning` của API Tử Vi (Zero-PII)."""
from __future__ import annotations

import ast
import asyncio
import logging
from pathlib import Path

import pytest
from fastapi import HTTPException

from api import tu_vi_3layer as layer3
from api import tu_vi_routes as routes
from api.schemas import TuViCastRequest

ROOT = Path(__file__).resolve().parents[2]
CANARY = "CANARY_1990_05_15_SECRET_TZ"


@pytest.mark.parametrize("rel_path", ["api/tu_vi_3layer.py", "api/tu_vi_routes.py"])
def test_no_raw_str_exception_in_logger_warning(rel_path: str) -> None:
    tree = ast.parse((ROOT / rel_path).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            assert node.func.attr != "exception", (
                f"Không dùng .exception() (lộ traceback/PII) tại {rel_path}:{node.lineno}"
            )
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "warning"
        ):
            src = ast.unparse(node)
            assert "str(" not in src, f"Còn rò str(...) trong warning tại {rel_path}:{node.lineno}: {src}"
            assert "repr(" not in src, f"Còn rò repr(...) trong warning tại {rel_path}:{node.lineno}: {src}"
            assert not any(isinstance(a, ast.JoinedStr) for a in node.args), (
                f"Không dùng f-string trong warning tại {rel_path}:{node.lineno}: {src}"
            )
            assert not any(
                kw.arg == "exc_info"
                and not (isinstance(kw.value, ast.Constant) and kw.value.value in (False, None, 0))
                for kw in node.keywords
            ), f"Không bật exc_info trong warning tại {rel_path}:{node.lineno}: {src}"


def test_3layer_endpoints_do_not_log_exception_message(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    async def _boom(*_args, **_kwargs):
        raise ValueError(CANARY)

    def _boom_sync(*_args, **_kwargs):
        raise ValueError(CANARY)

    monkeypatch.setattr(layer3, "render_from_birth", _boom)
    monkeypatch.setattr("engine.bat_tu.tu_tru.extract_tu_tru", _boom_sync)

    with caplog.at_level(logging.WARNING):
        for coro in (
            layer3.thien_luong_endpoint(layer3.ThienLuongInput(birth="1990-05-15T10:30")),
            layer3.duyen_ca_nhan_endpoint(layer3.DuyenInput(birth="1990-05-15T10:30")),
            layer3.gia_dao(layer3.GiaDaoInput(birth1="1990-05-15T10:30", birth2="1991-06-20T08:00")),
            layer3.dat_ten(layer3.DatTenInput(birth_con="2025-05-15T10:30")),
        ):
            with pytest.raises(HTTPException) as exc_info:
                asyncio.run(coro)
            assert exc_info.value.status_code == 422

    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert "(ValueError)" in joined


def test_tu_vi_routes_do_not_log_exception_message(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    def _boom(*_args, **_kwargs):
        raise ValueError(CANARY)

    monkeypatch.setattr("engine.tu_vi.van_han.life_arc", _boom)
    monkeypatch.setattr("engine.tu_vi.from_birth.cast_la_so_from_birth", _boom)
    monkeypatch.setattr("engine.tu_vi.van_han.van_han_luan", _boom)
    monkeypatch.setattr("engine.tu_vi.tu_hoa_phai.chuan_phai", _boom)

    with caplog.at_level(logging.WARNING):
        r_arc = routes.tu_vi_van_han(
            routes.TuViVanHanRequest(birth_datetime_local="1990-05-15T10:30", tang="life_arc"),
            caller={"sub": "test"},
        )
        r_ov = routes.tu_vi_van_han(
            routes.TuViVanHanRequest(birth_datetime_local="1990-05-15T10:30", tang="dai_van_overview"),
            caller={"sub": "test"},
        )
        r_lu = routes.tu_vi_van_han(
            routes.TuViVanHanRequest(
                birth_datetime_local="1990-05-15T10:30", tang="luu_nien", year=2027, want_llm=False
            ),
            caller={"sub": "test"},
        )
        r_cast = routes.tu_vi_cast(
            TuViCastRequest(birth_datetime_local="1990-05-15T10:30", tu_hoa_phai=CANARY)
        )

    assert r_arc["status"] == "error"
    assert r_ov["status"] == "error"
    assert r_lu["status"] == "error"
    assert r_cast["status"] == "error"
    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert "(ValueError)" in joined
