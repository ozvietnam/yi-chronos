# -*- coding: utf-8 -*-
"""Kiểm thử chỉ mục tra nhanh đoạn trích -> `(slug sách, chương, trang)` < 300ms (ADR-0059/0060)."""
from __future__ import annotations

import json
import threading
import time
import unicodedata
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import book_search_index as bsi
from engine.yi_library import restored_books, unified_catalog


def _write_fixture_book(
    root: Path,
    slug: str,
    md: str,
    *,
    public_domain: bool = True,
    spdx: str = "PUBLIC-DOMAIN",
    title_vi: str = "Sách Cổ Thử Nghiệm",
    school: str = "tu_vi",
    pages: int = 4,
) -> None:
    d = root / slug
    d.mkdir(parents=True)
    (d / "content.md").write_text(md, encoding="utf-8")
    (d / "manifest.json").write_text(
        json.dumps(
            {
                "book_id": slug,
                "title_vi": title_vi,
                "school": school,
                "public_domain": public_domain,
                "source_license_spdx": spdx,
                "extractor": "lop_chu",
                "pages": pages,
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )


def test_locate_and_search_return_slug_chapter_page_line_and_enforce_pd(tmp_path: Path, monkeypatch) -> None:
    import api.auth as auth_mod

    root = tmp_path / "restored_books"
    root.mkdir()
    _write_fixture_book(
        root,
        "tu-vi-tinh-he-thu-nghiem-pd",
        (
            "# Khái Yếu Tinh Hệ\n\n"
            "<!-- page 1 -->\n"
            "Phần mở đầu dẫn nhập.\n\n"
            "## Chương 1 · Tam Hợp Tử Phủ\n\n"
            "<!-- page 2 -->\n"
            "Khi cung Mệnh đóng tại **Dần Thân**, thế **Tử Phủ Vũ Tướng**\n"
            "giữ trục cân bằng tự nhiên giữa công việc và gia đạo.\n\n"
            "## Chương 2 · Cơ Nguyệt Đồng Lương\n\n"
            "<!-- page 3 -->\n"
            "Cách cục Cơ Nguyệt Đồng Lương ưu tiên đường công chức và tham mưu.\n"
        ),
        title_vi="Tử Vi Tinh Hệ Thử Nghiệm",
        school="tu_vi",
    )
    _write_fixture_book(
        root,
        "tu-vi-sach-mat-noi-bo",
        "# Bí Mật Nội Bộ\n\n<!-- page 1 -->\nThế Tử Phủ Vũ Tướng chỉ dành cho tài khoản chủ trang.\n",
        public_domain=False,
        spdx="UNKNOWN",
        title_vi="Sách Mật Nội Bộ",
        school="tu_vi",
    )

    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: root)
    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: None)
    restored_books.clear_list_books_cache()
    client = TestClient(app)

    # 1. Tìm đúng trích đoạn xuyên qua **đậm** & xuống dòng trên kho công cộng
    r_loc = client.get(
        "/api/library/restored-books/locate",
        params={"q": "thế Tử Phủ Vũ Tướng giữ trục cân bằng", "subject_id": "tu_vi"},
    )
    assert r_loc.status_code == 200
    assert "public" in r_loc.headers["cache-control"]
    d_loc = r_loc.json()
    assert d_loc["total_hits"] == 1
    hit = d_loc["hits"][0]
    assert hit["book_id"] == "tu-vi-tinh-he-thu-nghiem-pd"
    assert hit["slug"] == "tu-vi-tinh-he-thu-nghiem-pd"
    assert hit["chapter"] == "Chương 1 · Tam Hợp Tử Phủ"
    assert hit["chapter_index"] == 1
    assert hit["page"] == 2
    assert hit["line"] == 9
    assert hit["match_kind"] == "normalized"
    assert hit["public_domain"] is True
    assert "**" not in hit["snippet"]

    # 2. Đối xứng NFC vs NFD (macOS/Safari copy-paste)
    q_nfc = unicodedata.normalize("NFC", "đường công chức và tham mưu")
    q_nfd = unicodedata.normalize("NFD", "đường công chức và tham mưu")
    assert q_nfc != q_nfd
    res_nfc = client.get("/api/library/restored-books/locate", params={"q": q_nfc}).json()
    res_nfd = client.get("/api/library/restored-books/locate", params={"q": q_nfd}).json()
    assert res_nfc["hits"] == res_nfd["hits"]
    assert res_nfc["hits"][0]["page"] == 3
    assert res_nfc["hits"][0]["chapter"] == "Chương 2 · Cơ Nguyệt Đồng Lương"

    # 3. Khách truyền thẳng book_id non-PD hoặc path traversal phải trả rỗng fail-closed
    for bad_id in ("tu-vi-sach-mat-noi-bo", "../tu-vi-tinh-he-thu-nghiem-pd", "a/b"):
        r_bad = client.get(
            "/api/library/restored-books/locate",
            params={"q": "Tử Phủ Vũ Tướng", "book_id": bad_id},
        )
        assert r_bad.status_code == 200
        assert r_bad.json()["hits"] == []

    # 4. Chủ trang mở toàn kho kèm private, no-store
    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: {"user_id": 1, "role": "owner"})
    r_own = client.get("/api/library/restored-books/locate", params={"q": "Tử Phủ Vũ Tướng"})
    assert r_own.status_code == 200
    assert r_own.headers["cache-control"] == "private, no-store"
    assert {h["book_id"] for h in r_own.json()["hits"]} == {
        "tu-vi-tinh-he-thu-nghiem-pd",
        "tu-vi-sach-mat-noi-bo",
    }


def test_locate_and_search_handle_fts5_operators_and_edge_inputs(tmp_path: Path, monkeypatch) -> None:
    root = tmp_path / "restored_books"
    root.mkdir()
    _write_fixture_book(
        root,
        "sach-toan-tu-pd",
        "# Đề Mục\n\n<!-- page 1 -->\nNội dung chứa 100%_\\ AND OR NOT a:b x-y bình thường.\n",
    )
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: root)
    restored_books.clear_list_books_cache()
    client = TestClient(app)

    for weird_q in ("AND", "OR", "NOT", "NEAR", "a:b", "x-y", '""', "()", "!!!", "100%_\\", "a", "\x00"):
        for path in ("/api/library/restored-books/locate", "/api/library/restored-books/search"):
            r = client.get(path, params={"q": weird_q})
            assert r.status_code == 200, (path, weird_q, r.status_code)
            assert r.json()["status"] == "ok"

    ok = client.get("/api/library/restored-books/locate", params={"q": "100%_\\ AND OR NOT"}).json()
    assert ok["total_hits"] == 1
    assert ok["hits"][0]["page"] == 1


def test_real_pd_corpus_index_under_300ms_and_cold_ro_worker() -> None:
    restored_books.clear_list_books_cache()
    indexed_count = restored_books.warm_search_index(public_only=True)
    assert indexed_count >= 700, f"Kho PD phải có >= 700 đầu sách đã lập chỉ mục, nhận {indexed_count}"

    client = TestClient(app)

    # Mô phỏng worker mới khởi động chỉ nối cache FTS5 RO trên đĩa (không đọc lại hàng trăm tệp)
    restored_books.clear_list_books_cache()
    t_cold = time.perf_counter()
    r_cold = client.get("/api/library/restored-books/locate", params={"q": "Thái Ất"})
    cold_ms = (time.perf_counter() - t_cold) * 1000.0
    assert r_cold.status_code == 200
    assert r_cold.json()["total_hits"] >= 1
    assert cold_ms < 300.0, f"Nạp lại worker nguội vượt trần 300ms: {cold_ms:.1f}ms"

    # Kiểm thử 8 kệ môn + truy vấn ngắn 2 ký tự + Hán tự + không trúng đều < 300ms & khớp chiaChuongSach
    probes = [
        ("kinh_dich", "Hà Đồ"),
        ("tu_vi", "Tử Vi Viên"),
        ("bat_tu", "Bích Uyên Phú"),
        ("mai_hoa_luc_hao", "Thể Dụng"),
        ("ky_mon_thai_at", "Tam Kỳ Đắc Sử"),
        ("lich_phong_thuy", "Nhị Thập Tứ Sơn"),
        ("nhan_tuong", "Băng Giám"),
        (None, "Vượng Tướng"),
        (None, "khong_ton_tai_2027_xyz"),
    ]
    for subj, q in probes:
        params = {"q": q, "max_results": 3}
        if subj:
            params["subject_id"] = subj
        t0 = time.perf_counter()
        resp = client.get("/api/library/restored-books/locate", params=params)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        assert resp.status_code == 200
        assert elapsed_ms < 300.0, (subj, q, elapsed_ms)
        data = resp.json()
        if q != "khong_ton_tai_2027_xyz":
            assert data["total_hits"] >= 1, (subj, q)
            h = data["hits"][0]
            assert h["public_domain"] is True
            assert h["source_license_spdx"] == "PUBLIC-DOMAIN"
            assert h["page"] >= 1 and h["line"] >= 1
            content = client.get(f"/api/library/restored-books/{h['book_id']}/content").json()["content_md"]
            secs = bsi._split_chia_chuong_like_webapp(content)
            assert 0 <= h["chapter_index"] < len(secs)
            assert secs[h["chapter_index"]][0] == h["chapter"]

    t_2ch = time.perf_counter()
    r_2ch = client.get("/api/library/restored-books/search", params={"q": "Lý", "max_results": 10})
    ms_2ch = (time.perf_counter() - t_2ch) * 1000.0
    assert r_2ch.status_code == 200 and r_2ch.json()["total_hits"] >= 1
    assert ms_2ch < 300.0, ms_2ch


def test_locate_across_bold_italic_code_adjacent_to_punctuation(tmp_path: Path, monkeypatch) -> None:
    """Hồi quy P1: câu trích có **đậm**, *nghiêng*, `mã` sát dấu câu phải khớp cả trên FTS5 lẫn cold."""
    root = tmp_path / "restored_books"
    root.mkdir()
    _write_fixture_book(
        root,
        "sach-markdown-noi-tuyen-pd",
        (
            "# Chương Đầu\n\n"
            "<!-- page 1 -->\n"
            "Khi cung Mệnh đóng tại **Dần Thân**, thế *Tử Phủ* giữ... chữ `Thiên Phủ`, và câu **đọc**.\n"
        ),
        school="tu_vi",
    )
    # Thêm 50 sách đệm để ép kích hoạt đường FTS5 persisted (ngưỡng _MIN_PERSIST_BOOKS = 50)
    for i in range(55):
        _write_fixture_book(root, f"sach-dem-{i:02d}-pd", f"# Mục {i}\n\n<!-- page 1 -->\nVăn bản đệm.\n")

    fts_tmp = tmp_path / "fts_cache"
    fts_tmp.mkdir()
    monkeypatch.setattr(bsi.tempfile, "gettempdir", lambda: str(fts_tmp))
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: root)
    restored_books.clear_list_books_cache()
    restored_books.warm_search_index(public_only=True)
    client = TestClient(app)

    for q in ("Dần Thân, thế", "thế Tử Phủ giữ", "chữ Thiên Phủ, và", "câu đọc."):
        r_all = client.get("/api/library/restored-books/locate", params={"q": q}).json()
        r_bid = client.get(
            "/api/library/restored-books/locate",
            params={"q": q, "book_id": "sach-markdown-noi-tuyen-pd"},
        ).json()
        assert r_all["total_hits"] >= 1, q
        assert r_bid["total_hits"] == 1, q
        assert r_all["hits"][0]["book_id"] == "sach-markdown-noi-tuyen-pd"
        assert r_bid["hits"][0]["page"] == 1
        assert r_bid["hits"][0]["match_kind"] == "normalized"

    # Kiểm chứng trực tiếp 5 trích dẫn nguyên văn thật từ kho PD công cộng (cả toàn kho lẫn truyền book_id)
    monkeypatch.undo()
    restored_books.clear_list_books_cache()
    restored_books.warm_search_index(public_only=True)
    real_cases = [
        ("bat-tu-cung-thong-bao-giam-lan-giang-vong-pd", "sạch gồm 1.145 dòng, chia thành"),
        ("bat-tu-lac-luc-tu-tam-gia-chu-dam-oanh-tu-kho-pd", "hành trên kinhdich.online, bộ"),
        ("bat-tu-lac-luc-tu-tam-menh-tieu-tuc-phu-pd", "nam nữ là Sinh Nguyệt (cung Phụ Mẫu)."),
        ("bat-tu-lan-dai-dieu-tuyen-ma-huy-phu-pd", "sang Tứ Trụ Tử Bình."),
        ("balliett-philosophy-of-numbers", "Số Tên (Name Number)."),
    ]
    for bid, q in real_cases:
        t0 = time.perf_counter()
        r_all = client.get("/api/library/restored-books/locate", params={"q": q}).json()
        r_bid = client.get("/api/library/restored-books/locate", params={"q": q, "book_id": bid}).json()
        dt_ms = (time.perf_counter() - t0) * 1000.0
        assert any(h["book_id"] == bid for h in r_all["hits"]), (bid, q, r_all)
        assert r_bid["total_hits"] >= 1, (bid, q)
        assert r_bid["hits"][0]["page"] >= 1 and r_bid["hits"][0]["line"] >= 1
        assert dt_ms < 300.0, (bid, dt_ms)


def test_than_so_tu_vi_bat_tu_school_index_under_300ms(monkeypatch) -> None:
    """Chỉ mục sách gốc Thần Số / Tử Vi / Bát Tự < 300ms (kể cả cold RO attach & lọc trường phái)."""
    # 1) Bảo toàn 8 kệ môn chính + 1 kệ tham khảo ngoài môn trên unified_catalog
    main_subjects = set(unified_catalog.SUBJECT_SHELVES.keys()) - {unified_catalog.REFERENCE_SUBJECT_ID}
    assert len(main_subjects) == 8
    assert unified_catalog.resolve_subject(
        "balliett-philosophy-of-numbers", school_hint="than_so_hoc"
    )["subject_id"] == unified_catalog.REFERENCE_SUBJECT_ID

    # 2) Khởi tạo FTS5 v5 + ép cold attach qua SQLite RO
    restored_books.clear_list_books_cache()
    warm_count = restored_books.warm_search_index(public_only=True)
    assert warm_count >= 700
    with bsi._INDEX_LOCK:
        bsi._INDEX_CACHE.clear()

    client = TestClient(app)

    # Cold RO attach lần đầu phải < 300ms ngay khi lọc Thần Số
    t_cold = time.perf_counter()
    r_cold = client.get(
        "/api/library/restored-books/locate",
        params={"q": "Birth Digit", "subject_id": "than_so", "max_results": 5},
    )
    cold_ms = (time.perf_counter() - t_cold) * 1000.0
    assert r_cold.status_code == 200
    assert cold_ms < 300.0, f"Cold RO attach Thần Số chậm: {cold_ms:.2f}ms"
    assert any(h["book_id"] == "balliett-philosophy-of-numbers" for h in r_cold.json()["hits"])

    # Đủ 7 đầu sách PD Thần Số + Tử Vi + Bát Tự (gồm sách liên môn trường phái bat_tu)
    school_cases = [
        ("subject_id", "than_so", "balliett-philosophy-of-numbers", "Số Tên (Name Number)"),
        ("subject_id", "than_so_hoc", "campbell-your-days-are-numbered", "Florence Campbell"),
        ("school", "Thần Số Học", "than-so-thuc-chung-tong-hop", "thực chứng tự chủ"),
        ("school", "numerology", "tuong-so-cham-ngon-vang-pythagoras-olivet-1917-pd", "Fabre d'Olivet"),
        ("school", "than-so", "tuong-so-huyen-vi-con-so-westcott-1911-pd", "ấn bản thứ nhất"),
        ("subject_id", "than_so", "tuong-so-kabala-nhung-con-so-sepharial-1920-pd", "Hình học Tư duy"),
        ("school", "than_so_hoc", "tuong-so-ngay-tri-tue-rung-dong-con-so-1917-pd", "Mở Đầu & Tam Nguyên"),
        ("school", "tu_vi_dau_so", None, "Tử Vi Viên"),
        ("subject_id", "tu_vi", None, "Tử Vi Viên"),
        ("subject_id", "bat_tu", None, "Bích Uyên Phú"),
        ("school", "Tứ Trụ — Bát Tự", None, "Bích Uyên Phú"),
        ("school", "tu_binh", None, "Bích Uyên Phú"),
        ("school", "bat_tu", "tinh-duyen-lien-mon-thuc-chung-tong-hop", "Số đo thực chứng tiêu biểu"),
    ]
    # Kiểm nhánh fallback _entries_from_metadata khi mock thiếu school_tags
    fallback_entries = bsi._entries_from_metadata(
        restored_books._resolve_library_root(),
        [
            {
                "book_id": "bat-tu-cung-thong-bao-giam-lan-giang-vong-pd",
                "subject_id": "bat_tu",
                "public_domain": True,
            }
        ],
    )
    assert len(fallback_entries) == 1 and "tu_binh" in fallback_entries[0].school_tags
    # Kiểm thêm trích đoạn băng qua đánh dấu **...** với /locate
    r_md_cross = client.get(
        "/api/library/restored-books/locate",
        params={"q": "Số Tên (Name Number).", "subject_id": "than_so"},
    )
    assert r_md_cross.status_code == 200 and any(
        h["book_id"] == "balliett-philosophy-of-numbers" for h in r_md_cross.json()["hits"]
    )
    for param_key, param_val, expected_bid, query in school_cases:
        for endpoint in ("/api/library/restored-books/locate", "/api/library/restored-books/search"):
            t0 = time.perf_counter()
            resp = client.get(
                endpoint,
                params={"q": query, param_key: param_val, "max_results": 10},
            )
            dt_ms = (time.perf_counter() - t0) * 1000.0
            assert resp.status_code == 200
            assert dt_ms < 300.0, (endpoint, param_key, param_val, dt_ms)
            data = resp.json()
            assert data["total_hits"] >= 1, (endpoint, param_key, param_val, query)
            if expected_bid is not None:
                assert any(h["book_id"] == expected_bid for h in data["hits"]), (
                    endpoint,
                    param_val,
                    expected_bid,
                    [h["book_id"] for h in data["hits"]],
                )
            for h in data["hits"]:
                assert h["public_domain"] is True
                assert h["source_license_spdx"] == "PUBLIC-DOMAIN"

    # Cô lập kệ/môn: sách Thần Số trên kệ Hà Lạc không bị rò sang Kinh Dịch hay Tử Vi
    r_iso_kd = client.get(
        "/api/library/restored-books/locate",
        params={"q": "ấn bản thứ nhất", "subject_id": "kinh_dich", "max_results": 10},
    ).json()
    assert not any(
        h["book_id"] == "tuong-so-huyen-vi-con-so-westcott-1911-pd" for h in r_iso_kd["hits"]
    )
    r_iso_tv = client.get(
        "/api/library/restored-books/search",
        params={"q": "Birth Digit", "school": "tu_vi", "max_results": 10},
    ).json()
    assert r_iso_tv["total_hits"] == 0

    # Khóa bản quyền fail-closed: cheiro-book-of-numbers (non-PD) bị chặn với khách dù lọc than_so
    for param_key, param_val in (("subject_id", "than_so"), ("school", "than_so_hoc")):
        r_guest = client.get(
            "/api/library/restored-books/search",
            params={"q": "cheirosbookofnumber", param_key: param_val, "max_results": 10},
        ).json()
        assert not any(h["book_id"] == "cheiro-book-of-numbers" for h in r_guest["hits"])

    # Owner thật mới đọc được cheiro-book-of-numbers qua school=than_so (chứng minh test không rỗng)
    try:
        monkeypatch.setattr("api.main._is_owner_safe", lambda _req: True)
        r_owner = client.get(
            "/api/library/restored-books/search",
            params={"q": "cheirosbookofnumber", "school": "than_so", "max_results": 10},
        ).json()
        assert any(h["book_id"] == "cheiro-book-of-numbers" for h in r_owner["hits"])
    finally:
        # Đợi luồng nền FTS5 (`yi-fts-build-all`) kết thúc hoàn toàn trước khi pytest sang test fork khác
        with bsi._INDEX_LOCK:
            cached = list(bsi._INDEX_CACHE.values())
            bsi._INDEX_CACHE.clear()
        for _, idx_obj in cached:
            idx_obj.fts_ready_event.wait(timeout=30)
            idx_obj.close()
        for thr in list(threading.enumerate()):
            if thr.name.startswith("yi-fts-build-") and thr.is_alive():
                thr.join(timeout=5)
        restored_books.clear_list_books_cache()
    assert not any(t.name.startswith("yi-fts-build-") and t.is_alive() for t in threading.enumerate())


def test_non_token_queries_short_circuit_and_never_scan_corpus(tmp_path: Path, monkeypatch) -> None:
    """Hồi quy [P1-LOCATE-NEW]: `q=%'`, dấu câu thuần, 1 ký tự chữ + dấu câu trả rỗng < 50ms."""
    root = tmp_path / "restored_books"
    root.mkdir()
    _write_fixture_book(
        root,
        "sach-khong-duoc-quet-pd",
        "# Chương 1\n\n<!-- page 1 -->\nNội dung có ký tự % và dấu nháy ' để kiểm thử.\n",
    )
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: root)
    restored_books.clear_list_books_cache()
    monkeypatch.setattr(
        bsi,
        "_ensure_book_texts",
        lambda *_a, **_kw: (_ for _ in ()).throw(AssertionError("Không được đọc sách cho truy vấn rác")),
    )
    client = TestClient(app)

    for junk_q in ("%'", "%%'", "'%", "''", "...", "!!!", "** __", "---", "a'", "%a", "1%", "   "):
        for endpoint in ("/api/library/restored-books/locate", "/api/library/restored-books/search"):
            t0 = time.perf_counter()
            r = client.get(endpoint, params={"q": junk_q})
            dt_ms = (time.perf_counter() - t0) * 1000.0
            assert r.status_code == 200, (endpoint, junk_q)
            d = r.json()
            assert d["status"] == "ok" and d["total_hits"] == 0 and d["hits"] == [], (endpoint, junk_q, d)
            assert dt_ms < 50.0, (endpoint, junk_q, dt_ms)

    # Kể cả khi truyền book_id, chuỗi 0 token chữ/số vẫn phải thoát sớm
    r_bid = client.get(
        "/api/library/restored-books/locate",
        params={"q": "%'", "book_id": "sach-khong-duoc-quet-pd"},
    )
    assert r_bid.status_code == 200 and r_bid.json()["total_hits"] == 0


def test_vietnamese_nfd_d_fold_ranking_and_v5_cache_coexistence(tmp_path: Path, monkeypatch) -> None:
    """Hồi quy [P1-LOCATE-NEW]: fold NFD + `đ/Đ -> d`, ưu tiên exact, giữ nghiêm truy vấn có dấu & v5 cũ."""
    root = tmp_path / "restored_books"
    root.mkdir()
    _write_fixture_book(
        root,
        "sach-khong-dau-pd",
        "# Muc Dau\n\n<!-- page 1 -->\nTu Vi co ban cho nguoi moi.\n",
        school="tu_vi",
    )
    _write_fixture_book(
        root,
        "sach-co-dau-pd",
        (
            "# Khai Yếu\n\n<!-- page 1 -->\n"
            "Khoa **Tử** Vi **Đẩu** Số bàn về đường công chức và tham mưu.\n\n"
            "<!-- page 2 -->\n"
            "Chuyên khảo TỬ VI và ĐƯỜNG học hỏi, kèm nghĩa tự vị và vãn niên.\n"
        ),
        school="tu_vi",
    )
    _write_fixture_book(
        root,
        "sach-mat-tu-vi",
        "# Nội bộ\n\n<!-- page 1 -->\nTử Vi Đẩu Số mật không công khai.\n",
        public_domain=False,
        spdx="UNKNOWN",
        school="tu_vi",
    )
    # 55 sách đệm để ép ghi đĩa cache SQLite FTS5 v6 `content=''`
    for i in range(55):
        _write_fixture_book(root, f"sach-dem-fold-{i:02d}-pd", f"# Mục {i}\n\n<!-- page 1 -->\nĐoạn văn đệm.\n")

    fts_tmp = tmp_path / "fts_v6"
    fts_tmp.mkdir()
    stale_v5 = fts_tmp / "yi_restored_search_v5_oldfakehash.sqlite3"
    stale_v5.write_bytes(b"legacy-v5-cache-untouched")

    monkeypatch.setattr(bsi.tempfile, "gettempdir", lambda: str(fts_tmp))
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: root)
    restored_books.clear_list_books_cache()
    assert restored_books.warm_search_index(public_only=True) == 57

    # Kiểm cache v5 cũ không bị chạm/xóa, còn v6 mới được tạo riêng
    assert stale_v5.read_bytes() == b"legacy-v5-cache-untouched"
    v6_files = list(fts_tmp.glob("yi_restored_search_v6_*.sqlite3"))
    assert len(v6_files) == 1

    # Mô phỏng cold worker attach lại v6 RO
    restored_books.clear_list_books_cache()
    client = TestClient(app)

    # 1. `Tu Vi` (không dấu): trả cả literal lẫn `Tử Vi` / `TỬ VI`, exact đứng trước, không lộ sách mật
    r_unacc = client.get("/api/library/restored-books/search", params={"q": "Tu Vi", "max_results": 10}).json()
    assert r_unacc["total_hits"] >= 3
    assert r_unacc["hits"][0]["book_id"] == "sach-khong-dau-pd"
    assert r_unacc["hits"][0]["match_kind"] == "exact"
    assert any(h["book_id"] == "sach-co-dau-pd" and h["match_kind"] == "folded" for h in r_unacc["hits"])
    assert not any(h["book_id"] == "sach-mat-tu-vi" for h in r_unacc["hits"])

    # 2. `Dau So` xuyên `**Đẩu** Số` qua /locate (test cả `đ/Đ -> d` lẫn markdown inline)
    r_loc_ds = client.get("/api/library/restored-books/locate", params={"q": "Dau So"}).json()
    assert r_loc_ds["total_hits"] == 1
    assert r_loc_ds["hits"][0]["book_id"] == "sach-co-dau-pd"
    assert r_loc_ds["hits"][0]["page"] == 1
    assert r_loc_ds["hits"][0]["match_kind"] == "normalized_folded"

    # 3. `Duong` (không dấu) khớp cả `đường` lẫn `ĐƯỜNG`
    r_duong = client.get("/api/library/restored-books/search", params={"q": "Duong", "max_results": 10}).json()
    assert r_duong["total_hits"] >= 2
    assert all(h["book_id"] == "sach-co-dau-pd" for h in r_duong["hits"])

    # 4. Truy vấn CÓ dấu giữ khớp chặt (không rò sang `tự vị` hay `vãn niên`)
    r_acc_tv = client.get("/api/library/restored-books/search", params={"q": "Tử Vi", "max_results": 10}).json()
    assert r_acc_tv["total_hits"] >= 1
    assert all(h["match_kind"] == "exact" and h["book_id"] == "sach-co-dau-pd" for h in r_acc_tv["hits"])
    r_acc_vn = client.get("/api/library/restored-books/search", params={"q": "Vân Niên", "max_results": 10}).json()
    assert r_acc_vn["total_hits"] == 0

    # 5. Kiểm ánh xạ offset an toàn khi văn bản có dấu tổ hợp không gộp sẵn NFC
    weird_txt = "a x\u0301 Tu\u0309 Vi"
    folded_w, fmap = bsi._fold_vi_with_map(weird_txt)
    assert fmap is not None
    idx_tv = folded_w.find("tu vi")
    assert idx_tv >= 0 and weird_txt[fmap[idx_tv]] == "T"


def test_real_pd_corpus_locate_pct_and_unaccented_tu_vi() -> None:
    """Đo thật trên kho PD 700+ sách: `locate?q=%'` < 50ms & `search?q=Tu Vi` == 30 hits < 300ms."""
    restored_books.clear_list_books_cache()
    assert restored_books.warm_search_index(public_only=True) >= 700
    client = TestClient(app)

    t_pct = time.perf_counter()
    r_pct = client.get("/api/library/restored-books/locate", params={"q": "%'"})
    ms_pct = (time.perf_counter() - t_pct) * 1000.0
    assert r_pct.status_code == 200 and r_pct.json()["total_hits"] == 0
    assert ms_pct < 50.0, f"locate?q=%' chậm: {ms_pct:.2f}ms"

    for q, min_hits in (("Tu Vi", 30), ("Tử Vi", 30), ("Duong", 30), ("Dau So", 30)):
        t0 = time.perf_counter()
        resp = client.get("/api/library/restored-books/search", params={"q": q, "max_results": 30})
        dt_ms = (time.perf_counter() - t0) * 1000.0
        assert resp.status_code == 200
        assert dt_ms < 300.0, (q, dt_ms)
        d = resp.json()
        assert d["total_hits"] >= min_hits, (q, d["total_hits"])
        assert all(h["public_domain"] is True for h in d["hits"])
        if q == "Tử Vi":
            assert all(h["match_kind"] == "exact" for h in d["hits"])
        if q == "Tu Vi":
            assert d["hits"][0]["match_kind"] == "exact"
            assert any(h["match_kind"] == "folded" for h in d["hits"])

    r_loc_ds = client.get("/api/library/restored-books/locate", params={"q": "Dau So", "max_results": 10})
    assert r_loc_ds.status_code == 200 and r_loc_ds.json()["total_hits"] >= 1


