"""Kiểm thử hồi quy YICHRONOS-334:
1. POST /api/yi-wiki/life-overview:
   - Làm sạch trích dẫn sách bản quyền hiện đại & số trang (`Thiệu Vĩ Hoa`, `Dự đoán`, `Tám chữ Hà Lạc`, `tr. XX`).
   - Trả HTTP 422 tiếng Việt cho ngày giờ sai (2026-02-29T10:30:00, T08:00:00), không trả 200 status='error'.
2. POST /api/wiki-12-tang/simulate-route:
   - Khách không đăng nhập không nhận mảng `tier2_legacy_atoms` (không lộ `legacy-*`, `so_doi_song:*`, `Câu cũ đã ghim`).
3. GET /api/sky-now & GET /api/eclipses:
   - Chặn tọa độ ngoài biên lat ∈ [-90, 90], lon ∈ [-180, 180] bằng HTTP 422.
"""
from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app, raise_server_exceptions=False)

_BAD_RE = re.compile(
    r"Thiệu\s+Vĩ\s+Hoa|Dự\s+đoán\s+(?:theo\s+)?Tứ\s+trụ|Tám\s+chữ\s+Hà\s+Lạc|"
    r"Xuân\s+Cang|Nguyễn\s+Văn\s+Mậu|\btr\.\s*\d",
    re.IGNORECASE,
)


@pytest.mark.parametrize("gender", ["nam", "nu"])
def test_life_overview_scrubs_modern_copyright_citations(gender: str) -> None:
    r = client.post(
        "/api/yi-wiki/life-overview",
        json={"birth_iso": "1990-05-15T10:30:00", "gender": gender},
    )
    assert r.status_code == 200, r.text
    assert r.json().get("status") == "ok"
    assert not _BAD_RE.search(r.text), f"Còn rò nguồn bản quyền ở gender={gender}: {_BAD_RE.findall(r.text)}"


@pytest.mark.parametrize("bad_iso", ["2026-02-29T10:30:00", "T08:00:00", "bad"])
def test_life_overview_invalid_birth_returns_422(bad_iso: str) -> None:
    r = client.post("/api/yi-wiki/life-overview", json={"birth_iso": bad_iso, "gender": "nam"})
    assert r.status_code == 422, f"{bad_iso} -> {r.status_code}: {r.text}"
    detail = r.json().get("detail", "")
    assert isinstance(detail, str) and detail.startswith("Chưa")


def test_simulate_route_hides_tier2_legacy_atoms_from_guest() -> None:
    r = client.post("/api/wiki-12-tang/simulate-route", json={"school": "bat_tu", "facts": {}})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["tier2_legacy_atoms"] == []
    assert isinstance(body.get("tier2_legacy_count"), int)
    for tok in ("legacy-battu-", "legacy-rule-bt-", "legacy-rule-tsuh-", "so_doi_song:", "Câu cũ đã ghim"):
        assert tok not in r.text, f"Lộ {tok!r} cho khách công khai"


@pytest.mark.parametrize(
    ("url", "params"),
    [
        ("/api/sky-now", {"lat": 999, "lon": 999}),
        ("/api/sky-now", {"lat": -91, "lon": 0}),
        ("/api/sky-now", {"lat": 0, "lon": 181}),
        ("/api/eclipses", {"birth_at": "1990-05-15T10:30:00Z", "lat": 999, "lon": 999}),
        ("/api/eclipses", {"birth_at": "1990-05-15T10:30:00Z", "lat": -95, "lon": 10}),
        ("/api/eclipses", {"birth_at": "1990-05-15T10:30:00Z", "lat": 10, "lon": -185}),
    ],
)
def test_sky_now_and_eclipses_reject_out_of_range_coords(url: str, params: dict) -> None:
    r = client.get(url, params=params)
    assert r.status_code == 422, f"{url} {params} -> {r.status_code}: {r.text}"
