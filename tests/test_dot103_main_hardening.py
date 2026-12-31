# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy bảo mật Đợt 103 — chặn path traversal, ép mime_map, info.get('title') & ẩn lỗi recompute."""
from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from api.main import app


def test_publication_and_share_block_path_traversal_and_unknown_fmt(tmp_path: Path) -> None:
    client = TestClient(app)
    pub_dir = tmp_path / "pub"
    pub_dir.mkdir()
    (pub_dir / "sample.pdf").write_bytes(b"%PDF-1.4\n%%EOF")

    # 1) Path traversal via formats[fmt] on /api/user/publications/{id}/file/{fmt}
    fake_pub_trav = {
        "user_id": "u1",
        "title": "Demo",
        "file_dir": "pub",
        "formats": {"pdf": "../../etc/passwd"},
    }
    with (
        patch("api.auth.get_current_user", return_value={"user_id": "u1", "role": "user"}),
        patch("engine.publications.get_publication", return_value=fake_pub_trav),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp = client.get("/api/user/publications/1/file/pdf")
    assert resp.status_code == 403, (resp.status_code, resp.text)

    # 2) Unknown format present in DB formats dict is rejected with 400
    fake_pub_html = {
        "user_id": "u1",
        "title": "Demo",
        "file_dir": "pub",
        "formats": {"html": "sample.pdf"},
    }
    with (
        patch("api.auth.get_current_user", return_value={"user_id": "u1", "role": "user"}),
        patch("engine.publications.get_publication", return_value=fake_pub_html),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp_fmt = client.get("/api/user/publications/1/file/html")
    assert resp_fmt.status_code == 400, (resp_fmt.status_code, resp_fmt.text)

    # 3) Path traversal on /api/share/{token}
    fake_share_trav = {
        "title": "Demo",
        "file_dir": "../outside",
        "formats": {"pdf": "secret.pdf"},
    }
    with (
        patch("engine.publications.resolve_share_token", return_value=fake_share_trav),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp_st = client.get("/api/share/tok-trav")
    assert resp_st.status_code == 403, (resp_st.status_code, resp_st.text)

    # 4) Missing "title" key on /api/share/{token} falls back safely to "shared.pdf"
    fake_share_notitle = {
        "file_dir": "pub",
        "formats": {"pdf": "sample.pdf"},
    }
    with (
        patch("engine.publications.resolve_share_token", return_value=fake_share_notitle),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp_nt = client.get("/api/share/tok-nt")
    assert resp_nt.status_code == 200, (resp_nt.status_code, resp_nt.text)
    assert resp_nt.headers.get("content-disposition") == 'attachment; filename="shared.pdf"'


def test_recompute_progress_hides_exception_details() -> None:
    client = TestClient(app)
    fake_store = MagicMock()
    fake_store.book_exists.return_value = True
    fake_store.recompute_progress.side_effect = RuntimeError("/Users/secret/boom.py")
    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("engine.yi_publishing.books_store.get_store", return_value=fake_store),
    ):
        resp = client.post("/api/yi-publishing/books/1/recompute-progress")
    assert resp.status_code == 500, (resp.status_code, resp.text)
    assert "/Users/" not in resp.text
    assert "boom" not in resp.text
    assert resp.json().get("detail") == "Không thể cập nhật tiến độ sách lúc này."
