"""Đợt 383 — Sửa lỗi lệch 1 tuổi quanh Tết và múi giờ trong hop_hon / duyen / gia_dao."""
from __future__ import annotations

import asyncio
from datetime import datetime as _dt
import inspect

from fastapi import HTTPException
import pytest

from api import tu_vi_3layer as L
from engine.tu_vi import from_birth as fb
from engine.tu_vi.la_so_input_builder import build_la_so_input


def _pin_now(monkeypatch: pytest.MonkeyPatch, iso_vn: str) -> None:
    target = _dt.fromisoformat(iso_vn)
    monkeypatch.setattr(fb, "_bay_gio_vn", lambda: target)


def _stub_render_from_birth(monkeypatch: pytest.MonkeyPatch) -> None:
    async def _fake_render(inp: L.BirthInput) -> dict:
        s = inp.birth_datetime_local.strip()
        ls = fb.cast_la_so_from_birth(
            birth_datetime_local=s,
            gender=inp.gender,
            timezone=inp.timezone,
            tu_hoa_phai=inp.tu_hoa_phai,
        )
        # Cố tình đặt birth_year dương lệch 1 năm (như production quanh Tết) để chứng minh
        # endpoint lấy năm âm lịch thay vì đọc la_so_input["birth_year"] hay cắt [:4].
        lsi = build_la_so_input(ls, inp.gender, birth_year=int(s[:4]))
        return {"la_so_input": lsi}

    monkeypatch.setattr(L, "render_from_birth", _fake_render)


def test_duyen_truoc_sau_tet_va_nam_am_hien_tai(monkeypatch: pytest.MonkeyPatch) -> None:
    _stub_render_from_birth(monkeypatch)
    # 2027-01-01 dương lịch vẫn là năm âm 2026 (Bính Ngọ), chưa sang Tết Đinh Mùi.
    _pin_now(monkeypatch, "2027-01-01T22:00")
    truoc_tet = asyncio.run(L.duyen_ca_nhan_endpoint(L.DuyenInput(birth=" 1990-01-15T10:00 ", gender="nam")))
    sau_tet = asyncio.run(L.duyen_ca_nhan_endpoint(L.DuyenInput(birth="1990-05-15T10:00", gender="nam")))

    assert truoc_tet["tuoi_mu"] == 38  # 2026 - 1989 + 1
    assert sau_tet["tuoi_mu"] == 37    # 2026 - 1990 + 1
    assert truoc_tet["nam_co_duyen"]["tu_nam"] == 2026
    assert sau_tet["nam_co_duyen"]["tu_nam"] == 2026
    assert sau_tet["nam_co_duyen"]["den_nam"] == 2037


def test_duyen_aware_iso_qua_giao_thua_va_tet(monkeypatch: pytest.MonkeyPatch) -> None:
    _stub_render_from_birth(monkeypatch)
    _pin_now(monkeypatch, "2027-01-01T22:00")
    # 1990-12-31T20:00z -> 1991-01-01T03:00 (+07:00) vẫn là năm âm 1990
    cuoi_nam_am = asyncio.run(L.duyen_ca_nhan_endpoint(L.DuyenInput(birth="1990-12-31T20:00z", gender="nữ")))
    # 1991-02-14T20:00z -> 1991-02-15T03:00 (+07:00) mùng 1 Tết Tân Mùi -> năm âm 1991
    mung_1_tet = asyncio.run(L.duyen_ca_nhan_endpoint(L.DuyenInput(birth="1991-02-14T20:00z", gender="nữ")))

    assert cuoi_nam_am["tuoi_mu"] == 37  # 2026 - 1990 + 1
    assert mung_1_tet["tuoi_mu"] == 36   # 2026 - 1991 + 1


def test_gia_dao_dung_nam_am_va_mui_gio_me(monkeypatch: pytest.MonkeyPatch) -> None:
    _stub_render_from_birth(monkeypatch)
    _pin_now(monkeypatch, "2027-01-01T22:00")
    # Mẹ là người 1 (sinh 1990-01-15 -> năm âm 1989); người 2 nam (1992-05-10).
    res = asyncio.run(L.gia_dao(L.GiaDaoInput(
        birth1="1990-01-15T10:00", gender1="nữ", timezone1="Asia/Ho_Chi_Minh",
        birth2="1992-05-10T09:00", gender2="nam", timezone2="Asia/Tokyo",
    )))
    nsc = res["nam_sinh_con"]
    assert nsc["tu_nam"] == 2026
    assert nsc["den_nam"] == 2035
    assert nsc["nam"], "phải có ít nhất 1 năm thuận trong cửa sổ 10 năm"
    for item in nsc["nam"]:
        assert item["tuoi_mu"] == item["nam"] - 1989 + 1

    # Kiểm tra truyền đúng timezone2 khi người 2 là nữ.
    captured: list[tuple[str, str | None]] = []
    goc = fb.nam_am_lich

    def _spy(thoi_diem: str, tz: str | None = None) -> int:
        captured.append((thoi_diem, tz))
        return goc(thoi_diem, tz)

    monkeypatch.setattr(fb, "nam_am_lich", _spy)
    res2 = asyncio.run(L.gia_dao(L.GiaDaoInput(
        birth1="1990-05-10T09:00", gender1="nam", timezone1="Asia/Ho_Chi_Minh",
        birth2="1990-01-15T10:00", gender2="nữ", timezone2="Asia/Tokyo",
    )))
    assert ("1990-01-15T10:00", "Asia/Tokyo") in captured
    assert res2["nam_sinh_con"]["tu_nam"] == 2026
    assert res2["nam_sinh_con"]["nam"][0]["tuoi_mu"] == res2["nam_sinh_con"]["nam"][0]["nam"] - 1989 + 1

    # nam+nam -> chọn người 1 (mui1), nữ+nữ -> chọn người 2 (mui2)
    captured.clear()
    asyncio.run(L.gia_dao(L.GiaDaoInput(
        birth1=" 1990-01-15T10:00 ", gender1="nam", timezone1="Asia/Tokyo",
        birth2="1992-05-10T09:00", gender2="nam", timezone2="Asia/Ho_Chi_Minh",
    )))
    assert ("1990-01-15T10:00", "Asia/Tokyo") in captured

    captured.clear()
    asyncio.run(L.gia_dao(L.GiaDaoInput(
        birth1="1992-05-10T09:00", gender1="nữ", timezone1="Asia/Ho_Chi_Minh",
        birth2=" 1990-01-15T10:00 ", gender2="nữ", timezone2="America/New_York",
    )))
    assert ("1990-01-15T10:00", "America/New_York") in captured


def test_hop_hon_dung_nam_am_cho_nam_hop_cuoi(monkeypatch: pytest.MonkeyPatch) -> None:
    _stub_render_from_birth(monkeypatch)
    _pin_now(monkeypatch, "2027-01-01T22:00")
    captured: dict[str, object] = {}
    tz_calls: list[tuple[str, str | None]] = []
    goc_nam = fb.nam_am_lich

    def _spy_nam(thoi_diem: str, tz: str | None = None) -> int:
        tz_calls.append((thoi_diem, tz))
        return goc_nam(thoi_diem, tz)

    from engine.tu_vi import hop_hon as hh
    goc = hh.nam_hop_cuoi

    def _spy(ls1, by1, ls2, by2, nam_xem, n_nam=10):
        captured["args"] = (by1, by2, nam_xem, n_nam)
        return goc(ls1, by1, ls2, by2, nam_xem, n_nam)

    monkeypatch.setattr(fb, "nam_am_lich", _spy_nam)
    monkeypatch.setattr(hh, "nam_hop_cuoi", _spy)
    res = asyncio.run(L.hop_hon(L.HopHonInput(
        birth1="1990-01-15T10:00", gender1="nam", timezone1="Asia/Tokyo",
        birth2="1990-05-15T10:00", gender2="nữ", timezone2="Asia/Ho_Chi_Minh",
    )))
    assert ("1990-01-15T10:00", "Asia/Tokyo") in tz_calls
    assert ("1990-05-15T10:00", "Asia/Ho_Chi_Minh") in tz_calls
    assert captured["args"] == (1989, 1990, 2026, 10)
    assert res["nam_hop_cuoi"]["tu_nam"] == 2026
    assert res["nam_hop_cuoi"]["den_nam"] == 2035


def test_duyen_va_gia_dao_nam_am_lich_value_error_tra_422(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    import logging

    _stub_render_from_birth(monkeypatch)
    monkeypatch.setattr(fb, "nam_am_lich", lambda *_a, **_kw: (_ for _ in ()).throw(ValueError("CANARY_PII")))
    with caplog.at_level(logging.WARNING):
        with pytest.raises(HTTPException) as exc1:
            asyncio.run(L.duyen_ca_nhan_endpoint(L.DuyenInput(birth="1990-05-15T10:00", gender="nam")))
    assert exc1.value.status_code == 422
    assert "CANARY_PII" not in str(exc1.value.detail)

    with caplog.at_level(logging.WARNING):
        with pytest.raises(HTTPException) as exc2:
            asyncio.run(L.gia_dao(L.GiaDaoInput(
                birth1="1990-05-15T10:00", gender1="nam",
                birth2="1991-06-20T08:00", gender2="nữ",
            )))
    assert exc2.value.status_code == 422
    assert "CANARY_PII" not in str(exc2.value.detail)

    with caplog.at_level(logging.WARNING):
        res_hh = asyncio.run(L.hop_hon(L.HopHonInput(
            birth1="1990-05-15T10:00", gender1="nam",
            birth2="1991-06-20T08:00", gender2="nữ",
        )))
    assert res_hh["nam_hop_cuoi"] is None
    assert "CANARY_PII" not in "\n".join(r.getMessage() for r in caplog.records)


def test_khong_con_cat_4_ky_tu_hay_datetime_now_year() -> None:
    for fn in (L.hop_hon, L.duyen_ca_nhan_endpoint, L.gia_dao):
        src = inspect.getsource(fn)
        assert "[:4]" not in src
        assert ".now().year" not in src
        assert "nam_am_lich" in src
        assert "nam_am_lich_hien_tai" in src
