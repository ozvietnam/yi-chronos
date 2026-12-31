"""Kiểm thử 3 bản vá nhỏ trong `couple_sync` & `trang_hoi_tu` (Đợt 259)."""
from __future__ import annotations

import math

import engine.bat_tu as bt_pkg
from engine.cross_paradigm.couple_sync import _pano_net
from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu

AS_OF = "2026-12-31T12:00:00"


def test_pano_net_rejects_bool_and_nonfinite() -> None:
    assert _pano_net({"panorama_hon_nhan": {"net": True}}) is None
    assert _pano_net({"panorama_hon_nhan": {"net": False}}) is None
    assert _pano_net({"panorama_hon_nhan": {"net": math.nan}}) is None
    assert _pano_net({"panorama_hon_nhan": {"net": math.inf}}) is None
    assert _pano_net({"panorama_hon_nhan": {"net": 0}}) == 0
    assert _pano_net({"panorama_hon_nhan": {"net": -2}}) == -2
    assert _pano_net({"panorama_hon_nhan": {"net": 1.5}}) == 1.5


def test_trang_hoi_tu_tie_metadata_explicit() -> None:
    tied_seen = False
    untied_seen = False
    for i in range(16):
        y = 1984 + i
        m = (i * 5) % 12 + 1
        d = (i * 7) % 27 + 1
        h = (i * 2) % 22
        out = build_trang_hoi_tu(
            birth_datetime_local=f"{y:04d}-{m:02d}-{d:02d}T{h:02d}:00:00",
            gender="nam" if i % 2 == 0 else "nữ",
            timezone="Asia/Ho_Chi_Minh",
            as_of_datetime_local=AS_OF,
        )
        ov = out["overview"]
        assert ov["concordance_denominator"] == 2
        if ov["concordance_pct"] == 50.0:
            tied_seen = True
            assert ov["concordance_tied"] is True
            assert len(ov["concordance_tied_directions"]) == 2
            assert ov["concordance_tie_note_vi"]
            assert out["paradigm_ok"] is True
        elif ov["concordance_pct"] == 100.0:
            untied_seen = True
            assert ov["concordance_tied"] is False
            assert ov["concordance_tied_directions"] == []
            assert ov["concordance_tie_note_vi"] is None
    assert tied_seen and untied_seen


def test_trang_hoi_tu_tie_3_schools_explicit() -> None:
    tie3_seen = False
    for i in range(24):
        y = 1984 + i
        m = (i * 5) % 12 + 1
        d = (i * 7) % 27 + 1
        h = (i * 2) % 22
        out = build_trang_hoi_tu(
            birth_datetime_local=f"{y:04d}-{m:02d}-{d:02d}T{h:02d}:00:00",
            gender="nam",
            timezone="Asia/Ho_Chi_Minh",
            facing_deg=180.0,
            as_of_datetime_local=AS_OF,
        )
        ov = out["overview"]
        if ov["concordance_pct"] == 33.3:
            tie3_seen = True
            assert ov["concordance_denominator"] == 3
            assert ov["concordance_tied"] is True
            assert ov["concordance_tied_directions"] == ["can_bang", "can_boi_duong", "can_tiet_giam"]
            assert ov["concordance_tie_note_vi"]
            assert out["paradigm_ok"] is True
            break
    assert tie3_seen


def test_bat_tu_missing_self_party_pct_does_not_fabricate_vote(monkeypatch) -> None:
    orig = bt_pkg.cast_bat_tu

    def _patched(*args, **kwargs):
        data = orig(*args, **kwargs)
        nh = data.get("ngu_hanh")
        if isinstance(nh, dict) and isinstance(nh.get("day_master_assessment"), dict):
            dma = dict(nh["day_master_assessment"])
            dma["ty_le_phe_minh"] = None
            if isinstance(dma.get("do_vuong"), dict):
                dma["do_vuong"] = {**dma["do_vuong"], "ty_le_phe_minh": None}
            data["ngu_hanh"] = {**nh, "day_master_assessment": dma}
        return data

    monkeypatch.setattr(bt_pkg, "cast_bat_tu", _patched)
    out = build_trang_hoi_tu(
        birth_datetime_local="1990-05-15T08:00:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
        as_of_datetime_local=AS_OF,
    )
    bt_sec = out["school_details"]["bat_tu"]
    ov = out["overview"]
    assert bt_sec["self_party_pct"] is None
    assert bt_sec["direction"] is None
    assert "bat_tu" not in ov["concordance_basis_schools"]
    assert ov["concordance_denominator"] == 1
    assert ov["concordance_tied"] is False
    assert all(dv["chu_de"] != "Nhịp năng lượng nền (Bát Tự ↔ Tử Vi)" for dv in out["divergences"])
