"""Kiểm thử Mốc 7–8 Mũi C: khử trùng danh mục sách, W04, falseFriendVi, kiểm chéo 0đ & nạp Thiết Bản."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.yi_lexicon import corpus_waves
from engine.yi_library import unified_catalog
from engine.yi_publishing.books_store import BooksStore
from scripts import audit_w01_w04_cross_model_0d as aud
from scripts import export_thiet_ban_gpu_batch as exp_tb
from scripts import import_thiet_ban_gpu_translations as imp_tb


def test_unified_catalog_loads_w04_and_deduplicates_deterministically(tmp_path: Path):
    entries = unified_catalog.load_lexicon_4cot()
    assert len(entries) >= 450
    w04_entries = [e for e in entries if e["sourceFile"] == "yi-corpus-w04-lexicon-4-cot.json"]
    assert len(w04_entries) == 90

    sample_books = [
        {"book_id": "tv-ocr", "title_vi": "Tử Vi Toàn Thư", "hanzi_title": "紫微斗數全書", "extractor": "ocr+gemma", "chars": 1000},
        {"book_id": "tv-clean", "title_vi": "Tử Vi Toàn Thư", "hanzi_title": "紫微斗數全書", "extractor": "lop_chu", "chars": 8000},
        {"book_id": "bt-dup-1", "title_vi": "Tứ Trụ", "source_pdf": "books/tu-tru.pdf", "extractor": "markitdown", "chars": 5000},
        {"book_id": "bt-dup-2", "title_vi": "Tứ Trụ Bản Cũ", "canonical_slug": "tu-tru-cu", "source_pdf": "books/tu-tru.pdf", "extractor": "markitdown", "chars": 3000},
        {"book_id": "mh-unique", "title_vi": "Mai Hoa", "extractor": "markitdown", "chars": 2000},
    ]
    res = unified_catalog.deduplicate_book_catalog(sample_books)
    assert res["input_count"] == 5
    assert res["dedup_count"] == 3
    assert res["duplicates_removed"] == 2
    by_id = {b["book_id"]: b for b in res["books"]}
    assert "tv-clean" in by_id and by_id["tv-clean"]["aliases"] == ["tv-ocr"]
    assert "bt-dup-1" in by_id and by_id["bt-dup-1"]["aliases"] == ["bt-dup-2"]
    assert "mh-unique" in by_id

    # Hồi quy P2: b0 có canonical_slug không được chặn b1/b2 cùng fallback title_vi gộp nhau; bản ghi rỗng không gộp chung.
    edge_books = [
        {"book_id": "b0", "canonical_slug": "slug-a", "title_vi": "Kinh Dịch"},
        {"book_id": "b1", "title_vi": "Kinh Dịch", "chars": 500},
        {"book_id": "b2", "title_vi": "Kinh Dịch", "chars": 900},
        {"book_id": "", "title_vi": ""},
        {"book_id": "   ", "title_vi": ""},
    ]
    edge_res = unified_catalog.deduplicate_book_catalog(edge_books)
    assert edge_res["dedup_count"] == 4
    edge_ids = {b["book_id"]: b for b in edge_res["books"]}
    assert "b0" in edge_ids and "b2" in edge_ids and edge_ids["b2"]["aliases"] == ["b1"]

    store = BooksStore(project_root=tmp_path)
    store.add_book(book_id="a1", title_vi="Trích Thiên Tủy", hanzi_title="滴天髓", page_count=100)
    store.add_book(book_id="a2", title_vi="Trích Thiên Tủy Bản 2", hanzi_title="滴天髓", page_count=200)
    rep = store.deduplicated_report()
    assert rep["duplicates_removed"] == 1
    assert rep["books"][0]["book_id"] == "a2"
    assert rep["books"][0]["aliases"] == ["a1"]


def test_corpus_waves_false_friend_audit_real_and_synthetic(tmp_path: Path):
    real = corpus_waves.audit_false_friend_duplicates(include_full_ttt=True)
    assert real["duplicateGroupCount"] == 0
    assert real["totalEntriesWithFalseFriend"] >= 360

    (tmp_path / "yi-corpus-w01-lexicon-4-cot.json").write_text(
        json.dumps(
            {"entries": [{"id": "e1", "schoolTags": ["bat_tu"], "vietGiaiNghia": {"falseFriendVi": "Không phải tiền bạc."}}]},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (tmp_path / "yi-corpus-w02-lexicon-4-cot.json").write_text(
        json.dumps(
            {"entries": [{"id": "e2", "schoolTags": ["tu_vi"], "vietGiaiNghia": {"falseFriendVi": "  không phải   tiền bạc. "}}]},
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    syn = corpus_waves.audit_false_friend_duplicates(corpus_dir=tmp_path)
    assert syn["duplicateGroupCount"] == 1
    assert syn["duplicates"][0]["count"] == 2


def test_thiet_ban_export_import_roundtrip_and_guards(tmp_path: Path):
    db = tmp_path / "wiki.sqlite3"
    conn = sqlite3.connect(str(db))
    conn.execute(
        """CREATE TABLE tabular_verses (
            verse_id INTEGER PRIMARY KEY,
            book_corpus_id TEXT,
            volume TEXT,
            seq_no INTEGER,
            seq_in_block INTEGER,
            seq_confidence TEXT,
            age_marks_raw TEXT,
            zh TEXT,
            vi TEXT,
            page_pdf INTEGER,
            line_ref TEXT,
            note TEXT,
            created_at INTEGER
        )"""
    )
    conn.executemany(
        "INSERT INTO tabular_verses VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [
            (1, "thiet-ban-than-so", "Tập 1", 1001, 1, "high", "31，32", "梅花開早春風暖", "", 10, "L1", "", 0),
            (2, "thiet-ban-than-so", "Tập 1", 1002, 1, "high", "40", "父母雙全福壽長", "Cha mẹ song toàn phúc thọ dài", 10, "L2", "human", 0),
            (3, "thiet-ban-than-so", "Tập 1", 1003, 1, "high", "25", "松柏經冬色不凋", "", 11, "L1", "", 0),
            (4, "thiet-ban-than-so", "Tập 1", 1004, 1, "high", "28", "山水相逢遇貴人", "", 11, "L2", "", 0),
            (5, "thiet-ban-than-so", "Tập 1", 1005, 1, "high", "29", "雲開見月照清輝", "", 12, "L1", "", 0),
        ],
    )
    conn.commit()
    conn.close()

    batch_path = tmp_path / "batch.jsonl"
    exp_rep = exp_tb.export_batch(db, out_jsonl=batch_path)
    assert exp_rep["exported_untranslated_rows"] == 4

    translated_path = tmp_path / "translated.jsonl"
    rows = [
        {"corpus": "thiet-ban-than-so", "verse_id": 1, "seq_no": 1001, "zh": "梅花開早春風暖", "vi": "Hoa mai nở sớm gió xuân ấm."},
        {"corpus": "thiet-ban-than-so", "verse_id": 2, "seq_no": 1002, "zh": "父母雙全福壽長", "vi": "Bản ghi đè không phép."},
        {"corpus": "thiet-ban-than-so", "verse_id": 3, "seq_no": 1003, "zh": "SAI NGUYÊN VĂN", "vi": "Tùng bách qua đông."},
        {"corpus": "thiet-ban-than-so", "verse_id": 4, "seq_no": 1004, "zh": "山水相逢遇貴人", "vi": "<think>lộ suy luận</think> gặp quý nhân"},
        {"corpus": "thiet-ban-than-so", "verse_id": 5, "seq_no": 1005, "zh": "雲開見月照清輝", "vi": "campbell your days are numbered"},
        {"corpus": "thiet-ban-than-so", "verse_id": 5, "seq_no": 9999, "zh": "雲開見月照清輝", "vi": "Mây tan thấy trăng sáng."},
        {"corpus": "thiet-ban-than-so", "verse_id": 5, "seq_no": 1005.9, "zh": "雲開見月照清輝", "vi": "Mây tan thấy trăng sáng."},
        {"corpus": "thiet-ban-than-so", "verse_id": 5, "seq_no": True, "zh": "雲開見月照清輝", "vi": "Mây tan thấy trăng sáng."},
        {"corpus": "thiet-ban-than-so", "verse_id": 5, "seq_no": "1005abc", "zh": "雲開見月照清輝", "vi": "Mây tan thấy trăng sáng."},
        {"corpus": "thiet-ban-than-so", "verse_id": 5, "seq_no": 1005, "zh": "雲開見月照清輝", "vi": "雲開見月照清輝"},
    ]
    translated_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")

    dry = imp_tb.import_translations(db_path=db, in_jsonl=translated_path, dry_run=True)
    assert dry["updated"] == 1
    assert dry["skipped_existing"] == 1
    assert dry["rejected"] == 8

    check_conn = sqlite3.connect(str(db))
    assert check_conn.execute("SELECT vi FROM tabular_verses WHERE verse_id=1").fetchone()[0] == ""
    check_conn.close()

    real = imp_tb.import_translations(db_path=db, in_jsonl=translated_path, dry_run=False, model_label="gpu-5060/qwen3.5:9b")
    assert real["updated"] == 1
    assert real["skipped_existing"] == 1
    assert real["rejected"] == 8
    assert real["reject_reasons"]["lech_nguyen_van_zh"] == 1
    assert real["reject_reasons"]["ro_prompt_hoac_think"] == 1
    assert real["reject_reasons"]["campbell_1931_blocked"] == 1
    assert real["reject_reasons"]["lech_seq_no"] == 4
    assert real["reject_reasons"]["chua_dich_het_han_tu"] == 1

    check_conn = sqlite3.connect(str(db))
    v1, n1 = check_conn.execute("SELECT vi, note FROM tabular_verses WHERE verse_id=1").fetchone()
    v2, n2 = check_conn.execute("SELECT vi, note FROM tabular_verses WHERE verse_id=2").fetchone()
    check_conn.close()
    assert v1 == "Hoa mai nở sớm gió xuân ấm."
    assert "gpu-0d-verified:gpu-5060/qwen3.5:9b:" in n1
    assert v2 == "Cha mẹ song toàn phúc thọ dài" and n2 == "human"


def test_audit_w01_w04_parsers_and_campbell_block(tmp_path: Path):
    assert aud.infer_model_family("gpu-5060/qwen3.5:9b") == "alibaba-qwen"
    assert aud.infer_model_family("gpu-nha-nhe/gemma4:26b") == "google"

    ok, reason = aud.is_card_safe_for_llm({"pinStatus": "NGUYEN_VAN", "sourceQuote": "Campbell 1931"})
    assert ok is False and reason == "campbell_1931_blocked"

    verdict = aud.parse_verdict_json('Kết luận: {"hanzi_faithful": true, "anachronistic_hype": false, "severity": "ok", "reason_vi": "khớp nghĩa"}')
    assert verdict["severity"] == "ok" and verdict["hanzi_faithful"] is True and verdict["anachronistic_hype"] is False

    str_bool = aud.parse_verdict_json('{"hanzi_faithful": "false", "anachronistic_hype": "true", "severity": "ok", "reason_vi": "test"}')
    assert str_bool["hanzi_faithful"] is False and str_bool["anachronistic_hype"] is True

    bad = aud.parse_verdict_json("không phải json")
    assert bad["severity"] == "warn" and bad["hanzi_faithful"] is False

    (tmp_path / "yi-corpus-w01-4-tang-cards.json").write_text(
        json.dumps(
            {
                "licenseSpdx": "PUBLIC-DOMAIN",
                "cards": [{"id": "c1", "pinStatus": "NGUYEN_VAN", "sourceQuote": "乾坤", "audit": {"writerModelFamily": "google"}}],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    dry = aud.run_audit(corpus_dir=tmp_path, report_path=None, dry_run=True)
    assert dry["totalAudited"] == 1
    assert dry["counts"]["ok"] == 1
