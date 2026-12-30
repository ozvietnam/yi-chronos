# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 56: API `/api/bat-tu/compatibility` tự trả đối chiếu song song
`da_ty_dual_convention` khi người A hoặc B sinh 23:00–23:59 (sau chuẩn ADR-0040).
"""
from __future__ import annotations

from api.main import BatTuCompatibilityRequest, bat_tu_compatibility


def test_compatibility_adds_da_ty_note_for_23h_birth() -> None:
    req = BatTuCompatibilityRequest(
        person_a_birth="1990-03-15T23:30",
        person_b_birth="1992-06-10T10:00",
        person_a_gender="nam",
        person_b_gender="nữ",
        timezone="Asia/Ho_Chi_Minh",
    )
    out = bat_tu_compatibility(req, caller={"user_id": 1})
    dt = out["compatibility"]["da_ty_dual_convention"]
    assert dt["affected_parties"] == ["A"]
    assert "23:00–23:59" in dt["note_vi"]
    assert dt["early_zi"]["label"] in {"rất thuận", "thuận", "trung bình", "thử thách"}
    assert dt["late_zi"]["label"] in {"rất thuận", "thuận", "trung bình", "thử thách"}
    assert dt["label_changed"] == (dt["early_zi"]["label"] != dt["late_zi"]["label"])


def test_compatibility_omits_da_ty_note_for_daytime_birth() -> None:
    req = BatTuCompatibilityRequest(
        person_a_birth="1990-03-15T10:00",
        person_b_birth="1992-06-10T14:00",
        person_a_gender="nam",
        person_b_gender="nữ",
        timezone="Asia/Ho_Chi_Minh",
    )
    out = bat_tu_compatibility(req, caller={"user_id": 1})
    assert "da_ty_dual_convention" not in out["compatibility"]


def test_compatibility_da_ty_respects_adr0040_saigon_clock_shift() -> None:
    from core import doi_gio

    # 1965-05-10 23:30 theo đồng hồ UTC+8 (MUI_TAM) sau khi lùi 1h theo ADR-0040 là 22:30 (không còn giờ Dạ Tý!)
    req_shifted = BatTuCompatibilityRequest(
        person_a_birth="1965-05-10T23:30",
        person_b_birth="1968-02-12T10:00",
        person_a_timezone=doi_gio.MUI_TAM,
        person_b_timezone=doi_gio.MUI_BAY,
    )
    out_shifted = bat_tu_compatibility(req_shifted, caller={"user_id": 1})
    assert "da_ty_dual_convention" not in out_shifted["compatibility"]

    # Đối xứng: 1965-05-11 00:30 theo đồng hồ UTC+8 lùi 1h theo ADR-0040 về 1965-05-10 23:30 -> PHẢI có Dạ Tý!
    req_into_23 = BatTuCompatibilityRequest(
        person_a_birth="1965-05-11T00:30",
        person_b_birth="1968-02-12T10:00",
        person_a_timezone=doi_gio.MUI_TAM,
        person_b_timezone=doi_gio.MUI_BAY,
    )
    out_into_23 = bat_tu_compatibility(req_into_23, caller={"user_id": 1})
    assert out_into_23["compatibility"]["da_ty_dual_convention"]["affected_parties"] == ["A"]
