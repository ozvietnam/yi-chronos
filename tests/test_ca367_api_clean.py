"""Khóa hồi quy Ca 366/367: sạch 'granularity' ở /api/yi-diep-sequence & link GitHub gương ở các route Nhân Tướng."""
from __future__ import annotations

from fastapi.testclient import TestClient


def test_clean_public_source_url_and_cache_intact() -> None:
    from api.nhan_tuong_routes import _clean_public_source_url, _load_book_index_cached

    assert hasattr(_load_book_index_cached, "cache_info"), "Mất @lru_cache trên _load_book_index_cached!"
    assert not hasattr(_clean_public_source_url, "cache_info")
    assert _load_book_index_cached.cache_info().maxsize >= 210

    assert _clean_public_source_url("HTTPS://GitHub.com/youngzs/xuanxue/blob/main/a.md") == ""
    assert _clean_public_source_url("https://github.com/ozvietnam/yi-chronos/blob/main/a.md") == ""
    assert _clean_public_source_url("https://zh.wikisource.org/wiki/test") == "https://zh.wikisource.org/wiki/test"
    assert _clean_public_source_url("https://archive.org/details/test") == "https://archive.org/details/test"
    assert _clean_public_source_url({"bad": 1}) == "{'bad': 1}"


def test_diep_sequence_and_nhan_tuong_routes_clean() -> None:
    from api.main import app

    client = TestClient(app)

    r_diep = client.get("/api/yi-diep-sequence")
    assert r_diep.status_code == 200
    src_ref = r_diep.json()["source_ref"]
    assert "granularity" not in src_ref
    assert "(mở rộng bậc diệp)" in src_ref

    for scope in ("core", "all"):
        r_s12 = client.get(f"/api/nhan-tuong/sach-12-tang?scope={scope}&limit=40")
        assert r_s12.status_code == 200, scope
        monos = r_s12.json().get("monographs") or []
        bad_m = [
            m.get("primary_source_url")
            for m in monos
            if "github.com/youngzs/xuanxue" in str(m.get("primary_source_url") or "").lower()
            or "github.com/ozvietnam/yi-chronos" in str(m.get("primary_source_url") or "").lower()
        ]
        assert bad_m == [], (scope, bad_m[:3])

    r_ml = client.get("/api/nhan-tuong/muc-luc-14-sach")
    assert r_ml.status_code == 200
    chapters = r_ml.json()["chapters"]
    assert len(chapters) > 500
    bad_urls = [
        ch["primary_source_url"]
        for ch in chapters
        if "github.com/youngzs/xuanxue" in str(ch.get("primary_source_url") or "").lower()
        or "github.com/ozvietnam/yi-chronos" in str(ch.get("primary_source_url") or "").lower()
    ]
    assert bad_urls == [], f"Còn rò URL gương GitHub: {bad_urls[:3]}"
    # Giữ nguyên liên kết gốc hợp lệ (wikisource / archive.org)
    assert any("wikisource.org" in str(ch.get("primary_source_url") or "") for ch in chapters)
    assert any("archive.org" in str(ch.get("primary_source_url") or "") for ch in chapters)
