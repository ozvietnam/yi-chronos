"""Kiểm thử hồi quy YICHRONOS-338 (2 P2 + 2 P3)."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app

_CLIENT = TestClient(app, raise_server_exceptions=False)


@pytest.mark.parametrize(
    "path",
    [
        "/api/life-timeline",
        "/api/progressed-moon-timeline",
    ],
)
def test_timeline_routes_reject_invalid_lat_lon(path: str) -> None:
    base = "1990-05-15T10:30:00"
    bad_both = {"birth_at": base, "lat": 999, "lon": 999}
    assert _CLIENT.get(path, params=bad_both).status_code == 422
    assert _CLIENT.get(path, params={"birth_at": base, "lat": -91}).status_code == 422
    assert _CLIENT.get(path, params={"birth_at": base, "lon": 181}).status_code == 422


def test_yi_wiki_author_missing_returns_404_vietnamese() -> None:
    r = _CLIENT.get("/api/yi-wiki/authors/999999")
    assert r.status_code == 404, r.text
    assert "Không tìm thấy" in str(r.json().get("detail", ""))


@pytest.mark.parametrize(
    ("url", "params"),
    [
        ("/api/yi-hermes/glossary", {"limit": -5}),
        ("/api/yi-hermes/glossary", {"limit": 0}),
        ("/api/yi-hermes/glossary", {"limit": 201}),
        ("/api/yi-publishing/wiki/search", {"q": "tu", "limit": -5}),
        ("/api/yi-publishing/wiki/search", {"q": "tu", "limit": 0}),
        ("/api/yi-publishing/wiki/search", {"q": "tu", "limit": 201}),
        ("/api/wiki-12-tang/lexicon/search", {"q": "tu", "limit": -5}),
        ("/api/wiki-12-tang/lexicon/search", {"q": "tu", "limit": 0}),
        ("/api/wiki-12-tang/lexicon/search", {"q": "tu", "limit": 101}),
        ("/api/wiki-12-tang/lexicon/search", {"q": "tu", "offset": -1}),
    ],
)
def test_limit_and_offset_negative_return_422(url: str, params: dict) -> None:
    r = _CLIENT.get(url, params=params)
    assert r.status_code == 422, f"{url} {params} -> {r.status_code}: {r.text}"


def test_lexicon_search_hides_jsonl_doc_gg_and_waves() -> None:
    from api.wiki_strata12 import _clean_public_lexicon_item

    r = _CLIENT.get("/api/wiki-12-tang/lexicon/search", params={"q": "tu", "limit": 50})
    assert r.status_code == 200, r.text
    txt = r.text
    assert ".jsonl" not in txt
    assert ".json" not in txt
    assert "urn:yi:doc_gg:" not in txt
    items = r.json().get("items", [])
    assert len(items) > 0
    for item in items:
        assert "waves" not in item

    keep = _clean_public_lexicon_item(
        {"source_origin": "西式手相學・Cheiro (1894/1900)"}
    )
    assert keep["source_origin"] == "西式手相學・Cheiro (1894/1900)"
    cleaned = _clean_public_lexicon_item(
        {
            "source_origin": "data/tuvidauso-zh/trang.jsonl (紫微斗數全書)",
            "source_urn": "urn:yi:doc_gg:tuvidauso-zh:p12:142-148",
            "waves": ["W01"],
        }
    )
    assert cleaned["source_origin"] == "紫微斗數全書"
    assert "source_urn" not in cleaned and "waves" not in cleaned
    cleaned_json = _clean_public_lexicon_item(
        {"source_origin": "mai_hoa/cau_sach.json (梅花易數)"}
    )
    assert cleaned_json["source_origin"] == "梅花易數"
