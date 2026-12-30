# -*- coding: utf-8 -*-
"""Regression test for QA Ca 303b: zero internal/dev leaks across all 64 Kinh Dịch hexagrams, cards & /daily."""
from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_wiki.luan_sau_kinhdich import (
    build_hexagram_graph,
    extract_hao_cards,
    get_daily_hexagram,
    get_hexagram,
    list_hexagrams,
)

_ROOT = Path(__file__).resolve().parents[1]
_LEAK_RE = re.compile(
    r"(?:Bookflow|YI-CHRONOS|Iron\s+Rule|\bparadigm\b|Cross-ref|engine/[a-z0-9_./]+|"
    r"\bEngine\s+(?:lesson|output|external_omen|phe_menh_sau|cảnh\s+báo|vs\s+Engine|tech\s+debt|có\s+quyền)|"
    r"\bengine\s+(?:interpret\.py|sage)\b|Anh\s*\+\s*em|Anh\s+chọn|Q3\s+v\d|"
    r"yi_lexicon|ho_warning|phe_menh_sau|external_omen|interpret\.py|safety_check\.py|"
    r"filler\s+rác|Master-Apprentice|Privacy\s+paradigm|mot-viec-bom-mot-lan|"
    r"privacy\s+incident|audit\s+privacy|blame-free\s+postmortem|PR\s+approved|"
    r"ticket\s+linked|hot\s+feature|pre-prod\s+check|double-test|layout-aware\s+OCR|"
    r"retry-loop|fix\s+root\s+cause|LLM\s+output|Trị\s+bug|Engine\s+debug|"
    r"engine\s+architecture|Trình\s+Di\s+nguyên\s+tắc|—\s+nguyên\s+tắc\s+(?:giao thoa|thiên hạ|CỐT)|"
    r"Áp\s+dụng\s+modern|newbie\s+engineer|co-founder|\bfounder\b|\bCEO\b|\bengine\b|"
    r"bug\s+(?:recurring|nhỏ|fix\s+delay)|open\s+source|family-business|"
    r"series\s+f|crisis\s+comms|vc\s+seed)",
    re.I,
)


def test_all_64_hexagrams_list_and_detail_clean() -> None:
    items = list_hexagrams()
    assert len(items) == 64
    leaks: list[str] = []
    for h in items:
        m = _LEAK_RE.search(h["description"])
        if m:
            leaks.append(f"list#{h['number']}:{m.group(0)}")
        d = get_hexagram(str(h["number"]))
        assert d is not None
        assert d["routing_keys"] == []
        for field in ("description", "body_markdown"):
            hit = _LEAK_RE.search(d[field])
            if hit:
                leaks.append(f"detail#{h['number']}.{field}:{hit.group(0)}")
    assert leaks == [], leaks[:15]


def test_hao_cards_and_daily_clean() -> None:
    cards = extract_hao_cards()
    assert len(cards) >= 300
    leaks = []
    for c in cards:
        for field in ("front", "back"):
            hit = _LEAK_RE.search(c[field])
            if hit:
                leaks.append(f"card#{c['card_id']}.{field}:{hit.group(0)}")
    assert leaks == [], leaks[:15]

    daily = get_daily_hexagram("2026-12-31")
    assert not _LEAK_RE.search(daily.get("daily_excerpt", ""))
    client = TestClient(app)
    r = client.get("/api/yi-wiki/kinh-dich/daily?date=2026-12-31")
    assert r.status_code == 200
    assert not _LEAK_RE.search(r.json()["deprecation_warning"])


def test_graph_preserves_crossref_edges_and_vue_clean() -> None:
    g = build_hexagram_graph()
    assert len(g["nodes"]) == 64
    assert len(g["edges"]) >= 120

    # Đảm bảo không cắt mất Kinh văn cổ điển (Quẻ 38 Khuê phải giữ Lời Tượng)
    khue = get_hexagram("38")
    assert khue is not None
    assert "象曰" in khue["body_markdown"] and "đồng mà khác" in khue["body_markdown"]

    browser = (_ROOT / "client/webapp/src/components/wiki/KinhDichBrowser.vue").read_text(encoding="utf-8")
    assert "Khóa định tuyến" not in browser
    hsr = (_ROOT / "client/webapp/src/components/wiki/HaoSpacedRepetition.vue").read_text(encoding="utf-8")
    assert "Đang tải cards..." not in hsr
