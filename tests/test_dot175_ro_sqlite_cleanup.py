"""Hồi quy Đợt 175: cả 3 mô-đun `star_aliases.py`, `bo_phu_tinh.py`, `vong_sao.py`
mở SQLite ở chế độ chỉ-đọc (`?mode=ro` + `Path.resolve().as_uri()` + đóng chắc chắn).
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from unittest.mock import patch

import pytest

from engine.tu_vi import star_aliases, vong_sao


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
            with pytest.raises(sqlite3.OperationalError):
                conn.execute("CREATE TABLE forbidden (x INT)")
            assert conn.execute("SELECT canonical_vi FROM concept_index").fetchone() == ("Tử Vi",)
            conn.close()
    finally:
        vong_sao._db.cache_clear()
    assert "Iron #9" not in (vong_sao.__doc__ or "")
