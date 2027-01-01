"""Đợt 385 — Sửa lỗi tuổi mụ dương lịch / cắt [:4] / rò str(e) trong cung Phu Thê liên cung."""
from __future__ import annotations

from datetime import datetime as _dt
import importlib
import inspect
from types import SimpleNamespace

import pytest

from api import tu_vi_routes as routes
from engine.tu_vi import from_birth as fb
from engine.tu_vi.an_sao import cast_la_so

clq = importlib.import_module("engine.tu_vi.phu_the.cung_lien_quan")


def _pin_now(monkeypatch: pytest.MonkeyPatch, iso_vn: str) -> None:
    target = _dt.fromisoformat(iso_vn)
    monkeypatch.setattr(fb, "_bay_gio_vn", lambda: target)


def test_compute_current_age_dung_nam_am_va_chan_bool(monkeypatch: pytest.MonkeyPatch) -> None:
    # 2027-01-01 dương lịch vẫn là năm âm 2026 (Bính Ngọ)
    _pin_now(monkeypatch, "2027-01-01T22:00")
    assert clq._compute_current_age({}, birth_year=1990) == 37
    assert clq._compute_current_age({"birth_year": 1989}) == 38
    assert clq._compute_current_age({"birth": {"year": 1991}}) == 36
    assert clq._compute_current_age({"birth": "malformed", "birth_year": 1990}) == 37
    assert clq._compute_current_age({"birth": None, "birth_year": 1990}) == 37
    assert clq._compute_current_age({"birth": None}) is None
    assert clq._compute_current_age({}, birth_year=0) is None
    assert clq._compute_current_age({"birth": {"year": 1990}}, birth_year=0) == 37
    assert clq._compute_current_age({"birth_year": 0}) is None
    assert clq._compute_current_age({}, birth_year=-5) is None
    assert clq._compute_current_age({}, birth_year=True) is None
    assert clq._compute_current_age({"birth_year": False}) is None
    assert clq._compute_current_age({}, birth_year=False) is None


def test_build_cross_reference_dai_van_error_zero_pii(monkeypatch: pytest.MonkeyPatch) -> None:
    ls = cast_la_so(
        lunar_month=5, lunar_day=15, hour_branch="Tý", year_stem="Canh", year_branch="Ngọ", gender="nam"
    )
    monkeypatch.setattr(
        "engine.tu_vi.dai_van_luu_nien_phu_the.cung_phu_the_dai_van",
        lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("CANARY_SECRET_PII")),
    )
    res = clq.build_cross_reference(ls, gender="nam", birth_year=1990)
    assert res["dai_van_hien_tai"] == {"_error": "RuntimeError"}
    assert "CANARY_SECRET_PII" not in str(res)


def test_bac_phai_endpoint_dung_nam_am_va_mui_gio(monkeypatch: pytest.MonkeyPatch) -> None:
    _pin_now(monkeypatch, "2027-01-01T22:00")
    person = SimpleNamespace(
        person_key="demo",
        birth_datetime_local=" 1990-01-15T10:00 ",
        gender="nam",
        timezone="Asia/Tokyo",
    )
    ls = cast_la_so(
        lunar_month=12, lunar_day=19, hour_branch="Tỵ", year_stem="Kỷ", year_branch="Tỵ", gender="nam"
    )
    seen_tz: list[tuple[str, str | None]] = []
    goc = fb.nam_am_lich

    def _spy(s: str, tz: str | None = None) -> int:
        seen_tz.append((s, tz))
        return goc(s, tz)

    monkeypatch.setattr(fb, "nam_am_lich", _spy)
    monkeypatch.setattr(routes, "_resolve_person_from_request", lambda *_a, **_kw: person)
    monkeypatch.setattr("engine.tu_vi.analyzer.TuViAnalyzer", lambda _p: SimpleNamespace(la_so=ls))
    monkeypatch.setattr("engine.tu_vi.phu_the.chiem_phu_the", lambda *_a, **_kw: {"school": "bac_phai", "thay_to_su": "demo"})
    monkeypatch.setattr("engine.tu_vi.phu_the.tom_tat", lambda *_a, **_kw: "")
    monkeypatch.setattr("engine.tu_vi.phu_the.quy_luat_phu_the", lambda *_a, **_kw: [])
    monkeypatch.setattr("engine.tu_vi.phu_the_partner_traits.build_partner_traits", lambda *_a, **_kw: None)
    monkeypatch.setattr("engine.tu_vi.interpretation.interpret_la_so", lambda *_a, **_kw: {"palace_readings": []})

    out = routes.yi_tuvi_cung_phu_the_bac_phai(routes._AnalyzeRequest(person_key="demo"), request=None)  # type: ignore[arg-type]
    assert ("1990-01-15T10:00", "Asia/Tokyo") in seen_tz
    # 1990-01-15 -> năm âm 1989; 2027-01-01 -> năm âm 2026 => tuổi mụ 38
    assert out["cross_reference"]["dai_van_hien_tai"]["current_age"] == 38


def test_khong_con_date_today_year_hay_cat_4_ky_tu() -> None:
    assert "date.today()" not in inspect.getsource(clq)
    assert "[:4]" not in inspect.getsource(routes.yi_tuvi_cung_phu_the_bac_phai)
