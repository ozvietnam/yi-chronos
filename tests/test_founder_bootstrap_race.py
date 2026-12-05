"""Khởi động LẦN ĐẦU trên dữ liệu trống: nhiều worker cùng tạo tài khoản founder không được làm
sập app, và mọi worker phải thống nhất MỘT mật khẩu khởi tạo.

Soát độc lập 2026-12-04, 8 lần khởi động gunicorn thật với 9 worker trên DB người dùng mới tinh:
2/8 lần master tắt — `api/auth.py` chạy `_ensure_initialized()` ngay lúc import, mỗi worker đều đếm
thấy bảng `users` trống rồi cùng INSERT; worker thua nhận `UNIQUE constraint failed: users.email`
→ "Worker failed to boot". Cùng lúc đó mỗi worker tự sinh một mật khẩu khởi tạo rồi ghi đè lên tệp
của nhau, nên mật khẩu trong tệp có thể không phải mật khẩu đã lưu vào DB.

(Cuộc đua tạo bảng của DB chính đã có test riêng: tests/test_startup_db_race.py.)
"""
from __future__ import annotations

import multiprocessing
import os
import sqlite3
import stat
import sys
import time
from pathlib import Path

import pytest

import api.auth as auth

needs_fork = pytest.mark.skipif(sys.platform == "win32", reason="cần fork")
WORKERS = 9          # số worker gunicorn trên máy chủ thật


def _run_workers(target, args: tuple) -> list:
    """Chạy WORKERS tiến trình con cùng xuất phát trên một hiệu lệnh; trả kết quả từng tiến trình."""
    ctx = multiprocessing.get_context("fork")
    start, results = ctx.Event(), ctx.Queue()
    # daemon + dọn trong `finally`: tiến trình con bị treo không được giữ cả lượt test đứng chờ.
    workers = [ctx.Process(target=target, args=(*args, start, results), daemon=True) for _ in range(WORKERS)]
    try:
        for worker in workers:
            worker.start()
        start.set()
        outcomes = [results.get(timeout=60) for _ in workers]
        for worker in workers:
            worker.join(timeout=30)
    finally:
        for worker in workers:
            if worker.is_alive():
                worker.terminate()
                worker.join(timeout=5)
    return outcomes


# ── Tài khoản founder ────────────────────────────────────────────────────────


@pytest.fixture()
def users_table(tmp_path):
    """DB người dùng mới tinh, đã có bảng nhưng chưa có dòng nào."""
    path = tmp_path / "users.sqlite3"
    db = sqlite3.connect(path)
    auth._init_schema(db)
    auth._migrate_v2_suspend_columns(db)
    yield db, path
    db.close()


def _founder_rows(db: sqlite3.Connection) -> list:
    return db.execute("SELECT email, role, password_hash, password_salt, must_change_password FROM users").fetchall()


def test_first_start_creates_exactly_one_owner(users_table):
    db, _path = users_table
    auth._seed_founder(db)
    rows = _founder_rows(db)
    assert len(rows) == 1
    email, role, _hash, _salt, must_change = rows[0]
    assert email == auth.FOUNDER_EMAIL and role == "owner" and must_change == 1


def test_seeding_again_changes_nothing(users_table):
    db, _path = users_table
    auth._seed_founder(db)
    before = _founder_rows(db)
    auth._seed_founder(db)
    assert _founder_rows(db) == before


class _CountedBeforeTheOtherWorkerWrote:
    """Kết nối của worker thua cuộc: phép đếm chạy TRƯỚC khi worker kia ghi, nên thấy bảng trống."""

    def __init__(self, real: sqlite3.Connection) -> None:
        self._real = real

    def execute(self, sql: str, *params):
        if "COUNT(*)" in sql:
            return self._real.execute("SELECT 0")
        return self._real.execute(sql, *params)

    def commit(self) -> None:
        self._real.commit()


def test_worker_that_lost_the_race_neither_crashes_nor_overwrites(users_table):
    db, _path = users_table
    auth._seed_founder(db)                                         # worker thắng
    before = _founder_rows(db)

    auth._seed_founder(_CountedBeforeTheOtherWorkerWrote(db))      # trước đây: IntegrityError

    assert _founder_rows(db) == before                             # không dòng thứ hai, không đổi mật khẩu


def test_seeding_never_touches_a_table_that_already_has_users(users_table):
    db, _path = users_table
    db.execute(
        "INSERT INTO users (email, display_name, password_hash, password_salt, role, created_at)"
        " VALUES ('khach@example.com', 'Khách', 'x', 'y', 'user', 1)"
    )
    db.commit()
    auth._seed_founder(db)
    assert [row[0] for row in _founder_rows(db)] == ["khach@example.com"]


def _seed_like_a_worker(db_path: str, start, results) -> None:
    """Tiến trình con: chờ hiệu lệnh rồi gieo founder vào cùng một DB trống."""
    import api.auth as worker_auth

    real_hash = worker_auth._hash_password

    def slow_hash(password, salt=None):
        # Băm mật khẩu nằm giữa "đếm" và "ghi": kéo dài nó để MỌI worker đều kịp đếm thấy bảng trống.
        time.sleep(0.3)
        return real_hash(password, salt)

    worker_auth._hash_password = slow_hash
    start.wait(timeout=30)
    db = sqlite3.connect(db_path)
    try:
        worker_auth._seed_founder(db)
        results.put("ok")
    except Exception as exc:  # noqa: BLE001 — báo về tiến trình cha
        results.put(f"{type(exc).__name__}: {exc}"[:300])
    finally:
        db.close()


@needs_fork
def test_nine_workers_seeding_one_fresh_database_all_start(users_table):
    db, path = users_table
    outcomes = _run_workers(_seed_like_a_worker, (str(path),))
    assert outcomes == ["ok"] * WORKERS, outcomes
    assert len(_founder_rows(db)) == 1


# ── Mật khẩu khởi tạo ────────────────────────────────────────────────────────


@pytest.fixture()
def fresh_data_dir(tmp_path, monkeypatch):
    """Thư mục dữ liệu trống + không có biến môi trường mật khẩu — đúng cảnh cài mới."""
    monkeypatch.setattr(auth, "AUTH_DB", tmp_path / "data" / "yi_users" / "users.sqlite3")
    monkeypatch.delenv("YI_CHRONOS_FOUNDER_PASSWORD", raising=False)
    return tmp_path / "data" / ".founder-bootstrap-pwd"


def _leftovers(password_file: Path) -> list[str]:
    return sorted(p.name for p in password_file.parent.iterdir() if p.name != password_file.name)


def test_first_start_generates_a_password_file_only_the_owner_can_read(fresh_data_dir):
    password = auth._resolve_founder_bootstrap_password()
    assert len(password) >= 20
    assert fresh_data_dir.read_text(encoding="utf-8") == password
    assert stat.S_IMODE(fresh_data_dir.stat().st_mode) == 0o600
    assert _leftovers(fresh_data_dir) == []                        # không để lại tệp tạm


def test_existing_password_file_is_reused_never_regenerated(fresh_data_dir):
    first = auth._resolve_founder_bootstrap_password()
    assert auth._resolve_founder_bootstrap_password() == first

    fresh_data_dir.write_text("  mat-khau-da-co \n", encoding="utf-8")
    assert auth._resolve_founder_bootstrap_password() == "mat-khau-da-co"
    assert fresh_data_dir.read_text(encoding="utf-8") == "  mat-khau-da-co \n"


@pytest.mark.parametrize("content", ["", "\n", "   \n"])
def test_empty_password_file_stops_startup_instead_of_creating_an_owner_with_an_empty_password(
    fresh_data_dir, content
):
    fresh_data_dir.parent.mkdir(parents=True, exist_ok=True)
    fresh_data_dir.write_text(content, encoding="utf-8")
    with pytest.raises(RuntimeError, match="rỗng"):
        auth._resolve_founder_bootstrap_password()
    assert fresh_data_dir.read_text(encoding="utf-8") == content   # không tự ghi đè


def test_environment_password_wins_and_no_file_is_written(fresh_data_dir, monkeypatch):
    monkeypatch.setenv("YI_CHRONOS_FOUNDER_PASSWORD", "tu-bien-moi-truong")
    assert auth._resolve_founder_bootstrap_password() == "tu-bien-moi-truong"
    assert not fresh_data_dir.exists()


def test_worker_that_lost_the_race_uses_the_winners_password(fresh_data_dir, monkeypatch):
    """Worker khác tạo xong tệp đúng vào khoảng giữa lúc mình kiểm "chưa có tệp" và lúc mình ghi."""
    real_link = os.link

    def other_worker_was_faster(src, dst, **kwargs):
        Path(dst).write_text("mat-khau-cua-worker-thang", encoding="utf-8")
        return real_link(src, dst, **kwargs)                       # → FileExistsError thật

    monkeypatch.setattr(auth.os, "link", other_worker_was_faster)
    assert auth._resolve_founder_bootstrap_password() == "mat-khau-cua-worker-thang"
    assert fresh_data_dir.read_text(encoding="utf-8") == "mat-khau-cua-worker-thang"
    assert _leftovers(fresh_data_dir) == []


def test_filesystem_without_hard_links_still_gets_a_password_file(fresh_data_dir, monkeypatch):
    def no_hard_links(_src, _dst, **_kwargs):
        raise PermissionError("hệ tệp không hỗ trợ hard link")

    monkeypatch.setattr(auth.os, "link", no_hard_links)
    password = auth._resolve_founder_bootstrap_password()
    assert len(password) >= 20
    assert fresh_data_dir.read_text(encoding="utf-8") == password
    assert stat.S_IMODE(fresh_data_dir.stat().st_mode) == 0o600
    assert _leftovers(fresh_data_dir) == []


def _resolve_like_a_worker(auth_db: str, start, results) -> None:
    """Tiến trình con: chờ hiệu lệnh rồi xin mật khẩu khởi tạo trên cùng một thư mục dữ liệu trống."""
    import api.auth as worker_auth

    worker_auth.AUTH_DB = Path(auth_db)
    os.environ.pop("YI_CHRONOS_FOUNDER_PASSWORD", None)
    start.wait(timeout=30)
    try:
        results.put(("ok", worker_auth._resolve_founder_bootstrap_password()))
    except Exception as exc:  # noqa: BLE001 — báo về tiến trình cha
        results.put(("lỗi", f"{type(exc).__name__}: {exc}"[:300]))


@needs_fork
def test_nine_workers_starting_together_agree_on_one_password(fresh_data_dir):
    outcomes = _run_workers(_resolve_like_a_worker, (str(auth.AUTH_DB),))
    assert [status for status, _ in outcomes] == ["ok"] * WORKERS, outcomes
    passwords = {password for _, password in outcomes}
    assert len(passwords) == 1, f"{len(passwords)} mật khẩu khác nhau cho cùng một tài khoản"
    assert fresh_data_dir.read_text(encoding="utf-8") == passwords.pop()
    assert _leftovers(fresh_data_dir) == []
