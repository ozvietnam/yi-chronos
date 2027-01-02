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


def test_compatibility_dien_bien_2305_clears_false_da_ty() -> None:
    # 1990-03-15T23:05 (EoT ≈ -9.66 phút):
    # - Không truyền tỉnh/kinh độ: giữ 23:05 -> giờ Bính Tý -> có da_ty_dual_convention.
    # - Điện Biên (103.02°Đ): giờ mặt trời thật ≈ 22:47 -> giờ Ất Hợi -> KHÔNG còn Dạ Tý.
    out_default = bat_tu_compatibility(
        BatTuCompatibilityRequest(
            person_a_birth="1990-03-15T23:05",
            person_b_birth="1992-06-10T10:00",
        ),
        caller={"user_id": 1},
    )
    assert out_default["chart_a"]["tu_tru"]["ganzhi_raw"]["hour"] == "Bính Tý"
    assert out_default["compatibility"]["da_ty_dual_convention"]["affected_parties"] == ["A"]

    out_province = bat_tu_compatibility(
        BatTuCompatibilityRequest(
            person_a_birth="1990-03-15T23:05",
            person_b_birth="1992-06-10T10:00",
            person_a_province="Điện Biên",
        ),
        caller={"user_id": 1},
    )
    assert out_province["chart_a"]["tu_tru"]["ganzhi_raw"]["hour"] == "Ất Hợi"
    assert "da_ty_dual_convention" not in out_province["compatibility"]
    assert "da_ty_dual_convention" not in out_province["chart_a"]

    out_lon = bat_tu_compatibility(
        BatTuCompatibilityRequest(
            person_a_birth="1990-03-15T23:05",
            person_b_birth="1992-06-10T10:00",
            person_a_longitude=103.02,
        ),
        caller={"user_id": 1},
    )
    assert out_lon["chart_a"]["tu_tru"]["ganzhi_raw"] == out_province["chart_a"]["tu_tru"]["ganzhi_raw"]
    assert "da_ty_dual_convention" not in out_lon["compatibility"]


def test_compatibility_default_none_matches_explicit_none_and_longitude_zero() -> None:
    # Parity khi mặc định None vs truyền tường minh None.
    out_base = bat_tu_compatibility(
        BatTuCompatibilityRequest(
            person_a_birth="1990-03-15T10:00",
            person_b_birth="1992-06-10T14:00",
        ),
        caller={"user_id": 1},
    )
    out_none = bat_tu_compatibility(
        BatTuCompatibilityRequest(
            person_a_birth="1990-03-15T10:00",
            person_b_birth="1992-06-10T14:00",
            person_a_province=None,
            person_a_longitude=None,
            person_b_province=None,
            person_b_longitude=None,
        ),
        caller={"user_id": 1},
    )
    assert out_none["chart_a"]["tu_tru"] == out_base["chart_a"]["tu_tru"]
    assert out_none["chart_b"]["tu_tru"] == out_base["chart_b"]["tu_tru"]
    assert out_none["compatibility"] == out_base["compatibility"]

    # Kinh độ 0.0° phải được xử lý như số hợp lệ, KHÔNG bị coi là falsy/None.
    # 1990-02-12T23:05 tại Europe/London (EoT ≈ -14.59 phút): lon=None -> 23:05 (Dạ Tý), lon=0.0 -> 22:50 (Hợi).
    out_london_none = bat_tu_compatibility(
        BatTuCompatibilityRequest(
            person_a_birth="1990-02-12T23:05",
            person_b_birth="1992-06-10T10:00",
            person_a_timezone="Europe/London",
        ),
        caller={"user_id": 1},
    )
    out_london_zero = bat_tu_compatibility(
        BatTuCompatibilityRequest(
            person_a_birth="1990-02-12T23:05",
            person_b_birth="1992-06-10T10:00",
            person_a_timezone="Europe/London",
            person_a_longitude=0.0,
        ),
        caller={"user_id": 1},
    )
    assert out_london_none["chart_a"]["tu_tru"]["ganzhi_raw"]["hour"] == "Giáp Tý"
    assert out_london_none["compatibility"]["da_ty_dual_convention"]["affected_parties"] == ["A"]
    assert out_london_zero["chart_a"]["tu_tru"]["ganzhi_raw"]["hour"] == "Quý Hợi"
    assert "da_ty_dual_convention" not in out_london_zero["compatibility"]


def test_compatibility_adr0040_hcm_province_matches_bangkok_no_double_shift() -> None:
    # 1970-06-15T07:30 TP.HCM (mien="nam", lon=106.70°Đ): lùi 1 lần về 06:30+07:00, khớp 06:30 Bangkok cùng kinh độ.
    out_hcm = bat_tu_compatibility(
        BatTuCompatibilityRequest(
            person_a_birth="1970-06-15T07:30",
            person_b_birth="1970-06-15T06:30",
            person_a_timezone="Asia/Ho_Chi_Minh",
            person_a_province="TP.HCM",
            person_b_timezone="Asia/Bangkok",
            person_b_longitude=106.70,
        ),
        caller={"user_id": 1},
    )
    assert out_hcm["chart_a"]["tu_tru"]["ganzhi_raw"] == out_hcm["chart_b"]["tu_tru"]["ganzhi_raw"]
    assert out_hcm["chart_a"]["tu_tru"]["ganzhi_raw"]["hour"] == "Tân Mão"


def test_compatibility_and_ai_chat_reject_invalid_location_and_birth_zero_pii() -> None:
    import json

    from fastapi.testclient import TestClient

    from api.main import app, require_caller

    client = TestClient(app)
    app.dependency_overrides[require_caller] = lambda: {"sub": "test-bee61", "role": "user"}
    long_province = "TinhBiMat_" + ("X" * 80)
    try:
        compat_bad_raw = [
            json.dumps({
                "person_a_birth": "1990-03-15T10:00",
                "person_b_birth": "1992-06-10T10:00",
                "person_a_longitude": True,
            }),
            json.dumps({
                "person_a_birth": "1990-03-15T10:00",
                "person_b_birth": "1992-06-10T10:00",
                "person_b_longitude": False,
            }),
            '{"person_a_birth":"1990-03-15T10:00","person_b_birth":"1992-06-10T10:00","person_a_longitude":NaN}',
            '{"person_a_birth":"1990-03-15T10:00","person_b_birth":"1992-06-10T10:00","person_a_longitude":Infinity}',
            json.dumps({
                "person_a_birth": "1990-03-15T10:00",
                "person_b_birth": "1992-06-10T10:00",
                "person_a_longitude": 999.0,
            }),
            json.dumps({
                "person_a_birth": "1990-03-15T10:00",
                "person_b_birth": "1992-06-10T10:00",
                "person_a_province": long_province,
            }),
            json.dumps({
                "person_a_birth": "not-a-birth-1990-03-15",
                "person_b_birth": "1992-06-10T10:00",
            }),
            json.dumps({
                "person_a_birth": "1990-03-15T10:00",
                "person_b_birth": "1992-06-10T10:00",
                "person_a_timezone": "Bad/Zone_1990-03-15",
            }),
        ]
        for raw in compat_bad_raw:
            resp = client.post(
                "/api/bat-tu/compatibility",
                content=raw,
                headers={"Content-Type": "application/json"},
            )
            assert resp.status_code == 422, (raw, resp.status_code, resp.text)
            assert "1990-03-15" not in resp.text
            assert "1992-06-10" not in resp.text
            assert "TinhBiMat_" not in resp.text

        chat_bad_raw = [
            json.dumps({"birth_datetime_local": "1990-06-15T23:05", "question": "hoi", "birth_longitude": True}),
            '{"birth_datetime_local":"1990-06-15T23:05","question":"hoi","birth_longitude":NaN}',
            '{"birth_datetime_local":"1990-06-15T23:05","question":"hoi","birth_longitude":Infinity}',
            json.dumps({"birth_datetime_local": "1990-06-15T23:05", "question": "hoi", "birth_longitude": 999.0}),
            json.dumps({"birth_datetime_local": "1990-06-15T23:05", "question": "hoi", "birth_province": long_province}),
        ]
        for raw in chat_bad_raw:
            resp = client.post(
                "/api/bat-tu/ai-chat",
                content=raw,
                headers={"Content-Type": "application/json"},
            )
            assert resp.status_code == 422, (raw, resp.status_code, resp.text)
            assert "1990-06-15" not in resp.text
            assert "TinhBiMat_" not in resp.text
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_bat_tu_ai_chat_passes_true_solar_hour_pillar_to_chat_about_chart(monkeypatch) -> None:
    import engine.bat_tu as engine_bat_tu
    from api.main import BatTuAIChatRequest, bat_tu_ai_chat

    captured: list[dict] = []

    def fake_chat(state, question, *, history=None, luan_giai=None, provider_preferred=None):
        captured.append(state)
        return {"answer": "ok", "method_id": "mock"}

    monkeypatch.setattr(engine_bat_tu, "chat_about_chart", fake_chat)

    # 1990-06-15T23:05 (EoT ≈ -0.24 phút):
    # - Điện Biên (103.02°Đ): 22:57 -> giờ Kỷ Hợi (không Dạ Tý)
    # - Hà Nội (105.85°Đ): 23:08 -> giờ Canh Tý (có Dạ Tý)
    bat_tu_ai_chat(
        BatTuAIChatRequest(
            birth_datetime_local="1990-06-15T23:05",
            timezone="Asia/Ho_Chi_Minh",
            gender="nam",
            birth_longitude=103.02,
            question="Xem giúp trụ giờ",
        )
    )
    bat_tu_ai_chat(
        BatTuAIChatRequest(
            birth_datetime_local="1990-06-15T23:05",
            timezone="Asia/Ho_Chi_Minh",
            gender="nam",
            birth_province="Hà Nội",
            question="Xem giúp trụ giờ",
        )
    )
    assert len(captured) == 2
    assert captured[0]["tu_tru"]["ganzhi_raw"]["hour"] == "Kỷ Hợi"
    assert "da_ty_dual_convention" not in captured[0]
    assert captured[1]["tu_tru"]["ganzhi_raw"]["hour"] == "Canh Tý"
    assert "da_ty_dual_convention" in captured[1]
