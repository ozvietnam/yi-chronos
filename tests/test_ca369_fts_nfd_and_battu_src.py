"""Khóa hồi quy P3-3 (#1815) & Ca 369: _fts_query/yi-wiki-search NFC và SOURCE_REF Bát Tự thuần Việt."""
from __future__ import annotations

import unicodedata


def test_fts_query_nfd_equals_nfc() -> None:
    from engine.yi_wiki.store import WikiStore

    for kw in ("Tử Vi", "Thái Âm", "Hóa Lộc", "Dụng Thần"):
        nfc = unicodedata.normalize("NFC", kw)
        nfd = unicodedata.normalize("NFD", kw)
        assert nfc != nfd
        assert WikiStore._fts_query(nfd) == WikiStore._fts_query(nfc)
    assert WikiStore._fts_query(unicodedata.normalize("NFD", "Tử Vi")) == '"Tử" OR "Vi"'


def test_yi_wiki_search_route_normalizes_nfd_to_nfc(monkeypatch) -> None:
    from fastapi.testclient import TestClient
    import api.main as api_main
    import engine.yi_wiki.store as store_mod

    seen: list[str] = []

    class _FakeStore:
        def search_concepts(self, q, limit=20):
            seen.append(q)
            return []

        def search_passages(self, q, limit=20):
            seen.append(q)
            return []

    monkeypatch.setattr(store_mod, "get_store", lambda: _FakeStore())
    client = TestClient(api_main.app)
    nfd = unicodedata.normalize("NFD", "Tử Vi")
    nfc = unicodedata.normalize("NFC", "Tử Vi")
    r = client.get("/api/yi-wiki/search", params={"q": nfd})
    assert r.status_code == 200
    assert seen and all(unicodedata.is_normalized("NFC", s) and s == nfc for s in seen)


def test_bat_tu_source_ref_plain_vi() -> None:
    from engine.bat_tu.cast import SOURCE_REF

    assert "canonical" not in SOURCE_REF.lower()
    assert "tradition" not in SOURCE_REF.lower()
    assert "Tử Bình Chân Thuyên" in SOURCE_REF
