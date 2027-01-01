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


def test_309_lexicon_search_strips_copyright_lock_notes() -> None:
    import json

    for q in ("Campbell", "Cheiro 1959"):
        res = client.get("/api/wiki-12-tang/lexicon/search", params={"q": q, "limit": 5})
        assert res.status_code == 200
        body = res.json()
        assert body["total"] == 0 and body["items"] == [], (q, body)
        items_dump = json.dumps(body["items"], ensure_ascii=False).lower()
        assert "campbell" not in items_dump
        assert "cheiro 1959" not in items_dump
    clean = client.get("/api/wiki-12-tang/lexicon/search", params={"q": "字母", "limit": 5})
    assert clean.status_code == 200
    assert any(it["id"] == "than-so-thanh-am-tu-mau" for it in clean.json()["items"])
    assert "campbell" not in clean.text.lower()
    assert "cheiro 1959" not in clean.text.lower()


def test_309_owner_only_lexicon_and_nhat_ky_auth_before_422() -> None:
    from unittest.mock import patch

    with patch("api.auth.get_current_user", return_value=None):
        for url in (
            "/api/yi-lexicon/stats",
            "/api/yi-lexicon/tiers/manifest",
            "/api/yi-lexicon/tiers/current-week",
            "/api/yi-lexicon/library/stats",
        ):
            r = client.get(url)
            assert r.status_code == 401, (url, r.status_code)

        for url in (
            "/api/yi-wiki/nhat-ky/create",
            "/api/yi-wiki/nhat-ky/update-outcome/1",
            "/api/yi-wiki/nhat-ky/llm-doc-lai",
        ):
            r = client.post(url, json={})
            assert r.status_code == 401, (url, r.status_code)


def test_309_yi_wiki_works_and_guest_no_store() -> None:
    from types import SimpleNamespace
    from unittest.mock import MagicMock, patch

    fake_works = [
        {"work_id": 2, "corpus_id": None, "notes": "CHỜ ANH TÌM. Cosmology + chu kỳ vũ trụ."},
        {"work_id": 6, "corpus_id": "thieu-khang-tiet-tq", "notes": "Bản TQ — Thang Hành Dịch biên soạn, 321 pages, 500 tranh."},
        {"work_id": 9, "corpus_id": "bat-tu-ha-lac-hoc-nang", "notes": "608 trang, NXB Saigon 1974."},
        {"work_id": 18, "corpus_id": "tu_vi_tianji", "notes": "1848 trích nguyên lời; harvest Renhuai123/ziwei-doushu 2026-11-06; CC-BY-NC (phi thương mại)."},
    ]
    fake_author = SimpleNamespace(
        author_id=1, name_vi="A", name_zh="甲", tier_in_lineage=1, era="X",
        birth_year=None, death_year=None, worldview_school="", bio_summary="",
        foundational_axioms="[]", hermeneutic_style="",
    )
    fake_store = MagicMock()
    fake_store.list_works.return_value = fake_works
    fake_store.list_methods.return_value = []
    fake_store.search_concepts.return_value = []
    fake_store.get_author.return_value = fake_author
    with (
        patch("engine.yi_wiki.get_store", return_value=fake_store),
        patch("api.auth.get_current_user", return_value=None),
    ):
        rw = client.get("/api/yi-wiki/works")
        rs = client.get("/api/yi-wiki/search?q=tu")
        ra = client.get("/api/yi-wiki/authors/1")
        rp = client.get("/api/yi-wiki/passages")
    assert rw.status_code == 200 and ra.status_code == 200
    assert rw.headers.get("cache-control") == "no-store"
    for body_text, works_list in ((rw.text, rw.json()["works"]), (ra.text, ra.json()["works"])):
        for bad in ("CHỜ ANH TÌM", "thieu-khang-tiet-tq", "bat-tu-ha-lac-hoc-nang", "tu_vi_tianji", "Bản TQ", "Renhuai123", "harvest", "CC-BY-NC"):
            assert bad not in body_text, bad
        assert all(w["corpus_id"] is None for w in works_list)
        assert "608 trang, NXB Saigon 1974." in works_list[2]["notes"]
        assert "Cosmology + chu kỳ vũ trụ." in works_list[0]["notes"]
        assert "1848 trích nguyên lời" in works_list[3]["notes"]
    assert rs.headers.get("cache-control") == "no-store"
    assert "Cookie" in (rs.headers.get("vary") or "")
    for resp in (ra, rp):
        assert resp.headers.get("cache-control") == "private, no-store"
        assert "Cookie" in (resp.headers.get("vary") or "")


def test_yi_wiki_cau_chu_case_studies_and_concepts_sanitized() -> None:
    from contextlib import contextmanager
    from unittest.mock import MagicMock, patch

    from engine.yi_wiki.store import filter_public_concepts

    rc = client.get("/api/yi-wiki/cau-chu")
    assert rc.status_code == 200
    assert "Lạng Sơn" not in rc.text and "Di ngôn" not in rc.text
    assert rc.json()["cau_chu"][0]["source"] == "Chu Dịch — quẻ Tốn ☴"

    filtered = filter_public_concepts([
        {"concept_id": 1, "canonical_vi": "Quẻ Càn", "short_note": "Thuần dương.", "mentioned_in_passages": '["thieu-khang-tiet-tq:p1"]'},
        {"concept_id": 2630, "canonical_vi": "Câu chú 1", "short_note": "★ DI NGÔN: 'Gió không gãy. Gió bao quanh.' — Niệm khi bị ép."},
        {"concept_id": 2633, "canonical_vi": "Sóng", "short_note": "★ Câu mở Thầy đêm Lạng Sơn. Nguyên tắc đứng đúng vị trí."},
    ])
    assert [c["concept_id"] for c in filtered] == [1]
    assert "mentioned_in_passages" not in filtered[0]

    # Kiểm tích hợp đường HTTP /api/yi-wiki/concepts/by-name (không được KeyError 500 sau khi pop mentioned_in_passages).
    fake_by_name_conn = MagicMock()
    fake_by_name_conn.execute.return_value.fetchone.return_value = {
        "concept_id": 1,
        "canonical_vi": "Quẻ Càn",
        "aliases": '["Càn vi Thiên"]',
        "short_note": "Thuần dương.",
        "mentioned_in_passages": '["thieu-khang-tiet-tq:p1"]',
    }

    @contextmanager
    def _fake_bn_cm():
        yield fake_by_name_conn

    fake_bn_store = MagicMock()
    fake_bn_store._conn = _fake_bn_cm
    with patch("engine.yi_wiki.get_store", return_value=fake_bn_store):
        rbn = client.get("/api/yi-wiki/concepts/by-name", params={"name": "Quẻ Càn"})
    assert rbn.status_code == 200
    assert rbn.json()["status"] == "ok"
    assert rbn.json()["concept"]["aliases"] == ["Càn vi Thiên"]
    assert "mentioned_in_passages" not in rbn.json()["concept"]

    fake_by_name_conn.execute.return_value.fetchone.return_value = {
        "concept_id": 2630,
        "canonical_vi": "Câu chú 1",
        "aliases": "[]",
        "short_note": "★ DI NGÔN: 'Gió không gãy.'",
        "mentioned_in_passages": "[]",
    }
    with patch("engine.yi_wiki.get_store", return_value=fake_bn_store):
        rbn_priv = client.get("/api/yi-wiki/concepts/by-name", params={"name": "Câu chú 1"})
    assert rbn_priv.status_code == 404
    assert "Không tìm thấy" in str(rbn_priv.json().get("detail", ""))

    fake_conn = MagicMock()
    fake_conn.execute.return_value.fetchall.return_value = [
        {"case_id": 1, "inputs_recorded": "{}", "source_book": "Mai Hoa Dịch Số (VN) trang 64-66"},
        {"case_id": 2, "inputs_recorded": "{}", "source_book": "thieu-khang-tiet-tq:p19"},
    ]

    @contextmanager
    def _fake_cm():
        yield fake_conn

    fake_store = MagicMock()
    fake_store._conn = _fake_cm
    with patch("engine.yi_wiki.get_store", return_value=fake_store):
        with patch("api.auth.get_current_user", return_value=None):
            r_guest = client.get("/api/yi-wiki/case-studies")
        with patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}):
            r_owner = client.get("/api/yi-wiki/case-studies")
    assert r_guest.status_code == 200 and r_guest.headers.get("cache-control") == "no-store"
    assert [c["source_book"] for c in r_guest.json()["case_studies"]] == ["Mai Hoa Dịch Số (VN) trang 64-66", ""]
    assert "thieu-khang-tiet-tq" not in r_guest.text
    assert r_owner.status_code == 200 and r_owner.headers.get("cache-control") == "private, no-store"
    assert r_owner.json()["case_studies"][1]["source_book"] == "thieu-khang-tiet-tq:p19"


def test_yi_wiki_methods_owner_only_fail_closed() -> None:
    from types import SimpleNamespace
    from unittest.mock import MagicMock, patch

    fake_methods = [
        {"method_id": 398, "notes": "Di ngôn Thầy đêm Lạng Sơn", "source_passages": '["thieu-khang-tiet-tq:p1"]'},
    ]
    fake_author = SimpleNamespace(
        author_id=1, name_vi="A", name_zh="甲", tier_in_lineage=1, era="X",
        birth_year=None, death_year=None, worldview_school="", bio_summary="",
        foundational_axioms="[]", hermeneutic_style="",
    )
    fake_store = MagicMock()
    fake_store.list_methods.return_value = fake_methods
    fake_store.list_works.return_value = []
    fake_store.list_passages.return_value = []
    fake_store.get_author.return_value = fake_author

    with patch("engine.yi_wiki.get_store", return_value=fake_store):
        with patch("api.auth.get_current_user", return_value=None):
            rm_guest = client.get("/api/yi-wiki/methods")
            ra_guest = client.get("/api/yi-wiki/authors/1")
        with patch("api.auth.get_current_user", return_value={"user_id": 2, "role": "user"}):
            rm_user = client.get("/api/yi-wiki/methods")
            ra_user = client.get("/api/yi-wiki/authors/1")
        with patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}):
            rm_owner = client.get("/api/yi-wiki/methods")
            ra_owner = client.get("/api/yi-wiki/authors/1")

    assert rm_guest.status_code == 401
    assert rm_user.status_code == 403
    assert ra_guest.status_code == 200 and ra_guest.json()["methods"] == []
    assert ra_user.status_code == 200 and ra_user.json()["methods"] == []
    assert "Lạng Sơn" not in ra_guest.text and "thieu-khang-tiet-tq" not in ra_guest.text
    assert rm_owner.status_code == 200 and len(rm_owner.json()["methods"]) == 1
    assert rm_owner.headers.get("cache-control") == "private, no-store"
    assert "Cookie" in (rm_owner.headers.get("vary") or "")
    assert ra_owner.status_code == 200 and len(ra_owner.json()["methods"]) == 1


def test_clean_public_concept_note_strips_wired_and_phase12_dev_markers() -> None:
    from engine.yi_wiki.store import filter_public_concepts

    cleaned = filter_public_concepts([
        {
            "id": 275,
            "vi": "Suy",
            "note": "Phase 6/12. Day Master bắt đầu suy giảm sau đỉnh. Điểm 0.",
        },
        {
            "id": 8419,
            "vi": "Đế Vương",
            "note": "Phase 5/12. Day Master cực thịnh — đỉnh điểm. Điểm +3. Đỉnh trước khi suy.",
        },
        {
            "id": 9233,
            "vi": "Nữ Mệnh Cốt Tủy Phú",
            "note": "Bài phú khẩu quyết trong Tử Vi Đẩu Số Toàn Thư. Wired vào engine tinh_duyen (nu_menh_co_van) 2026-07-02.",
        },
    ])
    assert [c["id"] for c in cleaned] == [275, 8419, 9233]
    assert cleaned[0]["note"] == "Giai đoạn 6/12. Nhật Chủ bắt đầu suy giảm sau đỉnh."
    assert cleaned[1]["note"] == "Giai đoạn 5/12. Nhật Chủ cực thịnh — đỉnh điểm. Đỉnh trước khi suy."
    assert cleaned[2]["note"] == "Bài phú khẩu quyết trong Tử Vi Đẩu Số Toàn Thư."
    for c in cleaned:
        low = c["note"].lower()
        assert "phase " not in low and "day master" not in low and "wired vào engine" not in low and "điểm " not in low
