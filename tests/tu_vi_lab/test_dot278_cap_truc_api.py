"""Kiểm thử Đợt 278 (`decisions/0053`, `0054`): endpoint POST /api/tu-vi/cap-truc trên api.main:app thật."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from engine.hermes_guard import DISCLAIMER


def test_post_cap_truc_tren_app_that_va_chan_ngay_sai() -> None:
    client = TestClient(app)

    # Tọa độ ẩn danh (không dùng hồ sơ cá nhân thật)
    r = client.post(
        "/api/tu-vi/cap-truc",
        json={
            "birth_datetime_local": "1990-05-15T10:30",
            "timezone": "Asia/Ho_Chi_Minh",
            "gender": "nam",
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["disclaimer"] == DISCLAIMER
    assert body["hinh_tuong_chu_dao"] is not None
    assert len(body["cap_truc"]) == 4
    assert [x["id"] for x in body["cap_truc"]] == [
        "menh_than_chu",
        "tai_phuc",
        "menh_cong_su",
        "quan_phu_the",
    ]
    for truc in body["cap_truc"]:
        assert truc["tang_1"]["hinh_tuong"]["tuong_hien_dai_thuan"]
        assert truc["tang_1"]["khe_tinh_thuc"]
        assert truc["tang_2"]["vi_sao"]

    bad = client.post(
        "/api/tu-vi/cap-truc",
        json={"birth_datetime_local": "khong-phai-ngay", "gender": "nam"},
    )
    assert bad.status_code == 422
