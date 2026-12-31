"""Hồi quy Đợt 175: cả 3 mô-đun `star_aliases.py`, `bo_phu_tinh.py`, `vong_sao.py`
mở SQLite ở chế độ chỉ-đọc (`?mode=ro` + `Path.resolve().as_uri()` + đóng chắc chắn).
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from unittest.mock import patch

import pytest

from engine.tu_vi import bo_phu_tinh, star_aliases, vong_sao


def _make_special_db(tmp_path: Path) -> Path:
    d = tmp_path / "kho #1 co dau cach"
    d.mkdir(parents=True)
    db = d / "wiki sample.sqlite3"
    con = sqlite3.connect(db)
    try:
        con.execute("CREATE TABLE concept_index (canonical_vi TEXT, aliases TEXT)")
        con.execute("INSERT INTO concept_index VALUES ('Tử Vi', '[\"Đế tinh test\"]')")
        con.commit()
    finally:
        con.close()
    return db


def test_star_aliases_reads_special_path_ro(tmp_path: Path) -> None:
    db = _make_special_db(tmp_path)
    with patch.object(star_aliases, "DB_PATH", db), patch.object(star_aliases, "_CACHE", None):
        table = star_aliases.alias_to_stars()
    assert "Đế tinh test" in table
    assert table["Đế tinh test"] == ["tu_vi"]


def test_vong_sao_db_opens_special_path_read_only(tmp_path: Path) -> None:
    db = _make_special_db(tmp_path)
    vong_sao._db.cache_clear()
    try:
        with patch.object(vong_sao, "_WIKI_DB", str(db)):
            conn = vong_sao._db()
            assert conn is not None
            with pytest.raises(sqlite3.OperationalError, match="readonly"):
                conn.execute("CREATE TABLE forbidden (x INT)")
            assert conn.execute("SELECT canonical_vi FROM concept_index").fetchone() == ("Tử Vi",)
            conn.close()
    finally:
        vong_sao._db.cache_clear()
    assert "Iron #9" not in (vong_sao.__doc__ or "")


def test_bo_phu_tinh_atoms_for_bo_reads_special_path_ro(tmp_path: Path) -> None:
    fake_root = tmp_path / "kho #1 co dau cach"
    db_dir = fake_root / "data" / "yi_wiki"
    db_dir.mkdir(parents=True)
    db = db_dir / "wiki.sqlite3"
    con = sqlite3.connect(db)
    try:
        con.execute("CREATE TABLE chunks_v2 (chunk_id INT, book_corpus_id TEXT)")
        con.execute(
            "CREATE TABLE atomic_questions (atom_id INT, chunk_id INT, source_quote TEXT, confidence REAL, subject_identifiers TEXT, founder_verified INT)"
        )
        con.commit()
    finally:
        con.close()

    real_connect = sqlite3.connect
    seen: list[tuple[str, bool]] = []
    conns: list[_CheckingConn] = []

    class _CheckingConn(sqlite3.Connection):
        def __init__(self, *args, **kwargs) -> None:
            super().__init__(*args, **kwargs)
            self.was_closed = False
            conns.append(self)

        def close(self) -> None:
            self.was_closed = True
            super().close()

    def _spy(dsn, *args, **kwargs):
        seen.append((str(dsn), bool(kwargs.get("uri"))))
        kwargs["factory"] = _CheckingConn
        return real_connect(dsn, *args, **kwargs)

    fake_file = fake_root / "engine" / "tu_vi" / "bo_phu_tinh.py"
    with patch.object(bo_phu_tinh, "__file__", str(fake_file)), patch.object(sqlite3, "connect", side_effect=_spy):
        res = bo_phu_tinh.atoms_for_bo("kinh_duong", "da_la")
    assert res == {"schools": {}, "total_atoms": 0}
    assert len(seen) == 1
    assert seen[0][0].startswith("file:") and seen[0][0].endswith("?mode=ro")
    assert seen[0][1] is True
    assert len(conns) == 1 and conns[0].was_closed is True
    # Xác nhận trực tiếp URI ?mode=ro chặn ghi
    ro_con = sqlite3.connect(seen[0][0], uri=True)
    try:
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            ro_con.execute("CREATE TABLE forbidden (x INT)")
    finally:
        ro_con.close()
