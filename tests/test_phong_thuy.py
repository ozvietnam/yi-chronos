"""Kiểm thử Phong Thủy Dương Trạch · Trạch Nhật · APIRouter độc lập (`0` pytest.skip)."""
from __future__ import annotations

from datetime import date

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.phong_thuy_routes import router
from engine.phong_thuy import (
    analyze_building_physics,
    analyze_duong_trach,
    analyze_trach_nhat_day,
    count_all_3x3_magic_squares,
    evaluate_bat_trach,
    la_ban_lookup,
    nien_tinh_center,
    nguyet_tinh_center,
    phi_tinh_chart,
    scan_trach_nhat_range,
    van_of_year,
    verify_lo_shu_properties,
    verify_z2_cubed_group,
)


def test_lo_shu_d4_uniqueness_and_phi_tinh_anchors():
    props = verify_lo_shu_properties()
    assert props["all_equal_15"] is True
    assert props["determinant"] == 360
    assert count_all_3x3_magic_squares() == 8
    assert van_of_year(2024) == 9 and van_of_year(2026) == 9 and van_of_year(2043) == 9
    assert nien_tinh_center(2024) == 3
    assert nien_tinh_center(2025) == 2
    assert nien_tinh_center(2026) == 1
    assert nien_tinh_center(2027) == 9
    # Năm Ngọ (2026) tháng Dần (1) khởi 8 Bạch, tháng Mão (2) là 7 Xích
    assert nguyet_tinh_center(2026, 1) == 8
    assert nguyet_tinh_center(2026, 2) == 7
    try:
        nguyet_tinh_center(2026, 0)
        raise AssertionError("phải chặn 0")
    except ValueError:
        pass
    try:
        nguyet_tinh_center(2026, 13)
        raise AssertionError("phải chặn 13")
    except ValueError:
        pass
    chart = phi_tinh_chart(2026, 1)
    assert len(chart["cells"]) == 9


def test_la_ban_24_son_and_khong_vong_boundaries():
    n = la_ban_lookup(0.0)
    assert n["son"] == "Tý" and n["quai"] == "Khảm" and n["toa"]["son"] == "Ngọ"
    assert n["boundary_status"] == "chinh_huong"
    kv = la_ban_lookup(22.5)
    assert kv["boundary_status"] == "dai_khong_vong"
    kh = la_ban_lookup(6.0)
    assert kh["boundary_status"] == "kiem_huong"


def test_bat_trach_z2_cubed_group_and_evaluation():
    grp = verify_z2_cubed_group()
    assert grp["pairs_checked"] == 64
    assert grp["symmetry_errors"] == 0
    assert grp["all_quai_have_4_cat_4_hung"] is True
    ev = evaluate_bat_trach(1990, "nam", 180.0)
    assert ev["cung_phi"]["quai"] == "Khảm"
    assert ev["facing_quai"] == "Ly"
    assert ev["du_nien"]["ten"] == "Diên Niên" and ev["du_nien"]["nhom"] == "cat"


def test_building_physics_hanoi_south_vs_west():
    se = analyze_building_physics(135.0, lat_deg=21.03)
    s = analyze_building_physics(180.0, lat_deg=21.03)
    w = analyze_building_physics(270.0, lat_deg=21.03)
    assert se["metrics"]["climate_score"] > w["metrics"]["climate_score"]
    assert s["metrics"]["climate_score"] > w["metrics"]["climate_score"]
    assert w["metrics"]["afternoon_heat_risk"] > 80.0
    # Đông chí Hà Nội ~45.5°, Hạ chí ~87.6°
    assert 44.5 <= s["solar_cardinal_points"][3]["altitude_deg"] <= 46.5
    assert 86.5 <= s["solar_cardinal_points"][1]["altitude_deg"] <= 88.5


def test_trach_nhat_cross_verified_anchors_and_solar_terms():
    # Kiểm chứng chéo 2 nguồn lịch cho Nhị Thập Bát Tú + Can Chi ngày + Lập Xuân
    d_tet = analyze_trach_nhat_day("2024-02-10")
    assert d_tet["lunar"]["label"] == "01/01"
    assert d_tet["can_chi"]["day"] == "Giáp Thìn"
    assert d_tet["nhi_thap_bat_tu"]["ten"] == "Đê"
    assert d_tet["nhi_thap_bat_tu"]["ten_day_du"] == "Đê Thổ Lạc"
    assert d_tet["tiet_khi"]["latest"] == "Lập Xuân"
    assert d_tet["tiet_khi"]["solar_month_index"] == 1

    # Ngày giao tiết Lập Xuân 2024-02-04: thống nhất core.chronos (trọn ngày tháng Dần, trực Thành)
    d_lx = analyze_trach_nhat_day("2024-02-04")
    assert d_lx["tiet_khi"]["month_branch"] == "Dần"
    assert d_lx["tiet_khi"]["latest"] == "Lập Xuân"
    assert d_lx["truc"]["ten"] == "Thành"

    d_2026 = analyze_trach_nhat_day("2026-01-01", birth_year=1988)
    assert d_2026["can_chi"]["day"] == "Ất Hợi"
    assert d_2026["nhi_thap_bat_tu"]["ten"] == "Tỉnh"
    assert d_2026["tiet_khi"]["latest"] == "Đông Chí"
    assert d_2026["tiet_khi"]["month_start_tiet"] == "Đại Tuyết"
    assert d_2026["owner_compatibility"]["loai"] == "binh_hoa"

    d_after_dong_chi = analyze_trach_nhat_day("2026-12-29")
    assert d_after_dong_chi["tiet_khi"]["latest"] == "Đông Chí"
    assert d_after_dong_chi["tiet_khi"]["month_start_tiet"] == "Đại Tuyết"

    d_tam_nuong = analyze_trach_nhat_day("2024-02-12")  # mùng 3 Tết Giáp Thìn
    assert "Tam Nương" in d_tam_nuong["flags_ky"]

    rng = scan_trach_nhat_range(date(2026, 2, 1), 30)
    assert rng["days"] == 30
    assert 0.4 <= rng["hoang_dao_rate"] <= 0.6


def test_standalone_api_router_endpoints():
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    assert client.get("/api/phong-thuy/paradigm").status_code == 200
    r_lb = client.get("/api/phong-thuy/la-ban?deg=180")
    assert r_lb.status_code == 200 and r_lb.json()["son"] == "Ngọ"
    r_pt = client.get("/api/phong-thuy/phi-tinh?year=2026&solar_month=1")
    assert r_pt.status_code == 200 and r_pt.json()["year_center_star"] == 1
    r_dt = client.post(
        "/api/phong-thuy/duong-trach",
        json={"facing_deg": 180.0, "birth_year": 1990, "gender": "nam", "survey_year": 2026},
    )
    assert r_dt.status_code == 200 and r_dt.json()["bat_trach"]["du_nien"]["ten"] == "Diên Niên"
    r_tn = client.get("/api/phong-thuy/trach-nhat?start_date=2026-12-29&days=14&birth_year=1988")
    assert r_tn.status_code == 200 and len(r_tn.json()["items"]) == 14
    # Kiểm biên không hợp lệ
    assert client.post("/api/phong-thuy/duong-trach", json={"facing_deg": 180.0, "trung_cung_mode": "sai"}).status_code == 422
    assert client.post("/api/phong-thuy/duong-trach", json={"facing_deg": 180.0, "birth_year": None}).status_code == 422
    assert client.post("/api/phong-thuy/duong-trach", json={"facing_deg": 180.0, "timezone": "Invalid/Zone"}).status_code == 422
    assert client.post("/api/phong-thuy/duong-trach", json={"facing_deg": 180.0, "gender": "invalid"}).status_code == 422
    assert client.get("/api/phong-thuy/trach-nhat?start_date=khong-phai-ngay").status_code == 422
    assert client.get("/api/phong-thuy/trach-nhat?start_date=2026-12-29xyz").status_code == 422
    assert client.get("/api/phong-thuy/trach-nhat?start_date=2026-12-29&timezone=Invalid/Zone").status_code == 422
    assert client.get("/api/phong-thuy/trach-nhat?days=5").status_code == 200
    # Kiểm ADR-0040 qua birth_datetime_local 1970 (lùi giờ VN)
    r_1970 = client.post(
        "/api/phong-thuy/duong-trach",
        json={"facing_deg": 135.0, "birth_datetime_local": "1970-02-04T06:00:00", "timezone": "Etc/GMT-8", "gender": "nam"},
    )
    assert r_1970.status_code == 200
    assert analyze_duong_trach(180.0)["la_ban"]["son"] == "Ngọ"
