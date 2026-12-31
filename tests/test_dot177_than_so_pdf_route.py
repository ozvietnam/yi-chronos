"""Kiểm thử API xuất bản Tổng tập Thần Số Học Thực Chứng v1.0 (Đợt 177)."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


def test_than_so_research_pdf_export_route_serves_exact_bytes():
    from api.main import app

    client = TestClient(app)
    resp = client.get("/api/library/restored-books/than-so-thuc-chung-tong-hop/export-pdf")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/pdf")
    assert (
        resp.content
        == (ROOT / "data/published/than-so-thuc-chung-tong-hop-v1.0.pdf").read_bytes()
    )
