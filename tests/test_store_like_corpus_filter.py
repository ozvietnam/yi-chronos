# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy: nhánh fallback LIKE trong WikiStore.search_passages lọc đúng corpus_id."""
from __future__ import annotations

import sqlite3
import unicodedata
from pathlib import Path

from engine.yi_wiki.store import WikiStore


def test_search_passages_like_fallback_filters_corpus_id(tmp_path: Path) -> None:
    db = tmp_path / "wiki.sqlite3"
    store = WikiStore(db)
    con = sqlite3.connect(db)
    con.execute(
        "INSERT INTO passages (author_id, corpus_id, page_start, page_end, raw_text, topic, created_at) "
        "VALUES (1, 'c1', 1, 1, ?, ?, 0)",
        ("Đoạn văn Tử Vi thuộc c1", "Tử Vi"),
    )
    con.execute(
        "INSERT INTO passages (author_id, corpus_id, page_start, page_end, raw_text, topic, created_at) "
        "VALUES (1, 'c2', 1, 1, ?, ?, 0)",
        ("Đoạn văn Tử Vi thuộc c2", "Tử Vi"),
    )
    con.execute("DROP TABLE IF EXISTS passages_fts")
    con.commit()
    con.close()

    nfd = unicodedata.normalize("NFD", "Tử Vi")
    assert len(store.search_passages(nfd, limit=10)) == 2
    rows_c1 = store.search_passages(nfd, limit=10, corpus_id="c1")
    assert [r["corpus_id"] for r in rows_c1] == ["c1"]
    assert store.search_passages(nfd, limit=10, corpus_id="other_corpus") == []
