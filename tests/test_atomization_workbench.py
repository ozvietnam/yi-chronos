"""Kiểm thử nâng cấp Bàn duyệt Atoms (mở mù 85,4%, vách bản quyền, atom_ghim & lọc tranh biện)."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient

import api.atomization as atom_mod
import api.main as main_mod

client = TestClient(main_mod.app)


def _seed_tmp_db(db_path: Path) -> None:
    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE chunks_v2 (
            chunk_id INTEGER PRIMARY KEY,
            book_corpus_id TEXT NOT NULL,
            page_start INTEGER NOT NULL,
            page_end INTEGER NOT NULL,
            text TEXT NOT NULL,
            section_id TEXT
        );
        CREATE TABLE chunk_classifications (
            cc_id INTEGER PRIMARY KEY,
            chunk_id INTEGER NOT NULL,
            format_style TEXT,
            is_chu_the INTEGER DEFAULT 0,
            is_cong_thuc INTEGER DEFAULT 0,
            is_luan_giai INTEGER DEFAULT 0,
            is_to_hop INTEGER DEFAULT 0,
            is_kinh_nghiem INTEGER DEFAULT 0
        );
        CREATE TABLE atomic_questions (
            atom_id INTEGER PRIMARY KEY,
            chunk_id INTEGER NOT NULL,
            cc_id INTEGER,
            question_text TEXT NOT NULL,
            from_category TEXT,
            from_template TEXT,
            subject_identifiers TEXT,
            source_quote TEXT,
            confidence REAL DEFAULT 0.85,
            founder_verified INTEGER DEFAULT 0,
            section_id TEXT
        );
        CREATE TABLE atom_commentaries (
            atom_id INTEGER PRIMARY KEY,
            viet_thuan TEXT,
            vi_du_doi_song TEXT,
            iron_rule_warning TEXT,
            nguyen_ly TEXT,
            cross_school_notes TEXT,
            han_viet_explain TEXT,
            meta_note TEXT,
            dang_son_applied INTEGER DEFAULT 0,
            confidence REAL
        );
        CREATE TABLE atom_ghim (
            atom_id INTEGER PRIMARY KEY,
            ghim TEXT NOT NULL,
            diem REAL
        );
        INSERT INTO chunks_v2 VALUES
            (1, 'tuvi-bon-ba-tiktok', 5, 6, 'Đoạn nội bộ TikTok', NULL),
            (2, 'sach-co-pd-demo', 22, 23, 'Đoạn cổ thư PD', NULL);
        INSERT INTO atomic_questions VALUES
            (10, 1, NULL, 'Câu nguyên văn nội bộ?', NULL, NULL, '{}', 'Đoạn nội bộ', 0.9, 1, NULL),
            (11, 1, NULL, 'Câu bị từ chối?', NULL, NULL, '{}', 'Không khớp', 0.0, -1, NULL),
            (12, 2, NULL, 'Câu mất neo?', NULL, NULL, '{}', 'Chưa thấy', 0.5, 0, NULL);
        INSERT INTO atom_ghim VALUES
            (10, 'nguyen_van', 100.0),
            (11, 'khong_thay', 0.0),
            (12, 'mat_neo', 10.0);
    """)
    conn.commit()
    conn.close()


def test_atomization_books_opens_blind_sources_and_copyright_wall(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "wiki.sqlite3"
    _seed_tmp_db(db_path)
    books_root = tmp_path / "data" / "restored_books"
    pd_dir = books_root / "sach-co-pd-demo"
    pd_dir.mkdir(parents=True)
    (pd_dir / "manifest.json").write_text(
        json.dumps({"title_vi": "Sách Cổ PD Demo", "public_domain": True, "source_license_spdx": "PUBLIC-DOMAIN"}),
        encoding="utf-8",
    )
    monkeypatch.setattr(atom_mod, "DB_PATH", db_path)
    monkeypatch.setattr(atom_mod, "PROJECT_ROOT", tmp_path)

    # Vẫn khóa owner-only
    assert client.get("/api/atomization/books").status_code in (401, 403)

    main_mod.app.dependency_overrides[atom_mod.require_owner] = lambda: {"user_id": 1, "role": "owner"}
    try:
        res = client.get("/api/atomization/books")
        assert res.status_code == 200
        items = {b["book"]: b for b in res.json()}
        assert "tuvi-bon-ba-tiktok" in items
        assert items["tuvi-bon-ba-tiktok"]["license_scope"] == "NOI-BO"
        assert items["tuvi-bon-ba-tiktok"]["public_safe"] is False
        assert items["tuvi-bon-ba-tiktok"]["n_disputed"] == 1
        assert items["sach-co-pd-demo"]["license_scope"] == "PUBLIC-DOMAIN"
        assert items["sach-co-pd-demo"]["public_safe"] is True
        assert items["sach-co-pd-demo"]["title_vi"] == "Sách Cổ PD Demo"

        # Section buckets cho chunk section_id IS NULL
        secs = client.get("/api/atomization/books/tuvi-bon-ba-tiktok/sections")
        assert secs.status_code == 200
        sec_list = secs.json()
        assert sec_list[0]["id"] == "__pages_1_20"
        assert sec_list[0]["n_atoms"] == 2
        assert sec_list[0]["n_disputed"] == 1

        # Lọc tranh biện & trả nhãn atom_ghim_loai
        all_atoms = client.get("/api/atomization/books/tuvi-bon-ba-tiktok/sections/__pages_1_20/atoms").json()
        assert {a["atom_ghim_loai"] for a in all_atoms} == {"nguyen_van", "khong_thay"}
        disp = client.get(
            "/api/atomization/books/tuvi-bon-ba-tiktok/sections/__pages_1_20/atoms?disputed_only=true&limit=99"
        ).json()
        assert [a["atom_id"] for a in disp] == [11]

        # Nguồn PD chỉ có manifest.json (0 chunk) trả 200 [] thay vì 404
        empty_pd = books_root / "pd-chua-tach-atom"
        empty_pd.mkdir(parents=True)
        (empty_pd / "manifest.json").write_text(
            json.dumps({"title_vi": "PD Chưa Tách", "public_domain": True, "source_license_spdx": "PUBLIC-DOMAIN"}),
            encoding="utf-8",
        )
        assert client.get("/api/atomization/books/pd-chua-tach-atom/sections").json() == []
        assert client.get("/api/atomization/books/khong-ton-tai-xyz/sections").status_code == 404
    finally:
        main_mod.app.dependency_overrides.pop(atom_mod.require_owner, None)
