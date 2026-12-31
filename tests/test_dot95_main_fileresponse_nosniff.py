# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 95 — nosniff & lọc tên tệp cho 3 cổng FileResponse tải tài liệu trong api/main.py."""
from __future__ import annotations

import re
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from api.main import app


def test_main_fileresponse_downloads_set_nosniff_and_sanitize_title(tmp_path: Path) -> None:
    client = TestClient(app)

    # 1) yi_lexicon_restored_download (GET /api/yi-lexicon/restored/{corpus_id}/download?fmt=md)
    restored_dir = tmp_path / "restored"
    restored_dir.mkdir()
    (restored_dir / "content.md").write_text("# Noi dung\n", encoding="utf-8")
    fake_corpus = SimpleNamespace(
        allow_download=1,
        copyright_status="PUBLIC-DOMAIN",
        restored_path=str(restored_dir),
    )
    fake_manifest = SimpleNamespace(book_slug='book"\r\nX-Injected: 1/../evil')
    with (
        patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}),
        patch("api.main._load_book_manifest", return_value=(fake_corpus, fake_manifest)),
    ):
        resp_lex = client.get("/api/yi-lexicon/restored/999/download?fmt=md")
    assert resp_lex.status_code == 200, (resp_lex.status_code, resp_lex.text)
    assert resp_lex.headers.get("x-content-type-options") == "nosniff"
    assert "x-injected" not in {k.lower() for k in resp_lex.headers.keys()}
    cd_lex = resp_lex.headers.get("content-disposition", "")
    assert re.fullmatch(r'attachment; filename="[A-Za-z0-9._-]+\.md"', cd_lex), cd_lex

    # Empty slug falls back cleanly to "book"
    fake_manifest_empty = SimpleNamespace(book_slug='"""///..')
    with (
        patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}),
        patch("api.main._load_book_manifest", return_value=(fake_corpus, fake_manifest_empty)),
    ):
        resp_lex_empty = client.get("/api/yi-lexicon/restored/999/download?fmt=md")
    assert resp_lex_empty.status_code == 200
    assert resp_lex_empty.headers.get("content-disposition") == 'attachment; filename="book.md"'

    # 2) yi_user_publication_file (GET /api/user/publications/{pub_id}/file/{fmt})
    pub_dir = tmp_path / "pub"
    pub_dir.mkdir()
    (pub_dir / "sample.pdf").write_bytes(b"%PDF-1.4\n%%EOF")
    fake_pub = {
        "user_id": "u1",
        "title": 'Bao cao"\r\nX-Injected: 1/../evil\\bad',
        "file_dir": "pub",
        "formats": {"pdf": "sample.pdf"},
    }
    with (
        patch("api.auth.get_current_user", return_value={"user_id": "u1", "role": "user"}),
        patch("engine.publications.get_publication", return_value=fake_pub),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp_pub = client.get("/api/user/publications/1/file/pdf")
    assert resp_pub.status_code == 200, (resp_pub.status_code, resp_pub.text)
    assert resp_pub.headers.get("x-content-type-options") == "nosniff"
    assert "x-injected" not in {k.lower() for k in resp_pub.headers.keys()}
    cd_pub = resp_pub.headers.get("content-disposition", "")
    assert re.fullmatch(r'attachment; filename="[A-Za-z0-9._-]+\.pdf"', cd_pub), cd_pub

    # Missing file must not leak server path
    fake_pub_missing = dict(fake_pub, formats={"pdf": "missing.pdf"})
    with (
        patch("api.auth.get_current_user", return_value={"user_id": "u1", "role": "user"}),
        patch("engine.publications.get_publication", return_value=fake_pub_missing),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp_miss = client.get("/api/user/publications/1/file/pdf")
    assert resp_miss.status_code == 404
    assert str(tmp_path) not in resp_miss.text
    assert resp_miss.json().get("detail") == "File missing on disk"

    # Empty / None title falls back cleanly to "publication"
    fake_pub_none = dict(fake_pub, title=None)
    with (
        patch("api.auth.get_current_user", return_value={"user_id": "u1", "role": "user"}),
        patch("engine.publications.get_publication", return_value=fake_pub_none),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp_none = client.get("/api/user/publications/1/file/pdf")
    assert resp_none.status_code == 200
    assert resp_none.headers.get("content-disposition") == 'attachment; filename="publication.pdf"'

    # 3) yi_share_resolve (GET /api/share/{token})
    fake_info = {
        "title": '""///..',
        "file_dir": "pub",
        "formats": {"pdf": "sample.pdf"},
    }
    with (
        patch("engine.publications.resolve_share_token", return_value=fake_info),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp_share = client.get("/api/share/tok-test")
    assert resp_share.status_code == 200, (resp_share.status_code, resp_share.text)
    assert resp_share.headers.get("x-content-type-options") == "nosniff"
    assert resp_share.headers.get("content-disposition") == 'attachment; filename="shared.pdf"'

    # Evil share title is sanitized cleanly
    fake_info_evil = dict(fake_info, title='Share"\r\nX-Injected: 1/../evil')
    with (
        patch("engine.publications.resolve_share_token", return_value=fake_info_evil),
        patch("engine.publications.PROJECT_ROOT", tmp_path),
    ):
        resp_share_evil = client.get("/api/share/tok-evil")
    assert resp_share_evil.status_code == 200
    assert "x-injected" not in {k.lower() for k in resp_share_evil.headers.keys()}
    cd_share = resp_share_evil.headers.get("content-disposition", "")
    assert re.fullmatch(r'attachment; filename="[A-Za-z0-9._-]+\.pdf"', cd_share), cd_share
