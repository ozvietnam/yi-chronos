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

    # Tôn trọng tu_hoa_phai (tái hiện trường hợp mặc định vs thien_luong khác hẳn) & chặn mã phái sai -> 422
    base_payload = {
        "birth_datetime_local": "1990-05-15T06:30",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nam",
    }
    r_def = client.post("/api/tu-vi/cap-truc", json=base_payload)
    r_tl = client.post("/api/tu-vi/cap-truc", json={**base_payload, "tu_hoa_phai": "thien_luong"})
    assert r_def.status_code == 200 and r_tl.status_code == 200
    assert r_def.json()["cap_truc"][2]["tang_2"]["vi_sao"] != r_tl.json()["cap_truc"][2]["tang_2"]["vi_sao"]
    assert "Hóa Kỵ" in r_tl.json()["cap_truc"][2]["tang_2"]["vi_sao"]

    bad_phai = client.post("/api/tu-vi/cap-truc", json={**base_payload, "tu_hoa_phai": "phai_khong_ton_tai"})
    assert bad_phai.status_code == 422

    # person_key khi chưa đăng nhập bị chặn 401
    r_unauth = client.post("/api/tu-vi/cap-truc", json={"person_key": "self"})
    assert r_unauth.status_code == 401
