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


def _locked() -> OperationalError:
    return OperationalError("CREATE TABLE gps_prediction (...)", {}, sqlite3.OperationalError("database is locked"))


class _FakeTime:
    """Đồng hồ + lệnh chờ giả: `sleep` chỉ tua đồng hồ, nên test "chờ" 20 giây mà không tốn giây nào."""

    def __init__(self) -> None:
        self.now = 500.0
        self.sleeps: list[float] = []

    def clock(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


def test_database_is_locked_is_retried_too(monkeypatch):
    """Worker khác đang giữ khoá ghi lúc tạo bảng: chờ rồi thử lại, không sập."""
    calls = []

    def fake_init_db():
        calls.append(1)
        if len(calls) <= 2:
            raise _locked()

    monkeypatch.setattr(main_module, "init_db", fake_init_db)
    main_module._init_db_startup(pause_s=0)
    assert len(calls) == 3


def test_keeps_trying_well_past_five_attempts(monkeypatch):
    """Đo với đĩa chậm (mỗi CREATE TABLE ~0,6 s): 5 lần thử như trước là không đủ, 14/18 worker
    vẫn chết. Nay thử theo tổng thời gian."""
    fake, calls = _FakeTime(), []

    def fake_init_db():
        calls.append(1)
        if len(calls) <= 11:
            raise _already_exists()

    monkeypatch.setattr(main_module, "init_db", fake_init_db)
    main_module._init_db_startup(clock=fake.clock, sleep=fake.sleep)
    assert len(calls) == 12
    # nghỉ dài dần rồi dừng ở mức trần — không nghỉ mỗi lần một lâu hơn mãi
    assert fake.sleeps == [0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.0, 2.0, 2.0]


def test_gives_up_when_the_time_budget_is_spent(monkeypatch):
    fake, calls = _FakeTime(), []

    def fake_init_db():
        calls.append(1)
        fake.now += 0.5                    # mỗi lượt tạo bảng hỏng cũng tốn thời gian thật
        raise _already_exists()

    monkeypatch.setattr(main_module, "init_db", fake_init_db)
    started = fake.now
    with pytest.raises(OperationalError):
        main_module._init_db_startup(budget_s=20.0, clock=fake.clock, sleep=fake.sleep)
    assert len(calls) > 5
    assert fake.now - started <= 20.0      # không bao giờ ngủ quá hạn
    assert fake.now - started > 20.0 - 2.5 # …nhưng dùng gần hết hạn rồi mới bỏ cuộc


def test_time_budget_stays_far_below_the_gunicorn_worker_timeout():
    """Trong lúc chờ, worker không gửi nhịp tim cho gunicorn: chờ lâu hơn `timeout` là bị giết."""
    import inspect
    import runpy
    from pathlib import Path

    budget = inspect.signature(main_module._init_db_startup).parameters["budget_s"].default
    gunicorn_conf = runpy.run_path(str(Path(main_module.__file__).resolve().parents[1] / "gunicorn.conf.py"))
    assert 10 <= budget <= gunicorn_conf["timeout"] / 3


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


def test_kho_chinh_tren_may_chu_nam_trong_o_luu_ben():
    """Ba gạch (`sqlite:///Users/...`) là đường dẫn tương đối: kho nằm trong container, mất sạch sau mỗi lần deploy
    (bị vậy từ tháng 5 tới 23/12/2026 mà không ai thấy, vì trang vẫn chạy). Kho phải nằm dưới ổ `data` gắn từ ngoài."""
    import re
    from pathlib import Path, PurePosixPath

    compose = (Path(__file__).resolve().parents[1] / "docker-compose.prod.yml").read_text(encoding="utf-8")
    kho = re.findall(r"^\s*- YI_CHRONOS_DATABASE_URL=sqlite:///(\S+)$", compose, re.M)
    o_ben = re.findall(r"^\s*- /opt/yi-chronos/data:(\S+)$", compose, re.M)
    assert len(kho) == compose.count("YI_CHRONOS_DATABASE_URL=") == len(o_ben) == 3
    for duong, o in zip(kho, o_ben, strict=True):
        assert PurePosixPath(duong).parent == PurePosixPath(o), f"kho {duong!r} nằm ngoài ổ lưu bền {o!r}"
