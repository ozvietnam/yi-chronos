"""Đợt 371 — Đồng bộ ISO có offset (`Z`/`z`/`+09:00`) ở `POST /api/tu-vi/cast` + khép nợ Zero-PII 3-layer."""
from __future__ import annotations

import asyncio
import logging

import pytest
from fastapi import HTTPException

from api import tu_vi_3layer as layer3
from api import tu_vi_routes as routes
from api.schemas import TuViCastRequest

CANARY = "CANARY_1990_05_15_SECRET_STDOUT"


def test_tu_vi_cast_aware_utc_matches_local_without_lon() -> None:
    r_utc = routes.tu_vi_cast(
        TuViCastRequest(birth_datetime_local="1990-08-14T03:50Z", timezone="Asia/Ho_Chi_Minh", gender="nam")
    )
    r_local = routes.tu_vi_cast(
        TuViCastRequest(birth_datetime_local="1990-08-14T10:50:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    )
    assert r_utc["la_so"]["hour_branch"] == "Tỵ"
    assert r_utc["la_so"]["chinh_tinh"] == r_local["la_so"]["chinh_tinh"]

    r_da_ty = routes.tu_vi_cast(
        TuViCastRequest(birth_datetime_local="1990-08-14T16:30z", timezone="Asia/Ho_Chi_Minh", gender="nam")
    )
    assert r_da_ty["la_so"]["hour_branch"] == "Tý"
    assert "song_la_da_ty" in r_da_ty


def test_tu_vi_cast_preserves_historical_vn_plus07() -> None:
    r_shifted = routes.tu_vi_cast(
        TuViCastRequest(birth_datetime_local="1970-06-15T06:30:00+07:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    )
    r_raw = routes.tu_vi_cast(
        TuViCastRequest(birth_datetime_local="1970-06-15T07:30:00", timezone="Etc/GMT-8", gender="nam")
    )
    assert r_shifted["la_so"]["hour_branch"] == "Mão"
    assert r_shifted["la_so"]["chinh_tinh"] == r_raw["la_so"]["chinh_tinh"]

    r_hn = routes.tu_vi_cast(
        TuViCastRequest(
            birth_datetime_local="1970-06-15T00:30Z",
            timezone="Asia/Ho_Chi_Minh",
            birth_province="Hà Nội",
            gender="nam",
        )
    )
    assert r_hn["la_so"]["hour_branch"] == "Thìn"

    with pytest.raises(HTTPException) as exc_info:
        routes.tu_vi_cast(
            TuViCastRequest(birth_datetime_local="1990-08-14T03:50Z", timezone="Invalid/Zone", gender="nam")
        )
    assert exc_info.value.status_code == 422

    with pytest.raises(HTTPException) as exc_bad_z:
        routes.tu_vi_cast(
            TuViCastRequest(birth_datetime_local="1990-08-14T03:50:00zz", timezone="Asia/Ho_Chi_Minh", gender="nam")
        )
    assert exc_bad_z.value.status_code == 422


def test_chu_de_llm_failure_uses_zero_pii_warning_not_print(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    capsys: pytest.CaptureFixture[str],
) -> None:
    async def _fake_render(_birth):
        return {"la_so_input": {"chi": "ngo", "can": "canh"}}

    def _boom(*_args, **_kwargs):
        raise RuntimeError(CANARY)

    monkeypatch.setattr(layer3, "render_from_birth", _fake_render)
    monkeypatch.setattr(layer3, "_load_feedback", lambda _req: None)
    monkeypatch.setattr(layer3, "rate_limit_caller", lambda *a, **kw: None)
    monkeypatch.setattr(
        "engine.tu_vi.chu_de.gom_chu_de",
        lambda _slug, _ls, _base: {"slug": "gia_dao", "ten": "Gia đạo", "icon": "home", "phu_the_signals": {"ok": True}},
    )
    monkeypatch.setattr("engine.atomization.narrative_gen.generate_chu_de_narrative", _boom)

    with caplog.at_level(logging.WARNING):
        out = asyncio.run(
            layer3.chu_de_from_birth(
                layer3.ChuDeBirthInput(birth_datetime_local="1990-05-15T10:30", chu_de="gia_dao"),
                request=None,  # type: ignore[arg-type]
                caller={"sub": "test"},
            )
        )
    captured = capsys.readouterr()
    assert out["narrative"] is None
    assert CANARY not in captured.out
    assert CANARY not in captured.err
    assert CANARY not in "\n".join(r.getMessage() for r in caplog.records)
    assert "(RuntimeError)" in "\n".join(r.getMessage() for r in caplog.records)


def test_missing_3_routes_zero_pii_canary(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    def _boom(*_args, **_kwargs):
        raise ValueError(CANARY)

    monkeypatch.setattr("engine.tu_vi.from_birth.cast_la_so_from_birth", _boom)
    monkeypatch.setattr("engine.tu_vi.tu_hoa_phai.chuan_phai", _boom)
    monkeypatch.setattr("api.auth.get_current_user", lambda _req: {"id": "u1"})
    monkeypatch.setattr(routes, "_resolve_person_from_request", lambda _req, _request: type("P", (), {
        "birth_datetime_local": "1990-05-15T10:30", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"
    })())

    with caplog.at_level(logging.WARNING):
        with pytest.raises(HTTPException) as exc1:
            routes.tu_vi_chu_de_doi_tam(
                routes._ChuDeRequest(chu_de="su_nghiep", birth_datetime_local="1990-05-15T10:30"),
                request=None,  # type: ignore[arg-type]
            )
        assert exc1.value.status_code == 422
        with pytest.raises(HTTPException) as exc2:
            routes._nguoi_doc_sau("test_key", request=None, tu_hoa_phai=CANARY)  # type: ignore[arg-type]
        assert exc2.value.status_code == 422

    joined = "\n".join(r.getMessage() for r in caplog.records)
    assert CANARY not in joined
    assert joined.count("(ValueError)") == 2
