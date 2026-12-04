"""SPA fallback không được phục vụ file NGOÀI thư mục web (path traversal).

Phát hiện 2026-12-04: `GET /..%2F..%2F..%2Frequirements.txt` và `GET /%2Fetc%2Fhosts`
trả nguyên nội dung file ngoài `client/webapp/dist` — trên máy chủ thật nghĩa là đọc
được cả `data/ai_keys.json`. Test phần lõi (`_safe_dist_file`) bằng thư mục giả nên
chạy được ở CI (nơi KHÔNG có dist); test tích hợp tự bỏ qua khi chưa build webapp.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import api.main as main_module
from api.main import _safe_dist_file, app


@pytest.fixture()
def fake_site(tmp_path):
    dist = tmp_path / "site" / "dist"
    (dist / "sub").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html>", encoding="utf-8")
    (dist / "sub" / "a.json").write_text("{}", encoding="utf-8")
    secret = tmp_path / "site" / "secret.txt"
    secret.write_text("SECRET", encoding="utf-8")
    return dist, secret


def test_serves_real_files_inside_dist(fake_site):
    dist, _ = fake_site
    assert _safe_dist_file(dist, "index.html") == (dist / "index.html").resolve()
    assert _safe_dist_file(dist, "sub/a.json") == (dist / "sub" / "a.json").resolve()
    # `..` mà vẫn ở TRONG dist thì hợp lệ (giữ hành vi cũ cho URL thật)
    assert _safe_dist_file(dist, "sub/../index.html") == (dist / "index.html").resolve()


@pytest.mark.parametrize(
    "path",
    ["../secret.txt", "sub/../../secret.txt", "../../site/secret.txt", "..", "../", "sub/../.."],
)
def test_blocks_dot_dot_escape(fake_site, path):
    dist, _ = fake_site
    assert _safe_dist_file(dist, path) is None


def test_blocks_absolute_segment(fake_site):
    dist, secret = fake_site
    # pathlib: nối một đoạn tuyệt đối thì BỎ luôn gốc → phải bị chặn
    assert _safe_dist_file(dist, str(secret)) is None
    assert _safe_dist_file(dist, "/etc/hosts") is None


def test_blocks_symlink_pointing_outside(fake_site):
    dist, secret = fake_site
    link = dist / "leak.txt"
    try:
        os.symlink(secret, link)
    except (OSError, NotImplementedError):
        pytest.skip("hệ file không hỗ trợ symlink")
    assert _safe_dist_file(dist, "leak.txt") is None


@pytest.mark.parametrize("path", ["", "sub", "khong-co.txt", "sub/\x00a.json"])
def test_non_files_return_none(fake_site, path):
    dist, _ = fake_site
    assert _safe_dist_file(dist, path) is None


_DIST = Path(main_module.__file__).resolve().parent.parent / "client" / "webapp" / "dist"


@pytest.mark.skipif(not (_DIST / "index.html").exists(), reason="chưa build webapp (không có dist)")
@pytest.mark.parametrize(
    "url, expected_status",
    [
        # Rơi vào SPA fallback → phải nhận trang chủ, không phải nội dung file bị nhắm tới.
        ("/..%2F..%2F..%2Frequirements.txt", 200),
        ("/..%2F..%2F..%2Fapi%2F__init__.py", 200),
        ("/%2Fetc%2Fhosts", 200),
        ("/videos/..%2F..%2F..%2F..%2Frequirements.txt", 200),
        # Rơi vào một mount tệp tĩnh → StaticFiles tự chặn, trả 404.
        ("/oracle-cards/..%2F..%2F..%2F..%2Frequirements.txt", 404),
        ("/assets/..%2F..%2F..%2F..%2Frequirements.txt", 404),
        ("/assets/..%2Findex.html", 404),
        ("/assets/%2Fetc%2Fhosts", 404),
        ("/que-images/..%2F..%2F..%2F..%2Frequirements.txt", 404),
        ("/api/..%2F..%2Frequirements.txt", 404),
    ],
)
def test_no_url_serves_a_file_from_outside_dist(url, expected_status):
    """Dạng mã hoá `%2F` sống sót qua httpx và tới handler dưới dạng `..`/`//`.

    Mỗi URL có đúng MỘT kết cục hợp lệ (ghi rõ ở trên) — nếu một mount đổi hành vi, hoặc một
    URL chuyển từ mount sang SPA fallback, test phải báo chứ không âm thầm chấp nhận.
    """
    r = TestClient(app).get(url)
    assert r.status_code == expected_status, f"{url}: {r.status_code}, {r.text[:80]!r}"
    body = r.text.lstrip().lower()
    if expected_status == 200:
        assert body.startswith("<!doctype html"), f"{url} lọt ra ngoài dist: {r.text[:80]!r}"
        assert r.headers["content-type"].startswith("text/html")
    else:
        assert r.json() == {"detail": "Not Found"}
    assert "fastapi" not in body and "host database" not in body
