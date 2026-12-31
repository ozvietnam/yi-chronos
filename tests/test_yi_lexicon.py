"""Tests for engine.yi_lexicon — store, parser, ingestion stub, distill stub."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def _isolated_db(monkeypatch, tmp_path):
    """Isolate lexicon DB per test."""
    tmp_db = tmp_path / "lexicon.sqlite3"
    monkeypatch.setattr("engine.yi_lexicon.store._DB_PATH", tmp_db)
    yield


# ─── Schema + CRUD ──────────────────────────────────────────────────────────


def test_bootstrap_creates_tables():
    from engine.yi_lexicon import stats
    s = stats()
    assert s["concepts"] == 0
    assert s["mappings"] == 0


def test_add_and_get_concept():
    from engine.yi_lexicon import add_concept, get_concept

    c = add_concept(
        canonical_vi="lá",
        canonical_zh="葉", canonical_en="leaf",
        concept_type="object",
        aliases=["lá cây"],
        schools=["mai_hoa", "common"],
        confidence=0.95,
    )
    assert c.concept_id is not None
    assert c.canonical_vi == "lá"
    assert "lá cây" in c.aliases

    fetched = get_concept(canonical_vi="lá")
    assert fetched is not None and fetched.concept_id == c.concept_id


def test_add_concept_idempotent_on_duplicate():
    from engine.yi_lexicon import add_concept

    c1 = add_concept(canonical_vi="dương", concept_type="concept")
    c2 = add_concept(canonical_vi="dương", concept_type="concept")
    assert c1.concept_id == c2.concept_id


def test_add_mapping():
    from engine.yi_lexicon import add_concept, add_mapping, mappings_for

    c = add_concept(canonical_vi="lá", concept_type="object")
    m = add_mapping(c.concept_id, "ngu_hanh", "mộc",
                    reasoning_vi="Lá là phần của cây", confidence=0.9)
    assert m.mapping_id is not None

    mappings = mappings_for(c.concept_id)
    assert len(mappings) == 1
    assert mappings[0].dim_value == "mộc"


def test_reverse_lookup():
    from engine.yi_lexicon import add_concept, add_mapping, reverse_lookup_concepts

    for name in ["lá", "hoa", "cỏ"]:
        c = add_concept(canonical_vi=name, concept_type="object")
        add_mapping(c.concept_id, "ngu_hanh", "mộc")

    hits = reverse_lookup_concepts("ngu_hanh", "mộc")
    assert len(hits) == 3
    assert {c.canonical_vi for c in hits} == {"lá", "hoa", "cỏ"}


def test_search_concepts_fts():
    from engine.yi_lexicon import add_concept, search_concepts

    add_concept(canonical_vi="lá rơi", concept_type="phenomenon")
    add_concept(canonical_vi="hoa nở", concept_type="phenomenon")
    add_concept(canonical_vi="lá xanh", concept_type="object")

    hits = search_concepts("lá")
    assert len(hits) >= 2
    assert any("lá" in h.canonical_vi for h in hits)


def test_search_schools_filter():
    from engine.yi_lexicon import add_concept, search_concepts

    add_concept(canonical_vi="quẻ Càn", concept_type="symbol",
                schools=["mai_hoa"])
    add_concept(canonical_vi="Day Master", concept_type="concept",
                schools=["bat_tu"])

    mai_hoa_hits = search_concepts("Càn", schools=["mai_hoa"])
    assert any("Càn" in h.canonical_vi for h in mai_hoa_hits)


# ─── Core seed ───────────────────────────────────────────────────────────────


def test_seed_all_loads_bedrock():
    from engine.yi_lexicon.core_seed import seed_all

    result = seed_all()
    assert result["concepts"] >= 50    # 5 hành × 5 dims + 8 quẻ + 10 can + 12 chi + ...
    assert result["mappings"] >= 100
    # Some core dim types should be populated
    assert "ngu_hanh" in result["mappings_by_dim"]
    assert "bat_quai" in result["mappings_by_dim"]


def test_seed_8_bat_quai():
    from engine.yi_lexicon import reverse_lookup_concepts
    from engine.yi_lexicon.core_seed import seed_all

    seed_all()
    # Each of the 8 trigrams should be discoverable
    for trigram in ("Càn", "Khôn", "Chấn", "Tốn", "Khảm", "Ly", "Cấn", "Đoài"):
        hits = reverse_lookup_concepts("bat_quai", trigram)
        assert hits, f"No concept maps to bat_quai={trigram}"


def test_seed_5_ngu_hanh_each_has_color():
    from engine.yi_lexicon import reverse_lookup_concepts
    from engine.yi_lexicon.core_seed import seed_all

    seed_all()
    for elem in ("mộc", "hỏa", "thổ", "kim", "thủy"):
        hits = reverse_lookup_concepts("ngu_hanh", elem)
        assert any(h.concept_type == "color" for h in hits), (
            f"{elem} has no color concept"
        )


# ─── Parser ──────────────────────────────────────────────────────────────────


def test_parser_extracts_numbers_arabic_and_vi():
    from engine.yi_lexicon.parser import _extract_numbers

    assert _extract_numbers("9h sáng 2 lá") == [9, 2]
    assert 2 in _extract_numbers("hai chiếc lá rơi")
    # Combined
    nums = _extract_numbers("3h sáng có hai cốc nước")
    assert 3 in nums and 2 in nums


def test_parser_extracts_time():
    from engine.yi_lexicon.parser import _extract_time

    assert "9h" in _extract_time("9h sáng đi làm").lower()
    assert _extract_time("không có giờ") is None


def test_interpret_observation_full_pipeline():
    """The flagship anh-example: 9h sáng 2 lá rơi"""
    from engine.yi_lexicon.core_seed import seed_all
    from engine.yi_lexicon.parser import interpret_observation

    seed_all()
    ctx = interpret_observation("9h sáng em ra đường gặp hai chiếc lá rơi")
    assert ctx.numbers_extracted == [9, 2]
    assert ctx.time_context is not None and "9h" in ctx.time_context
    # Lexicon should match lá + rơi + sáng + đường + gặp
    matched_vis = {t.canonical_vi for t in ctx.tokens}
    assert "lá" in matched_vis
    assert "rơi" in matched_vis
    # Mai Hoa candidate should be computed
    assert ctx.mai_hoa_candidate is not None
    assert ctx.mai_hoa_candidate["upper_quai"] in (
        "Càn", "Đoài", "Ly", "Chấn", "Tốn", "Khảm", "Cấn", "Khôn"
    )
    # Dimensions should be populated
    assert "mộc" in ctx.ngu_hanh_distribution
    # Narrative should reference findings
    assert "Phát hiện" in ctx.narrative_summary


def test_interpret_handles_empty_text():
    from engine.yi_lexicon.parser import interpret_observation

    ctx = interpret_observation("")
    assert ctx.tokens == []
    assert ctx.numbers_extracted == []


# ─── Distill queue ───────────────────────────────────────────────────────────


def test_distill_queue_default_auto_accepted():
    from engine.yi_lexicon import add_distill_item, get_distill_queue

    item = add_distill_item(
        kind="new_concept",
        payload={"canonical_vi": "xe đạp", "concept_type": "object"},
        source="council:test",
        confidence=0.7,
    )
    assert item.status == "auto_accepted"

    queue = get_distill_queue(status="auto_accepted")
    assert any(i.item_id == item.item_id for i in queue)


def test_resolve_distill_item():
    from engine.yi_lexicon import add_distill_item, get_distill_queue, resolve_distill_item

    item = add_distill_item(
        kind="new_concept",
        payload={"canonical_vi": "test"},
        source="council:test",
    )
    ok = resolve_distill_item(item.item_id, status="approved", reviewer_note="anh OK")
    assert ok

    queue = get_distill_queue(status="approved")
    assert any(i.item_id == item.item_id for i in queue)


def test_resolve_distill_rejects_invalid_status():
    from engine.yi_lexicon import resolve_distill_item

    with pytest.raises(ValueError):
        resolve_distill_item(1, status="maybe")


# ─── API integration ─────────────────────────────────────────────────────────


def test_api_lexicon_stats(as_owner):
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    r = client.get("/api/yi-lexicon/stats")
    assert r.status_code == 200
    assert r.headers.get("cache-control") == "private, no-store"
    assert "concepts" in r.json()["stats"]


def test_api_interpret_anh_example(as_owner):
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    # lifespan auto-seeds — but tests use isolated DB, so manually seed first
    from engine.yi_lexicon.core_seed import seed_all
    seed_all()

    r = client.post("/api/yi-lexicon/interpret", json={
        "text": "9h sáng em gặp hai chiếc lá rơi",
    })
    assert r.status_code == 200
    ctx = r.json()["context"]
    assert ctx["numbers_extracted"] == [9, 2]
    assert ctx["mai_hoa_candidate"] is not None


def test_api_concept_crud(as_owner):
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    r = client.post("/api/yi-lexicon/concepts", json={
        "canonical_vi": "máy bay",
        "concept_type": "object",
        "schools": ["common"],
    })
    assert r.status_code == 200
    cid = r.json()["concept"]["concept_id"]

    r2 = client.post("/api/yi-lexicon/mappings", json={
        "concept_id": cid, "dim_type": "ngu_hanh", "dim_value": "kim",
        "reasoning_vi": "Máy bay là máy móc kim loại",
    })
    assert r2.status_code == 200

    r3 = client.get(f"/api/yi-lexicon/concepts/{cid}")
    assert len(r3.json()["mappings"]) == 1


def test_api_reverse_lookup(as_owner):
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    from engine.yi_lexicon.core_seed import seed_all
    seed_all()

    r = client.get("/api/yi-lexicon/reverse-lookup?dim_type=ngu_hanh&dim_value=mộc")
    assert r.status_code == 200
    results = r.json()["results"]
    assert len(results) > 0


def test_api_lexicon_and_research_require_owner_guest_and_user(monkeypatch):
    """Khóa hồi quy: mọi endpoint đột biến / nội bộ của lexicon & research từ chối khách (401) và user thường (403)."""
    from fastapi.testclient import TestClient
    import api.auth as auth
    from api.main import app

    client = TestClient(app)
    guarded = [
        ("POST", "/api/yi-lexicon/concepts", {"canonical_vi": "x", "concept_type": "object", "schools": ["common"]}),
        ("GET", "/api/yi-lexicon/concepts?q=am", None),
        ("GET", "/api/yi-lexicon/concepts/1", None),
        ("GET", "/api/yi-lexicon/reverse-lookup?dim_type=tu_vi&dim_value=tu_vi", None),
        ("POST", "/api/yi-lexicon/mappings", {"concept_id": 1, "dim_type": "ngu_hanh", "dim_value": "kim"}),
        ("POST", "/api/yi-lexicon/interpret", {"text": "test"}),
        ("POST", "/api/yi-lexicon/corpora", {"name": "c", "file_path": "/none", "school": "mai_hoa"}),
        ("POST", "/api/yi-lexicon/ingest", {"corpus_id": 1}),
        ("POST", "/api/yi-lexicon/distill", {"root_id": "r"}),
        ("POST", "/api/yi-lexicon/distill-queue/1/resolve", {"status": "approved"}),
        ("POST", "/api/yi-lexicon/conflicts/1/resolve", {"status": "dismissed"}),
        ("PATCH", "/api/yi-lexicon/library/books/1", {"notes": "x"}),
        ("POST", "/api/yi-lexicon/library/analyze", {"file_path": "/none"}),
        ("POST", "/api/yi-lexicon/library/scan-text-layers", None),
        ("GET", "/api/yi-lexicon/library/classify/1", None),
        ("POST", "/api/yi-lexicon/library/sync", None),
        ("POST", "/api/yi-lexicon/schools", {"key": "k", "vi_label": "K"}),
        ("POST", "/api/yi-lexicon/restore", {"corpus_id": 1}),
        ("PATCH", "/api/yi-lexicon/restored/1/figures/f1", {"description": "x"}),
        ("POST", "/api/yi-lexicon/restored/plan", {"corpus_id": 1}),
        ("POST", "/api/yi-lexicon/restored/plan/advance", {"corpus_id": 1, "to_phase": 2}),
        ("POST", "/api/yi-lexicon/restored/plan/batch", {"corpus_id": 1, "batch_id": "b1", "status": "done"}),
        ("POST", "/api/yi-lexicon/restored/plan/note", {"corpus_id": 1, "note": "n"}),
        ("GET", "/api/yi-lexicon/restore/ollama-status", None),
        ("POST", "/api/yi-research/run", {"query": "test"}),
        ("GET", "/api/yi-research/jobs/j1", None),
        ("GET", "/api/yi-research/jobs", None),
        ("GET", "/api/yi-research/reports/j1", None),
        ("POST", "/api/yi-research/jobs/j1/catalog-apply", None),
        ("GET", "/api/yi-lexicon/corpora", None),
        ("GET", "/api/yi-lexicon/distill-queue", None),
        ("GET", "/api/yi-lexicon/conflicts", None),
        ("GET", "/api/yi-lexicon/library", None),
        ("GET", "/api/yi-lexicon/library/books/1", None),
        ("GET", "/api/yi-lexicon/library/scan", None),
        ("GET", "/api/yi-lexicon/restore/nightly/queue", None),
        ("GET", "/api/yi-lexicon/restored/1/plan", None),
        ("GET", "/api/yi-lexicon/restored/1", None),
        ("GET", "/api/yi-lexicon/restored/1/page/1", None),
        ("GET", "/api/yi-lexicon/restored/1/translation-status", None),
        ("GET", "/api/yi-lexicon/restored/1/figure/f1", None),
        ("GET", "/api/yi-lexicon/restored/1/figures", None),
        ("GET", "/api/yi-lexicon/restored/1/hashtags", None),
        ("GET", "/api/yi-lexicon/restored/1/persons", None),
        ("GET", "/api/yi-lexicon/restored/1/search", None),
        ("GET", "/api/yi-lexicon/restored/1/wikilinks", None),
    ]

    # 1) Khách chưa đăng nhập -> 401
    monkeypatch.setattr(auth, "get_current_user", lambda request: None, raising=True)
    for method, path, payload in guarded:
        resp = client.request(method, path, json=payload) if payload is not None else client.request(method, path)
        assert resp.status_code == 401, f"guest {method} {path} got {resp.status_code}"

    # 2) User thường (role='user') -> 403
    monkeypatch.setattr(
        auth,
        "get_current_user",
        lambda request: {"user_id": 99, "email": "u@example.com", "role": "user", "display_name": "U"},
        raising=True,
    )
    for method, path, payload in guarded:
        resp = client.request(method, path, json=payload) if payload is not None else client.request(method, path)
        assert resp.status_code == 403, f"user {method} {path} got {resp.status_code}"


def test_api_lexicon_concepts_and_research_run_reject_401_before_422(monkeypatch):
    """Khóa hồi quy Ca 301: body rỗng {} không token phải trả 401/403 trước Pydantic 422."""
    from fastapi.testclient import TestClient
    import api.auth as auth
    from api.main import app

    client = TestClient(app)
    routes = ("/api/yi-lexicon/concepts", "/api/yi-research/run")

    monkeypatch.setattr(auth, "get_current_user", lambda request: None, raising=True)
    for path in routes:
        resp = client.post(path, json={})
        assert resp.status_code == 401, f"guest empty POST {path} got {resp.status_code}"
    for get_path in (
        "/api/yi-lexicon/concepts",
        "/api/yi-lexicon/concepts/1",
        "/api/yi-lexicon/reverse-lookup",
    ):
        resp = client.get(get_path)
        assert resp.status_code == 401, f"guest GET {get_path} got {resp.status_code}"

    monkeypatch.setattr(
        auth,
        "get_current_user",
        lambda request: {"user_id": 99, "email": "u@example.com", "role": "user", "display_name": "U"},
        raising=True,
    )
    for path in routes:
        resp = client.post(path, json={})
        assert resp.status_code == 403, f"user empty POST {path} got {resp.status_code}"
    for get_path in (
        "/api/yi-lexicon/concepts",
        "/api/yi-lexicon/concepts/1",
        "/api/yi-lexicon/reverse-lookup",
    ):
        resp = client.get(get_path)
        assert resp.status_code == 403, f"user GET {get_path} got {resp.status_code}"
