"""Hồi quy Đợt 342: `engine/tu_vi/holistic_verifier.py` + `POST /api/tu-vi/holistic-verify` + Cohort 100."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from engine.tu_vi.holistic_verifier import (
    compute_tu_vi_thanh_troc,
    separate_tu_vi_temperament,
    verify_holistic_tu_vi_from_birth,
)


def test_holistic_tu_vi_schema_and_anti_doan_kien() -> None:
    out = verify_holistic_tu_vi_from_birth(birth_datetime_local="1990-08-14T10:30", gender="nam")
    assert out["schema_version"] == "tu_vi_holistic_verifier_v1"
    assert out["epistemic_tier"] == "TIER_C_HERITAGE_CONSENSUS"
    assert out["pho_khi_chat"]["total_pct"] == 100
    assert len(out["tier1_plain_vi"]["temperament_axes"]) == 5
    assert sum(ax["share_pct"] for ax in out["tier1_plain_vi"]["temperament_axes"]) == 100
    assert out["gio_mat_troi_that"]["solar_hour_branch"] == "Tỵ"
    assert out["thanh_troc"]["baseline_mean"] == 0.59
    assert out["thanh_troc"]["mode"] in ("tro_luc_troi", "can_bang_dan_xen", "ma_sat_troi")
    assert set(out["tam_phuong_tu_chinh"].keys()) == {"menh", "tai_bach", "quan_loc", "thien_di"}
    # Kiểm chứng trung tính: không đoán định mệnh trong văn bản Tầng 1
    text = " ".join(out["tier1_plain_vi"]["lines"]).lower()
    for banned in ("sẽ giàu", "sẽ nghèo", "chắc chắn", "đoản thọ", "chết sớm"):
        assert banned not in text


def test_holistic_tu_vi_ascii_gender_and_invalid_gender() -> None:
    out = verify_holistic_tu_vi_from_birth(birth_datetime_local="1992-03-10T09:15", gender="nu")
    assert out["pho_khi_chat"]["total_pct"] == 100
    with pytest.raises(ValueError, match="gender"):
        verify_holistic_tu_vi_from_birth(birth_datetime_local="1992-03-10T09:15", gender="khong_ro")


def test_holistic_tu_vi_invalid_chart_raises() -> None:
    with pytest.raises(ValueError, match="menh_index"):
        compute_tu_vi_thanh_troc({"menh_index": 99, "chinh_tinh": {"Tử Vi": 0}})
    with pytest.raises(ValueError, match="chinh_tinh"):
        separate_tu_vi_temperament({"menh_index": 2, "chinh_tinh": {}})


def test_holistic_tu_vi_vo_chinh_dieu_and_counterbalance() -> None:
    la_so = {
        "menh_index": 0,
        "than_index": 4,
        "chinh_tinh": {"Tử Vi": 6},  # Mệnh 0 Vô Chính Diệu, đối cung Thiên Di 6 có Tử Vi
        "phu_tinh": {"Thiên Khôi": 0, "Tả Phù": 4},
        "sat_tinh": {"Kình Dương": 8, "Lộc Tồn": 4},
        "tu_hoa": {"Khoa": "Tử Vi", "Kỵ": "Tử Vi"},
        "do_sang": {"Tử Vi": {"level": "miếu"}},
        "tuan": [0, 1],
        "triet": [2, 3],
    }
    tt = compute_tu_vi_thanh_troc(la_so)
    assert tt["vo_chinh_dieu_menh"] is True
    assert tt["has_counterbalance"] is True
    assert tt["has_tuan_triet_menh"] is True
    assert tt["than_in_tam_phuong"] is True
    assert any("Vô Chính Diệu" in s for s in tt["signals_vi"])


def test_holistic_tu_vi_api_route_and_cohort_script() -> None:
    from api.main import app
    from scripts.tu_vi_lab.do_holistic_cohort_100 import run_cohort_measurement

    client = TestClient(app)
    r = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam"},
    )
    assert r.status_code == 200
    d = r.json()
    assert d["schema_version"] == "tu_vi_holistic_verifier_v1"
    assert d["pho_khi_chat"]["total_pct"] == 100

    r_hcm = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_longitude": 106.7},
    )
    assert r_hcm.status_code == 200
    assert r_hcm.json()["gio_mat_troi_that"]["lon_deg"] == 106.7

    r_bad_lon = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_longitude": 250.0},
    )
    assert r_bad_lon.status_code == 422

    # P1: birth_longitude vượt ranh canh giờ phải đồng bộ cả la_so lẫn gio_mat_troi_that
    r_shift = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:50", "gender": "nam", "birth_longitude": 109.3},
    )
    assert r_shift.status_code == 200
    d_shift = r_shift.json()
    assert d_shift["gio_mat_troi_that"]["solar_hour_branch"] == "Ngọ"
    assert d_shift["gio_mat_troi_that"]["shifted_hour_branch"] is True
    assert d_shift["tam_phuong_tu_chinh"]["menh"] == "Sửu"

    # P2: chặn JSON boolean cho birth_longitude (cả API lẫn hàm Python)
    r_bool = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_longitude": True},
    )
    assert r_bool.status_code == 422
    with pytest.raises(ValueError, match="boolean"):
        verify_holistic_tu_vi_from_birth(
            birth_datetime_local="1990-08-14T10:30", gender="nam", birth_longitude=True  # type: ignore[arg-type]
        )

    # P2: đồng bộ ADR-0040 (Etc/GMT-8 lịch sử VN 1968-05-01T11:10 -> 10:10+07:00, std_meridian=105.0)
    r_hist = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1968-05-01T11:10", "gender": "nam", "timezone": "Etc/GMT-8"},
    )
    assert r_hist.status_code == 200
    d_hist = r_hist.json()
    assert d_hist["gio_mat_troi_that"]["std_meridian_deg"] == 105.0
    assert d_hist["gio_mat_troi_that"]["solar_hour_branch"] == "Tỵ"

    # P3: birth_province dùng kinh độ tỉnh; bool không được khớp nhầm menh_index=1
    out_dn = verify_holistic_tu_vi_from_birth(
        birth_datetime_local="1990-08-14T10:30", gender="nam", birth_province="Đà Nẵng"
    )
    assert out_dn["gio_mat_troi_that"]["lon_deg"] == pytest.approx(108.22, abs=0.05)
    tt_bool = compute_tu_vi_thanh_troc({"menh_index": 1, "chinh_tinh": {"Tử Vi": True}})
    assert tt_bool["vo_chinh_dieu_menh"] is True
    assert tt_bool["thanh_count"] == 0

    summary = run_cohort_measurement()
    assert summary["cohort_total"] == 100
    assert summary["measured_with_recorded_hour"] == 91
    assert summary["excluded_missing_hour"] == 9
    assert summary["counterbalance_count"] > 70
