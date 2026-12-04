"""Đồng hồ "bước qua mốc" cho pytest (`-p stepclock`) — tìm test đỏ ngẫu nhiên vì ĐỌC ĐỒNG HỒ THẬT HAI LẦN.

Một test kiểu đó chỉ đỏ khi đồng hồ thật vừa sang giây/phút/giờ mới đúng vào khoảng hở giữa hai lần
đọc, nên chạy lặp bình thường gần như không bao giờ bắt được. Plugin này dựng đúng tình huống đó
cho TỪNG test, một cách tất định:

  YI_STEP_MODE=count  chỉ đếm số lần mỗi test đọc đồng hồ (không đổi giờ).
  YI_STEP_MODE=once   K lần đọc đầu của mỗi test nằm ngay TRƯỚC một mốc (cách nhau 1 ms), từ lần
                      đọc thứ K+1 trở đi nằm ngay SAU mốc rồi trôi theo thời gian thật.
  YI_STEP_MODE=every  mỗi lần đọc rơi vào một đơn vị mới (mọi cặp đọc liền nhau đều vắt qua mốc);
                      giờ giả chạy nhanh hơn thật nên ca đỏ ở chế độ này phải soát lại bằng `once`.
  YI_STEP_UNIT        độ dài đơn vị tính bằng giây (1 = giây, 60 = phút, 3600 = giờ, 86400 = ngày UTC).
  YI_STEP_K           số lần đọc trước mốc (chế độ once).
  YI_STEP_OUT         tệp JSON ghi số lần đọc của từng test.

Chỉ đổi đồng hồ phía Python (datetime.now/utcnow/today, date.today, time.time/time_ns/localtime/
gmtime/strftime). `time.monotonic`/`perf_counter` và `datetime('now')` của SQLite vẫn là giờ thật.

Cách dùng (công cụ soát TAY, không nằm trong cổng kiểm tra; tests/test_stepclock_tool.py giữ cho nó
còn chạy được). Ví dụ quét cả danh sách cổng ở mốc phút rồi mốc giây:

    PYTHONPATH=scripts/ci YI_STEP_MODE=once YI_STEP_UNIT=60 YI_STEP_K=1 \
        .venv/bin/python3 -m pytest -q -p stepclock -p no:cacheprovider $(cat tests/gate_files.txt)
    PYTHONPATH=scripts/ci YI_STEP_MODE=once YI_STEP_UNIT=1 YI_STEP_K=1 \
        .venv/bin/python3 -m pytest -q -p stepclock -p no:cacheprovider $(cat tests/gate_files.txt)

Chạy thêm K=2, 3… để bắt test đọc đồng hồ nhiều lần. Ca đỏ ở chế độ `once` = test (hoặc mã) đang để
đồng hồ thật quyết định kết quả → ghim "bây giờ" qua một tên riêng của module (xem `_utcnow` trong
collectors/jpl_horizons.py và fixture `jpl_env` trong tests/test_collectors_cache.py).

Bối cảnh: 2026-12-04 một nhóm test so hai lượt lấy số liền nhau đỏ 2 lần trong 11 lượt chạy cổng vì
đồng hồ thật sang phút mới đúng giữa hai lượt; chạy lặp thường không tái hiện được, công cụ này thì có.
"""
import datetime as _dt
import json
import math
import os
import time as _time

import pytest

# Nạp sẵn các thư viện có giữ tham chiếu tới lớp datetime gốc TRƯỚC khi thay lớp, để chúng không
# vô tình kế thừa lớp giả. Đặt YI_STEP_PREIMPORT=0 để bỏ bước này (khởi động nhanh hơn ~1–2 giây).
if os.environ.get("YI_STEP_PREIMPORT", "1") != "0":
    for _name in ("pydantic", "pydantic.v1", "fastapi", "starlette", "sqlalchemy", "httpx", "skyfield.api",
                  "dateutil.parser", "jinja2", "yaml", "celery", "redis", "weasyprint", "markdown", "numpy"):
        try:
            __import__(_name)
        except Exception:
            pass

_MODE = os.environ.get("YI_STEP_MODE", "count")
_UNIT = float(os.environ.get("YI_STEP_UNIT", "60"))
_K = int(os.environ.get("YI_STEP_K", "1"))
_OUT = os.environ.get("YI_STEP_OUT")

_RealDatetime, _RealDate = _dt.datetime, _dt.date
_real_time, _real_perf = _time.time, _time.perf_counter
_real_localtime, _real_gmtime, _real_strftime = _time.localtime, _time.gmtime, _time.strftime

_state = {"active": False, "reads": 0, "boundary": 0.0, "cross_perf": None}
_counts: dict[str, int] = {}


def _now_ts() -> float:
    if not _state["active"]:
        return _real_time()
    n = _state["reads"]
    _state["reads"] = n + 1
    if _MODE == "count":
        return _real_time()
    if _MODE == "every":
        return _state["boundary"] - _UNIT / 2 + n * _UNIT
    if n < _K:
        return _state["boundary"] - (_K - n) * 1e-3
    if _state["cross_perf"] is None:
        _state["cross_perf"] = _real_perf()
    return _state["boundary"] + 1e-4 + (_real_perf() - _state["cross_perf"])


class _DatetimeMeta(type):
    def __instancecheck__(cls, obj):
        return isinstance(obj, _RealDatetime) if cls is FakeDatetime else super().__instancecheck__(obj)

    def __subclasscheck__(cls, sub):
        return issubclass(sub, _RealDatetime) if cls is FakeDatetime else super().__subclasscheck__(sub)


class FakeDatetime(_RealDatetime, metaclass=_DatetimeMeta):
    def __new__(cls, *args, **kwargs):
        if cls is FakeDatetime:
            return _RealDatetime(*args, **kwargs)
        return _RealDatetime.__new__(cls, *args, **kwargs)

    @classmethod
    def now(cls, tz=None):
        return _RealDatetime.fromtimestamp(_now_ts(), tz)

    @classmethod
    def utcnow(cls):
        return _RealDatetime.fromtimestamp(_now_ts(), _dt.timezone.utc).replace(tzinfo=None)

    @classmethod
    def today(cls):
        return _RealDatetime.fromtimestamp(_now_ts())


class _DateMeta(type):
    def __instancecheck__(cls, obj):
        return isinstance(obj, _RealDate) if cls is FakeDate else super().__instancecheck__(obj)

    def __subclasscheck__(cls, sub):
        return issubclass(sub, _RealDate) if cls is FakeDate else super().__subclasscheck__(sub)


class FakeDate(_RealDate, metaclass=_DateMeta):
    def __new__(cls, *args, **kwargs):
        if cls is FakeDate:
            return _RealDate(*args, **kwargs)
        return _RealDate.__new__(cls, *args, **kwargs)

    @classmethod
    def today(cls):
        return _RealDate.fromtimestamp(_now_ts())


_dt.datetime, _dt.date = FakeDatetime, FakeDate
_time.time = _now_ts
_time.time_ns = lambda: int(_now_ts() * 1_000_000_000)
_time.localtime = lambda secs=None: _real_localtime(_now_ts() if secs is None else secs)
_time.gmtime = lambda secs=None: _real_gmtime(_now_ts() if secs is None else secs)
_time.strftime = lambda fmt, t=None: _real_strftime(fmt, _time.localtime() if t is None else t)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item):
    real = _real_time()
    boundary = math.ceil(real / _UNIT) * _UNIT
    if boundary - real < 0.01:
        boundary += _UNIT
    _state.update(active=True, reads=0, boundary=boundary, cross_perf=None)


@pytest.hookimpl(trylast=True)
def pytest_runtest_teardown(item, nextitem):
    _counts[item.nodeid] = _state["reads"]


def pytest_runtest_logfinish(nodeid, location):
    _counts[nodeid] = max(_counts.get(nodeid, 0), _state["reads"])
    _state["active"] = False


def pytest_sessionfinish(session, exitstatus):
    if _OUT:
        with open(_OUT, "w", encoding="utf-8") as fh:
            json.dump(_counts, fh, ensure_ascii=False)


def pytest_report_header(config):
    return f"stepclock: mode={_MODE} unit={_UNIT:g}s k={_K}"
