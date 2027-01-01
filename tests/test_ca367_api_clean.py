"""Khóa hồi quy Ca 366/367: sạch 'granularity' ở /api/yi-diep-sequence & link GitHub gương ở /api/nhan-tuong/muc-luc-14-sach."""
from __future__ import annotations

from fastapi.testclient import TestClient


def test_diep_sequence_and_muc_luc_14_sach_clean() -> None:
    from api.main import app

    client = TestClient(app)

    r_diep = client.get("/api/yi-diep-sequence")
    assert r_diep.status_code == 200
    src_ref = r_diep.json()["source_ref"]
    assert "granularity" not in src_ref
    assert "(mở rộng bậc diệp)" in src_ref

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
