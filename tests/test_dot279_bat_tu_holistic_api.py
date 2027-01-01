"""Kiểm thử Đợt 279: sửa P3 `holistic_verifier.py` + `resolve_longitude` + API `/api/bat-tu/holistic`."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from core.true_solar_time import resolve_longitude
from engine.bat_tu.holistic_verifier import std_meridian_for_tz, verify_holistic_bat_tu


_SAMPLE_PILLARS = {
    "year": {"stem": "Canh", "branch": "Ngọ"},
    "month": {"stem": "Kỷ", "branch": "Mão"},
    "day": {"stem": "Kỷ", "branch": "Mão"},
    "hour": {"stem": "Mậu", "branch": "Thìn"},
}


def test_std_meridian_for_tz_adr0040() -> None:
    assert std_meridian_for_tz("Etc/GMT-8") == 120.0
    assert std_meridian_for_tz("Etc/GMT-7") == 105.0
    assert std_meridian_for_tz("Asia/Ho_Chi_Minh") == 105.0
    assert std_meridian_for_tz("Asia/Saigon") == 105.0
    assert std_meridian_for_tz("Asia/Tokyo") == 135.0
    assert std_meridian_for_tz("Unknown/Invalid_Zone") == 105.0


def test_tier1_has_no_typo_or_tang_can_jargon() -> None:
    res = verify_holistic_bat_tu(
        _SAMPLE_PILLARS,
        birth_datetime_local="1990-03-15T08:20:00",
        timezone="Etc/GMT-8",
        lon_deg=120.0,
    )
    tier1_text = " ".join(res["tier1_plain_vi"]["lines"]) + " " + res["pho_tai_nang"]["note_vi"]
    assert "đủ ý" not in tier1_text
    assert "tàng can" not in tier1_text.lower()
    assert res["gio_mat_troi_that"]["lon_deg"] == 120.0
    assert res["pho_tai_nang"]["sum_pct"] == 100.0


def test_resolve_longitude_guards_bool_nan_inf_overflow() -> None:
    assert resolve_longitude(birth_longitude=True) is None
    assert resolve_longitude(birth_longitude=False) is None
    assert resolve_longitude(birth_longitude=float("nan")) is None
    assert resolve_longitude(birth_longitude=float("inf")) is None
    assert resolve_longitude(birth_longitude=10**400) is None
    assert resolve_longitude(birth_longitude=108.22) == 108.22
    assert resolve_longitude(birth_province="Đà Nẵng") == 108.22
    assert resolve_longitude(birth_longitude=181.0) is None


def test_api_bat_tu_holistic_contract_and_guards(monkeypatch: pytest.MonkeyPatch) -> None:
    import api.main as main_mod
    from api.service_auth import require_caller

    main_mod.app.dependency_overrides[require_caller] = lambda: {"sub": "test"}
    try:
        client = TestClient(main_mod.app)
        resp = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1990-03-15T08:20",
                "timezone": "Asia/Ho_Chi_Minh",
                "gender": "nữ",
                "birth_province": "Đà Nẵng",
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["longitude_source"] == "province"
        assert body["std_meridian_deg"] == 105.0
        h = body["holistic"]
        assert h["schema_version"] == "holistic_verifier_v1"
        assert h["pho_tai_nang"]["sum_pct"] == 100.0
        assert "tier1_plain_vi" in h and "tier3_classical" in h
        assert "tàng can" not in " ".join(h["tier1_plain_vi"]["lines"]).lower()
        ht = h.get("hinh_tuong_mua") or {}
        assert ht.get("title_vi")
        assert ht.get("tuong_doi_song_hien_dai")
        assert ht.get("co_che_can_bang_vi")
        cn = h.get("cau_noi_ba_mon") or {}
        assert cn.get("chu_dich", {}).get("full_name_vi")
        assert cn.get("dong_y_nhip_song", {}).get("medical_guard_vi")
        assert cn.get("tong_hop_vong_3_vi")

        # ISO có hậu tố Z với Etc/GMT-8 ngoài 1943–1975 giữ đúng UTC+8 / 120°E
        resp_g8_z = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1990-03-15T00:20Z",
                "timezone": "Etc/GMT-8",
                "gender": "nữ",
                "birth_longitude": 120.0,
            },
        )
        assert resp_g8_z.status_code == 200
        assert resp_g8_z.json()["std_meridian_deg"] == 120.0
        assert resp_g8_z.json()["holistic"]["gio_mat_troi_that"]["clock_datetime"].startswith("1990-03-15T08:20")

        # Ngoài VN (Asia/Tokyo) lấy kinh tuyến chuẩn 135°E
        resp_jp = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1995-07-04T10:15",
                "timezone": "Asia/Tokyo",
                "gender": "nam",
                "birth_longitude": 139.69,
            },
        )
        assert resp_jp.status_code == 200
        assert resp_jp.json()["longitude_source"] == "explicit"
        assert resp_jp.json()["std_meridian_deg"] == 135.0

        # Etc/GMT-8 ngoài giai đoạn 1943–1975 phải giữ kinh tuyến 120°E (không lệch +60 phút!)
        resp_g8_1990 = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1990-03-15T08:20",
                "timezone": "Etc/GMT-8",
                "gender": "nữ",
                "birth_longitude": 120.0,
            },
        )
        assert resp_g8_1990.status_code == 200
        b90 = resp_g8_1990.json()
        assert b90["std_meridian_deg"] == 120.0
        assert b90["effective_timezone"] == "Etc/GMT-8"
        assert b90["holistic"]["gio_mat_troi_that"]["longitude_offset_min"] == 0.0
        assert b90["holistic"]["gio_mat_troi_that"]["shifted_hour_branch"] is False

        # Etc/GMT-8 TRONG giai đoạn 1943–1975 (1968): quy về UTC+7, std_meridian=105.0, không lùi 2 lần
        resp_g8_1968 = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1968-06-15T08:00",
                "timezone": "Etc/GMT-8",
                "gender": "nam",
                "birth_longitude": 106.7,
            },
        )
        assert resp_g8_1968.status_code == 200
        b68 = resp_g8_1968.json()
        assert b68["std_meridian_deg"] == 105.0
        assert b68["holistic"]["gio_mat_troi_that"]["solar_datetime"].startswith("1968-06-15T07:0")

        # ISO có hậu tố Z phải quy đổi sang múi giờ yêu cầu trước khi tính
        resp_z = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1995-07-04T01:15Z",
                "timezone": "Asia/Tokyo",
                "gender": "nam",
                "birth_longitude": 135.0,
            },
        )
        assert resp_z.status_code == 200
        assert resp_z.json()["holistic"]["gio_mat_troi_that"]["clock_datetime"].startswith("1995-07-04T10:15")

        # Thiếu tọa độ/tỉnh: chỉ VN mới rơi về 105.85°E (default_hanoi); múi giờ khác neo std_meridian (Đợt 389)
        resp_vn_def = client.post(
            "/api/bat-tu/holistic",
            json={"birth_datetime_local": "1995-07-04T10:15", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"},
        )
        assert resp_vn_def.status_code == 200
        assert resp_vn_def.json()["longitude_source"] == "default_hanoi"
        assert resp_vn_def.json()["holistic"]["gio_mat_troi_that"]["lon_deg"] == 105.85

        for dt_s, tz_s, exp_m in (
            ("1995-07-04T10:15", "Asia/Bangkok", 105.0),
            ("1995-07-04T10:15", "Asia/Tokyo", 135.0),
            ("1995-01-15T10:15", "America/New_York", -75.0),
            ("1995-07-04T10:15", "UTC", 0.0),
            ("2020-01-15T10:00", "Pacific/Auckland", -165.0),
        ):
            r_def = client.post(
                "/api/bat-tu/holistic",
                json={"birth_datetime_local": dt_s, "timezone": tz_s, "gender": "nam"},
            )
            assert r_def.status_code == 200, (tz_s, r_def.text)
            body_def = r_def.json()
            assert body_def["longitude_source"] == "default_tz_meridian", tz_s
            assert body_def["std_meridian_deg"] == exp_m, (tz_s, body_def["std_meridian_deg"])
            gm = body_def["holistic"]["gio_mat_troi_that"]
            assert gm["lon_deg"] == exp_m, (tz_s, gm["lon_deg"])
            assert gm["longitude_offset_min"] == 0.0, (tz_s, gm["longitude_offset_min"])

        # Etc/GMT-8 lịch sử 1970 (không rõ tỉnh/tọa độ) neo std_meridian 105.0°E, khớp Asia/Bangkok sau khi lùi 1h
        r_g8_70 = client.post(
            "/api/bat-tu/holistic",
            json={"birth_datetime_local": "1970-06-15T07:30:00", "timezone": "Etc/GMT-8", "gender": "nam"},
        )
        r_bkk_70 = client.post(
            "/api/bat-tu/holistic",
            json={"birth_datetime_local": "1970-06-15T06:30:00", "timezone": "Asia/Bangkok", "gender": "nam"},
        )
        assert r_g8_70.status_code == 200 and r_bkk_70.status_code == 200
        assert r_g8_70.json()["longitude_source"] == "default_tz_meridian"
        assert r_g8_70.json()["holistic"]["gio_mat_troi_that"]["lon_deg"] == 105.0
        assert r_g8_70.json()["holistic"]["gio_mat_troi_that"] == r_bkk_70.json()["holistic"]["gio_mat_troi_that"]

        # Các trường hợp đầu vào sai phải trả 422 (gồm bool JSON và chuỗi chỉ có ngày)
        assert (
            client.post(
                "/api/bat-tu/holistic",
                json={"birth_datetime_local": "1990-03-15T08:20", "birth_longitude": True},
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/bat-tu/holistic",
                json={"birth_datetime_local": "1990-03-15", "gender": "nam"},
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/bat-tu/holistic",
                json={"birth_datetime_local": "bad-date", "gender": "nam"},
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/bat-tu/holistic",
                json={"birth_datetime_local": "1990-03-15T08:20", "birth_longitude": 200.0},
            ).status_code
            == 422
        )
        assert (
            client.post(
                "/api/bat-tu/holistic",
                json={"birth_datetime_local": "1990-03-15T08:20", "timezone": "Not/AZone"},
            ).status_code
            == 422
        )
    finally:
        main_mod.app.dependency_overrides.pop(require_caller, None)
