"""Khóa hồi quy P3-2 (#1825) & lời dẫn Tử Vi: nhánh fallback LIKE chuẩn hoá NFC và bỏ 'MƯỢN khung soi tâm'."""
from __future__ import annotations

import sqlite3
import unicodedata
from pathlib import Path


def test_wiki_store_like_fallback_normalizes_nfd(tmp_path: Path) -> None:
    from engine.yi_wiki.store import WikiStore

    db = tmp_path / "no_fts.sqlite3"
    store = WikiStore(db)
    con = sqlite3.connect(db)
    con.execute(
        "INSERT INTO passages (author_id, corpus_id, page_start, page_end, raw_text, topic, created_at) "
        "VALUES (1, 'c1', 1, 1, ?, ?, 0)",
        ("Tử Vi ở cung Mệnh", "Tử Vi"),
    )
    con.execute(
        "INSERT INTO concept_index (canonical_vi, aliases, short_note, created_at) VALUES (?, ?, ?, 0)",
        ("Tử Vi", "Đế tinh", "Sao chính."),
    )
    con.execute("DROP TABLE IF EXISTS passages_fts")
    con.execute("DROP TABLE IF EXISTS concept_fts")
    con.commit()
    con.close()

    nfd = unicodedata.normalize("NFD", "Tử Vi")
    p_hits = store.search_passages(nfd)
    c_hits = store.search_concepts(nfd)
    assert len(p_hits) == 1 and p_hits[0]["topic"] == "Tử Vi"
    assert len(c_hits) == 1 and c_hits[0]["canonical_vi"] == "Tử Vi"


def test_doc_tien_trinh_disclaimer_plain_vi(tmp_path: Path) -> None:
    from engine.tu_vi import doc_tien_trinh as dtt

    db = tmp_path / "empty.sqlite3"
    con = sqlite3.connect(db)
    con.execute(
        "CREATE TABLE sao_noi_dung ("
        "id INTEGER PRIMARY KEY, sao_vi TEXT, lop TEXT, cung TEXT, founder_verified INTEGER, "
        "dich_thuan_viet TEXT, quote_goc TEXT, nguon_book TEXT, nguon_loc TEXT)"
    )
    con.commit()
    con.close()

    r_full = dtt.doc_la_so_tien_trinh("1990-05-15T10:30:00", "nam", db_path=str(db))
    r_one = dtt.doc_mot_cung("1990-05-15T10:30:00", "nam", "Mệnh", db_path=str(db))
    for r in (r_full, r_one):
        disc = r["meta"]["disclaimer"]
        assert "MƯỢN khung soi tâm" not in disc
        assert "Phần Tử Vi mượn khung đối chiếu tâm lý" in disc
