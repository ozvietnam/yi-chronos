"""Đợt 379 — Khóa kiểm thử canary runtime vĩnh viễn cho `cdk nội tâm` (Zero-PII)."""
from __future__ import annotations

import logging
from pathlib import Path

import pytest
from fastapi import HTTPException

from api import tu_vi_routes as routes

CANARY = "CANARY_1990_05_15_SECRET_BIRTH_PII"


def test_cdk_noi_tam_zero_pii_canary(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    tmp_path: Path,
) -> None:
    def _boom(*_args, **_kwargs):
        raise RuntimeError(CANARY)

    monkeypatch.setattr("api.auth.get_current_user", lambda _req: {"id": "u1"})
    monkeypatch.setattr(routes, "_resolve_person_from_request", lambda *_a, **_kw: type("P", (), {
        "person_key": "demo_key",
        "user_id": "u1",
        "birth_datetime_local": "1990-05-15T10:30",
        "gender": "nam",
        "timezone": "Asia/Ho_Chi_Minh",
    })())
    monkeypatch.setattr("engine.tu_vi.cdk_cung_analyzer._cache_path", lambda *_a, **_kw: tmp_path / "missing.json")
    monkeypatch.setattr(routes, "_xu_precheck", lambda *_a, **_kw: None)
    monkeypatch.setattr("engine.tu_vi.from_birth.cast_chieu_dom_from_birth", _boom)

    with caplog.at_level(logging.WARNING):
        with pytest.raises(HTTPException) as exc_info:
            routes.yi_tuvi_cdk_luan_noi_tam(
                routes._AnalyzeRequest(person_key="demo_key"),
                request=None,  # type: ignore[arg-type]
            )
    assert exc_info.value.status_code == 422
    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert "(RuntimeError)" in joined
    assert all(r.exc_info is None for r in caplog.records)
