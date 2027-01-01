"""Kiểm thử Đợt 275 (decisions/0052): endpoint công khai GET /api/tu-vi/dinh-ly-goc trả đủ 6 định lý gốc chuẩn Khuôn 5 Tầng."""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.tu_vi_routes import router
from engine.tinh_hoa.dinh_ly_goc import KHUON_5_TANG


def test_get_dinh_ly_goc_endpoint_public_va_du_6_muc() -> None:
    app = FastAPI()
    app.include_router(router)
    client = TestClient(app)

    r = client.get("/api/tu-vi/dinh-ly-goc")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["khuon_5_tang"] == list(KHUON_5_TANG)
    ds = body["dinh_ly"]
    assert len(ds) == 6
    assert {x["id"] for x in ds} == {
        "khoi_viet_ky",
        "loc_kinh_da",
        "tu_hoa_tong_khong",
        "tuan_triet",
        "tu_phu_sat_pha",
        "thuy_hoa_ky_te",
    }
    for item in ds:
        assert item["ten"] and item["tom_tat_doi_thuong"]
        for tang in KHUON_5_TANG:
            assert isinstance(item[tang], str) and len(item[tang]) >= 30
