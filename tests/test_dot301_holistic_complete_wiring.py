"""Kiểm thử nối nốt 3 mô-đun đời thường (Nạp Âm 30, Tiết Khí 24, Địa Chi giờ sinh 12) vào `/api/bat-tu/holistic` (Đợt 301)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller


def _override_caller() -> dict[str, str]:
    return {"sub": "test-dot301", "role": "user"}


def test_holistic_endpoint_attaches_nap_am_tiet_khi_and_chi_gio_plain() -> None:
    app.dependency_overrides[require_caller] = _override_caller
    try:
        client = TestClient(app)
        resp = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1990-03-15T08:00",
                "gender": "nam",
                "timezone": "Asia/Ho_Chi_Minh",
            },
        )
        assert resp.status_code == 200, resp.text
        holistic = resp.json()["holistic"]

        # 1) Nạp Âm trụ năm 1990 (Canh Ngọ -> Lộ Bàng Thổ)
        na = holistic["nap_am_plain"]
        assert na is not None
        assert na["canonical_name"] == "Lộ Bàng Thổ"
        assert na["element"] == "thổ"
        assert na["plain_label"] and na["tuong_thien_nhien"] and na["tuong_doi_song_hien_dai"]
        assert "trích thiên tủy" in na["epistemic_note"].lower()

        # 2) Tiết khí sinh (1990-03-15 -> Kinh trập)
        tk = holistic["tiet_khi_plain"]
        assert tk is not None
        assert tk["name_vi"] == "Kinh trập"
        assert tk["tuong_thien_nhien"] and tk["tuong_doi_song_hien_dai"] and tk["nhip_sinh_hoat"]
        assert "không thay thế" in tk["medical_disclaimer_vi"].lower()

        # 3) Địa Chi giờ sinh (08:00 -> giờ Thìn 07:00–08:59)
        cg = holistic["chi_gio_plain"]
        assert cg is not None
        assert cg["branch"] == "Thìn"
        assert cg["clock_range"] == "07:00–08:59"
        assert cg["tuong_thien_nhien"] and cg["tuong_doi_song_hien_dai"] and cg["nhip_dieu_tiet"]
        assert "không thay thế" in cg["medical_disclaimer_vi"].lower()
    finally:
        app.dependency_overrides.pop(require_caller, None)
