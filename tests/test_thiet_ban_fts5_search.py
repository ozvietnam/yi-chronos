"""Regression tests for Thiết Bản FTS5 search safety, LIKE escaping, and read-only SQLite URI."""

from __future__ import annotations

import sqlite3
import unicodedata
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import api.main as main_mod
from engine.thiet_ban import verses

client = TestClient(main_mod.app)


def _seed_db(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    try:
        conn.execute(
            """CREATE TABLE tabular_verses (
                verse_id INTEGER PRIMARY KEY,
                book_corpus_id TEXT,
                seq_no INTEGER,
                volume TEXT,
                zh TEXT,
                vi TEXT,
                age_marks_raw TEXT,
                seq_confidence TEXT,
                page_pdf INTEGER
            )"""
        )
        conn.execute(
            """CREATE VIRTUAL TABLE tabular_verses_fts
               USING fts5(zh, vi, content='tabular_verses', content_rowid='verse_id', tokenize='unicode61')"""
        )
        rows = [
            (1, verses.CORPUS, 1001, "子集", "乾坤定位", "Trời đất định vị bình an", "", "vi-tri-2", 1),
            (2, verses.CORPUS, 1002, "子集", r"100%_\龍", "Phụ tử hòa thuận", "", "vi-tri-2", 2),
        ]
        conn.executemany(
            "INSERT INTO tabular_verses VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            rows,
        )
        conn.execute("INSERT INTO tabular_verses_fts(rowid, zh, vi) VALUES (1, '乾坤定位', 'Trời đất định vị bình an')")
        conn.execute("INSERT INTO tabular_verses_fts(rowid, zh, vi) VALUES (2, '100%_\\龍', 'Phụ tử hòa thuận')")
        conn.commit()
    finally:
        conn.close()


def test_search_handles_fts5_operators_punctuation_and_like_wildcards(tmp_path: Path) -> None:
    special_dir = tmp_path / "dir #1 %20"
    special_dir.mkdir()
    db_path = special_dir / "wiki.sqlite3"
    _seed_db(db_path)

    with patch.object(verses, "DB_PATH", db_path):
        for bad_q in ("AND", "OR", "NOT", "NEAR", "a:b", "x-y", '""', "()", "!!!", "AND OR NOT"):
            res = client.get("/api/thiet-ban/search", params={"q": bad_q})
            assert res.status_code == 200, f"q={bad_q!r} -> {res.status_code}"
            assert res.json()["status"] == "ok"

        for empty_q in ('""', "()", "!!!"):
            res = client.get("/api/thiet-ban/search", params={"q": empty_q})
            assert res.status_code == 200
            assert res.json()["mode"] == "empty"
            assert res.json()["results"] == []

        ok_vi = client.get("/api/thiet-ban/search", params={"q": "bình an"})
        assert ok_vi.status_code == 200
        assert [r["seq_no"] for r in ok_vi.json()["results"]] == [1001]

        # NFD Vietnamese (macOS/Safari decomposed accents) must match identically
        nfd_vi = client.get("/api/thiet-ban/search", params={"q": unicodedata.normalize("NFD", "định vị bình an")})
        assert nfd_vi.status_code == 200
        assert [r["seq_no"] for r in nfd_vi.json()["results"]] == [1001]

        ok_cjk = client.get("/api/thiet-ban/search", params={"q": "龍"})
        assert ok_cjk.status_code == 200
        assert [r["seq_no"] for r in ok_cjk.json()["results"]] == [1002]

        # LIKE wildcards (%, _, \) must be escaped literally
        esc_cjk = client.get("/api/thiet-ban/search", params={"q": r"%_\龍"})
        assert esc_cjk.status_code == 200
        assert [r["seq_no"] for r in esc_cjk.json()["results"]] == [1002]

        no_match = client.get("/api/thiet-ban/search", params={"q": "乾%"})
        assert no_match.status_code == 200
        assert no_match.json()["results"] == []
