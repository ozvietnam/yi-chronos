"""Nén gzip + Cache-Control cho tệp tĩnh (đợt tối ưu 2026-12-04).

Trước đợt này máy chủ gửi JS/CSS/JSON nguyên khối (Traefik không nén) và không tệp tĩnh
nào có `Cache-Control` → mỗi lần mở trang trình duyệt tải lại từ đầu.

Phần lõi (`_SelectiveGZip`, `_CachedStatic`) được test bằng app giả + thư mục tạm nên chạy
được ở CI, nơi KHÔNG có `client/webapp/dist` và không có DB. Phần chạm bản build thật tự bỏ
qua khi chưa build webapp.
"""
from __future__ import annotations

import gzip
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from starlette.applications import Starlette
from starlette.responses import JSONResponse, PlainTextResponse, Response, StreamingResponse
from starlette.routing import Mount, Route

import api.main as main_module
from api.main import _CACHE_DAY, _CACHE_IMMUTABLE, _CachedStatic, _SelectiveGZip, app

GZIP = {"Accept-Encoding": "gzip"}
TEXT_4K = ("xin chào thế giới — " * 400).encode("utf-8")   # dạng chữ, nén tốt
BIN_4K = bytes(range(256)) * 16                            # giả ảnh/PDF


def _client_for(content_type: str, body: bytes) -> TestClient:
    async def endpoint(_request):
        return Response(body, media_type=content_type)

    return TestClient(_SelectiveGZip(Starlette(routes=[Route("/x", endpoint)])))


# ── _SelectiveGZip: nén đúng thứ cần nén ─────────────────────────────────────


@pytest.mark.parametrize(
    "content_type",
    ["application/json", "text/html; charset=utf-8", "text/css", "text/javascript",
     "image/svg+xml", "text/markdown", "text/csv"],
)
def test_text_like_content_is_gzipped(content_type):
    r = _client_for(content_type, TEXT_4K).get("/x", headers=GZIP)
    assert r.status_code == 200
    assert r.headers.get("content-encoding") == "gzip"
    assert "accept-encoding" in r.headers.get("vary", "").lower()
    assert r.content == TEXT_4K          # httpx tự giải nén → nội dung phải nguyên vẹn
    assert int(r.headers["content-length"]) < len(TEXT_4K) // 3


def test_wire_bytes_are_real_gzip():
    """Đọc thẳng byte trên dây (không để httpx giải nén hộ) → phải là gzip hợp lệ."""
    client = _client_for("application/json", TEXT_4K)
    with client.stream("GET", "/x", headers=GZIP) as r:
        raw = b"".join(r.iter_raw())
    assert raw[:2] == b"\x1f\x8b"
    assert gzip.decompress(raw) == TEXT_4K


@pytest.mark.parametrize(
    "content_type",
    ["image/png", "image/jpeg", "image/webp", "image/gif", "application/pdf",
     "application/zip", "application/epub+zip", "application/octet-stream",
     "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
     "video/mp4", "audio/mpeg", "font/woff2", "text/event-stream", "application/x-ndjson",
     "application/jsonl", "IMAGE/PNG"],
)
def test_already_compressed_or_streaming_types_pass_through(content_type):
    r = _client_for(content_type, BIN_4K).get("/x", headers=GZIP)
    assert r.status_code == 200
    assert "content-encoding" not in r.headers
    assert r.content == BIN_4K
    assert int(r.headers["content-length"]) == len(BIN_4K)


def test_range_request_is_never_gzipped():
    """206 Partial Content mà bị gzip thì trình duyệt ghép sai byte (PDF/video hỏng)."""
    r = _client_for("application/json", TEXT_4K).get("/x", headers={**GZIP, "Range": "bytes=0-99"})
    assert "content-encoding" not in r.headers
    assert r.content == TEXT_4K


def test_small_responses_are_not_gzipped():
    small = b'{"ok": true}'
    r = _client_for("application/json", small).get("/x", headers=GZIP)
    assert "content-encoding" not in r.headers
    assert r.content == small


def test_client_without_gzip_gets_plain_body():
    r = _client_for("application/json", TEXT_4K).get("/x", headers={"Accept-Encoding": "identity"})
    assert "content-encoding" not in r.headers
    assert r.content == TEXT_4K


def test_streaming_text_response_round_trips():
    chunks = [("dòng %04d — nội dung lặp lại để nén\n" % i).encode("utf-8") for i in range(300)]

    async def endpoint(_request):
        async def gen():
            for c in chunks:
                yield c
        return StreamingResponse(gen(), media_type="text/csv")

    client = TestClient(_SelectiveGZip(Starlette(routes=[Route("/x", endpoint)])))
    r = client.get("/x", headers=GZIP)
    assert r.headers.get("content-encoding") == "gzip"
    assert r.content == b"".join(chunks)


def test_empty_body_response_passes_through():
    async def endpoint(_request):
        return Response(status_code=204)

    client = TestClient(_SelectiveGZip(Starlette(routes=[Route("/x", endpoint, methods=["GET"])])))
    r = client.get("/x", headers=GZIP)
    assert r.status_code == 204
    assert "content-encoding" not in r.headers


def test_head_reports_the_same_headers_as_get():
    client = _client_for("application/json", TEXT_4K)
    get = client.get("/x", headers=GZIP)
    head = client.head("/x", headers=GZIP)
    assert head.status_code == 200 and head.content == b""
    assert head.headers.get("content-encoding") == "gzip"
    assert head.headers["content-length"] == get.headers["content-length"]


# ── _CachedStatic: Cache-Control theo loại tệp ───────────────────────────────


@pytest.fixture()
def static_client(tmp_path):
    (tmp_path / "app-abc12345.js").write_bytes(b"console.log('x');" * 400)
    (tmp_path / "pic.png").write_bytes(BIN_4K)
    (tmp_path / "cards.json").write_text('{"cards": []}', encoding="utf-8")
    (tmp_path / "page.html").write_text("<!doctype html><p>x</p>", encoding="utf-8")
    (tmp_path / "BANG.JSON").write_text('{"bang": []}', encoding="utf-8")
    inner = Starlette(
        routes=[Mount("/s", _CachedStatic(directory=str(tmp_path), cache_control=_CACHE_IMMUTABLE))]
    )
    return TestClient(_SelectiveGZip(inner))


def test_static_files_get_cache_control(static_client):
    r = static_client.get("/s/app-abc12345.js", headers=GZIP)
    assert r.status_code == 200
    assert r.headers["cache-control"] == _CACHE_IMMUTABLE
    assert r.headers.get("content-encoding") == "gzip"          # JS: vừa nhớ lâu vừa nén
    assert r.content == b"console.log('x');" * 400

    r = static_client.get("/s/pic.png", headers=GZIP)
    assert r.headers["cache-control"] == _CACHE_IMMUTABLE
    assert "content-encoding" not in r.headers                  # ảnh: nhớ lâu, không nén lại


@pytest.mark.parametrize("name", ["cards.json", "page.html", "BANG.JSON"])
def test_json_and_html_always_revalidate(static_client, name):
    """Tên không đổi mà nội dung đổi được → trình duyệt phải hỏi lại, không dùng bản cũ."""
    r = static_client.get(f"/s/{name}")
    assert r.status_code == 200
    assert r.headers["cache-control"] == "no-cache"


def test_missing_static_file_is_404_without_cache_header(static_client):
    r = static_client.get("/s/khong-co.js")
    assert r.status_code == 404
    assert "cache-control" not in r.headers


def test_not_modified_keeps_cache_control(static_client):
    first = static_client.get("/s/pic.png")
    r = static_client.get("/s/pic.png", headers={"If-None-Match": first.headers["etag"]})
    assert r.status_code == 304
    assert r.headers["cache-control"] == _CACHE_IMMUTABLE


def test_static_range_request_returns_exact_bytes(static_client):
    r = static_client.get("/s/app-abc12345.js", headers={**GZIP, "Range": "bytes=0-9"})
    assert r.status_code == 206
    assert "content-encoding" not in r.headers
    assert r.content == (b"console.log('x');" * 400)[:10]
    assert r.headers["cache-control"] == _CACHE_IMMUTABLE


# ── Bản nén ≠ bản gốc: không dùng chung ETag mạnh, không mời tải nối tiếp ───────
# Request có `Range` luôn đi lối KHÔNG nén. Nếu bản nén cũng quảng cáo `Accept-Ranges` và
# mang cùng ETag mạnh, trình khách nối tiếp một bản nén tải dở sẽ ghép byte chưa nén vào → tệp hỏng.

JS_BODY = b"console.log('x');" * 400


def test_gzipped_static_file_has_weak_etag_and_no_accept_ranges(static_client):
    plain = static_client.get("/s/app-abc12345.js", headers={"Accept-Encoding": "identity"})
    packed = static_client.get("/s/app-abc12345.js", headers=GZIP)

    strong = plain.headers["etag"]
    assert not strong.startswith("W/")
    assert plain.headers.get("accept-ranges") == "bytes"     # bản gốc: vẫn tải nối tiếp được
    assert "content-encoding" not in plain.headers

    assert packed.headers.get("content-encoding") == "gzip"
    assert packed.headers["etag"] == "W/" + strong
    assert "accept-ranges" not in packed.headers
    assert packed.content == JS_BODY


def test_weak_etag_of_gzipped_copy_still_revalidates(static_client):
    packed = static_client.get("/s/app-abc12345.js", headers=GZIP)
    r = static_client.get(
        "/s/app-abc12345.js", headers={**GZIP, "If-None-Match": packed.headers["etag"]}
    )
    assert r.status_code == 304
    assert r.headers["cache-control"] == _CACHE_IMMUTABLE


def test_resuming_a_gzipped_copy_gets_the_whole_file_not_a_slice(static_client):
    packed = static_client.get("/s/app-abc12345.js", headers=GZIP)
    r = static_client.get(
        "/s/app-abc12345.js",
        headers={**GZIP, "Range": "bytes=100-", "If-Range": packed.headers["etag"]},
    )
    assert r.status_code == 200          # không phải 206: ETag yếu không dùng để nối tiếp được
    assert r.content == JS_BODY


def test_uncompressed_types_keep_strong_etag_and_ranges(static_client):
    r = static_client.get("/s/pic.png", headers=GZIP)
    assert "content-encoding" not in r.headers
    assert not r.headers["etag"].startswith("W/")
    assert r.headers.get("accept-ranges") == "bytes"


# ── App thật: middleware có được gắn không ───────────────────────────────────


def test_gzip_middleware_is_outermost_on_real_app():
    assert app.user_middleware, "app không có middleware nào"
    assert app.user_middleware[0].cls is _SelectiveGZip


def test_real_app_stack_gzips_large_json():
    """Đi qua trọn chồng middleware thật (CORS + gzip) bằng một route tạm, không cần dist/DB."""
    payload = {"du_lieu": ["mục %d" % i for i in range(600)]}

    async def endpoint(_request):
        return JSONResponse(payload)

    probe = Route("/__probe_gzip__", endpoint)
    app.router.routes.insert(0, probe)      # chèn ĐẦU để không bị catch-all của SPA nuốt
    try:
        r = TestClient(app).get("/__probe_gzip__", headers=GZIP)
    finally:
        app.router.routes.remove(probe)
    assert r.status_code == 200
    assert r.headers.get("content-encoding") == "gzip"
    assert r.json() == payload


@pytest.mark.parametrize("size, encoding", [(1023, None), (1024, "gzip")])
def test_real_app_compression_threshold_is_one_kilobyte(size, encoding):
    """Ngưỡng gắn trên app thật (không phải mặc định của lớp): dưới 1 KB nén chỉ tốn CPU mà
    gói tin không nhỏ đi."""
    body = "x" * size

    async def endpoint(_request):
        return PlainTextResponse(body)

    probe = Route("/__probe_gzip_size__", endpoint)
    app.router.routes.insert(0, probe)
    try:
        r = TestClient(app).get("/__probe_gzip_size__", headers=GZIP)
    finally:
        app.router.routes.remove(probe)
    assert r.status_code == 200 and r.text == body
    assert r.headers.get("content-encoding") == encoding


def test_health_check_is_served_plain():
    """Câu trả lời của /api/health chỉ vài chục byte — Docker và Traefik hỏi liên tục."""
    r = TestClient(app).get("/api/health", headers=GZIP)
    assert r.status_code == 200 and r.json()["status"] == "ok"
    assert "content-encoding" not in r.headers


# ── Bản build thật (bỏ qua khi chưa `npm run build`) ─────────────────────────

_DIST = Path(main_module.__file__).resolve().parent.parent / "client" / "webapp" / "dist"
needs_dist = pytest.mark.skipif(
    not (_DIST / "index.html").exists(), reason="chưa build webapp (không có dist)"
)


@needs_dist
def test_hashed_assets_are_immutable_and_gzipped():
    js = sorted((_DIST / "assets").glob("index-*.js"))
    assert js, "dist/assets không có index-*.js"
    r = TestClient(app).get(f"/assets/{js[0].name}", headers=GZIP)
    assert r.status_code == 200
    assert r.headers["cache-control"] == _CACHE_IMMUTABLE
    assert r.headers.get("content-encoding") == "gzip"
    assert r.content == js[0].read_bytes()


@needs_dist
def test_index_html_is_never_cached():
    client = TestClient(app)
    for url in ("/", "/mot-duong-dan-ao/khong-co-that"):
        r = client.get(url)
        assert r.status_code == 200
        assert r.headers["cache-control"] == "no-cache, must-revalidate"
        assert r.text.lstrip().lower().startswith("<!doctype html")


@needs_dist
def test_missing_asset_is_404_not_index_html():
    client = TestClient(app)
    assert client.get("/assets/khong-co.js").status_code == 404
    if (_DIST / "oracle-cards").exists():
        r = client.get("/oracle-cards/khong-co.webp")
        assert r.status_code == 404     # trước đây: 200 + trang chủ HTML đội lốt ảnh


@needs_dist
def test_oracle_cards_images_cached_json_revalidated():
    cards = _DIST / "oracle-cards"
    if not cards.exists():
        pytest.skip("bản build không có oracle-cards")
    client = TestClient(app)
    image = next((p for p in sorted(cards.rglob("*.webp"))), None)
    if image is not None:
        r = client.get("/oracle-cards/" + image.relative_to(cards).as_posix(), headers=GZIP)
        assert r.status_code == 200
        assert r.headers["cache-control"] == _CACHE_DAY
        assert "content-encoding" not in r.headers
    data = next((p for p in sorted(cards.rglob("*.json"))), None)
    if data is not None:
        r = client.get("/oracle-cards/" + data.relative_to(cards).as_posix())
        assert r.status_code == 200
        assert r.headers["cache-control"] == "no-cache"


@needs_dist
def test_root_files_get_short_cache_and_html_revalidates():
    client = TestClient(app)
    for path in sorted(_DIST.iterdir()):
        if not path.is_file() or path.name == "index.html":
            continue
        r = client.get(f"/{path.name}", headers=GZIP)
        assert r.status_code == 200, path.name
        expected = (
            "no-cache, must-revalidate" if path.suffix.lower() in (".html", ".json")
            else "public, max-age=3600"
        )
        assert r.headers["cache-control"] == expected, path.name


# ── Ảnh lá bài (ADR-0035): kho mã chỉ giữ bản WebP, ảnh gốc ở máy chủ công ty ──
def test_moi_la_bai_deu_co_anh_nho_va_anh_phong_to_du_nhe():
    import json

    public = Path(__file__).resolve().parent.parent / "client/webapp/public"
    so_the = 0
    for bo in sorted((public / "oracle-cards").rglob("cards.json")):
        d = json.loads(bo.read_text(encoding="utf-8"))
        for the in d["cards"]:
            for khoa in ("image", "full_image"):
                anh = public / the[khoa].lstrip("/")
                assert anh.is_file(), (the["title"], the[khoa])
                assert anh.stat().st_size < 700 * 1024, f"{anh.name} nặng quá, nén lại"
            so_the += 1
    assert so_the >= 117
    assert not list((public / "oracle-cards").rglob("*.png"))


def test_anh_goc_la_bai_khong_quay_lai_kho_ma():
    import subprocess

    goc = Path(__file__).resolve().parent.parent
    r = subprocess.run(["git", "ls-files", "data/tu_vi/oracle_cards"], cwd=goc, capture_output=True, text=True)
    if r.returncode:                                  # bản chép không kèm git thì không có gì để soát
        return
    assert not [p for p in r.stdout.splitlines() if p.lower().endswith((".png", ".webp", ".jpg", ".jpeg"))]
    assert len((goc / "data/tu_vi/oracle_cards/anh_goc.sha256").read_text().splitlines()) == 266
