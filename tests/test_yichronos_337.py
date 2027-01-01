"""Kiểm thử hồi quy YICHRONOS-337 (2 P2 + 3 P3)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.bat_tu import extract_tu_tru
from engine.dong_y.health_monthly_view import build_monthly_health_view
from engine.dong_y.health_synthesis import build_health_synthesis
from engine.dong_y.weekly_planner import build_weekly_plan

_ROOT = Path(__file__).resolve().parents[1]
_VN_TZ = timezone(timedelta(hours=7))
_CLIENT = TestClient(app, raise_server_exceptions=False)


def test_dong_y_weekly_and_monthly_default_to_vn_clock() -> None:
    before_vn = datetime.now(_VN_TZ)
    wp = build_weekly_plan("1990-05-15T10:30:00", "Asia/Ho_Chi_Minh", gender="nam")
    r_wk = _CLIENT.post(
        "/api/dong-y/weekly-plan",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"},
    )
    r_mo = _CLIENT.post(
        "/api/dong-y/monthly-health",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"},
    )
    base = extract_tu_tru("1990-05-15T10:30:00", "Asia/Ho_Chi_Minh")
    mv_direct = build_monthly_health_view({"pillars": base["pillars"]})
    syn_direct = build_health_synthesis(
        "1990-05-15T10:30:00", "Asia/Ho_Chi_Minh", "nam"
    )
    after_vn = datetime.now(_VN_TZ)

    valid_dates = {before_vn.strftime("%Y-%m-%d"), after_vn.strftime("%Y-%m-%d")}
    valid_years = {before_vn.year, after_vn.year}

    assert wp.start_date in valid_dates
    assert r_wk.status_code == 200, r_wk.text
    assert r_wk.json()["result"]["start_date"] in valid_dates
    assert r_mo.status_code == 200, r_mo.text
    assert r_mo.json()["monthly_view"]["current_year"] in valid_years
    assert mv_direct["current_year"] in valid_years and len(mv_direct["months"]) == 12
    assert syn_direct.van_khi_year in valid_years


@pytest.mark.parametrize("bad_year", [-1, 0, 1899, 2101])
def test_dong_y_monthly_health_rejects_out_of_range_year(bad_year: int) -> None:
    r = _CLIENT.post(
        "/api/dong-y/monthly-health",
        json={
            "birth_datetime_local": "1990-05-15T10:30:00",
            "gender": "nam",
            "year": bad_year,
        },
    )
    assert r.status_code == 422, f"year={bad_year} -> {r.status_code}: {r.text}"


@pytest.mark.parametrize("missing_term", ["Thiên Mệnh", "khong_ton_tai_qa_999"])
def test_glossary_term_missing_returns_404_vietnamese(missing_term: str) -> None:
    r = _CLIENT.get(f"/api/yi-hermes/glossary/term/{missing_term}")
    assert r.status_code == 404, f"{missing_term} -> {r.status_code}: {r.text}"
    assert "Không tìm thấy" in str(r.json().get("detail", ""))


@pytest.mark.parametrize("slug", ["kien", "mong", "1", "4"])
def test_kinh_dich_que_hides_internal_file_and_routing_keys(slug: str) -> None:
    r = _CLIENT.get(f"/api/yi-wiki/kinh-dich/que/{slug}")
    assert r.status_code == 200, r.text
    body = r.json()
    assert "file" not in body
    assert "routing_keys" not in body
    assert body.get("body_markdown")


@pytest.mark.parametrize("bad_cung", ["InvalidPalace", "", "   ", "Foo"])
def test_ky_mon_cell_deep_rejects_invalid_palace(bad_cung: str) -> None:
    r = _CLIENT.post(
        "/api/ky-mon/cell-deep",
        json={
            "cung_vn": bad_cung,
            "mon_vn": "Khai",
            "tinh_vn": "Thiên Tâm",
            "than_vn": "Trị Phù",
        },
    )
    assert r.status_code == 422, f"cung_vn={bad_cung!r} -> {r.status_code}: {r.text}"
    assert "Cung không hợp lệ" in str(r.json().get("detail", ""))


def test_ky_mon_cell_deep_accepts_valid_palace_and_badges_wrap() -> None:
    r = _CLIENT.post(
        "/api/ky-mon/cell-deep",
        json={
            "cung_vn": "Khảm",
            "mon_vn": "Khai",
            "tinh_vn": "Thiên Tâm",
            "than_vn": "Trị Phù",
        },
    )
    assert r.status_code == 200, r.text
    assert r.json()["cell_deep"]["cung"] == "Khảm"

    for rel, cls in (
        ("client/webapp/src/components/ThietBanPanel.vue", ".tb-badge"),
        ("client/webapp/src/components/TamThucPanel.vue", ".tt-badge"),
    ):
        css = (_ROOT / rel).read_text(encoding="utf-8")
        idx = css.index(f"{cls} {{")
        block = css[idx : css.index("}", idx)]
        assert "max-width: 100%" in block and "white-space: normal" in block, rel
