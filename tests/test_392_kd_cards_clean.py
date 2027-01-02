# -*- coding: utf-8 -*-
"""Regression test for Ca 392 [392-KD-CARDS-01]: zero raw Markdown ** or * markers in Kinh Dịch cards & daily_excerpt."""
from __future__ import annotations

import datetime

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_wiki.luan_sau_kinhdich import (
    _strip_markdown_stars,
    extract_hao_cards,
    get_daily_hexagram,
)


def test_strip_markdown_stars_preserves_text() -> None:
    assert _strip_markdown_stars("**Trên cứng (Kiền)** dưới hiểm") == "Trên cứng (Kiền) dưới hiểm"
    assert _strip_markdown_stars("Điểm *nhấn* và **đậm**") == "Điểm nhấn và đậm"
    assert _strip_markdown_stars("2 * 3") == "2 * 3"
    assert _strip_markdown_stars("") == ""


def test_all_hao_cards_have_no_markdown_bold_or_italic_stars() -> None:
    cards = extract_hao_cards()
    assert len(cards) == 343
    dirty: list[str] = []
    for c in cards:
        for field in ("front", "back"):
            val = str(c.get(field, ""))
            if "**" in val or "*" in val:
                dirty.append(f"{c['lookup_key']}.{field}")
    assert dirty == [], f"Raw Markdown stars remain in cards: {dirty[:10]}"

    # Spot-check cards called out in Ca 392 still retain their meaningful content
    by_key = {c["lookup_key"]: c for c in cards}
    assert "Điểm sâu sắc nhất quẻ Khôn" in by_key["2.1"]["back"]
    assert "váng rắn sẽ đến" in by_key["2.1"]["back"]
    assert "3 đức đất" in by_key["2.2"]["back"]
    assert "Bàn hoàn" in by_key["3.1"]["back"]
    assert "Bao hoang" in by_key["11.2"]["back"]


def test_all_64_daily_excerpts_have_no_markdown_stars() -> None:
    seen: dict[int, str] = {}
    d0 = datetime.date(2026, 1, 1)
    for offset in range(400):
        iso = (d0 + datetime.timedelta(days=offset)).isoformat()
        data = get_daily_hexagram(iso)
        num = data["number"]
        if num not in seen:
            seen[num] = str(data.get("daily_excerpt", ""))
        if len(seen) == 64:
            break

    assert len(seen) == 64
    dirty = [num for num, ex in sorted(seen.items()) if "**" in ex or "*" in ex]
    assert dirty == [], f"Raw Markdown stars remain in daily_excerpt for hexagrams: {dirty}"


def test_public_endpoints_cards_and_daily_clean() -> None:
    client = TestClient(app)

    r_cards = client.get("/api/yi-wiki/kinh-dich/cards")
    assert r_cards.status_code == 200
    body_cards = r_cards.json()
    assert body_cards["total"] == 343
    assert all("**" not in c["front"] and "**" not in c["back"] for c in body_cards["cards"])

    r_daily = client.get("/api/yi-wiki/kinh-dich/daily?date=2026-12-31")
    assert r_daily.status_code == 200
    excerpt = r_daily.json().get("daily_excerpt", "")
    assert "**" not in excerpt and "*" not in excerpt
