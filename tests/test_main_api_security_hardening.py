"""Security tests for api/main.py path traversal containment and exception-detail masking."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

import api.main as main_mod

client = TestClient(main_mod.app)


def test_safe_child_path_blocks_traversal_and_symlink(tmp_path: Path) -> None:
    base = tmp_path / "root"
    base.mkdir()
    inside = base / "book"
    inside.mkdir()
    valid = inside / "img.png"
    valid.write_bytes(b"ok")

    secret = tmp_path / "secret.txt"
    secret.write_text("TOP_SECRET_VALUE", encoding="utf-8")
    link = base / "escape.png"
    link.symlink_to(secret)

    assert main_mod._safe_child_path(base, "book", "img.png") == valid.resolve()
    assert main_mod._safe_child_path(base, "..", "secret.txt") is None
    assert main_mod._safe_child_path(base, "book/../../secret.txt") is None
    assert main_mod._safe_child_path(base, "book\\..\\secret.txt") is None
    assert main_mod._safe_child_path(base, "bad\x00.png") is None
    assert main_mod._safe_child_path(base, "bad:name.png") is None
    assert main_mod._safe_child_path(base, "bad\rname.png") is None
    assert main_mod._safe_child_path(base, "bad*glob.png") is None
    assert main_mod._safe_child_path(base, ".") is None
    assert main_mod._safe_child_path(base, "escape.png") is None


def test_redrawn_and_extracted_images_block_traversal(tmp_path: Path) -> None:
    secret = tmp_path / "secret.env"
    secret.write_text("DB_SECRET=should_never_leak", encoding="utf-8")

    redrawn_root = tmp_path / "redrawn"
    book_dir = redrawn_root / "sample-book"
    book_dir.mkdir(parents=True)
    ok_png = book_dir / "p0001-r1-v01.png"
    ok_png.write_bytes(b"\x89PNG\r\n\x1a\n")
    escape_link = book_dir / "escape.png"
    escape_link.symlink_to(secret)

    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch.object(main_mod, "REDRAWN_ROOT", redrawn_root),
    ):
        res_ok = client.get("/api/yi-publishing/redrawn/sample-book/p0001-r1-v01.png")
        assert res_ok.status_code == 200
        assert res_ok.headers.get("x-content-type-options") == "nosniff"

        res_sym = client.get("/api/yi-publishing/redrawn/sample-book/escape.png")
        assert "should_never_leak" not in res_sym.text
        assert res_sym.json().get("status") == "error"

        res_trav = client.get("/api/yi-publishing/redrawn/sample-book/..%2F..%2Fsecret.env")
        assert "should_never_leak" not in res_trav.text
        assert res_trav.status_code == 404 or res_trav.json().get("status") == "error"

    mineru_root = tmp_path / "mineru"
    ocr_dir = mineru_root / "sample-book" / "ocr"
    img_dir = ocr_dir / "images"
    img_dir.mkdir(parents=True)
    (ocr_dir / "demo_content_list_v2.json").write_text("[]", encoding="utf-8")
    (img_dir / "escape.jpg").symlink_to(secret)
    (img_dir / "ok.jpg").write_bytes(b"\xff\xd8\xff\xe0")

    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch.object(main_mod, "MINERU_OUTPUT_ROOT", mineru_root),
    ):
        res_img_ok = client.get("/api/yi-publishing/images/sample-book/ok.jpg")
        assert res_img_ok.status_code == 200
        assert res_img_ok.headers.get("x-content-type-options") == "nosniff"

        res_img_sym = client.get("/api/yi-publishing/images/sample-book/escape.jpg")
        assert "should_never_leak" not in res_img_sym.text
        assert res_img_sym.json().get("status") == "error"


def test_cover_endpoints_block_traversal_and_escape(tmp_path: Path) -> None:
    secret = tmp_path / "secret.txt"
    secret.write_text("PRIVATE_KEY_DATA", encoding="utf-8")
    proj_root = tmp_path / "proj"
    covers_root = proj_root / "covers"
    upload_root = proj_root / "uploads"
    covers_root.mkdir(parents=True)
    upload_root.mkdir(parents=True)
    (covers_root / "ok.jpg").write_bytes(b"\xff\xd8\xff\xe0")
    (upload_root / "u1-cover.jpg").write_bytes(b"\xff\xd8\xff\xe0")

    (proj_root / "data").mkdir(parents=True)
    (proj_root / "data" / "ai_keys.json").write_text('{"demo":"NOT_REAL"}', encoding="utf-8")

    def _fake_get_book(bid: str):
        if bid == "escaped-book":
            return {"cover_path": str(secret)}
        if bid == "root-secret-book":
            return {"cover_path": "data/ai_keys.json"}
        return None

    fake_store = SimpleNamespace(
        get_book=_fake_get_book,
        book_exists=lambda bid: bid == "ok",
    )

    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch.object(main_mod, "PUBLISHING_PROJECT_ROOT", proj_root),
        patch.object(main_mod, "COVERS_ROOT", covers_root),
        patch.object(main_mod, "UPLOAD_TEMP_ROOT", upload_root),
        patch("engine.yi_publishing.books_store.get_store", return_value=fake_store),
    ):
        res_ok = client.get("/api/yi-publishing/books/ok/cover")
        assert res_ok.status_code == 200
        assert res_ok.headers.get("x-content-type-options") == "nosniff"
        res_esc = client.get("/api/yi-publishing/books/escaped-book/cover")
        assert res_esc.status_code == 404
        assert "PRIVATE_KEY_DATA" not in res_esc.text
        res_root = client.get("/api/yi-publishing/books/root-secret-book/cover")
        assert res_root.status_code == 404
        assert "NOT_REAL" not in res_root.text

        assert client.get("/api/yi-publishing/uploads/u1/cover").status_code == 200
        assert client.get("/api/yi-publishing/uploads/../cover").status_code == 404
        assert client.get("/api/yi-publishing/uploads/..%2Fsecret/cover").status_code == 404
        assert client.get("/api/yi-publishing/uploads/..%2f..%2fsecret/cover").status_code == 404


def test_public_and_publishing_endpoints_mask_raw_exceptions(tmp_path: Path) -> None:
    sentinel = "SQLITE_SECRET_PATH_/srv/internal/users.db"

    def boom(*_args, **_kwargs):
        raise RuntimeError(sentinel)

    fake_store = SimpleNamespace(search_concepts=boom, search_passages_hybrid=boom)
    with patch("engine.yi_wiki.store.get_store", return_value=fake_store):
        res_wiki = client.get("/api/yi-wiki/search?q=thien")
        assert res_wiki.status_code == 200
        body = res_wiki.json()
        assert body["status"] == "error"
        assert sentinel not in body["message"]

    mineru_root = tmp_path / "mineru"
    book_dir = mineru_root / "bad-book"
    book_dir.mkdir(parents=True)
    (book_dir / "bad_content_list_v2.json").write_text("{not-json", encoding="utf-8")
    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch.object(main_mod, "MINERU_OUTPUT_ROOT", mineru_root),
    ):
        res_pages = client.get("/api/yi-publishing/books/bad-book/pages")
        assert res_pages.json()["status"] == "error"
        assert "Expecting property name" not in res_pages.json()["message"]

    proj_root = tmp_path / "proj"
    phu_path = proj_root / "data" / "yi_publishing" / "translations" / "tuvidauso-zh" / "_phu_thai_vi_layer3.json"
    phu_path.parent.mkdir(parents=True)
    phu_path.write_text("{corrupt", encoding="utf-8")
    with patch.object(main_mod, "PUBLISHING_PROJECT_ROOT", proj_root):
        res_phu = client.get("/api/yi-publishing/phu/phu-thai-vi")
        assert res_phu.json()["status"] == "error"
        assert "Expecting property name" not in res_phu.json()["message"]

    fake_pub_store = SimpleNamespace(book_exists=lambda _bid: True, recompute_progress=boom)
    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("engine.yi_publishing.books_store.get_store", return_value=fake_pub_store),
    ):
        res_recompute = client.post("/api/yi-publishing/books/demo/recompute-progress")
        assert res_recompute.status_code == 500
        assert sentinel not in res_recompute.json()["detail"]


def test_yi_wiki_search_hides_raw_passages_from_non_owners() -> None:
    calls = {"passages": 0}

    def fake_concepts(_q: str, limit: int = 20):
        return [{"canonical_vi": "Tứ Trụ", "canonical_zh": "四柱", "short_note": "Định nghĩa công khai"}]

    def fake_passages(_q: str, limit: int = 6):
        calls["passages"] += 1
        return [{"corpus_id": "du-doan-tu-tru-thieu-vy-hoa", "topic": "Tr. 1", "raw_text": "SECRET_BOOK_TEXT"}]

    fake_store = SimpleNamespace(search_concepts=fake_concepts, search_passages_hybrid=fake_passages)
    with patch("engine.yi_wiki.store.get_store", return_value=fake_store):
        # 1) Khách chưa đăng nhập: chỉ trả concepts, passages rỗng, không gọi search_passages_hybrid
        with patch("api.auth.get_current_user", return_value=None):
            r_guest = client.get("/api/yi-wiki/search?q=tu%20tru")
        assert r_guest.status_code == 200
        body_g = r_guest.json()
        assert body_g["results"] and body_g["passages"] == []
        assert "SECRET_BOOK_TEXT" not in r_guest.text
        assert calls["passages"] == 0
        vary_g = r_guest.headers.get("vary", "")
        assert all(tok in vary_g for tok in ("Cookie", "Authorization", "X-Session-Token"))

        # 2) User thường: vẫn chặn passages
        with patch("api.auth.get_current_user", return_value={"user_id": 2, "role": "user"}):
            r_user = client.get("/api/yi-wiki/search?q=tu%20tru")
        assert r_user.status_code == 200
        assert r_user.json()["passages"] == []
        assert calls["passages"] == 0

        # 3) Lỗi xác thực: fail-closed (chặn passages)
        with patch("api.auth.get_current_user", side_effect=RuntimeError("auth down")):
            r_err = client.get("/api/yi-wiki/search?q=tu%20tru")
        assert r_err.status_code == 200
        assert r_err.json()["passages"] == []
        assert calls["passages"] == 0

        # 4) Owner: xem đủ passages + Cache-Control private, no-store
        with patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}):
            r_owner = client.get("/api/yi-wiki/search?q=tu%20tru")
        assert r_owner.status_code == 200
        body_o = r_owner.json()
        assert len(body_o["passages"]) == 1
        assert calls["passages"] == 1
        assert r_owner.headers.get("cache-control") == "private, no-store"
        vary_o = r_owner.headers.get("vary", "")
        assert all(tok in vary_o for tok in ("Cookie", "Authorization", "X-Session-Token"))


def test_page_image_blocks_cached_png_symlink_and_middle_json_escape(tmp_path: Path) -> None:
    secret = tmp_path / "ext_secret.txt"
    secret.write_text("EXT_SECRET_CONTENT", encoding="utf-8")
    mineru_root = tmp_path / "mineru"
    ocr_dir = mineru_root / "b1" / "ocr"
    page_images = ocr_dir / "page_images"
    page_images.mkdir(parents=True)
    (ocr_dir / "b1_content_list_v2.json").write_text("[]", encoding="utf-8")
    (page_images / "p0001.png").symlink_to(secret)
    (ocr_dir / "b1_middle.json").symlink_to(secret)

    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch.object(main_mod, "MINERU_OUTPUT_ROOT", mineru_root),
    ):
        res = client.get("/api/yi-publishing/pages/b1/1/image")
        assert "EXT_SECRET_CONTENT" not in res.text
        assert res.json().get("status") == "error"
        assert main_mod._find_middle_json("b1") is None
        assert main_mod._find_middle_json("../b1") is None


def test_finalize_handles_symlinked_project_root_and_preserves_429_retry(tmp_path: Path) -> None:
    real_root = tmp_path / "real_root"
    (real_root / "uploads").mkdir(parents=True)
    (real_root / "raw_pdfs").mkdir(parents=True)
    (real_root / "covers").mkdir(parents=True)
    link_root = tmp_path / "link_root"
    link_root.symlink_to(real_root)
    (real_root / "uploads" / "t1.pdf").write_bytes(b"%PDF-1.4\n")
    saved_books: dict[str, dict] = {}
    fake_store = SimpleNamespace(
        book_exists=lambda bid: bid in saved_books,
        add_book=lambda **kw: saved_books.setdefault(kw["book_id"], kw),
    )
    with (
        patch.object(main_mod, "PUBLISHING_PROJECT_ROOT", link_root),
        patch.object(main_mod, "UPLOAD_TEMP_ROOT", link_root / "uploads"),
        patch.object(main_mod, "RAW_PDFS_ROOT", link_root / "raw_pdfs"),
        patch.object(main_mod, "COVERS_ROOT", link_root / "covers"),
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("engine.yi_publishing.books_store.get_store", return_value=fake_store),
        patch("engine.yi_publishing.cover_extractor.extract_pdf_metadata", return_value={"page_count": 3}),
    ):
        res = client.post(
            "/api/yi-publishing/books/finalize",
            json={"temp_id": "t1", "book_id": "sym-book", "title_vi": "Demo"},
        )
        assert res.status_code == 200
        assert res.json()["book"]["pdf_path"] == "raw_pdfs/sym-book.pdf"

    def rate_boom(*_args, **_kwargs):
        raise RuntimeError("HTTP 429 rate limit exceeded secret_token_xyz")

    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch.object(main_mod, "yi_publishing_page_layout", return_value={
            "status": "ok",
            "regions": [{"region_id": "r001", "type": "text", "lines": [{"line_id": "l1", "source_text": "道"}]}],
        }),
        patch.object(main_mod, "TRANSLATIONS_ROOT", tmp_path / "trans"),
        patch("engine.yi_publishing.translator.translate_page_lines", side_effect=rate_boom),
    ):
        res_tr = client.post("/api/yi-publishing/pages/sym-book/1/auto-translate", json={})
        assert res_tr.status_code == 200
        out = res_tr.json()
        assert out["status"] == "error"
        assert out["rate_limited"] is True
        assert "429" in out["message"]
        assert "secret_token_xyz" not in out["message"]


def test_main_uses_portable_project_root_and_hides_pdf_abs_paths(tmp_path: Path) -> None:
    src = Path(main_mod.__file__).read_text(encoding="utf-8")
    assert "/Users/ozvietnamdesktop" not in src

    secret_pdf = tmp_path / "secret_missing_dir" / "internal.pdf"
    fake_store = SimpleNamespace(
        get_book=lambda _bid: {"pdf_path": str(secret_pdf)},
        book_exists=lambda _bid: True,
        update_book=lambda _bid, **_kw: (_ for _ in ()).throw(ValueError("INTERNAL_VAL_SECRET")),
    )
    with (
        patch("api.auth.require_owner", return_value={"user_id": 1, "role": "owner"}),
        patch("engine.yi_publishing.books_store.get_store", return_value=fake_store),
    ):
        r_onboard = client.post("/api/yi-publishing/books/demo/onboard", json={})
        assert r_onboard.status_code == 404
        assert str(secret_pdf) not in r_onboard.json()["detail"]

        r_ocr = client.post("/api/yi-publishing/books/demo/jobs/ocr", json={"start_page": 1, "end_page": 2})
        assert r_ocr.status_code == 404
        assert str(secret_pdf) not in r_ocr.json()["detail"]

        r_patch = client.patch("/api/yi-publishing/books/demo", json={"title_vi": "X"})
        assert r_patch.status_code == 400
        assert "INTERNAL_VAL_SECRET" not in r_patch.json()["detail"]


def test_yi_publishing_internal_get_routes_require_owner() -> None:
    """Phiếu [YICHRONOS-306-P2-01]: 13 tuyến GET xưởng biên tập nội bộ bắt buộc require_owner."""
    owner_only_gets = (
        "/api/yi-publishing/books",
        "/api/yi-publishing/books/tuvidauso-zh/pages",
        "/api/yi-publishing/pages/tuvidauso-zh/1",
        "/api/yi-publishing/pages/tuvidauso-zh/1/image",
        "/api/yi-publishing/images/tuvidauso-zh/a.png",
        "/api/yi-publishing/redrawn/tuvidauso-zh/a.png",
        "/api/yi-publishing/regions/tuvidauso-zh/1/r1/redrawn",
        "/api/yi-publishing/translator/status",
        "/api/yi-publishing/uploads/t1/cover",
        "/api/yi-publishing/books/tuvidauso-zh/cover",
        "/api/yi-publishing/books/tuvidauso-zh/plan",
        "/api/yi-publishing/jobs",
        "/api/yi-publishing/jobs/j1",
    )
    for path in owner_only_gets:
        resp = client.get(path)
        assert resp.status_code in (401, 403), f"{path} leaked with HTTP {resp.status_code}"

    # Các tuyến từ điển / phú công khai vẫn hoạt động khi chưa đăng nhập
    no_raise_client = TestClient(main_mod.app, raise_server_exceptions=False)
    for public_path in (
        "/api/yi-publishing/wiki/lookup?zh=紫微",
        "/api/yi-publishing/wiki/all-tuvi",
        "/api/yi-publishing/wiki/search?q=",
        "/api/yi-publishing/phu/phu-thai-vi",
    ):
        resp = no_raise_client.get(public_path)
        assert resp.status_code not in (401, 403), f"{public_path} unexpectedly blocked ({resp.status_code})"


def test_ca311_unicode_nfd_gender_matches_nfc() -> None:
    """Ca 311: 'nữ' dạng NFD (macOS/iOS copy) phải đồng nhất với NFC trên toàn bộ schema và helper."""
    import unicodedata

    import api.phong_thuy_routes as pt_routes
    import api.schemas as schemas_mod
    import api.trang_hoi_tu_routes as tht_routes
    import api.tu_vi_routes as tv_routes
    from engine.cross_paradigm.phan_bien_ket_qua_user import _birth_key_normalized
    from engine.cross_paradigm.trang_hoi_tu import _norm_gender as tht_norm_gender
    from engine.yi_wiki.life_overview import _gioi

    nu_nfc = "nữ"
    nu_nfd = unicodedata.normalize("NFD", nu_nfc)
    assert nu_nfd != nu_nfc

    assert schemas_mod.normalize_gender_nfc(nu_nfd) == nu_nfc
    assert main_mod._chuan_hoa_gioi_tinh_ha_lac(nu_nfd) == nu_nfc
    assert pt_routes._validate_gender(nu_nfd) == nu_nfc
    assert tht_routes._validate_gender(nu_nfd) == nu_nfc
    assert _gioi(nu_nfd) == nu_nfc
    assert tht_norm_gender(nu_nfd) == nu_nfc
    assert _birth_key_normalized({"gender": nu_nfd})[2] == nu_nfc

    assert schemas_mod.LienHoaCastRequest(question_text="Q", number_right_hand=2, number_left_hand=3, gender=nu_nfd).gender == nu_nfc
    assert schemas_mod.BatTuCastRequest(birth_datetime_local="1992-05-10T10:30", gender=nu_nfd).gender == nu_nfc
    assert schemas_mod.BatTuKhongGioSinhRequest(birth_date="1992-05-10", gender=nu_nfd).gender == nu_nfc
    assert schemas_mod.HaLacCastRequest(birth_datetime_local="1992-05-10T10:30", gender=nu_nfd).gender == nu_nfc
    assert schemas_mod.TuViCastRequest(birth_datetime_local="1992-05-10T10:30", gender=nu_nfd).gender == nu_nfc
    assert tv_routes.TuViVanHanRequest(birth_datetime_local="1992-05-10T10:30", tang="life_arc", gender=nu_nfd).gender == nu_nfc
    assert tv_routes._AnalyzeRequest(birth_datetime_local="1992-05-10T10:30", gender=nu_nfd).gender == nu_nfc

    # Kiểm thử HTTP đầu cuối cho các route Tử Vi / Bát Tự / Hà Lạc / Liên Hoa
    r_lh_nfc = client.post("/api/lien-hoa/cast", json={"question_text": "Hỏi việc", "number_right_hand": 2, "number_left_hand": 3, "gender": nu_nfc})
    r_lh_nfd = client.post("/api/lien-hoa/cast", json={"question_text": "Hỏi việc", "number_right_hand": 2, "number_left_hand": 3, "gender": nu_nfd})
    assert r_lh_nfc.status_code == 200 and r_lh_nfd.status_code == 200
    assert r_lh_nfd.json() == r_lh_nfc.json()

    main_mod.app.dependency_overrides[main_mod.require_caller] = lambda: {"kind": "user", "user_id": 1, "role": "user"}
    try:
        r_bt_nfc = client.post("/api/bat-tu/cast", json={"birth_datetime_local": "1992-05-10T10:30", "gender": nu_nfc})
        r_bt_nfd = client.post("/api/bat-tu/cast", json={"birth_datetime_local": "1992-05-10T10:30", "gender": nu_nfd})
        assert r_bt_nfc.status_code == 200 and r_bt_nfd.status_code == 200
        assert r_bt_nfd.json() == r_bt_nfc.json()

        r_hl_nfc = client.post("/api/ha-lac/cast", json={"birth_datetime_local": "1992-05-10T10:30", "gender": nu_nfc})
        r_hl_nfd = client.post("/api/ha-lac/cast", json={"birth_datetime_local": "1992-05-10T10:30", "gender": nu_nfd})
        assert r_hl_nfc.status_code == 200 and r_hl_nfd.status_code == 200
        assert r_hl_nfd.json() == r_hl_nfc.json()
    finally:
        main_mod.app.dependency_overrides.pop(main_mod.require_caller, None)

    # Xác nhận các tuyến từng sót ở audit V1 (bat-tu/*, dong-y/*, gio-sinh/tim) và helper engine
    from engine.bat_tu.cast import cast_bat_tu
    from engine.ha_lac.cast import cast_ha_lac
    from engine.phong_thuy.bat_trach import evaluate_bat_trach

    assert cast_bat_tu(birth_datetime_local="1992-05-10T10:30", gender=nu_nfd)["tu_tru"] == cast_bat_tu(birth_datetime_local="1992-05-10T10:30", gender=nu_nfc)["tu_tru"]
    assert cast_ha_lac(birth_datetime_local="1992-05-10T10:30", gender=nu_nfd) == cast_ha_lac(birth_datetime_local="1992-05-10T10:30", gender=nu_nfc)
    assert evaluate_bat_trach(1992, nu_nfd, 180.0) == evaluate_bat_trach(1992, nu_nfc, 180.0)

    r_lg_nfc = client.post("/api/bat-tu/luan-giai", json={"birth_datetime_local": "1992-05-10T10:30", "gender": nu_nfc})
    r_lg_nfd = client.post("/api/bat-tu/luan-giai", json={"birth_datetime_local": "1992-05-10T10:30", "gender": nu_nfd})
    assert r_lg_nfc.status_code == 200 and r_lg_nfd.status_code == 200
    assert r_lg_nfd.json()["bat_tu_state"] == r_lg_nfc.json()["bat_tu_state"]

    r_cns_nfc = client.post("/api/dong-y/cau-noi-suc-khoe", json={"birth_datetime_local": "1992-05-10T10:30", "gender": nu_nfc})
    r_cns_nfd = client.post("/api/dong-y/cau-noi-suc-khoe", json={"birth_datetime_local": "1992-05-10T10:30", "gender": nu_nfd})
    assert r_cns_nfc.status_code == 200 and r_cns_nfd.status_code == 200
    assert r_cns_nfc.json().get("status") == "ok"
    assert r_cns_nfd.json() == r_cns_nfc.json()

    r_gs_nfc = client.post("/api/gio-sinh/tim", json={"ngay": "1992-05-10", "gioi": nu_nfc})
    r_gs_nfd = client.post("/api/gio-sinh/tim", json={"ngay": "1992-05-10", "gioi": nu_nfd})
    assert r_gs_nfc.status_code == 200 and r_gs_nfd.status_code == 200
    assert r_gs_nfd.json() == r_gs_nfc.json()

    main_mod.app.dependency_overrides[main_mod.require_caller] = lambda: {"kind": "user", "user_id": 1, "role": "user"}
    try:
        r_cmp_nfc = client.post("/api/bat-tu/compatibility", json={"person_a_birth": "1990-05-15T10:30", "person_b_birth": "1992-05-10T10:30", "person_a_gender": "nam", "person_b_gender": nu_nfc})
        r_cmp_nfd = client.post("/api/bat-tu/compatibility", json={"person_a_birth": "1990-05-15T10:30", "person_b_birth": "1992-05-10T10:30", "person_a_gender": "nam", "person_b_gender": nu_nfd})
        assert r_cmp_nfc.status_code == 200 and r_cmp_nfd.status_code == 200
        assert r_cmp_nfd.json()["compatibility"] == r_cmp_nfc.json()["compatibility"]
    finally:
        main_mod.app.dependency_overrides.pop(main_mod.require_caller, None)


def test_ca311_unicode_nfd_chi_and_luu_van_422() -> None:
    """Ca 311: 'Tỵ' NFD / 'Tị' / 'Tí' chuẩn hóa sạch; địa chi sai ở luu-van/snapshot trả 422 thay vì 500."""
    import unicodedata

    from engine.yi_wiki.cast import chuan_chi

    ty_nfd = unicodedata.normalize("NFD", "Tỵ")
    ti_nfc = "Tị"
    ti_nfd = unicodedata.normalize("NFD", "Tị")
    assert chuan_chi(ty_nfd) == "Tỵ"
    assert chuan_chi(ti_nfc) == "Tỵ"
    assert chuan_chi(ti_nfd) == "Tỵ"
    assert chuan_chi(unicodedata.normalize("NFD", "Tý")) == "Tý"
    assert chuan_chi("Tí") == "Tý"

    base = client.post("/api/yi-wiki/cast/niennguyetnhatthoi", json={"year_chi": "Tỵ", "month": 5, "day": 10, "hour_chi": "Tỵ"})
    assert base.status_code == 200
    for variant in (ty_nfd, ti_nfc, ti_nfd):
        res = client.post("/api/yi-wiki/cast/niennguyetnhatthoi", json={"year_chi": variant, "month": 5, "day": 10, "hour_chi": variant})
        assert res.status_code == 200, f"{variant!r} failed: {res.status_code} {res.text}"
        assert res.json()["chinh_quai"] == base.json()["chinh_quai"]
        assert res.json()["moving_line"] == base.json()["moving_line"]

        ri = client.post("/api/yi-wiki/interpret", json={"year_chi": variant, "month": 5, "day": 10, "hour_chi": variant})
        assert ri.status_code == 200

    lv_base = client.post("/api/yi-wiki/luu-van/snapshot", json={"birth_year_chi": "Tỵ", "birth_lunar_month": 5, "birth_lunar_day": 10, "birth_hour_chi": "Tỵ", "now_solar": "2026-12-31 12:00"})
    lv_var = client.post("/api/yi-wiki/luu-van/snapshot", json={"birth_year_chi": ty_nfd, "birth_lunar_month": 5, "birth_lunar_day": 10, "birth_hour_chi": ti_nfd, "now_solar": "2026-12-31 12:00"})
    assert lv_base.status_code == 200 and lv_var.status_code == 200
    assert lv_var.json()["input"] == lv_base.json()["input"]
    assert lv_var.json()["vong_1_khoi_sinh"] == lv_base.json()["vong_1_khoi_sinh"]
    assert lv_var.json()["vong_7_cong_huong"] == lv_base.json()["vong_7_cong_huong"]

    no_raise_client = TestClient(main_mod.app, raise_server_exceptions=False)
    lv_bad = no_raise_client.post("/api/yi-wiki/luu-van/snapshot", json={"birth_year_chi": "KhongTonTai", "birth_lunar_month": 5, "birth_lunar_day": 10, "birth_hour_chi": "Tý"})
    assert lv_bad.status_code == 422


def test_ca311_auth_before_422_on_10_routes() -> None:
    """Ca 311: 10 tuyến nhạy cảm bắt buộc trả 401 trước khi Pydantic kiểm body 422."""
    routes = (
        "/api/email/resend/key",
        "/api/yi-hermes/persons",
        "/api/yi-hermes/persons/p1/layer",
        "/api/yi-hermes/persons/p1/notes",
        "/api/yi-hermes/relationships",
        "/api/wallet/redeem",
        "/api/yi-hermes/memory/u1/facts",
        "/api/yi-hermes/memory/u1/summaries",
        "/api/yi-hermes/dyad/analyze",
        "/api/user/publications/share",
    )
    for path in routes:
        resp = client.post(path, json={})
        assert resp.status_code == 401, f"{path} expected 401 before 422, got {resp.status_code}"


def test_310_auth_before_422_and_all_tuvi_cache_and_filter() -> None:
    from unittest.mock import patch

    from engine.yi_wiki.store import filter_public_concepts

    client = TestClient(main_mod.app)
    with patch("api.auth.get_current_user", return_value=None):
        for path in (
            "/api/yi-lexicon/restored/not_an_int/plan",
            "/api/yi-lexicon/library/books/not_an_int",
            "/api/yi-lexicon/library/classify/not_an_int",
        ):
            assert client.get(path).status_code == 401, path
        for path in (
            "/api/yi-lexicon/mappings", "/api/yi-lexicon/interpret", "/api/yi-lexicon/corpora",
            "/api/yi-lexicon/ingest", "/api/yi-lexicon/distill", "/api/yi-lexicon/distill-queue/1/resolve",
            "/api/yi-lexicon/library/analyze", "/api/yi-lexicon/schools", "/api/yi-lexicon/restore",
            "/api/yi-lexicon/restored/plan", "/api/yi-lexicon/restored/plan/advance",
            "/api/yi-lexicon/restored/plan/batch", "/api/yi-lexicon/restored/plan/note",
            "/api/yi-publishing/wiki/concepts", "/api/yi-publishing/books/finalize",
            "/api/yi-publishing/books/upload", "/api/yi-publishing/books/1/auto-batch",
            "/api/yi-publishing/books/1/jobs/ocr",
            "/api/admin/promo/codes", "/api/admin/subscriptions/grant", "/api/admin/users/bulk",
            "/api/admin/hermes/commander/ask", "/api/admin/hermes/evolve/1/review",
        ):
            assert client.post(path, json={}).status_code == 401, path
        for path in (
            "/api/yi-publishing/regions/1/1/1/translation",
            "/api/yi-publishing/regions/1/1/1/lines/1/translation",
            "/api/admin/hermes/sage/tuvi/soul",
        ):
            assert client.put(path, json={}).status_code == 401, path
        assert client.delete("/api/yi-wiki/nhat-ky/delete/not_an_int").status_code == 401
        assert client.patch("/api/admin/users/not_an_int", json={}).status_code == 401

    cleaned = filter_public_concepts([
        {"concept_id": 1, "canonical_vi": "Tử Vi", "short_note": "Đế tinh.", "corpora": "a", "first_seen_corpus": "bat-tu-thieu-vi-hoa"},
        {"concept_id": 2, "canonical_vi": "Key", "short_note": "Tâm pháp/routing key cho quẻ 62 Tiểu Quá"},
        {"concept_id": 3, "canonical_vi": "Hà Lạc", "short_note": "_Nguồn: Xuân Cang (PBC phụ chú)_"},
        {"concept_id": 4, "canonical_vi": "Sách 2", "short_note": "Sách số 2 của Thầy. Bản hiện đại Thang Hành Dịch."},
        {"concept_id": 5, "canonical_vi": "Sách TQ", "short_note": "Biên soạn bản TQ hiện đại."},
    ])
    assert [c["concept_id"] for c in cleaned] == [1]
    assert "corpora" not in cleaned[0] and "first_seen_corpus" not in cleaned[0]

    for pub_url in (
        "/api/yi-publishing/wiki/search?q=",
        "/api/yi-wiki/concepts",
    ):
        r = client.get(pub_url)
        assert r.status_code == 200
        assert r.headers.get("cache-control") == "public, max-age=300, stale-while-revalidate=600", pub_url


def test_312_redteam_paths_and_sync_auth(monkeypatch) -> None:
    """Ca 312: khóa auth-trước-422 cho /api/sync & yi-hermes, xóa đường dẫn nội bộ/non-PD trên API công khai."""
    from unittest.mock import patch

    from engine.tu_vi.phu_the.nen import chiem_phu_the

    # 1) /api/yi-hermes/modules & 6 tuyến yi-hermes/* trả 401 trước 422
    with patch("api.auth.get_current_user", return_value=None):
        assert client.get("/api/yi-hermes/modules").status_code == 401
        assert client.post("/api/yi-hermes/chat", json={}).status_code == 401
        assert client.put("/api/yi-hermes/glossary/term/test", json={}).status_code == 401
        assert client.delete("/api/yi-hermes/memory/facts/not_an_int").status_code == 401
        assert client.get("/api/yi-hermes/memory/u1/search").status_code == 401
        assert client.put("/api/yi-hermes/context/manifest", json={}).status_code == 401
        assert client.put("/api/yi-hermes/context/founder", json={}).status_code == 401

    # 2) /api/sync/* chặn 503/401 trước Pydantic 422
    sync_probes = (
        ("POST", "/api/sync/upsert-from-firebase", {}),
        ("POST", "/api/sync/persons", {}),
        ("POST", "/api/sync/castings", {}),
        ("POST", "/api/sync/wallet/grant", {}),
        ("POST", "/api/sync/hon-nhan-song-phai", {}),
    )
    monkeypatch.delenv("YI_SYNC_API_KEY", raising=False)
    for method, path, body in sync_probes:
        r503 = client.request(method, path, json=body)
        assert r503.status_code == 503, f"{path} expected 503 before 422, got {r503.status_code}"
    monkeypatch.setenv("YI_SYNC_API_KEY", "test-sync-key-312")
    for method, path, body in sync_probes:
        r401 = client.request(method, path, json=body, headers={"X-API-Key": "wrong"})
        assert r401.status_code == 401, f"{path} expected 401 before 422, got {r401.status_code}"

    # 3) Bắc phái Phu Thê không lộ đường dẫn sách non-PD trung-chau-tu-vi-dau-so-2
    sample_ls = {"palaces": [{"name": "Phu Thê", "branch": "Tý", "branch_index": 0, "stars": [{"name": "Tử Vi", "type": "chinh"}]}]}
    pt_out = chiem_phu_the(sample_ls)
    pt_text = str(pt_out)
    assert "trung-chau-tu-vi-dau-so-2" not in pt_text
    assert "data/restored_books/" not in pt_text
    assert "source_file" not in pt_text

    # 4) Thần số không lộ docs/design/ hay data/than_so/
    r_ts = client.post("/api/than-so/cast", json={"name": "Nguyen Van A", "birth_date": "1990-05-15"})
    assert r_ts.status_code == 200
    assert "docs/design/" not in r_ts.text
    assert "data/than_so/" not in r_ts.text
    assert '"spec"' not in r_ts.text and '"journal"' not in r_ts.text

    # 5) wiki-12-tang/overview & adr0002/tan-bien-guard sạch đường dẫn nội bộ & nhãn ADR-0002
    r_ov = client.get("/api/wiki-12-tang/overview")
    assert r_ov.status_code == 200
    assert "data/tu_vi/" not in r_ov.text and "docs/design/" not in r_ov.text
    from api.wiki_strata12 import _clean_public_obj, _clean_public_overview_text
    assert _clean_public_overview_text("https://example.com/docs/guide") == "https://example.com/docs/guide"
    assert _clean_public_overview_text("https://example.com/data/v1/items.json") == "https://example.com/data/v1/items.json"
    assert "data/tu_vi/" not in _clean_public_overview_text("Đối chiếu (28 Q1 + 73 Q2, data/tu_vi/di_ban_toan_thu.json).")
    sample_url = "https://github.com/ozvietnam/yi-chronos/blob/main/docs/guide.md"
    assert _clean_public_obj({"primary_source_url": sample_url})["primary_source_url"] == ""
    ext_url = "https://zh.wikisource.org/wiki/%E5%91%A8%E6%98%93"
    assert _clean_public_obj({"primary_source_url": ext_url})["primary_source_url"] == ext_url
    r_gd = client.get("/api/wiki-12-tang/adr0002/tan-bien-guard")
    assert r_gd.status_code == 200
    gd_json = r_gd.json()
    assert "source_file" not in gd_json
    assert gd_json.get("policy") != "ADR-0002"

    # 6) trang_hoi_tu không trả cts_urn nội bộ urn:yi:repo:...
    import engine.cross_paradigm.trang_hoi_tu as tht_mod

    with (
        patch.object(tht_mod, "_cached_cards_by_school", return_value={"tu_vi": ({"card_id": "c1", "cts_urn": "urn:yi:repo:docs/design/TU-HOA-THEO-SACH.md:L21-L55", "active_statement_vi": "Thiên Cơ chủ biến động mềm."},)}),
        patch("engine.yi_wiki.strata12.route_progressive_reading", return_value={"tier1_cards": [{"card_id": "c1", "cts_urn": "urn:yi:repo:docs/design/TU-HOA-THEO-SACH.md:L21-L55", "active_statement_vi": "Thiên Cơ chủ biến động mềm."}]}),
    ):
        cits = tht_mod._pull_citations("tu_vi", {}, limit=3)
    assert len(cits) == 1
    assert cits[0]["cts_urn"] is None


def test_313_auth19_and_cd314_pbc_xuan_cang_filter() -> None:
    """Ca 313 + CD314-P1-01: 19 tuyến auth/topup/user trả 401 trước 422, lọc sạch PBC/Xuân Cang ở filter_public_concepts."""
    from unittest.mock import patch

    from engine.yi_wiki.store import filter_public_concepts

    with patch("api.auth.get_current_user", return_value=None):
        auth_401_probes = (
            ("POST", "/api/auth/setup-profile", {}),
            ("POST", "/api/auth/change-password", {}),
            ("POST", "/api/auth/switch-person", {}),
            ("POST", "/api/auth/my/persons", {}),
            ("PATCH", "/api/auth/my/persons/not_an_int", {}),
            ("DELETE", "/api/auth/my/persons/not_an_int", None),
            ("POST", "/api/auth/my/castings", {}),
            ("DELETE", "/api/auth/my/castings/not_an_int", None),
            ("POST", "/api/auth/my/favorites", {}),
            ("DELETE", "/api/auth/my/favorites/not_an_int", None),
            ("POST", "/api/hermes/ask", {}),
            ("POST", "/api/hermes/council", {}),
            ("POST", "/api/hermes/council/enqueue", {}),
            ("GET", "/api/yi-wiki/nhat-ky/get/not_an_int", None),
            ("GET", "/api/user/publications/not_an_int", None),
            ("GET", "/api/user/publications/not_an_int/file/pdf", None),
            ("POST", "/api/user/publications/not_an_int/archive", {}),
            ("DELETE", "/api/user/publications/shares/not_an_int", None),
            ("POST", "/api/topup/orders", {}),
        )
        for method, path, body in auth_401_probes:
            r = client.request(method, path, json=body) if body is not None else client.request(method, path)
            assert r.status_code == 401, f"{method} {path} expected 401 before 422, got {r.status_code}"

    cleaned = filter_public_concepts([
        {"concept_id": 1, "school": "ha_lac", "canonical_vi": "Quẻ Càn", "short_note": "Cương kiện."},
        {"concept_id": 9113, "school": "ha_lac", "canonical_vi": "Case study Hà Lạc — Bĩ hào tổng — PBC bình tổng quan Thái-Bĩ", "short_note": "_Nguồn: Xuân Cang p.128-129 (PBC tổng quan)_"},
        {"concept_id": 9070, "school": "ha_lac", "canonical_vi": "Quẻ Hà Lạc — Bác", "short_note": "**PBC bình quẻ Bác**"},
        {"concept_id": 9140, "school": "ha-lac-xuan-cang", "canonical_vi": "Case study Phần Ba — Tản Đà", "short_note": "Nội dung."},
        {"concept_id": 9999, "school": "tu_vi", "canonical_vi": "Bí danh", "aliases": '["Xuân Cang chú"]', "short_note": "Bình thường."},
    ])
    assert [c["concept_id"] for c in cleaned] == [1]


def test_remaining_auth_before_422_sweep() -> None:
    """Quét dứt điểm 29 tuyến auth-trước-422 cuối cùng (auth, buoc_di, topup, tu_vi_3layer, main)."""
    from unittest.mock import patch

    with patch("api.auth.get_current_user", return_value=None):
        probes = (
            ("POST", "/api/auth/register", {}),
            ("GET", "/api/auth/my/castings?limit=bad", None),
            ("GET", "/api/admin/buoc?so_ngay=bad", None),
            ("GET", "/api/admin/buoc/report?so_ngay=bad", None),
            ("GET", "/api/topup/orders/abc", None),
            ("POST", "/api/topup/orders/abc/demo-confirm", {}),
            ("GET", "/api/hermes/van-nam-nhanh/latest?target_year=bad", None),
            ("POST", "/api/hermes/van-nam-nhanh", {"target_year": "bad"}),
            ("POST", "/api/tu-vi/3-layer/feedback", {}),
            ("POST", "/api/hermes/deep-reading/enqueue", {}),
            ("GET", "/api/wallet/transactions?limit=bad", None),
            ("PUT", "/api/yi-hermes/soul/u1", {}),
            ("GET", "/api/yi-hermes/memory/u1/facts?limit=bad", None),
            ("GET", "/api/yi-hermes/memory/u1/summaries?limit=bad", None),
            ("GET", "/api/yi-hermes/memory/u1/top-terms?limit=bad", None),
            ("GET", "/api/yi-wiki/nhat-ky/list?limit=bad", None),
            ("GET", "/api/yi-hermes/persons?limit=bad", None),
            ("PUT", "/api/yi-hermes/persons/p1", {}),
            ("GET", "/api/yi-hermes/persons/p1/notes?limit=bad", None),
            ("GET", "/api/yi-hermes/relationships?limit=bad", None),
            ("GET", "/api/yi-lexicon/conflicts?limit=bad", None),
            ("POST", "/api/yi-lexicon/conflicts/bad/resolve", {}),
            ("GET", "/api/yi-research/jobs?limit=bad", None),
            ("GET", "/api/yi-publishing/books?hide_test=bad", None),
            ("GET", "/api/yi-publishing/pages/b1/bad", None),
            ("GET", "/api/yi-publishing/pages/b1/bad/image", None),
            ("POST", "/api/yi-publishing/pages/b1/bad/auto-translate", {}),
            ("GET", "/api/yi-publishing/jobs?limit=bad", None),
            ("GET", "/api/admin/users-list-for-vip", None),
        )
        for method, path, body in probes:
            r = client.request(method, path, json=body) if body is not None else client.request(method, path)
            assert r.status_code == 401, f"{method} {path} expected 401 before 422, got {r.status_code}"

    with patch("api.auth.get_current_user", return_value={"user_id": 2, "role": "user"}):
        assert client.get("/api/admin/users-list-for-vip").status_code == 403


def test_317_chu_de_catalog_owner_only() -> None:
    """Ca 317 (CD317-P1-01): khóa owner-only cho /api/chu-de-catalog và /{id}."""
    from unittest.mock import patch

    with patch("api.auth.get_current_user", return_value=None):
        assert client.get("/api/chu-de-catalog").status_code == 401
        assert client.get("/api/chu-de-catalog/bat-tu-can-ban").status_code == 401
    with patch("api.auth.get_current_user", return_value={"user_id": 2, "role": "user"}):
        assert client.get("/api/chu-de-catalog").status_code == 403
        assert client.get("/api/chu-de-catalog/bat-tu-can-ban").status_code == 403
    with patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}):
        assert client.get("/api/chu-de-catalog").status_code == 200
        assert client.get("/api/chu-de-catalog/ha_do_lac_thu").status_code == 200


def test_317_glossary_and_battu_markdown_clean() -> None:
    """Ca 317 (CD317-P2-01): sạch thuật ngữ kỹ thuật ở glossary công khai và mã thô ở markdown Bát Tự."""
    from engine.bat_tu.phu_uc_route import PATH_TRUNG_HOA, PhuUcResult, render_phu_uc_markdown
    from engine.bat_tu.tong_cach_route import ALL_TONG_PATHS, TongResult, render_tong_markdown
    from engine.yi_hermes.glossary import clean_public_glossary_dict

    cleaned = clean_public_glossary_dict({
        "term_vi": "Cách Cục",
        "short_def": "Hành tinh chuyển động hiện tại tác động lên natal",
        "long_def": "Nhật chủ (còn gọi Day Master). Đặt vào framework Tượng-Số-Lý-Chiêm, là layer 'bản chất tinh thần', overlay lên natal chart (real-time).",
        "example": "Day Master Kỷ + bản khí Trụ Tháng Mùi.",
    })
    joined = f"{cleaned['short_def']} {cleaned['long_def']} {cleaned['example']}"
    for bad in ("Pattern", "framework", "layer", "overlay", "natal", "chart", "real-time", "Day Master", "còn gọi là Nhật chủ"):
        assert bad not in joined, (bad, joined)

    md_pu = render_phu_uc_markdown(PhuUcResult(
        day_master_stem="Giáp", day_master_element="mộc", strength_tag="trung_hòa",
        pressure_dominant="quan_sát", path_id=PATH_TRUNG_HOA["path_id"],
        dung_than=PATH_TRUNG_HOA["dung_than"], dung_than_elements=["mộc"],
        ky_than=PATH_TRUNG_HOA["ky_than"], ky_than_elements=["kim"],
        ly_do_sach=PATH_TRUNG_HOA["ly_do_sach"], trich_dan=PATH_TRUNG_HOA["trich_dan"],
        hanh_dong=PATH_TRUNG_HOA["hanh_dong"], sach_nguon=["Trích Thiên Tủy"],
    ))
    assert "TRUNG_HÒA_LƯU_THÔNG" not in md_pu and "Trung hòa lưu thông" in md_pu
    assert "quan_sát" not in md_pu and "Quan Sát" in md_pu
    assert "trace" not in md_pu.lower()

    p0 = ALL_TONG_PATHS[0]
    md_tc = render_tong_markdown(TongResult(
        is_tong=True, day_master_stem="Giáp", day_master_element="mộc",
        path_id=p0["path_id"], ten_viet=p0["ten_viet"], condition=p0["condition"],
        dung_than=p0["dung_than"], dung_than_elements=["hỏa"],
        ky_than=p0["ky_than"], ky_than_elements=["thủy"],
        ly_do_sach=p0["ly_do_sach"], trich_dan=p0["trich_dan"],
        hanh_dong=p0["hanh_dong"], sach_nguon=["Trích Thiên Tủy"],
    ))
    assert p0["path_id"] not in md_tc and p0["ten_viet"] in md_tc


def test_319_tu_vi_pd_wall_and_restored_download_owner_only() -> None:
    """Ca 319 (CD319-P1-01 + CD319-P2-01): khóa restored download owner-only, lọc non-PD cụm Tử Vi, sạch ghi chú & 404."""
    from unittest.mock import patch

    with patch("api.auth.get_current_user", return_value=None):
        assert client.get("/api/yi-lexicon/restored/20/download?fmt=md").status_code == 401
    with patch("api.auth.get_current_user", return_value={"user_id": 2, "role": "user"}):
        assert client.get("/api/yi-lexicon/restored/20/download?fmt=md").status_code == 403

    fake_vs = {
        "stars": [
            {
                "sao_vi": "Bác Sĩ",
                "items": [
                    {"dich": "x", "quote_goc": "y", "nguon": "Tử Vi Hàm Số"},
                    {"dich": "ok", "quote_goc": "ok", "nguon": "Tử Vi Đạo Tạng (Hán)"},
                ],
                "cung_items": [],
                "ket_hop_items": [],
            },
            {
                "sao_vi": "Lộc Tồn",
                "items": [{"dich": "x", "quote_goc": "y", "nguon": "Trung Châu Tử Vi Đẩu Số"}],
                "cung_items": [],
                "ket_hop_items": [],
            },
        ],
        "total": 2,
        "disclaimer": "d",
    }
    fake_tm = {
        "dong_cung": {
            "nguyen_tac": {"text": "q", "source": "Tử Vi Đẩu Số Toàn Thư (Vũ Tài Lục)"},
            "luan": [{"text": "q", "source": "Nghiệm Lý Toàn Thư (Thiên Lương)"}],
        },
        "khac_cung": {
            "intro": "i",
            "vi_tri": [{"palace": "Mệnh", "y_nghia": [{"text": "q", "source": "Nghiệm Lý Toàn Thư (Thiên Lương)"}], "chua_co_nguon": False}],
        },
    }
    with (
        patch("api.auth.get_current_user", return_value=None),
        patch("engine.tu_vi.vong_sao.list_vong_sao", return_value=fake_vs),
        patch("engine.tu_vi.than_cu.list_than_menh", return_value=fake_tm),
    ):
        r_vs = client.get("/api/tu-vi/vong-sao")
        assert r_vs.status_code == 200
        assert r_vs.headers.get("cache-control") == "private, no-store"
        body_vs = r_vs.json()
        assert body_vs["total"] == 1 and len(body_vs["stars"]) == 1
        assert body_vs["stars"][0]["items"][0]["nguon"] == "Tử Vi Đạo Tạng (Hán)"

        r_tm = client.get("/api/tu-vi/than-menh")
        assert r_tm.status_code == 200
        assert r_tm.headers.get("cache-control") == "private, no-store"
        assert r_tm.json()["dong_cung"]["nguyen_tac"] is None
        assert r_tm.json()["dong_cung"]["luan"] == []
        assert r_tm.json()["khac_cung"]["vi_tri"][0]["chua_co_nguon"] is True

    fake_ngu_uan = {
        "school": "tu_vi_bon_ba_extended",
        "source": {"video_idx": 64, "url": "https://www.tiktok.com/@tuvibonba/video/123"},
        "quotes": ["trích dẫn TikTok"],
    }
    fake_v3 = {
        "sao": "Tử Vi",
        "l3_atoms_nguon": [{"corpus": "sao_noi_dung_synth", "text": "trích non-PD"}],
    }
    with (
        patch("api.auth.get_current_user", return_value=None),
        patch("engine.tu_vi.ngu_uan.get_star_profile", return_value=fake_ngu_uan),
        patch("engine.tu_vi.ngu_uan.get_star_v3", return_value=fake_v3),
        patch("engine.tu_vi.ngu_uan.sao_o_dau_thi", return_value="Bôn Ba p.83"),
    ):
        r_sp = client.get("/api/tu-vi/star-profiles")
    assert r_sp.status_code == 200
    assert r_sp.headers.get("cache-control") == "private, no-store"
    for bad in ("vòng đọc sâu", "@tuvibonba", "sao_noi_dung_synth", "trung-chau-tu-vi-dau-so-2", "Bôn Ba", "Vương Đình Chỉ", "Hàm Số", "Trần Đoàn VN"):
        assert bad not in r_sp.text, bad
    p0 = r_sp.json()["profiles"][0]
    assert p0["co_ban"]["ten_vi"] and p0["mieu_ham_12_chi"]
    assert p0["ngu_uan"] is None and p0["v3"] is None and p0["sao_o_dau_thi"] is None
    assert "luan_giai_sau" not in p0

    # Owner vẫn nhận đủ dữ liệu nghiên cứu.
    with (
        patch("api.auth.get_current_user", return_value={"user_id": 1, "role": "owner"}),
        patch("engine.tu_vi.ngu_uan.get_star_profile", return_value=fake_ngu_uan),
        patch("engine.tu_vi.ngu_uan.get_star_v3", return_value=fake_v3),
    ):
        r_sp_own = client.get("/api/tu-vi/star-profiles")
    assert r_sp_own.status_code == 200
    assert r_sp_own.json()["profiles"][0]["ngu_uan"] is not None
    assert r_sp_own.json()["profiles"][0]["v3"] is not None

    r_dh = client.get("/api/tu-vi/do-hinh-co")
    assert r_dh.status_code == 200
    assert "vòng đọc sâu" not in r_dh.text and "(attribution)" not in r_dh.text and "p146-178" not in r_dh.text

    r_tq = client.get("/api/tu-vi/q4/thien-quan-archetype/Ty/1")
    assert r_tq.status_code == 404

    from engine.hoang_cuc import SOURCE_REF
    assert "Mốc cũ '1980" not in SOURCE_REF


def test_318_cau_noi_and_lap_la_bat_tu_422() -> None:
    """Ca 318 (CD318-P2-01): cau-noi-suc-khoe trả 422 (không 200 error) & 7 tuyến _lap_la_bat_tu báo đúng lỗi giới tính."""
    r_bad_dt = client.post(
        "/api/dong-y/cau-noi-suc-khoe",
        json={"birth_datetime_local": "bad", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert r_bad_dt.status_code == 422
    assert r_bad_dt.json()["detail"] == "Ngày giờ sinh hoặc múi giờ không hợp lệ."

    r_bad_g = client.post(
        "/api/dong-y/cau-noi-suc-khoe",
        json={"birth_datetime_local": "1990-06-05T01:30", "gender": "nu", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert r_bad_g.status_code == 422
    assert r_bad_g.json()["detail"] == "Giới tính chỉ nhận 'nam' hoặc 'nữ'."

    for slug in ("luan-giai", "luu-nien", "hon-nhan", "su-nghiep", "tai-van", "luc-than", "suc-khoe"):
        r = client.post(
            f"/api/bat-tu/{slug}",
            json={"birth_datetime_local": "1990-06-05T01:30", "gender": "nu", "timezone": "Asia/Ho_Chi_Minh"},
        )
        assert r.status_code == 422, (slug, r.status_code)
        assert r.json()["detail"] == "Giới tính chỉ nhận 'nam' hoặc 'nữ'.", (slug, r.json())

    # Input người dùng chứa chữ 'gender' không được bị đổ nhầm thành lỗi giới tính.
    for path, body in (
        ("/api/dong-y/cau-noi-suc-khoe", {"birth_datetime_local": "gender", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"}),
        ("/api/dong-y/cau-noi-suc-khoe", {"birth_datetime_local": "1990-06-05T01:30", "gender": "nam", "timezone": "gender"}),
        ("/api/bat-tu/luan-giai", {"birth_datetime_local": "gender", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"}),
        ("/api/bat-tu/luan-giai", {"birth_datetime_local": "1990-06-05T01:30", "gender": "nam", "timezone": "gender"}),
        ("/api/dong-y/weekly-plan", {"birth_datetime_local": "1990-06-05T01:30", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh", "start_date": "gender"}),
    ):
        r = client.post(path, json=body)
        assert r.status_code == 422, (path, body, r.status_code)
        assert r.json()["detail"] == "Ngày giờ sinh hoặc múi giờ không hợp lệ.", (path, r.json())

    # mat_bat_tu không được lộ repr(exception) khi gặp lỗi nội bộ
    from unittest.mock import patch
    from engine.dong_y.cau_noi_suc_khoe import mat_bat_tu

    with patch("engine.bat_tu.cast_bat_tu", side_effect=RuntimeError("SECRET_PATH=/internal/db")):
        out = mat_bat_tu("1990-06-05T01:30", gender="nam", timezone="Asia/Ho_Chi_Minh", year=2026)
    assert out["available"] is False
    assert out.get("error") == "Tạm thời chưa tính được phần Bát Tự / Đông y."
    assert "SECRET_PATH" not in str(out.get("error") or "")
