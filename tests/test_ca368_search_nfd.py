"""Khóa hồi quy Ca 368 ([368-NFD-01]): tìm kiếm sách & wiki đối xứng 100% giữa NFC và NFD (copy-paste macOS/iOS)."""
from __future__ import annotations

import sqlite3
import unicodedata
from pathlib import Path

from fastapi.testclient import TestClient


def test_restored_books_and_wiki_search_nfd_equals_nfc(tmp_path: Path, monkeypatch) -> None:
    import api.main as api_main

    client = TestClient(api_main.app)

    for kw in ("Tuân Tử", "Thuyết Văn", "Khâm Định", "Tứ Trụ", "Nhân Tướng"):
        nfc = unicodedata.normalize("NFC", kw)
        nfd = unicodedata.normalize("NFD", kw)
        assert nfc != nfd
        r_nfc = client.get("/api/library/restored-books/search", params={"q": nfc})
        r_nfd = client.get("/api/library/restored-books/search", params={"q": nfd})
        assert r_nfc.status_code == 200 and r_nfd.status_code == 200
        assert r_nfc.json()["total_hits"] > 0, kw
        assert r_nfd.json()["total_hits"] == r_nfc.json()["total_hits"], kw
        assert [h["offset"] for h in r_nfd.json()["hits"]] == [h["offset"] for h in r_nfc.json()["hits"]], kw

    db_path = tmp_path / "wiki.sqlite3"
    con = sqlite3.connect(db_path)
    con.execute(
        """
        CREATE TABLE concept_index (
            concept_id TEXT, canonical_vi TEXT, canonical_zh TEXT,
            aliases TEXT, short_note TEXT, category TEXT, school TEXT
        )
        """
    )
    con.executemany(
        "INSERT INTO concept_index VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            ("c1", "Tử Vi", "紫微", "Đế tinh", "Sao chính trong lá số.", "sao", "tu_vi"),
            ("c2", "Thái Âm", "太陰", "Mặt trăng", "Biểu trưng chiều sâu.", "sao", "tu_vi"),
            ("c3", "Hóa Lộc", "化祿", "Lộc", "Sắc thái thuận lợi.", "hoa", "tu_vi"),
        ],
    )
    con.commit()
    con.close()
    monkeypatch.setattr(api_main, "YI_WIKI_DB", str(db_path))

    for kw in ("Tử Vi", "Thái Âm", "Hóa Lộc"):
        nfc = unicodedata.normalize("NFC", kw)
        nfd = unicodedata.normalize("NFD", kw)
        assert nfc != nfd
        s_nfc = client.get("/api/yi-publishing/wiki/search", params={"q": nfc})
        s_nfd = client.get("/api/yi-publishing/wiki/search", params={"q": nfd})
        assert s_nfc.status_code == 200 and s_nfd.status_code == 200
        assert len(s_nfc.json()["matches"]) == 1, kw
        assert s_nfd.json()["matches"] == s_nfc.json()["matches"], kw

    for kw in ("Tử Vi", "Thái Âm"):
        nfc = unicodedata.normalize("NFC", kw)
        nfd = unicodedata.normalize("NFD", kw)
        l_nfc = client.get("/api/yi-publishing/wiki/lookup", params={"vi": nfc})
        l_nfd = client.get("/api/yi-publishing/wiki/lookup", params={"vi": nfd})
        assert l_nfc.status_code == 200 and l_nfd.status_code == 200
        assert len(l_nfc.json()["matches"]) == 1, kw
        assert l_nfd.json()["matches"] == l_nfc.json()["matches"], kw
