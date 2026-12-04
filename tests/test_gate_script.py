"""Cổng kiểm tra tự kiểm chính nó: scripts/ci/gate.sh phải ĐỎ ở đúng những chỗ nó hứa đỏ.

Mỗi luật dưới đây từng là một lỗ "xanh giả" tìm ra bằng cách phá thử (soát độc lập 2026-12-04):
danh sách test bị cắt cụt mà cổng vẫn xanh; một dòng tuỳ chọn pytest (`--co`) lọt vào danh sách
làm cổng xanh trong khi không test nào chạy; test bị bỏ qua (skip) trên CI; chuỗi khởi động
(lifespan) hỏng mà bước import vẫn qua. Sửa gate.sh mà làm mất một luật thì test ở đây đỏ.

Cách làm: dựng một dự án giả tí hon trong thư mục tạm (app FastAPI vài dòng + vài tệp test), rồi
chạy ĐÚNG tệp gate.sh của repo trên đó bằng trình thông dịch đang chạy test. Khác duy nhất so với
tệp thật: con số EXPECTED_FILES trong bản chép được hạ xuống số tệp của dự án giả, để thời gian
chạy của test này không lớn dần theo số tệp của cổng thật.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
GATE = REPO / "scripts" / "ci" / "gate.sh"
_EXPECTED_LINE = re.compile(r"^EXPECTED_FILES=(\d+)$", re.MULTILINE)
REAL_EXPECTED_FILES = int(_EXPECTED_LINE.search(GATE.read_text(encoding="utf-8")).group(1))
EXPECTED_FILES = 8          # số tệp test của dự án giả

_STUB_APP = '''\
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI


@asynccontextmanager
async def lifespan(_app):
    if os.environ.get("STUB_LIFESPAN_BROKEN") == "1":
        raise RuntimeError("lifespan hỏng")
    yield


app = FastAPI(lifespan=lifespan)


@app.get("/api/health")
def health():
    return {"status": os.environ.get("STUB_HEALTH_STATUS", "ok")}
'''

_PASSING_TEST = "def test_ok():\n    assert True\n"


class _Project:
    """Dự án giả: đủ để gate.sh chạy trọn ba bước."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.files = [f"tests/test_stub_{index:03d}.py" for index in range(EXPECTED_FILES)]
        (root / "scripts" / "ci").mkdir(parents=True)
        script, replaced = _EXPECTED_LINE.subn(f"EXPECTED_FILES={EXPECTED_FILES}", GATE.read_text(encoding="utf-8"))
        assert replaced == 1, "gate.sh phải có đúng một dòng EXPECTED_FILES=<số>"
        (root / "scripts" / "ci" / "gate.sh").write_text(script, encoding="utf-8")
        (root / "api").mkdir()
        (root / "api" / "__init__.py").write_text("", encoding="utf-8")
        (root / "api" / "main.py").write_text(_STUB_APP, encoding="utf-8")
        (root / "tests").mkdir()
        for name in self.files:
            (root / name).write_text(_PASSING_TEST, encoding="utf-8")
        self.write_list(self.files)
        dist = root / "client" / "webapp" / "dist"
        dist.mkdir(parents=True)
        (dist / "index.html").write_text("<!doctype html><title>giả</title>", encoding="utf-8")

    def write_list(self, lines: list[str]) -> None:
        text = "# danh sách cổng (giả)\n\n" + "\n".join(lines) + "\n"
        (self.root / "tests" / "gate_files.txt").write_text(text, encoding="utf-8")

    def write_test(self, index: int, source: str) -> None:
        (self.root / self.files[index]).write_text(source, encoding="utf-8")

    def run(self, *, ci: bool = False, **extra_env: str) -> subprocess.CompletedProcess:
        # Không để môi trường của lượt chạy bên ngoài (CI=true trên máy kiểm, tuỳ chọn pytest
        # riêng của người chạy) lọt vào dự án giả.
        dropped = {"CI", "YI_GATE_REAL_STARTUP", "PYTEST_ADDOPTS", "PYTHONPATH", "YI_PROJECT_ROOT"}
        env = {k: v for k, v in os.environ.items() if k not in dropped and not k.startswith("STUB_")}
        env["PYTHON"] = sys.executable
        if ci:
            env["CI"] = "true"
        env.update(extra_env)
        return subprocess.run(
            ["bash", str(self.root / "scripts" / "ci" / "gate.sh")],
            cwd=self.root, env=env, capture_output=True, text=True, timeout=180,
        )


@pytest.fixture()
def project(tmp_path) -> _Project:
    return _Project(tmp_path / "du-an-gia")


def _output(result: subprocess.CompletedProcess) -> str:
    return result.stdout + result.stderr


# ── Con số của cổng thật khớp danh sách thật ─────────────────────────────────


def test_the_real_expected_count_matches_the_real_list():
    listed = [
        line for line in (REPO / "tests" / "gate_files.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    assert len(listed) == REAL_EXPECTED_FILES
    assert listed == sorted(set(listed)), "tests/gate_files.txt: giữ thứ tự chữ cái, không lặp"
    assert "tests/test_gate_script.py" in listed, "bài tự kiểm của cổng phải nằm trong cổng"


# ── Đường xanh: cổng phải qua khi mọi thứ đúng ───────────────────────────────


def test_a_healthy_project_passes_locally(project):
    result = project.run()
    assert result.returncode == 0, _output(result)
    assert f"{EXPECTED_FILES} tệp test" in result.stdout
    assert f"cổng: {EXPECTED_FILES} test, 0 bị bỏ qua" in result.stdout
    assert "bỏ qua khi chạy tay" in result.stdout          # bước khởi động thật không tự chạy trên máy


def test_a_healthy_project_passes_on_ci_including_the_real_startup(project):
    result = project.run(ci=True)
    assert result.returncode == 0, _output(result)
    assert "khởi động thật OK" in result.stdout


# ── Danh sách test: đúng số, đúng tệp, không lặp ─────────────────────────────


def test_a_shortened_list_is_red(project):
    project.write_list(project.files[:-1])
    result = project.run()
    assert result.returncode != 0
    assert "EXPECTED_FILES" in _output(result)


def test_a_list_longer_than_the_declared_count_is_red(project):
    """Thêm tệp mà không sửa con số: con số là chỗ ghi nhận "đổi danh sách có chủ đích" — cả hai chiều."""
    extra = "tests/test_stub_them.py"
    (project.root / extra).write_text(_PASSING_TEST, encoding="utf-8")
    project.write_list(project.files + [extra])
    result = project.run()
    assert result.returncode != 0
    assert "EXPECTED_FILES" in _output(result)


@pytest.mark.parametrize(
    "stray_line",
    [
        "--co",                                    # chỉ liệt kê, không chạy test nào
        "-k khong_co_test_nao",
        "--deselect=tests/test_stub_001.py",
        "tests/test_stub_001.py::test_ok",         # node-id thay cho cả tệp
        "tests/",                                  # cả thư mục
        "tests/helper.py",                         # không phải tệp test
    ],
)
def test_a_line_that_is_not_a_test_file_is_red(project, stray_line):
    """Số dòng vẫn đủ nên phép đếm không bắt được — phải kiểm từng dòng."""
    project.write_list([stray_line] + project.files[1:])
    result = project.run()
    assert result.returncode != 0
    assert "không phải một tệp test" in _output(result)


def test_a_listed_file_that_does_not_exist_is_red(project):
    project.write_list(["tests/test_khong_ton_tai.py"] + project.files[1:])
    result = project.run()
    assert result.returncode != 0
    assert "không có tệp" in _output(result)


def test_a_repeated_line_is_red(project):
    """Lặp một dòng để bù cho một tệp bị rụng: số dòng đủ nhưng số tệp thực chạy thiếu một."""
    project.write_list([project.files[1]] + project.files[1:])
    result = project.run()
    assert result.returncode != 0
    assert "dòng lặp" in _output(result)


def test_an_empty_or_comment_only_list_is_red(project):
    project.write_list([])
    assert project.run().returncode != 0
    (project.root / "tests" / "gate_files.txt").write_text("", encoding="utf-8")
    assert project.run().returncode != 0


# ── Kết quả chạy: hỏng, không chạy, bỏ qua ───────────────────────────────────


def test_a_failing_test_is_red(project):
    project.write_test(3, "def test_hong():\n    assert 1 == 2\n")
    assert project.run().returncode != 0


def test_a_listed_file_that_runs_no_test_is_red(project):
    """Test bị đổi tên nên pytest không nhận: tệp vẫn nằm trong danh sách nhưng không kiểm gì."""
    project.write_test(3, "def kiem_tra_bi_doi_ten():\n    assert True\n")
    result = project.run()
    assert result.returncode != 0
    assert "không chạy test nào" in _output(result)
    assert project.files[3] in _output(result)


def test_tests_deselected_through_pytest_options_are_red(project):
    """`-k`/`--deselect` đặt qua pytest.ini làm rụng test của một tệp mà pytest vẫn "xanh"."""
    (project.root / "pytest.ini").write_text(
        f"[pytest]\naddopts = --deselect={project.files[5]}::test_ok\n", encoding="utf-8",
    )
    result = project.run()
    assert result.returncode != 0
    assert "không chạy test nào" in _output(result)


_SKIPPED_TEST = (
    "import pytest\n\n\n"
    "def test_ok():\n    assert True\n\n\n"
    "def test_can_du_lieu():\n    pytest.skip('thiếu dữ liệu')\n"
)


def test_a_skipped_test_is_red_on_ci_but_tolerated_locally(project):
    project.write_test(7, _SKIPPED_TEST)

    local = project.run()
    assert local.returncode == 0, _output(local)
    assert "1 bị bỏ qua" in local.stdout

    on_ci = project.run(ci=True)
    assert on_ci.returncode != 0
    assert "bị bỏ qua trên CI" in _output(on_ci)
    assert "test_can_du_lieu" in _output(on_ci)


def test_an_expected_failure_is_not_counted_as_a_skip(project):
    project.write_test(
        7,
        "import pytest\n\n\n@pytest.mark.xfail(reason='lỗi đã biết', strict=True)\n"
        "def test_loi_da_biet():\n    assert 1 == 2\n",
    )
    result = project.run(ci=True)
    assert result.returncode == 0, _output(result)
    assert "0 bị bỏ qua" in result.stdout


# ── Riêng trên CI: phải có bản build webapp và phải khởi động thật được ──────


def test_ci_requires_the_webapp_build(project):
    shutil.rmtree(project.root / "client" / "webapp" / "dist")
    assert project.run().returncode == 0                   # chạy tay thì không ép
    on_ci = project.run(ci=True)
    assert on_ci.returncode != 0
    assert "chưa build webapp" in _output(on_ci)


def test_a_broken_startup_is_red_on_ci_and_on_request(project):
    """`import api.main` vẫn qua khi lifespan hỏng — chỉ bước khởi động thật mới thấy."""
    broken = {"STUB_LIFESPAN_BROKEN": "1"}
    assert project.run(**broken).returncode == 0           # chạy tay mặc định không chạy bước này
    assert project.run(ci=True, **broken).returncode != 0
    assert project.run(YI_GATE_REAL_STARTUP="1", **broken).returncode != 0


def test_an_unhealthy_health_check_is_red_on_ci(project):
    result = project.run(ci=True, STUB_HEALTH_STATUS="degraded")
    assert result.returncode != 0


# ── Lượt đẩy sửa cổng phải kích hoạt deploy ──────────────────────────────────


def _deploy_paths_ignore() -> list[str]:
    """Các mẫu đường dẫn mà .github/workflows/deploy.yml bỏ qua (đọc thẳng tệp, không cần PyYAML)."""
    lines = (REPO / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8").splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "paths-ignore:")
    indent = len(lines[start]) - len(lines[start].lstrip())
    patterns = []
    for line in lines[start + 1:]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if len(line) - len(line.lstrip()) <= indent:
            break                                          # hết khối paths-ignore
        assert stripped.startswith("- "), line
        patterns.append(stripped[2:].strip().strip("'\""))
    return patterns


def test_a_push_that_only_fixes_the_gate_still_triggers_a_deploy():
    """Mọi thứ định nghĩa cổng nằm trong tests/ và scripts/. Nếu deploy.yml bỏ qua hai thư mục đó thì
    lượt đẩy làm cổng xanh trở lại không kích hoạt gì: main đã đúng mà máy chủ vẫn chạy bản cũ."""
    ignored = _deploy_paths_ignore()
    assert "docs/**" in ignored, f"không đọc đúng khối paths-ignore của deploy.yml: {ignored}"
    for pattern in ignored:
        if pattern == "**.md":             # tệp .md không tham gia cổng
            continue
        assert not pattern.startswith(("tests", "scripts", "*", ".github")), (
            f"deploy.yml bỏ qua '{pattern}' — lượt đẩy chỉ sửa cổng/test sẽ không bao giờ được deploy"
        )
