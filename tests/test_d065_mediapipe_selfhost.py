"""Kiểm tự host 478-point 3D Face Mesh & Hand Landmarker / MediaPipe WASM (decisions/0065, 0068, khớp PR #2251).

Đảm bảo:
- `mimetypes` đăng ký `application/wasm` (`.wasm`), `application/octet-stream` (`.task`), `text/javascript` (`.mjs`).
- `_serve_spa` chặn fallback HTML cho `/models`, `/models/`, `/models?x=1`, `/models/mediapipe/missing.task`, `/models/..%2Findex.html`.
- `_CachedStatic` phục vụ `vision_bundle.mjs`, `wasm/vision_wasm_*.wasm`, `face_landmarker.task`, `hand_landmarker.task`
  với đúng MIME, `Cache-Control: immutable`, và không nén gzip `.task` qua `_SelectiveGZip`.
- `scripts/fetch-mediapipe-models.mjs` chép `vision_bundle.mjs` + 4 tệp `vision_wasm_*` vào `wasm/`, loại `mask_tracker_wasm_*`,
  quản lý cả `face_landmarker.task` & `hand_landmarker.task` trong `MODELS`, siết `storage.googleapis.com`,
  từ chối symlink, dùng tệp tạm `.tmp.<pid>.<rand>`, từ chối cờ URL lạ.
- `.gitignore` chặn toàn bộ binary trong `client/webapp/public/models/` (gồm cả `hand_landmarker.task`) nhưng cho phép
  `client/webapp/public/models/mediapipe/README.md`.
- `.dockerignore` loại `client/webapp/public/models/`.
- `Dockerfile` Stage 1 chạy `--pkg-dir /build/node_modules/@mediapipe/tasks-vision --out /build/public/models/mediapipe` trước `npm run build`.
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
from api.main import _CACHE_IMMUTABLE, _CachedStatic, _SelectiveGZip, app

ROOT = Path(__file__).resolve().parent.parent
FETCH_SCRIPT = ROOT / "scripts" / "fetch-mediapipe-models.mjs"
DIST_ROOT = Path(main_module.__file__).resolve().parent.parent / "client" / "webapp" / "dist"


def test_mediapipe_mimetypes_registered():
    assert mimetypes.guess_type("foo.wasm")[0] == "application/wasm"
    assert mimetypes.guess_type("face_landmarker.task")[0] == "application/octet-stream"
    assert mimetypes.guess_type("hand_landmarker.task")[0] == "application/octet-stream"
    assert mimetypes.guess_type("vision_bundle.mjs")[0] == "text/javascript"


def test_serve_spa_blocks_models_fallback():
    if (DIST_ROOT / "index.html").exists():
        client = TestClient(app)
        for path in (
            "/models",
            "/models/",
            "/models?x=1",
            "/models/mediapipe/missing.task",
            "/models/..%2Findex.html",
        ):
            r = client.get(path)
            assert r.status_code == 404, f"{path} phải trả 404, nhận {r.status_code}"
            assert "text/html" not in r.headers.get("content-type", "").lower()

    # Kiểm trực tiếp mã nguồn phòng trường hợp môi trường không có dist/
    src = (ROOT / "api" / "main.py").read_text(encoding="utf-8")
    assert 'mimetypes.add_type("application/wasm", ".wasm")' in src
    assert 'mimetypes.add_type("application/octet-stream", ".task")' in src
    assert 'mimetypes.add_type("text/javascript", ".mjs")' in src
    assert 'name="webapp-models"' in src
    assert 'full_path == "models"' in src
    assert '"models/"' in src


def test_cached_static_serves_mediapipe_layout_with_mime_and_immutable(tmp_path):
    mp_dir = tmp_path / "mediapipe"
    wasm_dir = mp_dir / "wasm"
    wasm_dir.mkdir(parents=True)

    bundle_bytes = b"export const FaceLandmarker = {};"
    wasm_bytes = b"\x00asm\x01\x00\x00\x00" + (b"\x00" * 16)
    task_bytes = b"TFL3" + (b"\x00" * 2048)
    hand_task_bytes = b"TFL3HAND" + (b"\x00" * 2048)

    (mp_dir / "vision_bundle.mjs").write_bytes(bundle_bytes)
    (wasm_dir / "vision_wasm_internal.wasm").write_bytes(wasm_bytes)
    (wasm_dir / "vision_wasm_internal.js").write_text("export default 1;", encoding="utf-8")
    (mp_dir / "face_landmarker.task").write_bytes(task_bytes)
    (mp_dir / "hand_landmarker.task").write_bytes(hand_task_bytes)

    inner = Starlette(
        routes=[Mount("/models", _CachedStatic(directory=str(tmp_path), cache_control=_CACHE_IMMUTABLE))]
    )
    client = TestClient(_SelectiveGZip(inner))

    r_mjs = client.get("/models/mediapipe/vision_bundle.mjs")
    assert r_mjs.status_code == 200
    assert "text/javascript" in r_mjs.headers.get("content-type", "")
    assert r_mjs.headers["cache-control"] == _CACHE_IMMUTABLE
    assert r_mjs.content == bundle_bytes

    r_wasm = client.get("/models/mediapipe/wasm/vision_wasm_internal.wasm")
    assert r_wasm.status_code == 200
    assert "application/wasm" in r_wasm.headers.get("content-type", "")
    assert r_wasm.headers["cache-control"] == _CACHE_IMMUTABLE
    assert r_wasm.content == wasm_bytes

    for filename, expected_body in (
        ("face_landmarker.task", task_bytes),
        ("hand_landmarker.task", hand_task_bytes),
    ):
        r_task = client.get(
            f"/models/mediapipe/{filename}",
            headers={"Accept-Encoding": "gzip"},
        )
        assert r_task.status_code == 200
        assert r_task.headers.get("content-type") == "application/octet-stream"
        assert r_task.headers["cache-control"] == _CACHE_IMMUTABLE
        assert "content-encoding" not in r_task.headers
        assert r_task.content == expected_body

    assert client.get("/models/mediapipe/missing.task").status_code == 404


def test_gitignore_and_dockerignore_rules():
    gitignore_lines = [
        line.strip()
        for line in (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    for required in (
        "client/webapp/public/models/*",
        "!client/webapp/public/models/mediapipe/",
        "client/webapp/public/models/mediapipe/*",
        "!client/webapp/public/models/mediapipe/README.md",
    ):
        assert required in gitignore_lines, f"Thiếu dòng trong .gitignore: {required}"

    dockerignore_lines = [
        line.strip()
        for line in (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    assert "client/webapp/public/models/" in dockerignore_lines

    # Kiểm thật bằng git check-ignore nếu nằm trong repo git
    r_readme = subprocess.run(
        ["git", "check-ignore", "client/webapp/public/models/mediapipe/README.md"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if r_readme.returncode in (0, 1):
        assert r_readme.returncode == 1, "README.md trong public/models/mediapipe/ KHÔNG được bị ignore"
        for ignored_path in (
            "client/webapp/public/models/mediapipe/vision_bundle.mjs",
            "client/webapp/public/models/mediapipe/face_landmarker.task",
            "client/webapp/public/models/mediapipe/hand_landmarker.task",
            "client/webapp/public/models/mediapipe/wasm/vision_wasm_internal.wasm",
            "client/webapp/public/models/other.bin",
        ):
            r_ign = subprocess.run(
                ["git", "check-ignore", ignored_path],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            assert r_ign.returncode == 0, f"Binary phải bị .gitignore chặn: {ignored_path}"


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
        "RUN node /fetch-mediapipe-models.mjs --pkg-dir /build/node_modules/@mediapipe/tasks-vision --out /build/public/models/mediapipe"
    )
    idx_build = stage1.index("RUN npm run build")
    assert idx_copy < idx_run < idx_build


def test_fetch_script_url_hardening():
    script_url = FETCH_SCRIPT.as_uri()
    js = f"""
import assert from "node:assert/strict";
import {{ assertAllowedUrl }} from {json.dumps(script_url)};

assertAllowedUrl("https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task");
assertAllowedUrl("https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task");
for (const bad of [
  "http://storage.googleapis.com/mediapipe-models/face_landmarker.task",
  "http://storage.googleapis.com/mediapipe-models/hand_landmarker.task",
  "https://evil.googleapis.com/mediapipe-models/face_landmarker.task",
  "https://storage.googleapis.com:8443/mediapipe-models/face_landmarker.task",
  "https://user:pass@storage.googleapis.com/mediapipe-models/face_landmarker.task",
  "https://storage.googleapis.com.evil.example/x.task",
]) {{
  assert.throws(() => assertAllowedUrl(bad), `Phải từ chối: ${{bad}}`);
}}
console.log("URL_POLICY_OK");
"""
    r = subprocess.run(
        ["node", "--input-type=module", "-e", js],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r.returncode == 0, r.stderr
    assert "URL_POLICY_OK" in r.stdout


def test_fetch_script_layout_filtering_and_validation(tmp_path):
    src = FETCH_SCRIPT.read_text(encoding="utf-8")
    assert "lstatSync" in src
    assert ".tmp.${process.pid}." in src

    script_url = FETCH_SCRIPT.as_uri()
    js_models = f"""
import assert from "node:assert/strict";
import {{ MODELS, assertAllowedUrl }} from {json.dumps(script_url)};

assert.equal(MODELS.length, 2);
const byName = Object.fromEntries(MODELS.map((m) => [m.filename, m]));
assert.ok(byName["face_landmarker.task"], "Thiếu face_landmarker.task trong MODELS");
assert.ok(byName["hand_landmarker.task"], "Thiếu hand_landmarker.task trong MODELS");
for (const m of MODELS) {{
  assertAllowedUrl(m.url);
  assert.ok(Number.isInteger(m.expectedBytes) && m.expectedBytes > 0, `expectedBytes lỗi cho ${{m.filename}}`);
  assert.match(m.expectedSha256, /^[0-9a-f]{{64}}$/, `expectedSha256 lỗi cho ${{m.filename}}`);
}}
assert.equal(
  byName["face_landmarker.task"].url,
  "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task",
);
assert.equal(
  byName["hand_landmarker.task"].url,
  "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task",
);
console.log("MODELS_OK");
"""
    r_models = subprocess.run(
        ["node", "--input-type=module", "-e", js_models],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_models.returncode == 0, r_models.stderr
    assert "MODELS_OK" in r_models.stdout

    out_dir = tmp_path / "out"

    # Thiếu --pkg-dir -> thoát lỗi rõ ràng, không tạo outDir
    r_missing = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--pkg-dir", str(tmp_path / "missing-pkg"), "--out", str(out_dir)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_missing.returncode != 0
    assert not out_dir.exists()

    # Fake package có đủ vision_bundle.mjs + 4 vision_wasm_* + 2 mask_tracker_wasm_*
    fake_pkg = tmp_path / "tasks-vision"
    fake_wasm = fake_pkg / "wasm"
    fake_wasm.mkdir(parents=True)
    (fake_pkg / "vision_bundle.mjs").write_text("export {};", encoding="utf-8")
    for name in (
        "vision_wasm_internal.js",
        "vision_wasm_internal.wasm",
        "vision_wasm_module_internal.js",
        "vision_wasm_module_internal.wasm",
        "mask_tracker_wasm_internal.js",
        "mask_tracker_wasm_internal.wasm",
    ):
        (fake_wasm / name).write_bytes(b"\x00asm\x01\x00\x00\x00" if name.endswith(".wasm") else b"export {};")

    r_dry = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--pkg-dir", str(fake_pkg), "--out", str(out_dir), "--dry-run"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_dry.returncode == 0, r_dry.stderr
    assert "DRY-RUN" in r_dry.stdout
    assert "vision_bundle.mjs" in r_dry.stdout
    for kept in (
        "wasm/vision_wasm_internal.js",
        "wasm/vision_wasm_internal.wasm",
        "wasm/vision_wasm_module_internal.js",
        "wasm/vision_wasm_module_internal.wasm",
        "face_landmarker.task",
        "hand_landmarker.task",
    ):
        assert kept in r_dry.stdout, f"Thiếu {kept} trong output dry-run"
    assert "mask_tracker_wasm_" not in r_dry.stdout
    assert not out_dir.exists()

    # Tương thích ngược --wasm-dir
    r_legacy = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--wasm-dir", str(fake_wasm), "--out", str(out_dir), "--dry-run"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_legacy.returncode == 0, r_legacy.stderr
    assert "wasm/vision_wasm_internal.wasm" in r_legacy.stdout
    assert "mask_tracker_wasm_" not in r_legacy.stdout

    # Từ chối symlink trong wasm/
    outside_file = tmp_path / "outside.wasm"
    outside_file.write_bytes(b"\x00asm\x01\x00\x00\x00")
    sym_pkg = tmp_path / "sym-pkg"
    sym_wasm = sym_pkg / "wasm"
    sym_wasm.mkdir(parents=True)
    (sym_pkg / "vision_bundle.mjs").write_text("export {};", encoding="utf-8")
    (sym_wasm / "vision_wasm_internal.wasm").symlink_to(outside_file)
    r_sym = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--pkg-dir", str(sym_pkg), "--out", str(out_dir), "--dry-run"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_sym.returncode != 0
    assert "symlink" in r_sym.stderr.lower()

    # verify-only đỏ khi thiếu tệp
    r_verify_fail = subprocess.run(
        ["node", str(FETCH_SCRIPT), "--pkg-dir", str(fake_pkg), "--out", str(out_dir), "--verify-only"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert r_verify_fail.returncode != 0

    # Từ chối cờ URL tùy ý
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
