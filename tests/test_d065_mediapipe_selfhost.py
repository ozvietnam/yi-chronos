"""Kiểm tự host 478-point 3D Face Mesh / MediaPipe WASM (decisions/0065).

Đảm bảo:
- `mimetypes` đăng ký `application/wasm` cho `.wasm`.
- `_serve_spa` chặn fallback HTML cho `models` và `models/...` (trả 404).
- `_CachedStatic` phục vụ `.wasm` với `Content-Type: application/wasm` và `Cache-Control: immutable`.
- `scripts/fetch-mediapipe-models.mjs` khóa nguồn chính thức + SHA-256, từ chối cờ URL lạ / thiếu `wasm-dir`.
- `.gitignore` chặn `client/webapp/public/models/` để không làm phình Git.
- `Dockerfile` Stage 1 chạy script tải trước `npm run build`.
- Bất biến `def _dep_require_` trong `api/main.py` vẫn bằng `2`.
"""
from __future__ import annotations

import json
import mimetypes
import re
import subprocess
from pathlib import Path

from fastapi.testclient import TestClient
from starlette.applications import Starlette
from starlette.routing import Mount

import api.main as main_module
from api.main import _CACHE_IMMUTABLE, _CachedStatic, app

ROOT = Path(__file__).resolve().parent.parent
FETCH_SCRIPT = ROOT / "scripts" / "fetch-mediapipe-models.mjs"
DIST_ROOT = Path(main_module.__file__).resolve().parent.parent / "client" / "webapp" / "dist"


def test_wasm_mimetype_registered():
    assert mimetypes.guess_type("foo.wasm")[0] == "application/wasm"
    assert mimetypes.guess_type("face_landmarker.task")[0] == "application/octet-stream"


def test_serve_spa_blocks_models_fallback():
    if (DIST_ROOT / "index.html").exists():
        client = TestClient(app)
        for path in ("/models", "/models/mediapipe/missing.task"):
            r = client.get(path)
            assert r.status_code == 404, f"{path} phải trả 404, nhận {r.status_code}"
            assert "text/html" not in r.headers.get("content-type", "").lower()

    # Kiểm trực tiếp mã nguồn phòng trường hợp môi trường không có dist/
    src = (ROOT / "api" / "main.py").read_text(encoding="utf-8")
    assert 'mimetypes.add_type("application/wasm", ".wasm")' in src
    assert 'name="webapp-models"' in src
    assert 'full_path == "models"' in src
    assert '"models/"' in src


def test_cached_static_serves_wasm_with_mime_and_immutable(tmp_path):
    wasm_bytes = b"\x00asm\x01\x00\x00\x00" + (b"\x00" * 16)
    (tmp_path / "vision_wasm_internal.wasm").write_bytes(wasm_bytes)
    (tmp_path / "vision_wasm_internal.js").write_text("export default 1;", encoding="utf-8")

    test_app = Starlette(
        routes=[Mount("/models", _CachedStatic(directory=str(tmp_path), cache_control=_CACHE_IMMUTABLE))]
    )
    client = TestClient(test_app)

    r_wasm = client.get("/models/vision_wasm_internal.wasm")
    assert r_wasm.status_code == 200
    assert "application/wasm" in r_wasm.headers.get("content-type", "")
    assert "immutable" in r_wasm.headers.get("cache-control", "")
    assert r_wasm.headers["cache-control"] == _CACHE_IMMUTABLE
    assert r_wasm.content == wasm_bytes

    r_js = client.get("/models/vision_wasm_internal.js")
    assert r_js.status_code == 200
    assert "immutable" in r_js.headers.get("cache-control", "")

    r_missing = client.get("/models/missing.task")
    assert r_missing.status_code == 404


def test_gitignore_blocks_public_models():
    lines = [
        line.strip()
        for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    assert "client/webapp/public/models/" in lines


def test_package_json_pins_exact_mediapipe_version():
    pkg = json.loads((ROOT / "client" / "webapp" / "package.json").read_text(encoding="utf-8"))
    ver = pkg["dependencies"]["@mediapipe/tasks-vision"]
    assert re.fullmatch(r"\d+\.\d+\.\d+", ver), f"Phải ghim phiên bản chính xác, nhận: {ver!r}"
    assert "fetch:mediapipe" in pkg["scripts"]


def test_dockerfile_fetches_models_before_build():
    df = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    stage1 = df.split("FROM python:", 1)[0]
    idx_copy = stage1.index("COPY scripts/fetch-mediapipe-models.mjs /fetch-mediapipe-models.mjs")
    idx_run = stage1.index(
        "RUN node /fetch-mediapipe-models.mjs --wasm-dir /build/node_modules/@mediapipe/tasks-vision/wasm --out /build/public/models/mediapipe"
    )
    idx_build = stage1.index("RUN npm run build")
    assert idx_copy < idx_run < idx_build


def test_fetch_script_security_and_validation(tmp_path):
    src = FETCH_SCRIPT.read_text(encoding="utf-8")
    assert (
        "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task"
        in src
    )
    sha_match = re.search(r'EXPECTED_SHA256\s*=\s*"([0-9a-f]{64})"', src)
    assert sha_match, "EXPECTED_SHA256 phải là chuỗi hex 64 ký tự"

    # Thiếu wasm-dir -> thoát lỗi rõ ràng, không tạo outDir
    missing_wasm = tmp_path / "does-not-exist"
    out_dir = tmp_path / "out"
    r_missing = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--wasm-dir", str(missing_wasm), "--out", str(out_dir)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_missing.returncode != 0
    assert "Không tìm thấy thư mục WASM" in r_missing.stderr
    assert not out_dir.exists()

    # Fake wasm-dir hợp lệ cho dry-run, verify-only và chặn cờ URL tùy ý
    fake_wasm = tmp_path / "wasm"
    fake_wasm.mkdir()
    (fake_wasm / "vision_wasm_internal.wasm").write_bytes(b"\x00asm\x01\x00\x00\x00")
    (fake_wasm / "vision_wasm_internal.js").write_text("export {};", encoding="utf-8")

    r_dry = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--wasm-dir", str(fake_wasm), "--out", str(out_dir), "--dry-run"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_dry.returncode == 0, r_dry.stderr
    assert "DRY-RUN" in r_dry.stdout
    assert "vision_wasm_internal.wasm" in r_dry.stdout
    assert not out_dir.exists()

    r_verify_fail = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--wasm-dir", str(fake_wasm), "--out", str(out_dir), "--verify-only"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_verify_fail.returncode != 0

    r_bad_flag = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--url", "https://evil.example/model.task"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_bad_flag.returncode != 0
    assert "không được hỗ trợ" in r_bad_flag.stderr


def test_dep_require_invariant_is_two():
    src = (ROOT / "api" / "main.py").read_text(encoding="utf-8")
    count = sum(1 for line in src.splitlines() if line.startswith("def _dep_require_"))
    assert count == 2, f"Bất biến def _dep_require_ phải == 2, nhận {count}"
