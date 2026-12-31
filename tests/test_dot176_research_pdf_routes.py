"""Kiểm thử API xuất bản 2 Tổng tập PDF mới (`phong-thuy` & `thiet-ban-ky-mon`, Đợt 176)."""
from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    ("book_id", "pdf_name"),
    [
        ("phong-thuy-thuc-chung-tong-hop", "phong-thuy-thuc-chung-tong-hop-v1.0.pdf"),
        ("thiet-ban-ky-mon-thuc-chung-tong-hop", "thiet-ban-ky-mon-thuc-chung-tong-hop-v1.0.pdf"),
    ],
)
def test_research_pdf_export_route_serves_exact_bytes(book_id: str, pdf_name: str):
    from api.main import app

    client = TestClient(app)
    resp = client.get(f"/api/library/restored-books/{book_id}/export-pdf")
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("application/pdf")
    assert resp.content == (ROOT / "data/published" / pdf_name).read_bytes()
