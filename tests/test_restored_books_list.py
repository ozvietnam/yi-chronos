"""Danh sách sách phục dựng (📚 Thư viện) không được sập vì MỘT manifest ghi khác kiểu.

Phát hiện 2026-12-04: `GET /api/library/restored-books/list` trả 500 trên máy chủ thật.
`data/restored_books/dao-tang-tu-vi-dau-so/manifest.json` ghi `"pages": 49` (một con số — sách
.doc/.docx không tách trang) trong khi mã giả định `pages` luôn là danh sách → `len(49)` →
TypeError → cả danh sách biến mất với mọi người dùng.
"""
from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books


def _book(root, slug, manifest=None, *, chars=5000, raw_manifest=None):
    d = root / slug
    d.mkdir(parents=True)
    (d / "content.md").write_text("x" * chars, encoding="utf-8")
    if raw_manifest is not None:
        (d / "manifest.json").write_text(raw_manifest, encoding="utf-8")
    elif manifest is not None:
        (d / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return d


@pytest.fixture()
def library(tmp_path, monkeypatch):
    root = tmp_path / "restored_books"
    root.mkdir()
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: root)
    return root


def _pages_by_id(books):
    return {b["book_id"]: b["total_pages"] for b in books}


def test_manifest_with_page_count_as_a_number_is_listed(library):
    _book(library, "sach-word", {"pages": 49, "chars": 163423})
    assert _pages_by_id(restored_books.list_books()) == {"sach-word": 49}


def test_known_manifest_shapes_keep_their_page_counts(library):
    _book(library, "a-danh-sach", {"pages": [{"page": 1}, {"page": 2}, {"page": 3}]})
    _book(library, "b-co-tong", {"pages": [{"page": 1}], "total_pages": 120})
    _book(library, "c-khoang", {"page_range": [10, 19]})
    _book(library, "d-khong-manifest", chars=7600)
    _book(library, "e-manifest-rong", {}, chars=100)
    assert _pages_by_id(restored_books.list_books()) == {
        "a-danh-sach": 3,
        "b-co-tong": 120,
        "c-khoang": 10,
        "d-khong-manifest": 3,   # ước lượng: 7600 ký tự // 2500
        "e-manifest-rong": 1,    # ước lượng tối thiểu 1
    }


@pytest.mark.parametrize(
    "raw_manifest",
    [
        "[1, 2, 3]",                                  # JSON hợp lệ nhưng không phải object
        '"chi la mot chuoi"',
        "{ hỏng json",
        '{"pages": "bốn mươi chín"}',                 # kiểu lạ
        '{"pages": 49.5}',
        '{"pages": null, "page_range": [5]}',         # khoảng trang thiếu đầu mút
        '{"pages": null, "page_range": ["a", "b"]}',
        '{"pages": null, "page_range": [9, 2]}',      # khoảng trang ngược
        '{"pages": [], "total_pages": "120"}',
        '{"pages": -3}',
        '{"pages": 0}',
    ],
)
def test_one_odd_manifest_never_breaks_the_whole_list(library, raw_manifest):
    _book(library, "sach-tot", {"pages": 12})
    _book(library, "sach-la", raw_manifest=raw_manifest, chars=5000)
    pages = _pages_by_id(restored_books.list_books())
    assert pages["sach-tot"] == 12
    assert pages["sach-la"] == 2  # rơi về ước lượng theo số ký tự: 5000 // 2500
    assert all(isinstance(n, int) and not isinstance(n, bool) and n >= 1 for n in pages.values())


def test_api_lists_the_books_tracked_in_the_repo():
    """Chạy trên dữ liệu THẬT đi kèm kho mã — đúng thứ mà máy chủ thật đọc."""
    r = TestClient(app).get("/api/library/restored-books/list")
    assert r.status_code == 200, r.text[:200]
    payload = r.json()
    books = payload["books"] if isinstance(payload, dict) else payload
    assert books, "kho mã có sẵn sách phục dựng — danh sách không được rỗng"
    for b in books:
        assert isinstance(b["total_pages"], int) and b["total_pages"] >= 1, b
        assert b["category"] != "Khác", f"Sách {b['book_id']} vẫn rơi vào 'Khác'"
        assert b["subject_id"], f"Sách {b['book_id']} thiếu subject_id"
        assert b["maturity_rung"].startswith("NAC_"), f"Sách {b['book_id']} thiếu maturity_rung"
        assert b["source_quality_rank"] in (1, 2, 3), b
    by_id = {b["book_id"]: b for b in books}
    assert by_id["nhan-tuong-bacon-novum-organum-1901-pd"]["title"] == (
        "Francis Bacon · Tân Công Cụ (Novum Organum, 1901)"
    )


def test_resolve_category_handles_unknown_slug_without_khac():
    assert restored_books.resolve_category("sach-tu-vi-moi-2026") == "Tử Vi Đẩu Số"
    assert restored_books.resolve_category("ghi-chep-bat-tu-moi") == "Tứ Trụ — Bát Tự"
    assert restored_books.resolve_category("chu-dich-giai-ma") == "Chu Dịch — Dự Đoán"
    assert restored_books.resolve_category("chuyen-de-chua-gan-nhan") == "Chuyên Đề"


def test_markdown_to_safe_pdf_html_strips_html_comments():
    md = (
        "# Tiêu đề\n\n"
        "<!-- page 1 --> <!-- trang trống -->\n"
        "Đoạn một.\n"
        "<!-- ghi chú\nnhiều dòng --> Đoạn sau đóng.\n"
        "<!-- page 2 --> > Trích dẫn sau chú thích\n"
        "<!-- page 3 --> - Mục danh sách\n"
        "<!-- page 4 --> * Mục sao\n"
        "Đoạn giữ <!-- chưa đóng\nPhần bị cắt"
    )
    html_out = restored_books._markdown_to_safe_pdf_html("Sách thử", "Phụ đề", md)
    assert "<!--" not in html_out
    assert "&lt;!--" not in html_out
    assert "page 1" not in html_out
    assert "trang trống" not in html_out
    assert "nhiều dòng" not in html_out
    assert "Phần bị cắt" not in html_out
    assert "Đoạn một." in html_out
    assert "Đoạn sau đóng." in html_out
    assert "<blockquote>Trích dẫn sau chú thích</blockquote>" in html_out
    assert "<li>Mục danh sách</li>" in html_out
    assert "<li>Mục sao</li>" in html_out
    assert "Đoạn giữ" in html_out


def test_search_books_strips_html_comments_and_markdown(library):
    d = library / "sach-tim-kiem"
    d.mkdir(parents=True)
    (d / "manifest.json").write_text(json.dumps({"title_vi": "Sách thử", "pages": 10}), encoding="utf-8")
    (d / "content.md").write_text(
        "---\n<!-- page 9 -->\n# Phần 9: **Thái Tuế** Nhập Quái\n"
        "## I. Đại Vận\n> Lời dẫn `mã` với Thái Tuế và --- phân cách.\n",
        encoding="utf-8",
    )
    hits = restored_books.search_books("Thái Tuế")
    assert len(hits) == 2
    for hit in hits:
        snip = hit["snippet"]
        assert "Thái Tuế" in snip
        for bad in ("<!--", "-->", "---", "# ", "## ", "**", "__", "`", "> ", "*"):
            assert bad not in snip, f"Còn rò {bad!r} trong snippet: {snip!r}"


def test_clean_search_snippet_handles_arrows_tables_quotes_and_linear_time():
    import time

    assert "hoàn toàn đâu vào đó" in restored_books._clean_search_snippet("hoàn toàn đâu vào đó --------> sau")
    cleaned = restored_books._clean_search_snippet("| Cột A | Cột B |\n| :--- | --- |\n>> Dòng lồng __đậm__ *nghiêng*")
    for bad in ("| :---", "---", ">>", "__", "*", "|"):
        assert bad not in cleaned, cleaned
    assert "Dòng lồng đậm nghiêng" in cleaned
    t0 = time.perf_counter()
    restored_books._clean_search_snippet("---\n" * 4000)
    assert (time.perf_counter() - t0) < 0.05


def test_restored_books_and_wiki_search_fail_closed_and_set_vary_headers(library, monkeypatch):
    import api.auth as api_auth
    import api.main as api_main

    _book(
        library,
        "sach-pd",
        {"title_vi": "Sách PD", "pages": 1, "public_domain": True, "source_license_spdx": "PUBLIC-DOMAIN"},
    )
    (library / "sach-pd" / "content.md").write_text("Nội dung công cộng Thái Ất.", encoding="utf-8")
    _book(
        library,
        "sach-noi-bo",
        {"title_vi": "Sách Nội Bộ", "pages": 1, "public_domain": False, "source_license_spdx": "UNKNOWN"},
    )
    (library / "sach-noi-bo" / "content.md").write_text("Nội dung mật chỉ owner.", encoding="utf-8")

    assert not hasattr(api_main, "_is_owner_request")
    client = TestClient(app)
    expected_vary = {"cookie", "authorization", "x-session-token"}

    def _vary_tokens(resp) -> set[str]:
        return {part.strip().lower() for part in resp.headers.get("vary", "").split(",") if part.strip()}

    # 1. Auth lỗi -> fail-closed như khách, không HTTP 500
    def _boom(_request):
        raise RuntimeError("auth store unavailable")

    monkeypatch.setattr(api_auth, "get_current_user", _boom)

    r_list = client.get("/api/library/restored-books/list")
    assert r_list.status_code == 200
    assert [b["book_id"] for b in r_list.json()["books"]] == ["sach-pd"]
    assert expected_vary <= _vary_tokens(r_list)
    assert "public" in r_list.headers["cache-control"]

    r_403 = client.get("/api/library/restored-books/sach-noi-bo/content")
    assert r_403.status_code == 403
    assert expected_vary <= _vary_tokens(r_403)
    assert r_403.headers["cache-control"] == "private, no-store"

    r_pd = client.get("/api/library/restored-books/sach-pd/content")
    assert r_pd.status_code == 200
    assert expected_vary <= _vary_tokens(r_pd)
    assert "public" in r_pd.headers["cache-control"]

    r_search = client.get("/api/library/restored-books/search?q=Nội%20dung")
    assert r_search.status_code == 200
    assert [h["book_id"] for h in r_search.json()["hits"]] == ["sach-pd"]
    assert expected_vary <= _vary_tokens(r_search)
    assert "public" in r_search.headers["cache-control"]

    r_wiki = client.get("/api/yi-wiki/search?q=Thái%20Ất")
    assert r_wiki.status_code == 200
    assert r_wiki.json()["passages"] == []
    assert expected_vary <= _vary_tokens(r_wiki)
    assert "private" not in r_wiki.headers.get("cache-control", "")

    # 2. Owner -> thấy non-PD và luôn gắn private, no-store + Vary
    monkeypatch.setattr(api_auth, "get_current_user", lambda _req: {"role": "owner", "email": "owner@local"})

    r_owner_content = client.get("/api/library/restored-books/sach-noi-bo/content")
    assert r_owner_content.status_code == 200
    assert expected_vary <= _vary_tokens(r_owner_content)
    assert r_owner_content.headers["cache-control"] == "private, no-store"

    r_owner_search = client.get("/api/library/restored-books/search?q=Nội%20dung")
    assert r_owner_search.status_code == 200
    assert {h["book_id"] for h in r_owner_search.json()["hits"]} == {"sach-pd", "sach-noi-bo"}
    assert expected_vary <= _vary_tokens(r_owner_search)
    assert r_owner_search.headers["cache-control"] == "private, no-store"

