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
            is_kinh_nghiem INTEGER DEFAULT 0,
            knowledge_categories_json TEXT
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

        # Nguồn manifest.yaml rỗng (sections: []) vẫn trả 200 []
        empty_yaml = books_root / "yaml-rong"
        empty_yaml.mkdir(parents=True)
        (empty_yaml / "manifest.yaml").write_text("sections: []\n", encoding="utf-8")
        assert client.get("/api/atomization/books/yaml-rong/sections").json() == []

        # Chặn path traversal trực tiếp trong helper
        assert atom_mod._parse_json_manifest("../..") is None
        assert atom_mod._parse_manifest("../..") == []

        # Giới hạn limit
        assert client.get("/api/atomization/books/tuvi-bon-ba-tiktok/sections/__pages_1_20/atoms?limit=0").status_code == 422
        assert client.get("/api/atomization/books/tuvi-bon-ba-tiktok/sections/__pages_1_20/atoms?limit=501").status_code == 422
        assert len(client.get("/api/atomization/books/tuvi-bon-ba-tiktok/sections/__pages_1_20/atoms?limit=1").json()) == 1
    finally:
        main_mod.app.dependency_overrides.pop(atom_mod.require_owner, None)


def test_atomization_edge_cases_buckets_mismatch_and_no_ghim(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "edge.sqlite3"
    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE chunks_v2 (
            chunk_id INTEGER PRIMARY KEY, book_corpus_id TEXT NOT NULL,
            page_start INTEGER, page_end INTEGER, text TEXT NOT NULL, section_id TEXT
        );
        CREATE TABLE chunk_classifications (
            cc_id INTEGER PRIMARY KEY, chunk_id INTEGER NOT NULL, format_style TEXT,
            is_chu_the INTEGER DEFAULT 0, is_cong_thuc INTEGER DEFAULT 0,
            is_luan_giai INTEGER DEFAULT 0, is_to_hop INTEGER DEFAULT 0, is_kinh_nghiem INTEGER DEFAULT 0
        );
        CREATE TABLE atomic_questions (
            atom_id INTEGER PRIMARY KEY, chunk_id INTEGER NOT NULL, cc_id INTEGER,
            question_text TEXT NOT NULL, from_category TEXT, from_template TEXT,
            subject_identifiers TEXT, source_quote TEXT, confidence REAL,
            founder_verified INTEGER DEFAULT 0, section_id TEXT
        );
        CREATE TABLE atom_commentaries (
            atom_id INTEGER PRIMARY KEY, viet_thuan TEXT, vi_du_doi_song TEXT,
            iron_rule_warning TEXT, nguyen_ly TEXT, cross_school_notes TEXT,
            han_viet_explain TEXT, meta_note TEXT, dang_son_applied INTEGER, confidence REAL
        );
        INSERT INTO chunks_v2 VALUES
            (1, 'mix-book', 1, 1, 'Chunk null section nhung atom 1.1', NULL),
            (2, 'mix-book', 0, 0, 'Page 0', NULL),
            (3, 'mix-book', NULL, NULL, 'Page NULL', NULL);
        INSERT INTO atomic_questions VALUES
            (101, 1, NULL, 'Thuoc 1.1', NULL, NULL, '{}', '', 0.9, -1, '1.1'),
            (102, 2, NULL, 'Page zero atom', NULL, NULL, '{}', '', 0.9, 0, NULL),
            (103, 3, NULL, 'Page null atom', NULL, NULL, '{}', '', 0.9, 0, NULL);
    """)
    for cid in range(10, 35):
        conn.execute("INSERT INTO chunks_v2 VALUES (?, 'dense-book', 1, 1, 'p1', NULL)", (cid,))
    conn.commit()
    conn.close()

    books_root = tmp_path / "data" / "restored_books"
    mix_dir = books_root / "mix-book"
    mix_dir.mkdir(parents=True)
    (mix_dir / "manifest.yaml").write_text(
        'sections:\n  - id: "1.1"\n    title: "Muc 1.1"\n    page_start: 1\n    page_end: 1\n    n_pages: 1\n',
        encoding="utf-8",
    )
    hc_dir = books_root / "hoang-cuc-kinh-the-thuong"
    hc_dir.mkdir(parents=True)
    (hc_dir / "manifest.json").write_text(
        json.dumps({"corpus_id": "hoang-cuc-kinh-the-thuong", "source_book_id": "hoang-cuc-kinh-the-kim-thuyet-thuong"}),
        encoding="utf-8",
    )
    monkeypatch.setattr(atom_mod, "DB_PATH", db_path)
    monkeypatch.setattr(atom_mod, "PROJECT_ROOT", tmp_path)
    main_mod.app.dependency_overrides[atom_mod.require_owner] = lambda: {"user_id": 1, "role": "owner"}
    try:
        books = {b["book"]: b for b in client.get("/api/atomization/books").json()}
        assert books["dense-book"]["n_sections"] == 1
        assert len(client.get("/api/atomization/books/dense-book/sections").json()) == 1

        # mix-book: không trùng id bucket, atom 101 chỉ ở 1.1, atom 102/103 gom đúng vào __pages_1_20
        secs = client.get("/api/atomization/books/mix-book/sections").json()
        assert [s["id"] for s in secs] == ["1.1", "__pages_1_20"]
        named = client.get("/api/atomization/books/mix-book/sections/1.1/atoms").json()
        bucket = client.get("/api/atomization/books/mix-book/sections/__pages_1_20/atoms").json()
        assert [a["atom_id"] for a in named] == [101]
        assert sorted(a["atom_id"] for a in bucket) == [102, 103]

        # Không có bảng atom_ghim -> fallback disputed_only = founder_verified == -1
        disp = client.get("/api/atomization/books/mix-book/sections/1.1/atoms?disputed_only=true").json()
        assert [a["atom_id"] for a in disp] == [101]

        # hoàng cực kim thuyết fail-closed NOI-BO
        assert atom_mod._classify_license_scope(atom_mod._parse_json_manifest("hoang-cuc-kinh-the-thuong")) == ("NOI-BO", False)
    finally:
        main_mod.app.dependency_overrides.pop(atom_mod.require_owner, None)


def test_atomization_verify_and_bulk_bounds(tmp_path: Path, monkeypatch) -> None:
    db_path = tmp_path / "verify_bounds.sqlite3"
    _seed_tmp_db(db_path)
    monkeypatch.setattr(atom_mod, "DB_PATH", db_path)
    monkeypatch.setattr(atom_mod, "PROJECT_ROOT", tmp_path)

    # Khóa owner-only trên cả 3 endpoint atom/verify/verify-bulk
    assert client.get("/api/atomization/atom/10").status_code in (401, 403)
    assert client.post("/api/atomization/verify/10?verdict=1").status_code in (401, 403)
    assert client.post("/api/atomization/verify-bulk?verdict=1", json=[10]).status_code in (401, 403)

    main_mod.app.dependency_overrides[atom_mod.require_owner] = lambda: {"user_id": 1, "role": "owner"}
    try:
        big = str((1 << 63) + 5)
        max_int64 = str((1 << 63) - 1)
        assert client.get(f"/api/atomization/atom/{big}").status_code == 422
        assert client.get("/api/atomization/atom/0").status_code == 422
        assert client.get("/api/atomization/atom/-1").status_code == 422
        assert client.get(f"/api/atomization/atom/{max_int64}").status_code == 404
        assert client.get("/api/atomization/atom/10").status_code == 200

        assert client.post(f"/api/atomization/verify/{big}?verdict=1").status_code == 422
        assert client.post("/api/atomization/verify/0?verdict=1").status_code == 422
        assert client.post("/api/atomization/verify/-5?verdict=1").status_code == 422
        assert client.post("/api/atomization/verify/999?verdict=1").status_code == 404
        assert client.post("/api/atomization/verify/10?verdict=1").json() == {
            "atom_id": 10, "verdict": 1, "updated": True,
        }

        assert client.post("/api/atomization/verify-bulk?verdict=1", json=[]).json() == {"updated": 0, "verdict": 1}
        assert client.post("/api/atomization/verify-bulk?verdict=1", json=[True]).status_code == 422
        assert client.post("/api/atomization/verify-bulk?verdict=1", json=[0]).status_code == 422
        assert client.post("/api/atomization/verify-bulk?verdict=1", json=[1 << 63]).status_code == 422
        assert client.post("/api/atomization/verify-bulk?verdict=1", json=list(range(1, 502))).status_code == 422
        assert client.post("/api/atomization/verify-bulk?verdict=0", json=list(range(100, 600))).status_code == 200
        assert client.post("/api/atomization/verify-bulk?verdict=-1", json=[10, 10, 12]).json() == {
            "updated": 2, "verdict": -1,
        }

        conn = sqlite3.connect(db_path)
        try:
            rows = dict(conn.execute("SELECT atom_id, founder_verified FROM atomic_questions").fetchall())
            confs = dict(conn.execute("SELECT atom_id, confidence FROM atomic_questions").fetchall())
        finally:
            conn.close()
        assert rows == {10: -1, 11: -1, 12: -1}
        assert confs[10] == 0.0 and confs[12] == 0.0

        # OpenAPI schema khai báo rõ minimum/maximum cho verify-bulk items
        bulk_schema = main_mod.app.openapi()["paths"]["/api/atomization/verify-bulk"]["post"]["requestBody"]["content"]["application/json"]["schema"]
        assert bulk_schema["items"]["minimum"] == 1
        assert bulk_schema["items"]["maximum"] == (1 << 63) - 1
    finally:
        main_mod.app.dependency_overrides.pop(atom_mod.require_owner, None)
