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


def test_passage_sanitizer_strips_ca304e_ngo_tat_to_dev_notes() -> None:
    sample = (
        "# Quẻ 2 — Khôn 坤\n"
        "Khí Âm mới sinh ở dưới, hãy còn rất nhỏ.\n"
        "→ **Cross-ref**: Đây là gốc của BƯỚC 3 NGOẠI ỨNG trong Mai Hoa (engine `interpret.py`). Khi user gieo quẻ.\n"
        "- Phê mệnh DeepSeek V4 Pro mới em chỉnh tone về Việt thuần = Bạch Bí.\n"
        "### Mai Hoa Sage SOUL refactor 2026-05-18 (v0.14)\n"
        "- Anh chọn em (Claude) làm đồng tác giả 2026-05-18.\n"
        "- Em \"quan vật\" (audit `/api/yi-hermes/*` endpoints) → trace ra leak founder data.\n"
        "> — Em (Claude), 2026-05-27, học trò Thiệu Khang Tiết, đi với Anh.\n"
        "Giữ lại nguyên văn Lời Kinh sạch."
    )
    cleaned = clean_public_passage_text(sample)
    assert "Khí Âm mới sinh ở dưới, hãy còn rất nhỏ." in cleaned
    assert "Giữ lại nguyên văn Lời Kinh sạch." in cleaned
    for tok in ("interpret.py", "DeepSeek", "SOUL", "refactor", "Claude", "/api/", "founder", "em chỉnh tone", "user"):
        assert tok.lower() not in cleaned.lower(), f"Còn rò {tok}: {cleaned}"


def test_concept_and_author_sanitizers_preserve_valid_history_and_terms() -> None:
    assert clean_public_concept_note("Đường — đồng tác giả Thôi Bối Đồ.") == "Đường — đồng tác giả Thôi Bối Đồ."
    assert (
        clean_public_concept_note("Đồng tác giả + biên tập 'Dự đoán theo Tứ trụ' với Thiệu Vĩ Hoa.")
        == "Đồng tác giả + biên tập 'Dự đoán theo Tứ trụ' với Thiệu Vĩ Hoa."
    )
    trolley = "_Hiện đại_: Đưa case study mơ hồ về đạo đức (kiểu trolley problem) → xem họ ưu tiên giá trị nào."
    assert clean_public_concept_note(trolley) == trolley
    assert clean_public_concept_note("Phase 1/12. Trường Sinh.") == "Phase 1/12. Trường Sinh."


def test_restored_books_has_no_en_suffix_in_titles_or_categories() -> None:
    res = client.get("/api/library/restored-books/list")
    assert res.status_code == 200
    books = res.json()["books"]
    for b in books:
        assert "(EN)" not in str(b.get("title") or ""), b
        assert "(EN)" not in str(b.get("category") or ""), b
        assert "(EN)" not in str(b.get("subject_label") or ""), b


def test_chan_dung_get_hides_raw_chuan_phai_value_error() -> None:
    from unittest.mock import patch

    with (
        patch("api.auth.require_user", return_value={"user_id": 1, "role": "user"}),
        patch("engine.hermes_service._resolve_entry", return_value=(1, {"birth_iso": "1990-01-01T08:00"})),
    ):
        res = client.get("/api/chan-dung", params={"person_key": "self", "tu_hoa_phai": "SECRET_RAW_PHAI"})
    assert res.status_code == 422
    assert "SECRET_RAW_PHAI" not in res.text
    assert res.json()["detail"] == "Phái Tứ Hóa không hợp lệ."
