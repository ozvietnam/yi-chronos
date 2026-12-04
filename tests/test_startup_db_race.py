"""Khởi động nhiều worker cùng lúc không được làm sập app vì tranh nhau tạo bảng.

Đo trên máy chủ thật 2026-12-04 (ngay sau một lần deploy): 9 worker gunicorn cùng chạy
`metadata.create_all()` trên DB còn trống; worker thua cuộc nhận
`sqlite3.OperationalError: table gps_prediction already exists`, lifespan hỏng, gunicorn master
tắt hẳn và Docker phải dựng lại container. `_init_db_startup` thử lại thay vì sập.
"""
from __future__ import annotations

import multiprocessing
import sqlite3
import sys

import pytest
from sqlalchemy.exc import OperationalError

import api.main as main_module


def _already_exists() -> OperationalError:
    return OperationalError(
        "CREATE TABLE gps_prediction (...)", {}, sqlite3.OperationalError("table gps_prediction already exists")
    )


def test_retries_when_another_worker_created_the_table_first(monkeypatch):
    calls = []

    def fake_init_db():
        calls.append(1)
        if len(calls) <= 2:
            raise _already_exists()

    monkeypatch.setattr(main_module, "init_db", fake_init_db)
    main_module._init_db_startup(pause_s=0)
    assert len(calls) == 3


def test_other_errors_are_not_swallowed(monkeypatch):
    calls = []

    def fake_init_db():
        calls.append(1)
        raise OperationalError("CREATE TABLE x", {}, sqlite3.OperationalError("unable to open database file"))

    monkeypatch.setattr(main_module, "init_db", fake_init_db)
    with pytest.raises(OperationalError):
        main_module._init_db_startup(pause_s=0)
    assert len(calls) == 1        # lỗi thật thì báo ngay, không thử lại


def test_gives_up_after_the_last_attempt(monkeypatch):
    calls = []

    def fake_init_db():
        calls.append(1)
        raise _already_exists()

    monkeypatch.setattr(main_module, "init_db", fake_init_db)
    with pytest.raises(OperationalError):
        main_module._init_db_startup(attempts=4, pause_s=0)
    assert len(calls) == 4


def _create_schema_like_a_worker(db_url: str, start, results) -> None:
    """Chạy trong tiến trình con: chờ hiệu lệnh rồi tạo toàn bộ bảng trên cùng một DB trống."""
    from sqlalchemy import create_engine

    import api.main as worker_main
    from data.database import metadata

    worker_engine = create_engine(db_url)
    worker_main.init_db = lambda: metadata.create_all(worker_engine)
    start.wait(timeout=30)
    try:
        worker_main._init_db_startup(pause_s=0.05)
        results.put("ok")
    except Exception as exc:  # noqa: BLE001 — báo về tiến trình cha
        results.put(f"{type(exc).__name__}: {exc}"[:300])


@pytest.mark.skipif(sys.platform == "win32", reason="cần fork")
def test_many_workers_creating_the_schema_at_once_all_succeed(tmp_path):
    """Tái hiện đúng cảnh trên máy chủ: 9 tiến trình cùng tạo bảng trên một file DB mới tinh."""
    ctx = multiprocessing.get_context("fork")
    db_url = f"sqlite:///{tmp_path / 'fresh.sqlite3'}"
    start, results = ctx.Event(), ctx.Queue()
    # daemon + dọn trong `finally`: một tiến trình con bị treo không được giữ cả lượt test
    # (và cổng CI) đứng chờ — tiến trình con không-daemon còn sống sẽ bị chờ mãi lúc pytest thoát.
    workers = [
        ctx.Process(target=_create_schema_like_a_worker, args=(db_url, start, results), daemon=True)
        for _ in range(9)
    ]
    try:
        for w in workers:
            w.start()
        start.set()
        outcomes = [results.get(timeout=60) for _ in workers]
        for w in workers:
            w.join(timeout=30)
    finally:
        for w in workers:
            if w.is_alive():
                w.terminate()
                w.join(timeout=5)
    assert outcomes == ["ok"] * 9, outcomes

    tables = {row[0] for row in sqlite3.connect(tmp_path / "fresh.sqlite3").execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    )}
    assert "gps_prediction" in tables and "universe_snapshot" in tables
