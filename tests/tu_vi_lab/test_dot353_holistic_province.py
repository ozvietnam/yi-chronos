"""Hồi quy Đợt 353: truyền `birth_province` qua `POST /api/tu-vi/holistic-verify` đồng bộ lá số & Giờ Mặt Trời thật."""
from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from core.true_solar_time import province_longitude, province_mien

ROOT = Path(__file__).resolve().parents[2]


def test_all_ui_province_options_resolve_in_true_solar_time() -> None:
    src = (ROOT / "client/webapp/src/components/HolisticTuViPanel.vue").read_text(encoding="utf-8")
    m = re.search(r"const TINH_THANH_OPTIONS = \[(.*?)\]\.map", src, re.S)
    assert m is not None
    block = m.group(1)
    # Lấy value của object `{ label: '...', value: '...' }` hoặc chuỗi đơn độc
    values: list[str] = []
    for line in block.splitlines():
        obj_m = re.search(r"value:\s*'([^']+)'", line)
        if obj_m:
            values.append(obj_m.group(1))
        else:
            values.extend(re.findall(r"'([^']+)'", line))
    assert len(values) == 20
    missing = [v for v in values if province_longitude(v) is None]
    assert missing == [], f"Tỉnh không tra được kinh độ: {missing}"
    # TP.HCM (Hồ Chí Minh) phải nhận diện cả miền Nam cho đổi giờ lịch sử 1965 (ADR-0040)
    assert province_mien("Hồ Chí Minh") == "nam"


def test_holistic_verify_birth_province_shifts_chart_and_bounds() -> None:
    client = TestClient(app)

    r_hcm = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1965-05-15T10:30", "gender": "nam", "birth_province": "Hồ Chí Minh"},
    )
    assert r_hcm.status_code == 200
    assert abs(r_hcm.json()["gio_mat_troi_that"]["lon_deg"] - 106.7) < 0.05
    assert r_hcm.json()["gio_mat_troi_that"]["solar_datetime"].startswith("1965-05-15T09:")

    r_py = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:50", "gender": "nam", "birth_province": "Phú Yên"},
    )
    assert r_py.status_code == 200
    d_py = r_py.json()
    assert d_py["gio_mat_troi_that"]["lon_deg"] == 109.3
    assert d_py["gio_mat_troi_that"]["solar_hour_branch"] == "Ngọ"
    assert d_py["tam_phuong_tu_chinh"]["menh"] == "Sửu"

    r_dn = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_province": "Đà Nẵng"},
    )
    assert r_dn.status_code == 200
    assert abs(r_dn.json()["gio_mat_troi_that"]["lon_deg"] - 108.22) < 0.05

    r_unknown = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_province": "Tinh Khong Ton Tai"},
    )
    assert r_unknown.status_code == 200
    assert r_unknown.json()["gio_mat_troi_that"]["lon_deg"] == 105.85

    r_long = client.post(
        "/api/tu-vi/holistic-verify",
        json={"birth_datetime_local": "1990-08-14T10:30", "gender": "nam", "birth_province": "x" * 100},
    )
    assert r_long.status_code == 422
