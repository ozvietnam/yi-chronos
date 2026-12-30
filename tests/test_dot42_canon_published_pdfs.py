"""Khóa gắn `published_pdf` & đóng gói ảnh Docker cho 2 đại tạng Tử Vi (Đợt 42).

Khắc phục lỗi xuất PDF timeout (>15 s) cho `tu-vi-dau-so-toan-thu-viet` (242 trang)
và chậm (~11,6 s) cho `dao-tang-tu-vi-dau-so` (152 trang) bằng cách phục vụ thẳng
bản PDF dựng sẵn đã khớp 100% tập chữ Hán với `content.md`.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app

ROOT = Path(__file__).resolve().parents[1]
BOOKS = (
    ("tu-vi-dau-so-toan-thu-viet", "data/published/tu-vi-dau-so-toan-thu-viet-v1.0.pdf"),
    ("dao-tang-tu-vi-dau-so", "data/published/dao-tang-tu-vi-dau-so-v1.0.pdf"),
)


def test_both_canon_manifests_and_docker_embed_published_pdfs() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    dockerignore = (ROOT / ".dockerignore").read_text(encoding="utf-8")
    for slug, rel_pdf in BOOKS:
        manifest = json.loads((ROOT / f"data/restored_books/{slug}/manifest.json").read_text(encoding="utf-8"))
        assert manifest["published_pdf"] == rel_pdf
        assert manifest["public_domain"] is True
        pdf_file = ROOT / rel_pdf
        assert pdf_file.is_file() and pdf_file.stat().st_size > 1_000_000
        assert rel_pdf in dockerfile
        assert f"!{rel_pdf}" in dockerignore


def test_export_pdf_serves_prebuilt_canon_pdfs_fast() -> None:
    client = TestClient(app)
    for slug, rel_pdf in BOOKS:
        expected_bytes = (ROOT / rel_pdf).read_bytes()
        t0 = time.monotonic()
        resp = client.get(f"/api/library/restored-books/{slug}/export-pdf")
        elapsed_ms = (time.monotonic() - t0) * 1000
        assert resp.status_code == 200
        assert resp.headers.get("content-type", "").startswith("application/pdf")
        assert resp.content == expected_bytes
        assert elapsed_ms < 2000, f"{slug} took {elapsed_ms:.1f} ms"
