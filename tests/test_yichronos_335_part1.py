"""Kiểm thử hồi quy YICHRONOS-335 (Lô 1: P1 Đông Y, Hoàng Cực năm âm, Xông đất, limit=-5)."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_dong_y_paradigm_clean_copyright_and_medical_disclaimer() -> None:
    r = client.get("/api/dong-y/paradigm")
    assert r.status_code == 200, r.text
    text = r.text
    for bad in (
        "Lý Ngọc Sơn",
        "Lý Kiện Dân",
        "Chữa bệnh theo Chu Dịch",
        "trich_dong",
        "nang_cao_Q7",
        "(Q6)",
        "(Q7)",
        "(Q8)",
        "(Q9)",
        "(Q10)",
        "(Q11)",
        "(Q12)",
        "(DEFAULT)",
        "case 69",
        "20 phút khỏi",
        "mấy phút hết ngứa",
        "1 ngày khỏi",
        "bỏ kính",
        "dòng 3100",
    ):
        assert bad not in text, f"dong-y/paradigm còn rò {bad!r}"
    assert "mien_tru_y_khoa" in r.json()


def test_hoang_cuc_nam_que_rejects_negative_year_and_clean_he() -> None:
    r_bad = client.get("/api/hoang-cuc/nam-que", params={"year": -5})
    assert r_bad.status_code == 422, r_bad.text
    r_zero = client.get("/api/hoang-cuc/nam-que", params={"year": 0})
    assert r_zero.status_code == 422, r_zero.text
    r_ok = client.get("/api/hoang-cuc/nam-que", params={"year": 2026})
    assert r_ok.status_code == 200, r_ok.text
    he = r_ok.json()["nam_que"].get("he", "")
    assert "nested" not in he and "经世" not in he


def test_xong_dat_strips_internal_epistemic_and_license_keys() -> None:
    r = client.get("/api/phong-thuy/xong-dat", params={"host_year": 1990})
    assert r.status_code == 200, r.text
    assert "epistemic_tier" not in r.text
    assert "license_scope" not in r.text
    assert "TIER_C_HERITAGE_CONSENSUS" not in r.text
    assert "PUBLIC-DOMAIN" not in r.text


@pytest.mark.parametrize(
    ("url", "params"),
    [
        ("/api/wiki-12-tang/kinh-truyen-160", {"limit": -5}),
        ("/api/wiki-12-tang/kinh-truyen-160", {"offset": -1}),
        ("/api/wiki-12-tang/thuyet-van-540", {"limit": -5}),
        ("/api/wiki-12-tang/thuyet-van-540", {"offset": -1}),
        ("/api/yi-hermes/glossary/search", {"q": "can", "limit": -5}),
    ],
)
def test_limit_negative_returns_422(url: str, params: dict) -> None:
    r = client.get(url, params=params)
    assert r.status_code == 422, f"{url} {params} -> {r.status_code}: {r.text}"


def test_dong_y_full_metadata_clean_copyright() -> None:
    r = client.post(
        "/api/dong-y/full",
        json={
            "birth_datetime_local": "1990-05-15T10:30:00",
            "gender": "nam",
            "chan_thuong": "đau đầu",
        },
    )
    assert r.status_code == 200, r.text
    body = r.json()
    meta_txt = f"{body.get('iron_rule_note', '')} {body.get('sources', [])}"
    for bad in ("Lý Ngọc Sơn", "Lý Kiện Dân", "Chữa bệnh theo Chu Dịch"):
        assert bad not in meta_txt, f"dong-y/full còn rò {bad!r}"
