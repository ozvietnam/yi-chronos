"""Tests for YI-Hermes — concierge agent."""

from __future__ import annotations

import pytest

from engine.ai.kanban_council import HERMES_BIN

# /api/yi-hermes/chat + glossary write endpoints are login/owner gated.
pytestmark = pytest.mark.usefixtures("as_owner")

# Route sang council spawn task qua CLI Hermes thật; không có binary thì bỏ qua thay vì đỏ giả.
needs_hermes = pytest.mark.skipif(
    not HERMES_BIN.exists(),
    reason="thiếu binary Hermes (vendor/hermes-agent) — không có ở máy dev, CI hay image",
)


@pytest.fixture
def force_mock_hermes_provider(monkeypatch):
    """Ép đường LLM của Hermes chat về Mock.

    Hai test tra thuật ngữ bên dưới chỉ đi đường nhanh (glossary) khi DB thuật ngữ
    đã có dữ liệu. Ở checkout sạch (glossary rỗng) chúng rơi xuống đường LLM, và vì
    test_ai_council để lại key giả trong registry nên sẽ gọi thật ra
    api.anthropic.com / api.deepseek.com. Ghim Mock để không bao giờ ra mạng.
    """
    import engine.yi_hermes.chat as chat_mod
    from engine.ai.registry import get_registry

    mock = get_registry().get("mock")
    monkeypatch.setattr(
        chat_mod, "_provider_for_hermes", lambda: (mock, "mock-v1"), raising=True,
    )
    return mock


# ─── Librarian ────────────────────────────────────────────────────────────────


def test_librarian_lists_7_modules():
    from engine.yi_hermes import get_librarian

    lib = get_librarian()
    modules = lib.list_modules()
    assert len(modules) == 7


def test_librarian_schools_summary():
    from engine.yi_hermes import get_librarian

    sch = get_librarian().schools_summary()
    assert sch["total"] == 7
    assert len(sch["dong"]) == 6
    assert len(sch["tay"]) == 1
    assert "Mai Hoa" in sch["dong"][0] or "Tử Vi" in str(sch["dong"])


def test_librarian_find_by_name():
    from engine.yi_hermes import get_librarian

    results = get_librarian().find_by_name_vi("Tử Vi")
    assert len(results) >= 1
    assert any("Tử Vi" in m.name_vi for m in results)


# ─── Glossary ─────────────────────────────────────────────────────────────────


def test_glossary_seeded_with_core_terms():
    from engine.yi_hermes import get_glossary_store

    store = get_glossary_store()
    assert store.count() >= 50

    # Core terms must exist
    for term in ("Dụng Thần", "Nhật chủ", "Thập Thần", "Hổ quái", "Cung Mệnh"):
        t = store.get(term)
        assert t is not None, f"Missing term: {term}"
        assert t.short_def
        assert t.long_def


def test_glossary_search_fuzzy():
    from engine.yi_hermes import get_glossary_store

    results = get_glossary_store().search("hổ", limit=5)
    assert len(results) >= 1
    # Both Mai Hoa + Liên Hoa have Hổ quái
    names = [r.term_vi for r in results]
    assert any("Hổ" in n for n in names)


def test_glossary_modules_distribution():
    from engine.yi_hermes import get_glossary_store

    dist = get_glossary_store().modules_summary()
    expected = {"bat_tu", "tu_vi", "lien_hoa", "luc_hao", "ha_lac", "mai_hoa", "western", "shared"}
    assert set(dist.keys()) == expected


def test_glossary_upsert_and_delete():
    from engine.yi_hermes import GlossaryTerm, get_glossary_store

    store = get_glossary_store()
    term = GlossaryTerm(
        term_vi="Test Term Xyz",
        term_zh="测试",
        module="shared",
        short_def="Test definition",
        long_def="Longer test definition for unit testing.",
        example="Test example",
        see_also=["Nhật chủ"],
    )
    store.upsert(term)
    assert store.get("Test Term Xyz") is not None

    # Delete
    assert store.delete("Test Term Xyz")
    assert store.get("Test Term Xyz") is None


# ─── Chat engine ──────────────────────────────────────────────────────────────


def test_chat_greeting():
    from engine.yi_hermes import HermesChat, HermesContext

    chat = HermesChat()
    r = chat.send(user_message="chào em", context=HermesContext())
    assert r["intent"] == "greeting"
    assert r["provider"] == "local"
    assert "Hermes" in r["content"]


def test_chat_greeting_with_context():
    from engine.yi_hermes import HermesChat, HermesContext

    chat = HermesChat()
    r = chat.send(
        user_message="hi",
        context=HermesContext(
            active_tab="bat-tu",
            active_person_name="Test Person",
        ),
    )
    assert "Test Person" in r["content"]
    assert "Bát Tự" in r["content"]


def test_chat_glossary_hit_for_known_term(force_mock_hermes_provider):
    from engine.yi_hermes import HermesChat, HermesContext

    chat = HermesChat()
    r = chat.send(user_message="Dụng Thần", context=HermesContext())
    assert r["intent"] == "glossary_hit"
    assert "Dụng Thần" in r["content"]
    assert "Nhật chủ" in r["content"]  # cross-ref


@needs_hermes
def test_chat_route_to_council_keyword():
    """Council-keyword triggers auto-spawn (legacy `suggest_council` flag removed
    after v2 wiring — now returns council_root_id directly).
    """
    import os, subprocess
    from engine.ai import kanban_council as kc
    from engine.yi_hermes import HermesChat, HermesContext

    chat = HermesChat()
    r = chat.send(
        user_message="Em muốn tranh luận về có nên đổi nghề không?",
        context=HermesContext(),
    )
    try:
        assert r["intent"] == "route_to_council"
        # v2: spawned a real kanban consultation
        assert "council_root_id" in r
        assert r["council_sages"]  # at least one sage selected
    finally:
        # Cleanup the spawned tasks so daemon doesn't actually run them
        env = os.environ.copy()
        env["HERMES_HOME"] = str(kc.HERMES_HOME)
        session = kc.load_session(r["council_root_id"])
        if session:
            for tid in list(session.sage_task_ids.values()) + [session.arbiter_id]:
                subprocess.run(
                    [str(kc.HERMES_BIN), "kanban", "archive", tid],
                    env=env, capture_output=True, text=True,
                )


# ─── API endpoints ────────────────────────────────────────────────────────────


def test_api_yi_hermes_modules():
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    r = client.get("/api/yi-hermes/modules")
    assert r.status_code == 200
    payload = r.json()
    assert len(payload["modules"]) == 7
    assert payload["summary"]["total"] == 7


def test_api_yi_hermes_glossary_list():
    import re
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    r = client.get("/api/yi-hermes/glossary")
    assert r.status_code == 200
    payload = r.json()
    assert payload["count"] >= 50
    bad_re = re.compile(
        r"\b(pattern|phase|tagged|overlay|natal|chart|real-time|framework|layer|day master|day stem|"
        r"transit|aspects?|progressions?|secondary|conjunction|sextile|square|trine|opposition|"
        r"saturn return|uranus opposition|sun trine jupiter|sun square saturn|solar return)\b",
        re.IGNORECASE,
    )
    for term in payload["terms"]:
        assert not bad_re.search(str(term.get("term_vi") or "")), ("term_vi", term["term_vi"])
        for rel in term.get("see_also") or []:
            assert not bad_re.search(str(rel)), (term["term_vi"], "see_also", rel)
        for f in ("short_def", "long_def", "example"):
            assert not bad_re.search(str(term.get(f) or "")), (term["term_vi"], f, term.get(f))


def test_public_glossary_labels_and_reverse_lookup(monkeypatch):
    import urllib.parse
    from fastapi.testclient import TestClient
    from api.main import app
    import engine.yi_hermes as yi_hermes_pkg
    from engine.yi_hermes.chat import _format_related
    from engine.yi_hermes.glossary import GlossaryTerm, clean_public_glossary_dict, resolve_public_glossary_key

    cleaned = clean_public_glossary_dict({
        "term_vi": "Progressions",
        "module": "western",
        "short_def": "Bản đồ sao tiến triển",
        "long_def": "Secondary progressions: Khác transit (real-time astronomy), progressions là tiến triển nội tâm.",
        "example": "Sun trine Jupiter; Conjunction (0°); Day stem.",
        "see_also": ["Transit", "Solar return", "Aspect", "Natal chart"],
    })
    assert cleaned["term_vi"] == "Tiến vận"
    assert cleaned["see_also"] == ["Quá cảnh", "Hồi quy Mặt Trời", "Góc chiếu", "Lá số gốc"]
    assert "progressions" not in cleaned["long_def"].lower()
    assert "Tiến vận thứ cấp:" in cleaned["long_def"]
    assert "tiến vận là" in cleaned["long_def"]
    assert "Mặt Trời tam hợp Mộc Tinh" in cleaned["example"]
    assert "Hội hợp (0°)" in cleaned["example"]
    assert "Can ngày" in cleaned["example"]
    assert resolve_public_glossary_key("Góc chiếu") == "Aspect"
    assert resolve_public_glossary_key("góc chiếu") == "Aspect"
    rel_text = _format_related([
        GlossaryTerm("Aspect", "相位", "western", "s", "l"),
        GlossaryTerm("Progressions", "推運", "western", "s", "l"),
    ])
    assert rel_text == "**Có thể anh cũng tìm:** Góc chiếu, Tiến vận"

    aspect_term = GlossaryTerm(
        "Aspect",
        "相位",
        "western",
        "Góc quan hệ giữa 2 hành tinh",
        "5 aspect chính: Conjunction (0°, hòa hợp).",
        see_also=["Transit", "Natal chart"],
    )

    class _StubStore:
        def get(self, key: str):
            return aspect_term if key == "Aspect" else None

        def list_all(self):
            return [aspect_term]

        def search(self, query: str, limit: int = 30):
            q = query.casefold()
            if q in aspect_term.term_vi.casefold() or q in aspect_term.short_def.casefold():
                return [aspect_term][:limit]
            return []

    monkeypatch.setattr(yi_hermes_pkg, "get_glossary_store", lambda: _StubStore())
    monkeypatch.setattr("engine.yi_hermes.chat.get_glossary_store", lambda: _StubStore())

    client = TestClient(app)
    enc_vi = urllib.parse.quote("Góc chiếu")
    r = client.get(f"/api/yi-hermes/glossary/term/{enc_vi}")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["term"]["term_vi"] == "Góc chiếu"
    assert body["term"]["see_also"] == ["Quá cảnh", "Lá số gốc"]
    assert "5 góc chiếu chính:" in body["term"]["long_def"]

    # Tương thích ngược khóa gốc và ca not_found
    r_raw = client.get("/api/yi-hermes/glossary/term/Aspect")
    assert r_raw.status_code == 200 and r_raw.json()["term"]["term_vi"] == "Góc chiếu"
    r_miss = client.get("/api/yi-hermes/glossary/term/KhongTonTai")
    assert r_miss.status_code == 404 and "KhongTonTai" in r_miss.json()["detail"]

    # Tìm kiếm theo nhãn tiếng Việt và hỏi Hermes chat
    r_search = client.get(f"/api/yi-hermes/glossary/search?q={urllib.parse.quote('góc chiếu')}")
    assert r_search.status_code == 200
    sb = r_search.json()
    assert sb["count"] == 1 and sb["terms"][0]["term_vi"] == "Góc chiếu"

    from engine.yi_hermes.chat import _try_glossary_lookup

    ans = _try_glossary_lookup("Góc chiếu là gì?")
    assert ans is not None and ans.startswith("**Góc chiếu**")


def test_api_yi_hermes_glossary_list_by_module():
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    r = client.get("/api/yi-hermes/glossary?module=bat_tu")
    assert r.status_code == 200
    payload = r.json()
    assert all(t["module"] == "bat_tu" for t in payload["terms"])


def test_api_yi_hermes_glossary_search():
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    r = client.get("/api/yi-hermes/glossary/search?q=Nhật")
    assert r.status_code == 200
    payload = r.json()
    assert payload["count"] >= 1
    assert any("Nhật" in t["term_vi"] for t in payload["terms"])


def test_api_yi_hermes_glossary_term_lookup():
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    # URL-encoded "Dụng Thần"
    import urllib.parse
    encoded = urllib.parse.quote("Dụng Thần")
    r = client.get(f"/api/yi-hermes/glossary/term/{encoded}")
    assert r.status_code == 200
    payload = r.json()
    assert payload["status"] == "ok"
    assert payload["term"]["term_vi"] == "Dụng Thần"


def test_api_yi_hermes_chat_greeting():
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    r = client.post("/api/yi-hermes/chat", json={
        "user_message": "chào em",
        "context": {"active_tab": "bat-tu"},
    })
    assert r.status_code == 200
    payload = r.json()
    assert payload["response"]["intent"] == "greeting"


def test_api_yi_hermes_chat_term_lookup(force_mock_hermes_provider):
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    r = client.post("/api/yi-hermes/chat", json={
        "user_message": "Cách Cục",
    })
    assert r.status_code == 200
    payload = r.json()
    assert payload["response"]["intent"] == "glossary_hit"
