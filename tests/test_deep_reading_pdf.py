"""Kiểm tra xuất PDF Sổ Tay 99 xu: bảo vệ HTML XSS, 401/404 và trả bytes PDF hợp lệ."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from engine.tu_vi.deep_reading_pdf import render_deep_reading_html, render_deep_reading_pdf_bytes


def test_html_escape_chong_xss():
    doc = render_deep_reading_html(
        person_name="<script>alert(1)</script>",
        birth_info="1990-03-14 08:30",
        phe_menh={
            "khai_de": "📜 «Lời sách» (原文)\n— Toàn Thư, tr. 24\n\nLời giải **quan trọng** & <img src=x onerror=alert(2)>",
        },
    )
    assert "<script>" not in doc
    assert "<img" not in doc
    assert "&lt;script&gt;" in doc
    assert "<strong>quan trọng</strong>" in doc
    assert "«Lời sách»" in doc


def test_pdf_bytes_hop_le():
    pdf = render_deep_reading_pdf_bytes(
        person_name="Nguyễn Minh An",
        birth_info="Sinh: 1990-03-14 08:30",
        phe_menh={"khai_de": "Nội dung mẫu kiểm thử PDF."},
    )
    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 2000


def test_pdf_endpoint_401_va_404(users_db, monkeypatch):
    c = TestClient(app)
    assert c.get("/api/hermes/deep-reading/pdf?person_key=self").status_code == 401

    from api import auth
    from engine import deep_reading
    monkeypatch.setattr(auth, "require_user", lambda req: {"user_id": 1, "role": "user", "display_name": "An"})
    monkeypatch.setattr(deep_reading, "get_latest", lambda **kw: None)
    assert c.get("/api/hermes/deep-reading/pdf?person_key=self").status_code == 404

    monkeypatch.setattr(deep_reading, "get_latest", lambda **kw: {"status": "done", "phe_menh": {"khai_de": "Bài mẫu"}})
    monkeypatch.setattr(deep_reading, "_resolve", lambda **kw: (1, {"name": "An", "birth_datetime_local": "1990-03-14T08:30:00"}))
    ok = c.get("/api/hermes/deep-reading/pdf?person_key=self")
    assert ok.status_code == 200
    assert ok.headers["content-type"].startswith("application/pdf")
    assert ok.content.startswith(b"%PDF")
