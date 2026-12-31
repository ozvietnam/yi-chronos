# -*- coding: utf-8 -*-
"""Kiểm tra tiêu đề cache HTTP cho các danh mục tĩnh chỉ đọc (0 dữ liệu người dùng)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_wiki_overview_supports_cache_control_and_etag_304() -> None:
    client = TestClient(app)
    r1 = client.get("/api/wiki-12-tang/overview")
    assert r1.status_code == 200
    assert r1.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600"
    assert "Accept-Encoding" in (r1.headers.get("vary") or "")
    etag = r1.headers.get("etag")
    assert etag and etag.startswith('W/"')
    data = r1.json()
    assert data.get("metrics", {}).get("monographs_total", 0) >= 1

    r2 = client.get("/api/wiki-12-tang/overview", headers={"If-None-Match": etag})
    assert r2.status_code == 304
    assert r2.content == b""
    assert r2.headers.get("etag") == etag

    r3 = client.get(
        "/api/wiki-12-tang/overview",
        headers={"If-None-Match": f'W/"khac", {etag}'},
    )
    assert r3.status_code == 304

    r4 = client.get(
        "/api/wiki-12-tang/overview",
        headers={"If-None-Match": f'W/"a,b", {etag.removeprefix("W/")}'},
    )
    assert r4.status_code == 304

    r5 = client.get(
        "/api/wiki-12-tang/overview",
        headers={"If-None-Match": "*"},
    )
    assert r5.status_code == 304


def test_etag_matches_linear_no_redos() -> None:
    import time

    from api.wiki_strata12 import _etag_matches

    etag = 'W/"0123456789abcdef"'
    assert _etag_matches(f'W/"a, {etag}", "other"', etag) is False
    assert _etag_matches(f'khong-ngoac, {etag}', etag) is True
    assert _etag_matches(f'W/"a\\"b", {etag}', etag) is True
    assert _etag_matches('w/"0123456789abcdef"', etag) is False

    # Dưới trần 8192 ký tự vẫn quét tuyến tính O(n), không quay lui ReDoS.
    for payload in ('W/"' + '\\"' * 4000, 'W/"' + '\\"' * 20000):
        t0 = time.perf_counter()
        assert _etag_matches(payload, etag) is False
        assert (time.perf_counter() - t0) < 0.05


def test_wiki_monograph_cache_header_only_on_200() -> None:
    client = TestClient(app)
    overview = client.get("/api/wiki-12-tang/overview").json()
    slug = overview["monographs"][0]["slug"]

    ok = client.get(f"/api/wiki-12-tang/monographs/{slug}")
    assert ok.status_code == 200
    assert ok.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600"
    assert "Accept-Encoding" in (ok.headers.get("vary") or "")

    miss = client.get("/api/wiki-12-tang/monographs/khong-ton-tai-xyz")
    assert miss.status_code == 404
    assert "public" not in (miss.headers.get("cache-control") or "")


def test_restored_books_list_has_cache_header_and_private_routes_do_not() -> None:
    client = TestClient(app)
    books = client.get("/api/library/restored-books/list")
    assert books.status_code == 200
    assert books.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600"
    assert "Accept-Encoding" in (books.headers.get("vary") or "")
    assert books.json().get("total_books", 0) >= 1

    priv_get = client.get("/api/cross-paradigm/trang-hoi-tu/ung-nghiem")
    assert priv_get.status_code in (401, 403, 503)
    assert "public" not in (priv_get.headers.get("cache-control") or "")
    priv_post = client.post("/api/yi-lexicon/concepts", json={})
    assert priv_post.status_code == 401
    assert "public" not in (priv_post.headers.get("cache-control") or "")


def test_restored_book_export_pdf_cache_headers_and_error_guards(monkeypatch) -> None:
    from engine.yi_library import restored_books

    client = TestClient(app)

    monkeypatch.setattr(
        restored_books,
        "render_restored_book_pdf",
        lambda book_id: (b"%PDF-1.4\n%%EOF\n", f"yi-chronos-{book_id}.pdf"),
    )
    ok = client.get("/api/library/restored-books/sach-pd-mau/export-pdf")
    assert ok.status_code == 200
    assert ok.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600"
    assert ok.headers.get("x-content-type-options") == "nosniff"
    assert ok.content.startswith(b"%PDF-")

    def _raise_perm(_book_id: str):
        raise PermissionError("non-PD locked")

    monkeypatch.setattr(restored_books, "render_restored_book_pdf", _raise_perm)
    locked = client.get("/api/library/restored-books/sach-khoa/export-pdf")
    assert locked.status_code == 403
    assert locked.headers.get("cache-control") == "private, no-store"
    assert "Cookie" in (locked.headers.get("vary") or "")

    monkeypatch.setattr(restored_books, "render_restored_book_pdf", lambda _book_id: None)
    missing = client.get("/api/library/restored-books/khong-ton-tai/export-pdf")
    assert missing.status_code == 404
    assert missing.headers.get("cache-control") == "no-store"

    def _raise_rt(_book_id: str):
        raise RuntimeError("missing weasyprint")

    monkeypatch.setattr(restored_books, "render_restored_book_pdf", _raise_rt)
    err = client.get("/api/library/restored-books/sach-loi/export-pdf")
    assert err.status_code == 503
    assert err.headers.get("cache-control") == "no-store"

    def _raise_content_perm(_book_id: str, page=None, public_only=True):
        raise PermissionError("non-PD locked")

    monkeypatch.setattr(restored_books, "get_book_content", _raise_content_perm)
    locked_content = client.get("/api/library/restored-books/sach-khoa/content")
    assert locked_content.status_code == 403
    assert locked_content.headers.get("cache-control") == "private, no-store"
    assert "public" not in (locked_content.headers.get("cache-control") or "")
