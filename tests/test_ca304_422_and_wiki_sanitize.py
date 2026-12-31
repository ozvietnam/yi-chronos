"""Hồi quy Ca 304: HTTP 422 cho /calculate & /api/yi-narrative, sạch dev-note wiki/ky-mon & ẩn chi phí VIP."""
from __future__ import annotations

import re

from fastapi.testclient import TestClient

import api.main as main_mod
from engine.yi_wiki.store import clean_public_concept_note, clean_public_passage_text

client = TestClient(main_mod.app)
_BAD_DEV_RE = re.compile(
    r"bookflow|master-apprentice|iron rule|qwen-vl|safety_check\.py|commit message|engine/tu_vi|cross-link|yi-chronos|paradigm",
    re.I,
)


def test_calculate_and_yi_narrative_return_422_on_bad_input() -> None:
    r1 = client.post("/calculate", json={"datetime_local": "bad"})
    assert r1.status_code == 422
    r2 = client.post("/calculate", json={"timezone": "Invalid/Zone"})
    assert r2.status_code == 422
    r3 = client.get("/api/yi-narrative", params={"datetime_local": "bad", "timezone": "bad"})
    assert r3.status_code == 422
    r_ok = client.post("/calculate", json={})
    assert r_ok.status_code == 200
    r_nar_ok = client.get("/api/yi-narrative")
    assert r_nar_ok.status_code == 200


def test_my_vip_features_hides_cost_when_unauthenticated() -> None:
    from unittest.mock import patch

    res = client.get("/api/user/my-vip-features")
    assert res.status_code == 200
    catalog = res.json()["catalog"]
    assert catalog
    for item in catalog:
        assert "cost_estimate_usd" not in item

    with (
        patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}),
        patch("engine.subscriptions.list_user_subscriptions", return_value=[]),
    ):
        res_owner = client.get("/api/user/my-vip-features")
    assert res_owner.status_code == 200
    assert all("cost_estimate_usd" in item for item in res_owner.json()["catalog"])


def test_yi_wiki_works_sanitizes_notes() -> None:
    from unittest.mock import MagicMock, patch

    fake_store = MagicMock()
    fake_store.list_works.return_value = [
        {"work_id": 9, "notes": "Tài liệu gốc cho engine `engine/ha_lac/` trong YI-CHRONOS. 608 trang, NXB Saigon 1974."}
    ]
    with patch("engine.yi_wiki.get_store", return_value=fake_store):
        res = client.get("/api/yi-wiki/works")
    assert res.status_code == 200
    notes = res.json()["works"][0]["notes"]
    assert "608 trang, NXB Saigon 1974." in notes
    assert not _BAD_DEV_RE.search(notes), notes


def test_ky_mon_wiki_has_no_paradigm_key_or_token() -> None:
    res = client.get("/api/ky-mon/wiki")
    assert res.status_code == 200
    raw = res.text
    assert "paradigm" not in raw.lower()


def test_passage_and_author_sanitizers_strip_ca304_dev_notes() -> None:
    dirty = (
        "Quẻ Mông mở đầu bằng hình ảnh nước dưới núi.\n"
        "- **Bookflow**: Q3 v1.12 mark NOT-FINAL, rebuild qua Bookflow v3.0 layout-aware OCR.\n"
        "### Bookflow refactor\n"
        "Nội dung về Master-Apprentice paradigm và Iron Rule #4, qwen-vl, safety_check.py, commit message.\n"
        "Giữ lại câu cổ văn sạch này."
    )
    cleaned = clean_public_passage_text(dirty)
    assert "Giữ lại câu cổ văn sạch này." in cleaned
    assert not _BAD_DEV_RE.search(cleaned), cleaned
    author_bio = clean_public_concept_note("Tác giả cổ học. Paradigm KHOA HỌC + Cross-link engine YI-Chronos.")
    assert not _BAD_DEV_RE.search(author_bio), author_bio
