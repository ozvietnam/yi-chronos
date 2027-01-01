"""Kiểm thử nối tùy chọn `bat_tu_cross` (v3-roadmap #12/#23) vào `POST /api/lien-hoa/cast` (Đợt 425)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app

_CLIENT = TestClient(app)


def test_lien_hoa_cast_backward_compatible_without_birth() -> None:
    resp = _CLIENT.post(
        "/api/lien-hoa/cast",
        json={
            "question_text": "Kiểm tra tiến độ công việc tuần tới",
            "number_right_hand": 3,
            "number_left_hand": 5,
            "gender": "nam",
        },
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert "lien_hoa_state" in body
    assert "bat_tu_cross" not in body


def test_lien_hoa_cast_attaches_bat_tu_cross_and_preserves_adr0040() -> None:
    resp = _CLIENT.post(
        "/api/lien-hoa/cast",
        json={
            "question_text": "Cân nhắc đổi lịch dự án",
            "number_right_hand": 4,
            "number_left_hand": 7,
            "gender": "nam",
            "birth_datetime_local": "1968-06-15T07:15",
            "timezone": "Etc/GMT-8",
            "cast_datetime_local": "2027-02-06T12:00:00",
        },
    )
    assert resp.status_code == 200, resp.text
    body = resp.json()
    cross = body.get("bat_tu_cross")
    assert isinstance(cross, dict)
    assert "dai_van_cross" in cross
    assert "branch_interactions" in cross
    assert "1968-06-15" not in str(cross)

    # Đối chiếu trực tiếp ADR-0040: Etc/GMT-8 (1968-06-15T07:15) phải khác Asia/Ho_Chi_Minh (cùng giờ mặt đồng hồ)
    resp_hcm = _CLIENT.post(
        "/api/lien-hoa/cast",
        json={
            "question_text": "Cân nhắc đổi lịch dự án",
            "number_right_hand": 4,
            "number_left_hand": 7,
            "gender": "nam",
            "birth_datetime_local": "1968-06-15T07:15",
            "timezone": "Asia/Ho_Chi_Minh",
            "cast_datetime_local": "2027-02-06T12:00:00",
        },
    )
    assert resp_hcm.status_code == 200, resp_hcm.text
    assert resp_hcm.json()["bat_tu_cross"] != cross


def test_lien_hoa_cast_rejects_bad_timezone_and_birth() -> None:
    r_tz = _CLIENT.post(
        "/api/lien-hoa/cast",
        json={
            "question_text": "Test múi giờ sai",
            "number_right_hand": 2,
            "number_left_hand": 3,
            "birth_datetime_local": "1990-05-15T08:00",
            "timezone": "Mars/Olympus_Mons",
        },
    )
    assert r_tz.status_code == 422

    r_dt = _CLIENT.post(
        "/api/lien-hoa/cast",
        json={
            "question_text": "Test ngày sinh sai",
            "number_right_hand": 2,
            "number_left_hand": 3,
            "birth_datetime_local": "khong-phai-ngay",
        },
    )
    assert r_dt.status_code == 422
