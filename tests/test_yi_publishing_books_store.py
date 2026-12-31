"""Tests for engine.yi_publishing.books_store.

Uses tmp_path fixture to isolate each test from real data.
"""
from __future__ import annotations

import json
import threading
from pathlib import Path

import pytest

from engine.yi_publishing.books_store import (
    BooksStore,
    derive_stage,
    slugify,
    stage_label,
)


@pytest.fixture
def store(tmp_path: Path) -> BooksStore:
    """Fresh BooksStore rooted in tmp_path."""
    return BooksStore(project_root=tmp_path)


# ─── slugify ──────────────────────────────────────────────────────────────────


def test_slugify_basic():
    assert slugify("Tử Vi Đẩu Số") == "tu-vi-au-so"


def test_slugify_removes_special_chars():
    assert slugify("Q1 — Phú Thái Vi") == "q1-phu-thai-vi"


def test_slugify_max_length():
    long = "a" * 100
    assert len(slugify(long)) == 64


def test_slugify_empty():
    assert slugify("") == ""


# ─── derive_stage ─────────────────────────────────────────────────────────────


def test_derive_stage_uploaded():
    assert derive_stage(0, 0) == 1


def test_derive_stage_ocr_running():
    assert derive_stage(45, 0) == 4


def test_derive_stage_ocr_done_no_translation():
    assert derive_stage(100, 0) == 4


def test_derive_stage_translating():
    assert derive_stage(100, 50) == 5


def test_derive_stage_ready_publish():
    assert derive_stage(100, 100) == 6


def test_stage_label_known():
    assert stage_label(1) == "Thêm sách gốc"
    assert stage_label(5) == "Dịch thuật"


def test_stage_label_unknown():
    assert stage_label(99) == "Không xác định"


# ─── add_book ─────────────────────────────────────────────────────────────────


def test_add_book_persists_to_json(store: BooksStore):
    book = store.add_book(book_id="test-q1", title_vi="Sách Test", language="zh")
    assert book["book_id"] == "test-q1"
    assert book["stage"] == 1
    assert book["progress"]["ocr_pct"] == 0
    assert store.store_path.exists()

    raw = json.loads(store.store_path.read_text(encoding="utf-8"))
    assert raw["version"] == 1
    assert len(raw["books"]) == 1
    assert raw["books"][0]["book_id"] == "test-q1"


def test_add_book_rejects_duplicate_book_id(store: BooksStore):
    store.add_book(book_id="dup", title_vi="A", language="zh")
    with pytest.raises(ValueError, match="already exists"):
        store.add_book(book_id="dup", title_vi="B", language="zh")


def test_add_book_allows_reuse_after_soft_delete(store: BooksStore):
    store.add_book(book_id="reusable", title_vi="A", language="zh")
    store.delete_book("reusable", soft=True)
    # Should be allowed since soft-deleted books are filtered
    book = store.add_book(book_id="reusable", title_vi="B", language="zh")
    assert book["title_vi"] == "B"


def test_add_book_requires_title(store: BooksStore):
    with pytest.raises(ValueError, match="title_vi"):
        store.add_book(book_id="x", title_vi="", language="zh")


def test_add_book_validates_language(store: BooksStore):
    with pytest.raises(ValueError, match="language"):
        store.add_book(book_id="x", title_vi="T", language="es")


def test_add_book_requires_book_id(store: BooksStore):
    with pytest.raises(ValueError, match="book_id"):
        store.add_book(book_id="", title_vi="T", language="zh")


# ─── get_book / load_books ────────────────────────────────────────────────────


def test_get_book_returns_none_for_missing(store: BooksStore):
    assert store.get_book("nonexistent") is None


def test_load_books_filters_deleted_by_default(store: BooksStore):
    store.add_book(book_id="a", title_vi="A", language="zh")
    store.add_book(book_id="b", title_vi="B", language="zh")
    store.delete_book("a", soft=True)

    active = store.load_books()
    assert len(active) == 1
    assert active[0]["book_id"] == "b"

    all_books = store.load_books(include_deleted=True)
    assert len(all_books) == 2


def test_book_exists_excludes_deleted(store: BooksStore):
    store.add_book(book_id="a", title_vi="A", language="zh")
    assert store.book_exists("a") is True
    store.delete_book("a", soft=True)
    assert store.book_exists("a") is False


# ─── update_book ──────────────────────────────────────────────────────────────


def test_update_book_only_changes_specified_fields(store: BooksStore):
    store.add_book(book_id="x", title_vi="Old", author="A1", language="zh")
    updated = store.update_book("x", title_vi="New")
    assert updated["title_vi"] == "New"
    assert updated["author"] == "A1"  # unchanged
    assert updated["updated_at"] >= updated["created_at"]


def test_update_book_rejects_unknown_fields(store: BooksStore):
    store.add_book(book_id="x", title_vi="A", language="zh")
    with pytest.raises(ValueError, match="Cannot update"):
        store.update_book("x", weird_field="oops")


def test_update_book_missing_raises_keyerror(store: BooksStore):
    with pytest.raises(KeyError):
        store.update_book("ghost", title_vi="X")


# ─── delete_book ──────────────────────────────────────────────────────────────


def test_delete_book_soft_sets_flag(store: BooksStore):
    store.add_book(book_id="x", title_vi="A", language="zh")
    assert store.delete_book("x", soft=True) is True
    b = store.get_book("x")
    assert b is not None
    assert b["deleted"] is True


def test_delete_book_hard_removes_entry(store: BooksStore):
    store.add_book(book_id="x", title_vi="A", language="zh")
    assert store.delete_book("x", soft=False) is True
    assert store.get_book("x") is None


def test_delete_book_returns_false_for_missing(store: BooksStore):
    assert store.delete_book("ghost") is False


# ─── concurrency ──────────────────────────────────────────────────────────────


def test_concurrent_writes_use_lock(store: BooksStore):
    """Spawn 10 threads each adding 1 book; all should succeed without corruption."""
    errors = []

    def worker(i: int):
        try:
            store.add_book(book_id=f"book-{i}", title_vi=f"T{i}", language="zh")
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert errors == [], f"Concurrency errors: {errors}"
    assert len(store.load_books()) == 10


# ─── corrupt JSON recovery ────────────────────────────────────────────────────


def test_corrupt_json_backed_up_and_recovered(store: BooksStore):
    # Write garbage
    store.store_path.write_text("{not json", encoding="utf-8")
    # Reading should not raise — should backup + return empty
    books = store.load_books()
    assert books == []
    # Backup file exists
    backups = list(store.store_dir.glob("books.corrupt-*.json"))
    assert len(backups) == 1


# ─── recompute_progress ──────────────────────────────────────────────────────


def _setup_mineru_output(project_root: Path, book_id: str, *, pages: int, lines_per_page: int):
    """Synthesize MinerU output structure for testing recompute_progress."""
    book_dir = project_root / "data" / "yi_publishing_mineru" / book_id / "auto"
    book_dir.mkdir(parents=True, exist_ok=True)

    # content_list_v2.json — array, each entry = 1 page
    v2 = [[{"type": "text", "text": "x"}] for _ in range(pages)]
    (book_dir / f"{book_id}_content_list_v2.json").write_text(
        json.dumps(v2, ensure_ascii=False), encoding="utf-8"
    )

    # middle.json — has pdf_info with blocks/lines (for total lines count)
    middle = {
        "pdf_info": [
            {
                "preproc_blocks": [
                    {"lines": [{"spans": []} for _ in range(lines_per_page)]}
                ]
            }
            for _ in range(pages)
        ]
    }
    (book_dir / f"{book_id}_middle.json").write_text(
        json.dumps(middle, ensure_ascii=False), encoding="utf-8"
    )


def _setup_translations(
    project_root: Path, book_id: str, *, lines_done: int, schema: str = "production"
):
    """Synthesize translation region files with N completed lines.

    Two schemas supported:
      - "production" (real): {"lines": {"r1-l001": {"text_vi": "...", "status": ...}}}
      - "legacy" (older spec): {"lines": [{"line_id": ..., "translation": {"text_vi": ...}}]}
    """
    trans_dir = (
        project_root / "data" / "yi_publishing" / "translations" / book_id / "p0001"
    )
    trans_dir.mkdir(parents=True, exist_ok=True)

    if schema == "production":
        region_data = {
            "lines": {
                f"r1-l{i:03d}": {
                    "text_vi": "đã dịch",
                    "status": "auto",
                    "translator": "test",
                    "version": 1,
                }
                for i in range(lines_done)
            }
        }
    elif schema == "legacy":
        region_data = {
            "lines": [
                {"line_id": f"r1-l{i:03d}", "translation": {"text_vi": "đã dịch"}}
                for i in range(lines_done)
            ]
        }
    else:
        raise ValueError(f"Unknown schema: {schema}")

    (trans_dir / "r001.json").write_text(
        json.dumps(region_data, ensure_ascii=False), encoding="utf-8"
    )


def test_recompute_progress_empty_book(store: BooksStore):
    store.add_book(book_id="empty", title_vi="E", language="zh", page_count=100)
    book = store.recompute_progress("empty")
    assert book["progress"]["ocr_pct"] == 0
    assert book["progress"]["translation_pct"] == 0
    assert book["stage"] == 1


def test_recompute_progress_partial_ocr(store: BooksStore):
    store.add_book(book_id="partial", title_vi="P", language="zh", page_count=10)
    _setup_mineru_output(store.project_root, "partial", pages=5, lines_per_page=4)

    book = store.recompute_progress("partial")
    assert book["progress"]["ocr_pages_done"] == 5
    assert book["progress"]["ocr_pages_total"] == 10
    assert book["progress"]["ocr_pct"] == 50.0
    assert book["progress"]["translation_lines_total"] == 20
    assert book["progress"]["translation_pct"] == 0
    assert book["stage"] == 4  # ocr in progress


def test_recompute_progress_ocr_done_translating(store: BooksStore):
    store.add_book(book_id="trans", title_vi="T", language="zh", page_count=5)
    _setup_mineru_output(store.project_root, "trans", pages=5, lines_per_page=4)
    _setup_translations(store.project_root, "trans", lines_done=10)

    book = store.recompute_progress("trans")
    assert book["progress"]["ocr_pct"] == 100.0
    assert book["progress"]["translation_lines_done"] == 10
    assert book["progress"]["translation_lines_total"] == 20
    assert book["progress"]["translation_pct"] == 50.0
    assert book["stage"] == 5


def test_recompute_progress_full_done(store: BooksStore):
    store.add_book(book_id="full", title_vi="F", language="zh", page_count=2)
    _setup_mineru_output(store.project_root, "full", pages=2, lines_per_page=3)
    _setup_translations(store.project_root, "full", lines_done=6)

    book = store.recompute_progress("full")
    assert book["progress"]["ocr_pct"] == 100.0
    assert book["progress"]["translation_pct"] == 100.0
    assert book["stage"] == 6


def test_recompute_progress_legacy_schema(store: BooksStore):
    """Older translation files use array+nested translation.text_vi schema."""
    store.add_book(book_id="legacy", title_vi="L", language="zh", page_count=2)
    _setup_mineru_output(store.project_root, "legacy", pages=2, lines_per_page=3)
    _setup_translations(
        store.project_root, "legacy", lines_done=4, schema="legacy"
    )

    book = store.recompute_progress("legacy")
    assert book["progress"]["translation_lines_done"] == 4
    assert book["progress"]["translation_lines_total"] == 6


def test_recompute_progress_production_schema_with_status(store: BooksStore):
    """Production schema: lines is dict {line_id: {text_vi, status, ...}}.

    Counts entries with non-empty text_vi.
    """
    store.add_book(book_id="prod", title_vi="P", language="zh", page_count=1)
    _setup_mineru_output(store.project_root, "prod", pages=1, lines_per_page=5)

    trans_dir = (
        store.project_root / "data" / "yi_publishing" / "translations" / "prod" / "p0001"
    )
    trans_dir.mkdir(parents=True, exist_ok=True)
    # Mix: 3 done, 2 empty
    region_data = {
        "lines": {
            "r1-l001": {"text_vi": "Khang Tiết...", "status": "auto"},
            "r1-l002": {"text_vi": "thuyết Dịch", "status": "approved"},
            "r1-l003": {"text_vi": "", "status": "pending"},
            "r1-l004": {"status": "pending"},  # no text_vi field at all
            "r1-l005": {"text_vi": "third line", "status": "draft"},
        }
    }
    (trans_dir / "r001.json").write_text(
        json.dumps(region_data, ensure_ascii=False), encoding="utf-8"
    )

    book = store.recompute_progress("prod")
    assert book["progress"]["translation_lines_done"] == 3
    assert book["progress"]["translation_lines_total"] == 5
    assert book["progress"]["translation_pct"] == 60.0


def test_recompute_progress_missing_book_raises(store: BooksStore):
    with pytest.raises(KeyError):
        store.recompute_progress("ghost")


# ─── semantic_reflow & 5-layer quality gate (PR #149 live-site fixtures) ──────


def test_reflow_and_quality_gate_on_pr149_live_fixtures(tmp_path: Path, caplog):
    import logging
    from fastapi.testclient import TestClient

    from api import main as api_main
    from engine.yi_publishing import books_store as bs_mod
    from engine.yi_publishing import jobs as jobs_mod
    from engine.yi_publishing.semantic_reflow import (
        is_noise_line,
        is_test_fragment_book,
        load_errata_jsonl,
        reflow_ocr_lines_to_passages,
        select_cleanest_source,
        source_priority_rank,
        validate_five_layer_passage,
    )

    fixture_path = (
        Path(__file__).resolve().parent.parent
        / "docs/nghien-cuu/du-lieu-thi-diem/vong-thu-go-nghen-dich-sach-thu-vien.json"
    )
    data = json.loads(fixture_path.read_text(encoding="utf-8"))
    raw_lines = data["page21ReflowComparison"]["beforeRawLinesSample"]

    # 1. Reflow stitches 定局 and 魁钺 across physical MinerU lines and logs malformed JSONL lines
    errata_file = tmp_path / "_sua_han.jsonl"
    errata_file.write_text(
        "{bad json line\n"
        + json.dumps({"wrong": "行藏靡定", "right": "行藏靡定"}, ensure_ascii=False)
        + "\n"
        + json.dumps({"wrong": "重羊逐禄存", "right": "重羊逐祿存"}, ensure_ascii=False)
        + "\n",
        encoding="utf-8",
    )
    with caplog.at_level(logging.WARNING):
        errata = load_errata_jsonl(errata_file)
    assert any("dòng hỏng" in r.message for r in caplog.records)
    reflowed = reflow_ocr_lines_to_passages(
        raw_lines
        + [
            {"regionId": "r999", "type": "text", "zh": "全套定价：188,00元"},
            {"type": "text", "zh": "Không đè tiêu đề."},
        ],
        errata=errata,
    )
    texts = [p["han_co_text"] for p in reflowed["passages"]]
    assert any("星更躔度，数分定局。" in t for t in texts), texts
    dinh_cuc = next(p for p in reflowed["passages"] if "数分定局。" in p["han_co_text"])
    assert len(dinh_cuc["source_line_ids"]) == 2
    assert any("君子哉魁钺" in t for t in texts), texts
    assert any("重羊逐祿存" in t for t in texts), texts
    assert any(p["type"] == "fragment" and p["han_co_text"] == "Không đè tiêu đề." for p in reflowed["passages"])
    assert reflowed["stats"]["dropped_noise_count"] == 1
    assert reflowed["stats"]["errata_applied_count"] == 1

    # Empty input is handled safely
    assert reflow_ocr_lines_to_passages([])["stats"]["output_passages"] == 0

    # 2. Gate blocks live transliteration posing as Vietnamese translation & duplicate commentary
    bad_live = validate_five_layer_passage({
        "viShownAsMain": raw_lines[1]["viShownAsMain"],
        "hanVietRef": raw_lines[1]["viShownAsMain"],
        "luanGiai": raw_lines[6]["luanGiai"],
    }, prev_commentary=raw_lines[7]["luanGiai"])
    assert bad_live["ok"] is False
    assert "TRANSLITERATION_POSING_AS_TRANSLATION" in bad_live["codes"]
    assert "DUPLICATE_COMMENTARY" in bad_live["codes"]
    assert bad_live["transliteration_overlap"] == 1.0

    # Empty translation & fortune-telling in commentary + negated disclaimer check
    assert "EMPTY_TRANSLATION" in validate_five_layer_passage({})["codes"]
    assert "FORTUNE_TELLING_TONE" in validate_five_layer_passage({
        "viShownAsMain": "Phân tích bình thường.",
        "luanGiai": "Bạn chắc chắn sẽ giàu nứt vách!",
    })["codes"]
    assert "FORTUNE_TELLING_TONE" not in validate_five_layer_passage({
        "viShownAsMain": "Không nên phán kiểu chắc chắn sẽ giàu nứt vách.",
    })["codes"]

    # 3. Gate approves all 4 verified 5-layer pilot passages from PR #149
    for p in data["fiveLayerReaderPilot"]:
        res = validate_five_layer_passage(p)
        assert res["ok"] is True, (p["passageId"], res)
        assert res["transliteration_overlap"] < 0.70

    # 4. Noise price precision + linear-time ReDoS guard (40k chars < 200ms)
    import time as _time
    assert is_noise_line("188,00元") is True
    assert is_noise_line("Có 3,50 nguyên nhân dẫn tới sự thay đổi.") is False
    for bad_input, expected in (
        ("định giá" + " " * 40000 + "x", False),
        ("định giá: " + "1" * 40000 + "x", True),
        ("1" * 40000 + ".00 x", False),
    ):
        t0 = _time.perf_counter()
        assert is_noise_line(bad_input) is expected
        assert (_time.perf_counter() - t0) < 0.2
    noise_check = validate_five_layer_passage({"viShownAsMain": "Toàn bộ định giá: 188,00 nguyên"})
    assert "PRICE_OR_BOILERPLATE_NOISE" in noise_check["codes"]
    trunc_check = validate_five_layer_passage({"viShownAsMain": "Tử Vi tại mệnh, Tài,"})
    assert "TRUNCATED_SENTENCE" in trunc_check["codes"]

    # 5. Source priority: lop_chu / text-layer > markitdown > ocr+gemma / tesseract (+ tie-break on "250 trang")
    assert source_priority_rank("tesseract-vie-300dpi") == 1
    assert source_priority_rank("text-layer") == 3
    same_tier = select_cleanest_source([
        {"id": "short-ocr", "extractor": "ocr", "total_pages": 100},
        {"id": "long-ocr", "primaryExtractor": "tesseract-vie-300dpi", "total_pages": "250 trang"},
    ])
    assert same_tier["id"] == "long-ocr"
    best = select_cleanest_source([
        {"id": "gemma-ocr", "primaryExtractor": "tesseract-vie-300dpi", "total_pages": "250 trang", "chars": 600000},
        {"id": "clean-text", "extractor": "lop_chu", "total_pages": 180, "chars": 400000},
        {"id": "md", "extractor": "markitdown", "total_pages": 200, "chars": 450000},
    ])
    assert best["id"] == "clean-text"

    # 6. Test fragment detection & GET /api/yi-publishing/books?hide_test=true|false
    assert is_test_fragment_book("q3-first5") is True
    assert is_test_fragment_book("q3-pages6-15") is True
    assert is_test_fragment_book("tuvidauso-zh") is False

    test_store = BooksStore(project_root=tmp_path)
    test_store.add_book(book_id="tuvidauso-zh", title_vi="Tử Vi Toàn Thư", language="zh")
    test_store.add_book(book_id="q3-first5", title_vi="Mai Hoa thử 5 trang", language="zh")
    test_jobs = jobs_mod.JobsStore(project_root=tmp_path)
    orig_store, orig_jobs, orig_mineru = bs_mod.get_store, jobs_mod.get_default_store, api_main.MINERU_OUTPUT_ROOT
    from unittest.mock import patch

    try:
        bs_mod.get_store = lambda: test_store
        jobs_mod.get_default_store = lambda: test_jobs
        api_main.MINERU_OUTPUT_ROOT = tmp_path / "no_mineru"
        client = TestClient(api_main.app)
        with patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}):
            all_resp = client.get("/api/yi-publishing/books")
            assert all_resp.status_code == 200
            rows = all_resp.json()["books"]
            by_id = {b["book_id"]: b["is_test_fragment"] for b in rows}
            assert by_id == {"tuvidauso-zh": False, "q3-first5": True}
            assert all("has_dich_lai" in b and "dich_lai_pages_count" in b for b in rows)
            filtered = client.get("/api/yi-publishing/books?hide_test=true")
            assert filtered.status_code == 200
            assert [b["book_id"] for b in filtered.json()["books"]] == ["tuvidauso-zh"]
    finally:
        bs_mod.get_store, jobs_mod.get_default_store, api_main.MINERU_OUTPUT_ROOT = orig_store, orig_jobs, orig_mineru


def test_recompute_progress_clamps_overflowing_line_counts(store: BooksStore):
    """Không để màn hình hiện 7.100/6.984 (>100%) khi file dịch có nhiều line_id hơn middle.json."""
    store.add_book(book_id="over", title_vi="O", language="zh", page_count=1)
    _setup_mineru_output(store.project_root, "over", pages=1, lines_per_page=4)
    _setup_translations(store.project_root, "over", lines_done=7)

    book = store.recompute_progress("over")
    assert book["progress"]["translation_lines_total"] == 4
    assert book["progress"]["translation_lines_done"] == 4
    assert book["progress"]["raw_translation_lines_done"] == 7
    assert book["progress"]["translation_pct"] == 100.0
    assert book["stage"] == 6
