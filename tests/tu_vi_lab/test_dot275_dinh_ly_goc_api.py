"""Kiểm thử Đợt 275 (decisions/0052): endpoint công khai GET /api/tu-vi/dinh-ly-goc trên api.main:app thật và đường dẫn embedded_data/tu_vi/."""
from __future__ import annotations

import shutil

from fastapi.testclient import TestClient

from api.main import app
from engine.tinh_hoa.dinh_ly_goc import KHUON_5_TANG, TEN_TEP
from engine.tu_vi import _data_path as dp


def test_get_dinh_ly_goc_tren_app_that_va_du_6_muc() -> None:
    client = TestClient(app)

    r = client.get("/api/tu-vi/dinh-ly-goc")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["khuon_5_tang"] == list(KHUON_5_TANG)
    ds = body["dinh_ly"]
    assert len(ds) >= 128
    assert {
        "khoi_viet_ky",
        "loc_kinh_da",
        "tu_hoa_tong_khong",
        "tuan_triet",
        "tu_phu_sat_pha",
        "thuy_hoa_ky_te",
    }.issubset({x["id"] for x in ds})
    for item in ds:
        assert item["ten"] and item["tom_tat_doi_thuong"]
        for tang in KHUON_5_TANG:
            assert isinstance(item[tang], str) and len(item[tang]) >= 30


def test_get_dinh_ly_goc_chay_duoc_khi_chi_co_embedded_data(tmp_path, monkeypatch) -> None:
    src = dp.PROJECT_ROOT / "data" / "tu_vi" / TEN_TEP
    emb = tmp_path / "embedded_data" / "tu_vi"
    emb.mkdir(parents=True)
    shutil.copy2(src, emb / TEN_TEP)
    # Không tạo thư mục data/tu_vi/ trong tmp_path — mô phỏng Docker prod bị mount đè
    monkeypatch.setattr(dp, "PROJECT_ROOT", tmp_path)

    client = TestClient(app)
    r = client.get("/api/tu-vi/dinh-ly-goc")
    assert r.status_code == 200
    assert len(r.json()["dinh_ly"]) >= 128
