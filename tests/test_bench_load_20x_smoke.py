"""Kiểm thử hồi quy cho bộ đệm `restored_books` và hàm tiện ích của `bench_load_20x_2027.py`."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books

_SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

import bench_load_20x_2027 as bench  # noqa: E402


def _make_book(root: Path, slug: str, manifest: dict, body: str = "noi dung mau") -> Path:
    d = root / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "content.md").write_text(body, encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return d


@pytest.fixture()
def temp_library(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "restored_books"
    root.mkdir()
    doc_gg = tmp_path / "doc_gg"
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: root)
    monkeypatch.setattr(restored_books, "_resolve_doc_gg_root", lambda: doc_gg)
    restored_books.clear_list_books_cache()
    yield root
    restored_books.clear_list_books_cache()


def test_list_books_cache_invalidates_on_edit_and_isolates_callers(temp_library: Path) -> None:
    d_pub = _make_book(
        temp_library,
        "sach-pd-a",
        {"pages": 10, "public_domain": True, "source_license_spdx": "PUBLIC-DOMAIN"},
    )
    _make_book(
        temp_library,
        "sach-rieng-b",
        {"pages": 5, "public_domain": False},
    )

    pub_first = restored_books.list_books(public_only=True)
    assert [b["book_id"] for b in pub_first] == ["sach-pd-a"]
    # Sửa dict trả về không được làm bẩn cache nội bộ.
    pub_first[0]["title"] = "BI_SUA"
    pub_second = restored_books.list_books(public_only=True)
    assert pub_second[0]["title"] != "BI_SUA"

    all_books = restored_books.list_books(public_only=False)
    assert [b["book_id"] for b in all_books] == ["sach-pd-a", "sach-rieng-b"]

    # Cập nhật manifest.json (dịch mtime chắc chắn khác để không phụ thuộc độ phân giải FS).
    mpath = d_pub / "manifest.json"
    old_st = mpath.stat()
    mpath.write_text(
        json.dumps({"pages": 42, "public_domain": True, "source_license_spdx": "PUBLIC-DOMAIN"}),
        encoding="utf-8",
    )
    os.utime(mpath, ns=(old_st.st_atime_ns, old_st.st_mtime_ns + 1_000_000))

    pub_after = restored_books.list_books(public_only=True)
    assert pub_after[0]["total_pages"] == 42

    raw_bytes = restored_books.get_list_books_response_bytes(public_only=True, sig_ttl_sec=0.0)
    parsed = json.loads(raw_bytes.decode("utf-8"))
    assert parsed["status"] == "ok"
    assert parsed["total_books"] == 1
    assert parsed["total_pages"] == 42
    assert parsed["books"][0]["book_id"] == "sach-pd-a"
    assert len(parsed["categories"]) == 1


def test_list_books_http_owner_vs_guest_cache_isolation_and_freshness(
    temp_library: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import api.main as api_main

    d_pub = _make_book(
        temp_library,
        "sach-pd-iso",
        {"pages": 10, "public_domain": True, "source_license_spdx": "PUBLIC-DOMAIN"},
    )
    _make_book(
        temp_library,
        "sach-rieng-iso",
        {"pages": 5, "public_domain": False},
    )

    is_owner_flag = {"value": False}
    monkeypatch.setattr(api_main, "_is_owner_safe", lambda _req: is_owner_flag["value"])
    client = TestClient(app)

    guest_res = client.get("/api/library/restored-books/list")
    assert guest_res.status_code == 200
    assert guest_res.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600"
    guest_body = guest_res.json()
    assert [b["book_id"] for b in guest_body["books"]] == ["sach-pd-iso"]
    assert guest_body["books"][0]["total_pages"] == 10

    is_owner_flag["value"] = True
    owner_res = client.get("/api/library/restored-books/list")
    assert owner_res.status_code == 200
    assert owner_res.headers.get("cache-control") == "private, no-store"
    owner_body = owner_res.json()
    assert [b["book_id"] for b in owner_body["books"]] == ["sach-pd-iso", "sach-rieng-iso"]
    assert owner_body["total_pages"] == 15

    # Sửa manifest.json ngay lập tức: owner (sig_ttl_sec=0.0) phải thấy 77 ngay,
    # còn guest vẫn giữ cache tách biệt (trong TTL 5s).
    mpath = d_pub / "manifest.json"
    old_st = mpath.stat()
    mpath.write_text(
        json.dumps({"pages": 77, "public_domain": True, "source_license_spdx": "PUBLIC-DOMAIN"}),
        encoding="utf-8",
    )
    os.utime(mpath, ns=(old_st.st_atime_ns, old_st.st_mtime_ns + 1_000_000))

    owner_after = client.get("/api/library/restored-books/list")
    assert owner_after.status_code == 200
    assert owner_after.headers.get("cache-control") == "private, no-store"
    owner_after_body = owner_after.json()
    assert [b["book_id"] for b in owner_after_body["books"]] == ["sach-pd-iso", "sach-rieng-iso"]
    assert owner_after_body["books"][0]["total_pages"] == 77
    assert owner_after_body["total_pages"] == 82

    is_owner_flag["value"] = False
    guest_cached = client.get("/api/library/restored-books/list")
    assert guest_cached.status_code == 200
    guest_cached_body = guest_cached.json()
    assert [b["book_id"] for b in guest_cached_body["books"]] == ["sach-pd-iso"]
    assert guest_cached_body["books"][0]["total_pages"] == 10


def test_list_books_http_endpoint_keeps_cache_headers() -> None:
    client = TestClient(app)
    res = client.get("/api/library/restored-books/list")
    assert res.status_code == 200
    assert res.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600"
    assert "Accept-Encoding" in (res.headers.get("vary") or "")
    body = res.json()
    assert body["status"] == "ok"
    assert body["total_books"] == len(body["books"])
    assert body["total_books"] >= 1


def test_bench_script_helpers_and_loopback_guard() -> None:
    assert bench.is_loopback_url("http://127.0.0.1:8765") is True
    assert bench.is_loopback_url("http://localhost:8000") is True
    assert bench.is_loopback_url("ftp://127.0.0.1:8000") is False
    assert bench.is_loopback_url("file:///localhost") is False
    assert bench.is_loopback_url("https://kinhdich.online") is False
    assert bench.main(["--base-url", "https://kinhdich.online"]) == 2

    assert bench.percentile([10.0, 20.0, 30.0, 40.0, 50.0], 50.0) == 30.0
    assert bench.percentile([10.0, 20.0, 30.0, 40.0, 50.0], 95.0) == 48.0

    ok_res = bench.EndpointResult(
        name="GET /api/health",
        n=200,
        err=0,
        err_5xx=0,
        err_429=0,
        err_4xx=0,
        err_net=0,
        p50_ms=2.0,
        p95_ms=5.0,
        max_ms=9.0,
    )
    slow_res = bench.EndpointResult(
        name="GET /api/slow",
        n=200,
        err=0,
        err_5xx=0,
        err_429=0,
        err_4xx=0,
        err_net=0,
        p50_ms=300.0,
        p95_ms=450.0,
        max_ms=500.0,
    )
    assert bench.evaluate_results([ok_res], 400.0) == (True, [])
    passed, reasons = bench.evaluate_results([ok_res, slow_res], 400.0)
    assert passed is False
    assert any("450.00ms" in r for r in reasons)
    table = bench.format_table([ok_res])
    assert "endpoint | n | err | p50_ms | p95_ms | max_ms" in table
    assert "GET /api/health | 200 | 0 | 2.00 | 5.00 | 9.00" in table
