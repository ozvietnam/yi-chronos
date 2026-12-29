# -*- coding: utf-8 -*-
"""Kiểm chứng tích hợp đợt v5: sửa _norm tỉnh có chữ Đ/đ, Song Lá Dạ Tý & Bản Đồ Hội Tụ 1 Trang."""
from __future__ import annotations

import pytest

from core.true_solar_time import _TINH_MIEN_NAM, _norm, province_longitude
from engine.cross_paradigm.ban_hoi_tu_1_trang import build_ban_hoi_tu_1_trang
from engine.tu_vi.song_la_gio_ty import dung_song_la_da_ty


@pytest.mark.parametrize(
    ("province", "expected_key", "in_south"),
    [
        ("Đà Nẵng", "da nang", True),
        ("Điện Biên", "dien bien", False),
        ("Đắk Lắk", "dak lak", True),
        ("Đắk Nông", "dak nong", True),
        ("Đồng Nai", "dong nai", True),
        ("Đồng Tháp", "dong thap", True),
    ],
)
def test_province_longitude_handles_d_stroke(province: str, expected_key: str, in_south: bool):
    assert _norm(province) == expected_key
    lon = province_longitude(province)
    assert lon is not None and 102.0 <= lon <= 110.0
    assert (expected_key in _TINH_MIEN_NAM) is in_south


def test_song_la_da_ty_leap_month_and_plain_vietnamese_labels():
    res = dung_song_la_da_ty(
        birth_datetime_local="2023-04-06T23:30:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    nhan_a = res["la_a"]["nhan"]
    nhan_b = res["la_b"]["nhan"]
    assert "dayDivide" not in nhan_a and "早子時" not in nhan_a
    assert "dayDivide" not in nhan_b and "晚子時" not in nhan_b
    # 2023-04-06 là ngày 16 tháng 2 nhuận (nửa sau -> an theo tháng 3)
    assert "an theo tháng 3" in res["la_a"]["ngay_am"]
    assert "an theo tháng 3" in res["la_b"]["ngay_am"]


def test_ban_hoi_tu_single_school_labels_are_dynamic():
    bt_only = build_ban_hoi_tu_1_trang(
        bat_tu_state={
            "tu_tru": {"day_master": {"stem": "Nhâm", "element": "thủy"}},
            "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": 48.0}},
            "dung_than": {"dung_than_element": "thổ"},
        }
    )
    assert bt_only["hanh_dong_thuc_te"][0]["can_cu_phai"].startswith("Bát Tự")
    assert "Tử Vi" not in bt_only["hanh_dong_thuc_te"][1]["can_cu_phai"]

    tv_only = build_ban_hoi_tu_1_trang(
        la_so={
            "palaces": [{}],
            "menh_index": 0,
            "menh_branch": "Tý",
            "cuc_name": "Thổ Ngũ Cục",
            "chinh_tinh": {"Thiên Tướng": 0},
            "sat_tinh": {},
        }
    )
    assert "Bát Tự" not in tv_only["hanh_dong_thuc_te"][0]["can_cu_phai"]
    assert "Tử Vi" in tv_only["hanh_dong_thuc_te"][1]["can_cu_phai"]


def test_hoi_tu_1_trang_rejects_bad_person_data_with_422(monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    import api.cross_paradigm as cp
    from api.service_auth import require_caller

    app = FastAPI()
    app.include_router(cp.router)
    app.dependency_overrides[require_caller] = lambda: {"user_id": 1}
    client = TestClient(app, raise_server_exceptions=False)

    for bad_person in (
        {"birth_datetime_local": "not-a-date", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"},
        {"birth_datetime_local": "1990-06-15T10:00:00", "gender": "invalid", "timezone": "Asia/Ho_Chi_Minh"},
        {"birth_datetime_local": "1990-06-15T10:00:00", "gender": "nam", "timezone": "Mars/Olympus"},
    ):
        monkeypatch.setattr(cp, "_person", lambda uid, pk, p=bad_person: p)
        resp = client.post("/api/cross-paradigm/hoi-tu-1-trang", json={"person_key": "self"})
        assert resp.status_code == 422, f"{bad_person} -> {resp.status_code}: {resp.text}"


def test_ban_hoi_tu_derives_mien_and_kao_khac_has_vi():
    from engine.thiet_ban.kao_khac import kao_khac_cha_me

    # Đà Nẵng (miền Nam, 1970-06-15): kiểm không lỗi khi truyền birth_province
    out = build_ban_hoi_tu_1_trang(
        birth_datetime_local="1970-06-15T07:30:00",
        gender="nam",
        timezone="Etc/GMT-8",
        birth_province="Đà Nẵng",
    )
    assert "Bát Tự" in out["schools_included"] and "Tử Vi" in out["schools_included"]

    kk = kao_khac_cha_me("Mậu", "Thìn")
    assert kk["cha"]["vi"].startswith("Cha sinh năm ")
    assert kk["me"]["vi"].startswith("Mẹ sinh năm ")
