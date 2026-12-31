"""Hồi quy: search_passages_hybrid làm sạch vết nội bộ (Iron Rule / paradigm) trong raw_text."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from unittest.mock import patch

from engine.yi_wiki.store import WikiStore, clean_public_passage_text


def test_clean_public_passage_text_preserves_cheng_yi_and_drops_dev_lines() -> None:
    tiets = (
        '# Quẻ 60 — Tiết\n'
        '> _"Mọi sự cũng phải có đốt."_ — Trình Di paradigm\n'
        '## Lời Kinh\nTiết, hanh.'
    )
    cleaned_tiets = clean_public_passage_text(tiets)
    assert "paradigm" not in cleaned_tiets.lower()
    assert "— Trình Di" in cleaned_tiets
    assert "Mọi sự cũng phải có đốt." in cleaned_tiets
    assert "Tiết, hanh." in cleaned_tiets

    mong = (
        'Quẻ THỨ TƯ. "Mông" = mờ tối, trẻ thơ chưa mở mang. '
        '**Quẻ tâm pháp gốc của Master-Apprentice paradigm**. '
        'Chứa lời "Sơ phệ cốc" — **GỐC TRỰC TIẾP** của Iron Rule #4 quy tắc TÂM ("một việc chỉ bói một lần").'
    )
    cleaned_mong = clean_public_passage_text(mong)
    assert "Iron Rule" not in cleaned_mong
    assert "paradigm" not in cleaned_mong.lower()
    assert "Master-Apprentice" not in cleaned_mong
    assert '"Mông" = mờ tối' in cleaned_mong


def test_search_passages_hybrid_fts_fallback_cleans_iron_rule_and_paradigm() -> None:
    store = WikiStore.__new__(WikiStore)
    fake_hits = [
        {
            "passage_id": 1,
            "corpus_id": "kinh-dich-tron-bo-ngo-tat-to",
            "topic": "Quẻ 4 — Mông",
            "raw_text": (
                "Quẻ Mông — tinh thần cầu học.\n"
                "**Quẻ tâm pháp gốc của Master-Apprentice paradigm**.\n"
                'Chứa lời "Sơ phệ cốc" — **GỐC TRỰC TIẾP** của Iron Rule #4 quy tắc TÂM.\n'
                "## Lời Kinh\nMông hanh."
            ),
        },
        {
            "passage_id": 2,
            "corpus_id": "kinh-dich-tron-bo-ngo-tat-to",
            "topic": "Quẻ 60 — Tiết",
            "raw_text": "Mọi sự phải có tiết độ — Trình Di paradigm\n\n## Lời Kinh\nTiết, hanh.",
        },
        {
            "passage_id": 3,
            "corpus_id": "kinh-dich-tron-bo-ngo-tat-to",
            "topic": "Quẻ 1 — Càn",
            "raw_text": "Càn: nguyên hanh lợi trinh.",
        },
    ]
    with (
        patch.object(store, "search_passages", return_value=fake_hits),
        patch("engine.yi_wiki.embeddings.embed_one", return_value=None),
    ):
        out = store.search_passages_hybrid("Iron", limit=6)
    assert len(out) == 3
    for row in out:
        txt = row["raw_text"]
        assert "Iron Rule" not in txt, txt
        assert "paradigm" not in txt.lower(), txt
    assert "Mông hanh." in out[0]["raw_text"]
    assert "— Trình Di" in out[1]["raw_text"]
    assert "Tiết, hanh." in out[1]["raw_text"]
    assert out[2]["raw_text"] == "Càn: nguyên hanh lợi trinh."

    with patch.object(store, "search_passages", return_value=fake_hits):
        assert store.search_passages_hybrid("Iron", limit=0) == []
        assert store.search_passages_hybrid("Iron", limit=-1) == []

    # Làm sạch cả cột topic nếu lỡ chứa vết nội bộ
    dirty_topic = [
        {
            "passage_id": 99,
            "corpus_id": "c",
            "topic": "Master-Apprentice paradigm",
            "raw_text": "Nội dung sạch.",
        }
    ]
    with (
        patch.object(store, "search_passages", return_value=dirty_topic),
        patch("engine.yi_wiki.embeddings.embed_one", return_value=None),
    ):
        cleaned = store.search_passages_hybrid("paradigm", limit=2)
    assert len(cleaned) == 1
    assert "paradigm" not in cleaned[0]["topic"].lower()


def test_search_passages_hybrid_rrf_path_cleans_and_skips_empty() -> None:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE passages (passage_id INTEGER PRIMARY KEY, corpus_id TEXT, topic TEXT, raw_text TEXT)")
    conn.execute("INSERT INTO passages VALUES (10, 'c', 'Dev', 'Iron Rule #4 only note.')")
    conn.execute("INSERT INTO passages VALUES (11, 'c', 'Dev2', 'Master-Apprentice paradigm.')")
    conn.execute("INSERT INTO passages VALUES (12, 'c', 'Chu', 'Chu Hy nói rất rõ — Chu Hy paradigm')")

    store = WikiStore.__new__(WikiStore)

    class _FakeCursor:
        def fetchall(self):
            return [{"passage_id": 10}, {"passage_id": 11}, {"passage_id": 12}]

    class _ConnProxy:
        def execute(self, sql, params=()):
            if "passages_vec" in sql:
                return _FakeCursor()
            return conn.execute(sql, params)

    @contextmanager
    def _proxy_conn():
        yield _ConnProxy()

    with (
        patch.object(store, "search_passages", return_value=[]),
        patch.object(store, "_vec_available", return_value=True),
        patch.object(store, "_conn", _proxy_conn),
        patch("engine.yi_wiki.embeddings.embed_one", return_value=[0.1, 0.2]),
    ):
        out = store.search_passages_hybrid("Iron", limit=1)
    conn.close()
    assert len(out) == 1
    assert out[0]["passage_id"] == 12
    assert "paradigm" not in out[0]["raw_text"].lower()
    assert "— Chu Hy" in out[0]["raw_text"]


def test_filter_public_concepts_cleans_9190_and_ocr_tags() -> None:
    from engine.yi_wiki.store import filter_public_concepts

    items = [
        {
            "concept_id": 9190,
            "canonical_vi": "Phương Đồ Quẻ-Vận (key đọc bảng)",
            "vi": "Phương Đồ Quẻ-Vận (key đọc bảng)",
            "short_note": (
                "Bảng phối 64 quẻ. "
                "Bảng đầy đủ là HÌNH — trích cho engine v2 phải render qwen-VL. "
                "Công thức sinh số: ×12,×30 luân phiên (tr.235)."
            ),
            "thuan_viet_giai": (
                "Bảng vuông xếp 64 quẻ. "
                "Bảng đầy đủ là HÌNH — engine v2 phải render bằng qwen-VL mới đọc trọn."
            ),
            "first_seen_corpus": "hoang-cuc-kinh-the-thuong",
        },
        {
            "concept_id": 5747,
            "canonical_vi": "Ngang Kim thư",
            "short_note": "Loại thư tịch cổ bàn về ngũ hành.",
            "tags_json": '["tu_vi", "ngũ-hành", "ocr-nghi"]',
            "first_seen_corpus": "tuvidauso-zh-q1q3q4",
        },
        {
            "concept_id": 8003,
            "canonical_vi": "Tang",
            "short_note": "Không rõ, có thể là sai chính tả?",
            "thuan_viet_giai": "Mục bị mờ nghĩa, nhiều khả năng do lỗi nhập liệu/OCR. Chưa đủ căn cứ.",
            "first_seen_corpus": "mai-hoa-dich-so-q1q2",
        },
    ]
    out = filter_public_concepts(items)
    assert len(out) == 3
    c9190, c5747, c8003 = out
    assert "(key đọc bảng)" not in c9190["canonical_vi"]
    assert "(key đọc bảng)" not in c9190["vi"]
    assert "engine v2" not in c9190["short_note"].lower()
    assert "qwen-vl" not in c9190["short_note"].lower()
    assert "×12,×30" in c9190["short_note"]
    assert "engine v2" not in c9190["thuan_viet_giai"].lower()
    assert "ocr-nghi" not in c5747["tags_json"]
    assert "nhập liệu/ocr" not in c8003["thuan_viet_giai"].lower()


def test_clean_public_passage_text_blocks_cross_ref_and_is_linear_time() -> None:
    import time

    sample = (
        "Quẻ Mông mở sáng. "
        "Xem cross-ref mục 12 và safety_check.py (ho_warning, yi_lexicon, engine sage). "
        "Giữ lại lời kinh."
    )
    cleaned = clean_public_passage_text(sample)
    for bad in ("cross-ref", "safety_check.py", "ho_warning", "yi_lexicon", "engine sage"):
        assert bad not in cleaned.lower(), (bad, cleaned)
    assert "Quẻ Mông mở sáng." in cleaned
    assert "Giữ lại lời kinh." in cleaned

    # Bảo toàn tiêu đề/chú giải cổ thư khi thay 'Cross-ref' → 'Tham chiếu'
    assert clean_public_passage_text("## Cross-ref Tiên Nho") == "## Tham chiếu Tiên Nho"
    # Khớp test_ca303_security_privacy_500.py:121 + giữ khoảng trắng Unicode trong ngoặc
    assert clean_public_passage_text("Cung gốc lập lá số (Iron Rule #4).") == "Cung gốc lập lá số."
    assert clean_public_passage_text("Đoạn có (\xa0Iron Rule #4).") == "Đoạn có."
    assert clean_public_passage_text("Phần A; (Iron Rule #4); Phần B.") == "Phần A;; Phần B."

    # Kiểm đúng 2 ca O(n^2) thật trên origin/main (1.72-1.77s -> tuyến tính, nới ngưỡng 0.5s tránh flaky runner CI)
    adv_paren = "a" + (" " * 40000) + "(Iron Rule #4"
    adv_semi = "a" + (" " * 40000) + "; iron rule foo"
    t0 = time.perf_counter()
    clean_public_passage_text(adv_paren)
    clean_public_passage_text(adv_semi)
    assert (time.perf_counter() - t0) < 0.5
