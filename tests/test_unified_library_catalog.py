"""Kiểm thử Danh mục chủ 8 môn × 4 nấc trưởng thành, xuất PDF Public Domain, doc_gg và Từ điển 4 cột."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from api.main import app
from engine.yi_library import restored_books, unified_catalog


def _write_rb_book(root: Path, slug: str, content: str, manifest: dict) -> Path:
    d = root / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "content.md").write_text(content, encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return d


def _write_doc_gg_book(root: Path, slug: str, nguon: str, pages: list[dict]) -> Path:
    d = root / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "sach.json").write_text(
        json.dumps({"nguon": nguon, "trang": len(pages)}, ensure_ascii=False),
        encoding="utf-8",
    )
    (d / "trang.jsonl").write_text(
        "\n".join(json.dumps(p, ensure_ascii=False) for p in pages) + "\n",
        encoding="utf-8",
    )
    return d


def test_real_catalog_maps_all_books_to_8_subjects_and_separates_3_en_stubs():
    books = restored_books.list_books()
    assert books
    main_subjects = set(unified_catalog.SUBJECT_SHELVES.keys()) - {unified_catalog.REFERENCE_SUBJECT_ID}
    assert len(main_subjects) == 8
    assert "nhan_tuong" in main_subjects

    nt_books = [b for b in books if b["subject_id"] == "nhan_tuong"]
    nt_ids = {b["book_id"] for b in nt_books}
    assert {
        "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
        "nhan-tuong-tay-phuong-cheiro-galton",
        "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu",
        "nhan-tuong-ma-y-toan-bien-thai-thanh",
    }.issubset(nt_ids)
    for nb in nt_books:
        assert nb["public_domain"] is True
        assert nb["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert nb["maturity_rung"] == "NAC_4_XUAT_BAN"

    ref_books = [b for b in books if b["is_reference_stub"]]
    assert len(ref_books) == 3
    for rb in ref_books:
        assert rb["subject_id"] == unified_catalog.REFERENCE_SUBJECT_ID

    for b in books:
        assert b["category"] != "Khác"
        assert b["subject_id"] in unified_catalog.SUBJECT_SHELVES
        assert b["subject_label"] == unified_catalog.SUBJECT_SHELVES[b["subject_id"]]
        assert b["maturity_rung"] in unified_catalog.MATURITY_RUNGS
        assert b["maturity_label"] == unified_catalog.MATURITY_RUNGS[b["maturity_rung"]]
        assert b["source_quality_rank"] in (1, 2, 3)


def test_doc_gg_lop_chu_upgrades_ocr_book_and_fixes_can_chi(tmp_path, monkeypatch):
    rb_root = tmp_path / "restored_books"
    dg_root = tmp_path / "doc_gg"
    slug = "trich-thien-tuy-binh-chu-nham-thiet-tieu"
    dg_slug = "trich-thien-tuy-binh-chu-full-nham-thiet-tieu"

    _write_rb_book(
        rb_root,
        slug,
        "Bản OCR lỗi: Can chỉ thông luận, Dụng thần.",
        {"extractor": "ocr+gemma", "total_pages": 2},
    )
    _write_doc_gg_book(
        dg_root,
        dg_slug,
        "lop_chu",
        [
            {"trang_pdf": 1, "chu": "Mục lục Can chi thông luận và Dụng thần.", "nguon": "lop_chu"},
            {"trang_pdf": 2, "chu": "Trang hai về Thể dụng.", "nguon": "lop_chu"},
        ],
    )

    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: rb_root)
    monkeypatch.setenv("YI_DOC_GG_ROOT", str(dg_root))

    listed = restored_books.list_books()
    assert len(listed) == 1
    assert listed[0]["extractor"] == "lop_chu"
    assert listed[0]["source_quality_rank"] == 3
    assert listed[0]["upgraded_from_doc_gg"] is True
    assert listed[0]["maturity_rung"] == "NAC_2_SACH_CHUONG"

    full = restored_books.get_book_content(slug)
    assert full["status"] == "ok"
    assert full["extractor"] == "lop_chu"
    assert full["source_quality_rank"] == 3
    assert full["upgraded_from_doc_gg"] is True
    assert "Can chi" in full["content_md"]
    assert "Can chỉ" not in full["content_md"]
    assert "<!-- page 1 -->" in full["content_md"]
    assert "<!-- page 2 -->" in full["content_md"]

    p2 = restored_books.get_book_content(slug, page=2)
    assert p2["status"] == "ok"
    assert p2["page"] == 2
    assert "Trang hai về Thể dụng." in p2["content_md"]
    assert "Mục lục" not in p2["content_md"]


def test_missing_doc_gg_falls_back_gracefully_to_content_md(tmp_path, monkeypatch):
    rb_root = tmp_path / "restored_books"
    missing_dg = tmp_path / "khong-ton-tai"
    slug = "trich-thien-tuy-binh-chu-nham-thiet-tieu"

    _write_rb_book(
        rb_root,
        slug,
        "Can chỉ còn nguyên khi thiếu doc_gg.",
        {"extractor": "ocr+gemma", "total_pages": 1},
    )
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: rb_root)
    monkeypatch.setenv("YI_DOC_GG_ROOT", str(missing_dg))

    full = restored_books.get_book_content(slug)
    assert full["status"] == "ok"
    assert full["extractor"] == "ocr+gemma"
    assert full["source_quality_rank"] == 1
    assert full["upgraded_from_doc_gg"] is False
    assert "Can chỉ" in full["content_md"]
    assert full["maturity_rung"] == "NAC_1_CHU_THO"


def test_lexicon_4cot_loads_360_plus_public_domain_entries_and_isolates_school_tags():
    entries = unified_catalog.load_lexicon_4cot()
    assert len(entries) >= 360
    assert all(e["licenseSpdx"] == "PUBLIC-DOMAIN" for e in entries)
    assert all(e["pinStatus"] == "NGUYEN_VAN" for e in entries)

    # Khử trùng w01SourceId khi cùng schoolTag (`luc_hao`: luc-hao-phan-ngam-tsbd -> luc-hao-phan-ngam),
    # nhưng giữ nguyên bản khác trường phái (`ky_mon`: ky-mon-phan-ngam).
    ids = {e["id"] for e in entries}
    assert "luc-hao-phan-ngam" in ids
    assert "luc-hao-phan-ngam-tsbd" not in ids
    assert "ky-mon-phan-ngam" in ids

    # Sách Tử Vi chỉ được trả mục thuộc `tu_vi`, không lẫn `bat_tu` hay `ky_mon`.
    tv_match = unified_catalog.match_lexicon_4cot_for_book(
        "tu-vi-ham-so",
        "Xem Đắc viên 得垣, Tuần không, Hóa Kỵ, Phục ngâm và Thể dụng.",
    )
    assert tv_match["terms"]
    for t in tv_match["terms"]:
        assert "tu_vi" in t["schoolTags"], t
    assert tv_match["homonym_warnings"]
    for w in tv_match["homonym_warnings"]:
        assert "tu_vi" in w["currentSchool"]["schoolTags"]
        assert "tu_vi" not in w["otherSchool"]["schoolTags"]

    # Sách Bát Tự chỉ được trả mục thuộc `bat_tu`/`tu_binh`, không lẫn `tu_vi` hay `mai_hoa`.
    bt_match = unified_catalog.match_lexicon_4cot_for_book(
        "trich-thien-tuy-binh-chu-nham-thiet-tieu",
        "Luận Bất lộc 不祿, Thể dụng 體用 và Nhập mộ.",
    )
    assert bt_match["terms"]
    for t in bt_match["terms"]:
        assert set(t["schoolTags"]) & {"bat_tu", "tu_binh"}, t
    assert bt_match["homonym_warnings"]
    assert all(
        set(w["currentSchool"]["schoolTags"]) & {"bat_tu", "tu_binh"}
        for w in bt_match["homonym_warnings"]
    )

    # Sách tham khảo ngoài môn EN không được nạp thuật ngữ Đông phương.
    en_match = unified_catalog.match_lexicon_4cot_for_book(
        "balliett-philosophy-of-numbers",
        "Thể dụng Tuần không Đắc viên",
    )
    assert en_match == {"terms": [], "homonym_warnings": []}


def test_w01_source_id_dedup_only_merges_when_school_tags_overlap(tmp_path):
    w01 = {
        "entries": [
            {
                "id": "shared-term",
                "schoolTags": ["luc_hao"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {"pinStatus": "NGUYEN_VAN", "glyphTraditional": "伏吟"},
                "hanThuong": None,
                "viet": {"hanViet": "Phục ngâm", "thuanVietNgan": "Đứng yên"},
                "vietGiaiNghia": None,
            }
        ]
    }
    w02 = {
        "entries": [
            {
                "id": "shared-term-same-school",
                "schoolTags": ["luc_hao"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {"pinStatus": "NGUYEN_VAN", "w01SourceId": "shared-term", "glyphTraditional": "伏吟"},
                "viet": {"hanViet": "Phục ngâm"},
            },
            {
                "id": "shared-term-other-school",
                "schoolTags": ["ky_mon"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {"pinStatus": "NGUYEN_VAN", "w01SourceId": "shared-term", "glyphTraditional": "伏吟"},
                "viet": {"hanViet": "Phục ngâm"},
            },
            {
                "id": "rejected-non-pd",
                "schoolTags": ["ky_mon"],
                "licenseSpdx": "CC-BY-NC",
                "hanCo": {"pinStatus": "NGUYEN_VAN"},
            },
            None,
        ]
    }
    (tmp_path / "yi-corpus-w01-lexicon-4-cot.json").write_text(json.dumps(w01, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "yi-corpus-w02-lexicon-4-cot.json").write_text(json.dumps(w02, ensure_ascii=False), encoding="utf-8")

    loaded = unified_catalog.load_lexicon_4cot(data_dir=tmp_path)
    ids = {e["id"] for e in loaded}
    assert ids == {"shared-term", "shared-term-other-school"}

    # Sửa bản sao trả về không làm bẩn bộ nhớ đệm.
    loaded[0]["viet"]["hanViet"] = "Bị sửa"
    reloaded = unified_catalog.load_lexicon_4cot(data_dir=tmp_path)
    assert reloaded[0]["viet"]["hanViet"] == "Phục ngâm"


def test_api_content_exposes_catalog_metadata_and_lexicon():
    r = TestClient(app).get("/api/library/restored-books/bat-tu-lac-luc-tu-tam-menh-tieu-tuc-phu-pd/content")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["subject_id"] == "bat_tu"
    assert body["public_domain"] is True
    assert body["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert body["maturity_rung"] in unified_catalog.MATURITY_RUNGS
    assert isinstance(body["source_quality_rank"], int)
    assert isinstance(body["lexicon_4cot"], list)
    assert isinstance(body["homonym_warnings"], list)


def test_copyright_wall_blocks_non_pd_books_for_guests(monkeypatch):
    import api.auth as auth_mod

    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: None)
    client = TestClient(app)
    non_pd_ids = [
        "du-doan-tu-tru-thieu-vy-hoa",
        "kinh-dich-tron-bo-ngo-tat-to",
        "tu-vi-dau-so-toan-thu-vu-tai-luc",
        "trich-thien-tuy-binh-chu-nham-thiet-tieu",
    ]
    for bid in non_pd_ids:
        r = client.get(f"/api/library/restored-books/{bid}/content")
        assert r.status_code == 403, f"Non-PD {bid} phải trả 403 cho khách, nhận {r.status_code}"

    # Campbell 1931 (bản gốc Mỹ 1931) đã mở khóa Public Domain từ 2027-01-01 UTC
    r_cb = client.get("/api/library/restored-books/campbell-your-days-are-numbered/content")
    assert r_cb.status_code == 200
    assert r_cb.json()["public_domain"] is True
    assert r_cb.json()["source_license_spdx"] == "PUBLIC-DOMAIN"

    # /list chỉ trả sách PUBLIC-DOMAIN cho khách
    lst = client.get("/api/library/restored-books/list").json()
    assert lst["books"]
    assert all(b["public_domain"] is True and b["source_license_spdx"] == "PUBLIC-DOMAIN" for b in lst["books"])
    assert not any(b["book_id"] in non_pd_ids for b in lst["books"])

    # /search không xả trích đoạn từ sách non-PD cho khách
    srch = client.get("/api/library/restored-books/search?q=Th%C3%A1i%20Tu%E1%BA%BF&max_results=30").json()
    pd_ids = {b["book_id"] for b in lst["books"]}
    assert all(h["book_id"] in pd_ids for h in srch["hits"])
    srch_tvh = client.get("/api/library/restored-books/search?q=Thi%E1%BB%87u%20V%C4%A9%20Hoa&max_results=30").json()
    assert all(h["book_id"] in pd_ids for h in srch_tvh["hits"])
    assert not any(h["book_id"] in non_pd_ids for h in srch_tvh["hits"])
    assert client.get("/api/library/restored-books/search?q=Sachvui.Com&max_results=10").json()["hits"] == []

    # Chủ trang vẫn đọc được toàn kho (gồm cả nhánh doc_gg có đủ public_domain & source_license_spdx)
    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: {"user_id": 1, "role": "owner"})
    r_own = client.get("/api/library/restored-books/trich-thien-tuy-binh-chu-nham-thiet-tieu/content")
    assert r_own.status_code == 200
    b_own = r_own.json()
    assert "public_domain" in b_own and b_own["public_domain"] is False
    assert "source_license_spdx" in b_own
    assert client.get("/api/library/restored-books/list").json()["total_books"] > len(lst["books"])


def test_path_traversal_and_invalid_page_are_blocked(tmp_path, monkeypatch):
    rb_root = tmp_path / "restored_books"
    dg_root = tmp_path / "doc_gg"
    rb_root.mkdir()
    dg_root.mkdir()
    _write_rb_book(tmp_path, "secret-dir", "BI MAT", {"extractor": "markitdown"})
    _write_doc_gg_book(
        tmp_path,
        "dg-outside",
        "lop_chu",
        [{"trang_pdf": 1, "chu": "NGOAI VUNG", "nguon": "lop_chu"}],
    )
    _write_rb_book(rb_root, "sach-binh-thuong", "Noi dung sach.", {"extractor": "markitdown"})

    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: rb_root)
    monkeypatch.setenv("YI_DOC_GG_ROOT", str(dg_root))

    assert restored_books.get_book_content("../secret-dir")["status"] == "not_found"
    assert restored_books._find_doc_gg_lop_chu("../dg-outside") is None
    assert restored_books.get_book_content("sach-binh-thuong", page=0)["status"] == "not_found"
    assert restored_books.get_book_content("sach-binh-thuong", page=-1)["status"] == "not_found"
    assert restored_books.get_book_content("sach-binh-thuong", page=False)["status"] == "not_found"


def test_merged_w01_alias_preserves_inline_homonym_warning():
    res = unified_catalog.match_lexicon_4cot_for_book("tang-san-boc-dich", "Phản ngâm 反吟")
    phan_ngam = next((t for t in res["terms"] if t["id"] == "luc-hao-phan-ngam"), None)
    assert phan_ngam is not None
    assert "luc-hao-phan-ngam-tsbd" in phan_ngam.get("aliases", [])
    assert phan_ngam.get("homonymWarning") is not None
    assert phan_ngam["homonymWarning"]["pairId"] == "homonym-w02-02-phan-ngam"


def test_list_books_chars_matches_upgraded_doc_gg_content(tmp_path, monkeypatch):
    rb_root = tmp_path / "restored_books"
    dg_root = tmp_path / "doc_gg"
    slug = "tu-vi-ham-so"
    _write_rb_book(rb_root, slug, "OCR ngan", {"extractor": "ocr+gemma", "total_pages": 1})
    _write_doc_gg_book(
        dg_root,
        slug,
        "lop_chu",
        [{"trang_pdf": 1, "chu": "Lop chu sach dai hon rat nhieu so voi OCR ngan.", "nguon": "lop_chu"}],
    )
    monkeypatch.setattr(restored_books, "_resolve_library_root", lambda: rb_root)
    monkeypatch.setenv("YI_DOC_GG_ROOT", str(dg_root))

    listed = restored_books.list_books()
    full = restored_books.get_book_content(slug)
    assert listed[0]["upgraded_from_doc_gg"] is True
    assert listed[0]["chars"] == full["chars"]


def test_export_pdf_allows_public_domain_and_blocks_non_public_domain():
    client = TestClient(app)

    # Sách cổ PUBLIC-DOMAIN trong kệ Nhân Tướng Học phải xuất PDF thật
    ok = client.get("/api/library/restored-books/nhan-tuong-than-tuong-thiet-quan-dao-hua-phu/export-pdf")
    assert ok.status_code == 200, ok.text[:200]
    assert ok.headers["content-type"].startswith("application/pdf")
    assert ok.content.startswith(b"%PDF-")

    # Sách hiện đại / chưa khai báo PUBLIC-DOMAIN bắt buộc trả 403 (decisions/0049)
    blocked = client.get("/api/library/restored-books/ly-thuyet-tuong-so-hoang-tuan/export-pdf")
    assert blocked.status_code == 403

    # Chặn path traversal
    missing = client.get("/api/library/restored-books/khong-ton-tai-xyz/export-pdf")
    assert missing.status_code == 404


def test_markdown_to_safe_pdf_html_escapes_script_and_renders_tables():
    html_out = restored_books._markdown_to_safe_pdf_html(
        "Test <Title>",
        "Sub",
        "> Trích dẫn cổ\n\n| A | B |\n|---|---|\n| 1 | <script>alert(1)</script> |",
    )
    assert "<script>" not in html_out
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in html_out
    assert "<table>" in html_out
    assert "<blockquote>" in html_out


def test_escape_inline_md_is_linear_on_unclosed_brackets_and_preserves_urls():
    import time

    t0 = time.perf_counter()
    res = restored_books._escape_inline_md("[a" * 40000)
    elapsed = time.perf_counter() - t0
    assert elapsed < 0.5, f"ReDoS regression: {elapsed:.3f}s"
    assert res.startswith("[a[a")

    linked = restored_books._escape_inline_md("[Xem](https://example.com/a**b**c)")
    assert linked == '<a href="https://example.com/a**b**c">Xem</a>'

    not_table = restored_books._markdown_to_safe_pdf_html("T", "S", "| col |\n--- not a table")
    assert "<table>" not in not_table


def test_markdown_to_safe_pdf_html_renders_horizontal_rules():
    md = "Đoạn đầu\n---\nĐoạn hai\n\n***\n\n- - -\n\n___\n\n--- không phải kẻ ngang\n--"
    html_out = restored_books._markdown_to_safe_pdf_html("T", "S", md)
    assert html_out.count("<hr />") == 4
    assert "<p>---</p>" not in html_out
    assert "<p>***</p>" not in html_out
    assert "<p>___</p>" not in html_out
    assert "--- không phải kẻ ngang" in html_out
    assert "--" in html_out
    assert "hr {" in html_out

    list_hr = restored_books._markdown_to_safe_pdf_html("T", "S", "- mục 1\n- - -\n- mục 2\n* * *\n* mục 3")
    assert list_hr.count("<hr />") == 2
    assert "<li>- -</li>" not in list_hr
    assert "<li>* *</li>" not in list_hr
    assert list_hr.count("<li>mục ") == 3


def test_escape_inline_md_supports_italic_bold_code_and_stays_linear():
    import time

    assert restored_books._escape_inline_md("*Chú thích*") == "<em>Chú thích</em>"
    assert restored_books._escape_inline_md("**Chữ *nghiêng* đậm**") == "<strong>Chữ <em>nghiêng</em> đậm</strong>"
    assert restored_books._escape_inline_md("*a **b** c*") == "<em>a <strong>b</strong> c</em>"
    assert restored_books._escape_inline_md("*a *b*") == "*a <em>b</em>"
    assert restored_books._escape_inline_md("***Tựa***") == "<em><strong>Tựa</strong></em>"
    assert restored_books._escape_inline_md("***a** b*") == "<em><strong>a</strong> b</em>"
    assert restored_books._escape_inline_md("****Tựa****") == "<strong><strong>Tựa</strong></strong>"
    assert restored_books._escape_inline_md("**a***") == "<strong>a</strong>*"
    assert restored_books._escape_inline_md("***a**") == "*<strong>a</strong>"
    assert restored_books._escape_inline_md("`a*b*c` và 2 * 3 * 4") == "<code>a*b*c</code> và 2 * 3 * 4"
    assert restored_books._escape_inline_md("`[x](https://evil.test)`") == "<code>[x](https://evil.test)</code>"
    assert restored_books._escape_inline_md("[`b`](https://a.test)") == '<a href="https://a.test"><code>b</code></a>'
    assert (
        restored_books._escape_inline_md("[a `b` and `c`](https://a.test)")
        == '<a href="https://a.test">a <code>b</code> and <code>c</code></a>'
    )
    assert restored_books._escape_inline_md("[x](https://a.test/`b`)") == '<a href="https://a.test/`b`">x</a>'
    assert (
        restored_books._escape_inline_md("**[a `b`](https://a.test)**")
        == '<strong><a href="https://a.test">a <code>b</code></a></strong>'
    )
    assert (
        restored_books._escape_inline_md("[Xem](https://example.com/a*b*c)")
        == '<a href="https://example.com/a*b*c">Xem</a>'
    )
    # Chống va chạm và chống phình đệ quy placeholder
    assert restored_books._escape_inline_md("\x00YI0\x00 `foo`") == "\x00YI0\x00 <code>foo</code>"
    bomb = " ".join(f"`\x00YI{i + 1}\x00\x00YI{i + 1}\x00`" for i in range(12))
    bomb_out = restored_books._escape_inline_md(bomb)
    assert len(bomb_out) < len(bomb) * 3

    for label, unit, n_small, n_large in (
        ("italic", "*a ", 10000, 40000),
        ("bold", "**a ", 5000, 20000),
        ("code", "`a` ", 5000, 20000),
        ("link", "[a](https://x.test) ", 2500, 10000),
    ):
        small_s = unit * n_small
        large_s = unit * n_large
        # Lấy min của 3 lượt để loại nhiễu GC/VM steal đột biến trên runner CI dùng chung.
        def _best(payload: str) -> float:
            best = float("inf")
            for _ in range(3):
                t0 = time.perf_counter()
                _ = restored_books._escape_inline_md(payload)
                best = min(best, time.perf_counter() - t0)
            return best

        elapsed_small = _best(small_s)
        elapsed_large = _best(large_s)
        # 4x kích thước đầu vào: O(n) ~4x, O(n^2) ~16x; nới trần tường 2.0s tránh flake CI.
        assert elapsed_large < 2.0, f"ReDoS/O(n^2) regression on {label}: {elapsed_large:.3f}s"
        assert elapsed_large < max(elapsed_small * 10.0, 0.6), (
            f"Non-linear scaling on {label}: 1x={elapsed_small:.4f}s, 4x={elapsed_large:.4f}s"
        )


def test_all_sixteen_nhan_tuong_pd_books_are_free_of_raw_machine_jargon():
    forbidden = ("t_now", "Iron Rule", "Zero-Storage", "PUBLIC-DOMAIN", "ADR-", "PII")
    for slug in (
        "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
        "nhan-tuong-tay-phuong-cheiro-galton",
        "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu",
        "nhan-tuong-ma-y-toan-bien-thai-thanh",
        "nhan-tuong-nhan-luan-dai-thong-phu-pd",
        "nhan-tuong-ngoc-quan-chieu-than-cuc-pd",
        "nhan-tuong-nguyet-ba-dong-trung-ky-pd",
        "nhan-tuong-darwin-bieu-cam-1872-pd",
        "nhan-tuong-charles-bell-giai-phau-1844-pd",
        "nhan-tuong-lavater-pocket-1817-pd",
        "nhan-tuong-mantegazza-1890-pd",
        "nhan-tuong-linh-khu-ngu-sac-pd",
        "nhan-tuong-william-james-1890-pd",
        "nhan-tuong-duchenne-1862-pd",
        "nhan-tuong-nhan-vat-chi-pd",
        "nhan-tuong-francis-warner-1885-pd",
    ):
        body = restored_books.get_book_content(slug)
        assert body["status"] == "ok"
        assert body["public_domain"] is True
        for tok in forbidden:
            assert tok not in body["content_md"], f"{slug} còn lọt {tok!r}"

    client = TestClient(app)
    expected_pdfs = {
        "nhan-tuong-bang-giam-tam-tuong-tuan-tu": "nhan-tuong-bang-giam-co-dien-v1.0.pdf",
        "nhan-tuong-ma-y-toan-bien-thai-thanh": "nhan-tuong-ma-y-thai-thanh-v1.0.pdf",
        "nhan-tuong-ngoc-quan-chieu-than-cuc-pd": "nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf",
        "nhan-tuong-nguyet-ba-dong-trung-ky-pd": "nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf",
        "nhan-tuong-nhan-luan-dai-thong-phu-pd": "nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf",
        "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu": "nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf",
        "nhan-tuong-tay-phuong-cheiro-galton": "nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf",
        "nhan-tuong-darwin-bieu-cam-1872-pd": "nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf",
        "nhan-tuong-charles-bell-giai-phau-1844-pd": "nhan-tuong-charles-bell-giai-phau-1844-v1.0.pdf",
        "nhan-tuong-lavater-pocket-1817-pd": "nhan-tuong-lavater-pocket-1817-v1.0.pdf",
        "nhan-tuong-mantegazza-1890-pd": "nhan-tuong-mantegazza-1890-v1.0.pdf",
        "nhan-tuong-linh-khu-ngu-sac-pd": "nhan-tuong-linh-khu-ngu-sac-v1.0.pdf",
        "nhan-tuong-william-james-1890-pd": "nhan-tuong-william-james-1890-v1.0.pdf",
        "nhan-tuong-duchenne-1862-pd": "nhan-tuong-duchenne-1862-v1.0.pdf",
        "nhan-tuong-nhan-vat-chi-pd": "nhan-tuong-nhan-vat-chi-v1.0.pdf",
        "nhan-tuong-francis-warner-1885-pd": "nhan-tuong-francis-warner-1885-v1.0.pdf",
    }
    for slug, pdf_name in expected_pdfs.items():
        pdf_r = client.get(f"/api/library/restored-books/{slug}/export-pdf")
        assert pdf_r.status_code == 200 and pdf_r.content.startswith(b"%PDF-")
        pub_path = Path(__file__).resolve().parents[1] / "data" / "published" / pdf_name
        assert pub_path.is_file(), f"Thiếu ấn phẩm PDF đã xuất bản: {pub_path}"
        assert len(pdf_r.content) > 100_000, f"{pdf_name} quá nhỏ: {len(pdf_r.content)}"
        assert pdf_r.content == pub_path.read_bytes(), f"{slug} chưa phục vụ đúng PDF đã dàn trang"
        assert f"yi-chronos-{slug}.pdf" in pdf_r.headers.get("content-disposition", "")


def test_all_nhan_tuong_pd_books_dynamic_clean_and_exact_pdf():
    """Quét động TOÀN BỘ sách Nhân Tướng PD trên đĩa (>= 29 cuốn): sạch mã máy & khớp byte PDF."""
    import json

    repo_root = Path(__file__).resolve().parents[1]
    manifests = sorted((repo_root / "data" / "restored_books").glob("nhan-tuong-*/manifest.json"))
    assert len(manifests) >= 29
    forbidden = (
        "t_now",
        "iron rule",
        "zero-storage",
        "public-domain",
        "adr-",
        "pii",
        "sha256=",
    )
    client = TestClient(app)
    for mp in manifests:
        m = json.loads(mp.read_text(encoding="utf-8"))
        slug = m["book_id"]
        assert m.get("public_domain") is True, f"{slug} thiếu public_domain=True"
        content_path = mp.parent / "content.md"
        md_lower = content_path.read_text(encoding="utf-8").lower()
        for tok in forbidden:
            assert tok not in md_lower, f"{slug}/content.md còn lọt từ cấm {tok!r}"
        pub_rel = m["published_pdf"]
        pub_path = repo_root / pub_rel
        assert pub_path.is_file(), f"Thiếu PDF cho {slug}: {pub_path}"
        pdf_r = client.get(f"/api/library/restored-books/{slug}/export-pdf")
        assert pdf_r.status_code == 200 and pdf_r.content.startswith(b"%PDF-"), slug
        assert pdf_r.content == pub_path.read_bytes(), f"{slug} PDF API lệch byte tệp gốc"
        assert f"yi-chronos-{slug}.pdf" in pdf_r.headers.get("content-disposition", "")


def test_all_pd_books_resolve_human_vietnamese_titles_and_match_12_school_4cot_lexicon():
    books = restored_books.list_books()
    assert books

    # Không một đầu sách nào được rơi về slug thô thiếu dấu khi manifest đã khai `title_vi`.
    for b in books:
        assert b["title"], b
        if b["public_domain"] and b["book_id"] != "balliett-philosophy-of-numbers":
            assert b["title"] != restored_books._slug_to_title(b["book_id"]), b["book_id"]

    entries = unified_catalog.load_lexicon_4cot()
    assert len(entries) >= 1500
    all_tags = {tag for e in entries for tag in e.get("schoolTags", [])}
    assert {
        "phong_thuy",
        "trach_nhat",
        "dai_luc_nham",
        "thai_at",
        "hoang_cuc",
        "thiet_ban",
        "dong_y_van_khi",
        "nhan_tuong_hoc",
    }.issubset(all_tags)

    # Mọi sách PD thuộc Đông phương (ngoài EN stub) đều khớp từ điển 4 cột ngay trong trình đọc.
    for b in books:
        if not b["public_domain"] or b["is_reference_stub"]:
            continue
        content = restored_books.get_book_content(b["book_id"])
        assert content["status"] == "ok"
        assert content["title"] == b["title"]
        assert len(content["lexicon_4cot"]) >= 1, f"{b['book_id']} ({b['subject_id']}) thiếu từ điển 4 cột"

    # Kiểm tra riêng Nội Kinh Tố Vấn phải mang thẻ `dong_y_van_khi` và Mai Hoa Dịch Số phải về đúng kệ `mai_hoa_luc_hao`.
    nk_subj = unified_catalog.resolve_subject(
        "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd",
        school_hint="dong_y_van_khi",
    )
    assert "dong_y_van_khi" in nk_subj["school_tags"]

    mh_subj = unified_catalog.resolve_subject(
        "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd",
        school_hint="mai_hoa",
    )
    assert mh_subj["subject_id"] == "mai_hoa_luc_hao"
    assert "mai_hoa" in mh_subj["school_tags"]
    mh_content = restored_books.get_book_content("mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd")
    assert mh_content["subject_id"] == "mai_hoa_luc_hao"
    assert any("mai_hoa" in t.get("schoolTags", []) for t in mh_content["lexicon_4cot"])


def test_lexicon_falls_back_to_embedded_data_when_docs_dir_is_absent(tmp_path, monkeypatch):
    emb_dir = tmp_path / "embedded_data" / "du-lieu-thi-diem"
    emb_dir.mkdir(parents=True)
    sample = {
        "entries": [
            {
                "id": "emb-phong-thuy-minh-duong",
                "schoolTags": ["phong_thuy"],
                "licenseSpdx": "PUBLIC-DOMAIN",
                "hanCo": {"pinStatus": "NGUYEN_VAN", "glyphTraditional": "明堂"},
                "viet": {"hanViet": "Minh đường"},
            }
        ]
    }
    (emb_dir / "yi-corpus-w04-lexicon-4-cot.json").write_text(json.dumps(sample, ensure_ascii=False), encoding="utf-8")

    monkeypatch.setattr(unified_catalog, "_PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(unified_catalog, "DEFAULT_LEXICON_DIR", tmp_path / "docs" / "nghien-cuu" / "du-lieu-thi-diem")

    resolved = unified_catalog._resolve_default_lexicon_dir()
    assert resolved == emb_dir
    isolated = unified_catalog.load_lexicon_4cot()
    assert [e["id"] for e in isolated] == ["emb-phong-thuy-minh-duong"]
    matched = unified_catalog.match_lexicon_4cot_for_book("phong-thuy-hoang-de-trach-kinh-pd", "Xem Minh đường 明堂.")
    assert [t["id"] for t in matched["terms"]] == ["emb-phong-thuy-minh-duong"]



