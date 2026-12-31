"""Kiểm thử API xuất bản PDF Tử Vi phạm vi công cộng (Đợt 178)."""
from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]


def test_tu_vi_research_and_classic_pdf_export_routes_serve_exact_bytes():
    from api.main import app

    client = TestClient(app)
    cases = [
        (
            "tu-vi-thuc-chung-tong-hop",
            ROOT / "data/published/tu-vi-thuc-chung-tong-hop-v2.0.pdf",
        ),
        (
            "tu-vi-dau-so-toan-thu-viet",
            ROOT / "data/published/tu-vi-dau-so-toan-thu-viet-v1.0.pdf",
        ),
    ]
    for book_id, pdf_path in cases:
        resp = client.get(f"/api/library/restored-books/{book_id}/export-pdf")
        assert resp.status_code == 200
        assert resp.headers["content-type"].startswith("application/pdf")
        assert resp.content == pdf_path.read_bytes()
