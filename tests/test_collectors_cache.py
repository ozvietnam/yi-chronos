"""Bộ đệm cho hai nguồn dữ liệu bên ngoài: NASA/JPL (vị trí hành tinh) và NOAA (chỉ số Kp).

Rà 2026-12-04 trên máy chủ thật: mỗi lượt /api/planet-positions là 8 lời gọi nối tiếp sang
NASA (5,2–5,7 giây), mỗi lượt /api/universe-now là 1 lời gọi sang NOAA; còn bộ đọc Kp thì hỏng
từ khi NOAA đổi dạng dữ liệu (luôn trả giá trị dự phòng 2.0).

Không test nào ở đây gọi mạng thật: `urlopen` của từng module được thay bằng hàm giả, tệp đệm
trỏ vào thư mục tạm.
"""
from __future__ import annotations

import http.client
import json
from datetime import datetime, timedelta, timezone

import pytest

import collectors.jpl_horizons as jpl
import collectors.noaa_swpc as noaa


class _Resp:
    def __init__(self, payload) -> None:
        self._body = json.dumps(payload).encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *_exc) -> bool:
        return False


class _Clock:
    """Đồng hồ giả thay cho `_monotonic` của từng collector — tua thời gian mà không phải chờ."""

    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


# ═════════════════════════════ NASA / JPL ═════════════════════════════

_JPL_ROW = "header\n$$SOE\n2461378.5, A.D. 2026-Dec-04 00:00, 1.0, 2.0, 0.1, 0.01, 0.02, 0.0,\n$$EOE\nfooter"
# "Bây giờ" của collector trong mọi test JPL. Cố ý nằm sát cuối một phút và có phần lẻ giây: phép
# làm tròn xuống đầu phút luôn được chạy thật, và tua thêm 1 giây là sang phút mới.
_JPL_NOW = datetime(2026, 12, 4, 10, 56, 59, 750000, tzinfo=timezone.utc)
_JPL_THIS_MINUTE, _JPL_NEXT_MINUTE = "2026-12-04T10:56:00Z", "2026-12-04T10:57:00Z"


@pytest.fixture()
def jpl_env(tmp_path, monkeypatch):
    state = {"calls": 0, "down": False}

    def fake_urlopen(_url, timeout=None):
        state["calls"] += 1
        if state["down"]:
            raise OSError("NASA không trả lời")
        return _Resp({"result": _JPL_ROW})

    clock = _Clock()
    monkeypatch.setattr(jpl, "urlopen", fake_urlopen)
    monkeypatch.setattr(jpl, "CACHE_PATH", tmp_path / "cache" / "jpl_planets.json")
    monkeypatch.setattr(jpl, "_now_memo", None)
    monkeypatch.setattr(jpl, "_monotonic", clock)
    # Ghim "bây giờ" của collector; test nào cần thời gian trôi thì tự tua `state["utcnow"]`.
    # Trước 2026-12-04 fixture này để collector đọc đồng hồ thật: test so hai lượt lấy số liền nhau
    # đỏ mỗi khi đồng hồ thật vừa sang phút mới giữa hai lượt (bắt được 2 lần trong 11 lượt chạy cổng).
    state["utcnow"] = _JPL_NOW
    monkeypatch.setattr(jpl, "_utcnow", lambda: state["utcnow"])
    state["clock"] = clock
    state["new_worker"] = lambda: monkeypatch.setattr(jpl, "_now_memo", None)
    return state


def test_jpl_now_is_fetched_once_then_reused(jpl_env):
    first = jpl.get_planet_positions()
    second = jpl.get_planet_positions()
    assert jpl_env["calls"] == 8                      # 8 hành tinh, đúng 1 vòng
    assert first == second
    assert first["source"] == "NASA/JPL Horizons" and first["stale"] is False
    assert len(first["planets"]) == 8
    assert first["planets"][0]["x_au"] == 1.0


def test_jpl_callers_cannot_corrupt_the_memo(jpl_env):
    first = jpl.get_planet_positions()
    first["planets"].clear()
    first["source"] = "bị sửa"
    again = jpl.get_planet_positions()
    assert again["source"] == "NASA/JPL Horizons" and len(again["planets"]) == 8


def test_jpl_memo_expires_after_ttl(jpl_env):
    jpl.get_planet_positions()
    jpl_env["clock"].now += jpl._NOW_TTL_S - 1
    jpl.get_planet_positions()
    assert jpl_env["calls"] == 8
    # hết hạn nhớ trong worker; tệp dùng chung cũng phải coi là cũ → lấy lại
    jpl_env["clock"].now += 2
    stale_time = (jpl_env["utcnow"] - timedelta(seconds=jpl._NOW_TTL_S + 120)).replace(microsecond=0)
    cached = json.loads(jpl.CACHE_PATH.read_text())
    cached["timestamp_utc"] = stale_time.isoformat().replace("+00:00", "Z")
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl.get_planet_positions()
    assert jpl_env["calls"] == 16


def test_jpl_other_worker_reuses_shared_file(jpl_env):
    first = jpl.get_planet_positions()
    assert jpl.CACHE_PATH.exists()
    jpl_env["new_worker"]()                           # worker khác: chưa nhớ gì
    other = jpl.get_planet_positions()
    assert jpl_env["calls"] == 8                      # không gọi NASA thêm
    assert other == first
    assert "cached_at" not in other                   # trường nội bộ của tệp đệm không lọt ra API


def test_jpl_cache_write_is_atomic_and_leaves_no_temp_files(jpl_env):
    jpl.get_planet_positions()
    assert [p.name for p in jpl.CACHE_PATH.parent.iterdir()] == ["jpl_planets.json"]
    assert json.loads(jpl.CACHE_PATH.read_text())["source"] == "NASA/JPL Horizons"


@pytest.mark.parametrize(
    "tamper",
    [
        lambda c: c.update(stale=True),
        lambda c: c.update(source="LOCAL_FALLBACK"),
        lambda c: c.update(timestamp_utc="1988-06-05T16:30:00Z"),      # tệp cũ chứa một ngày sinh
        lambda c: c.update(timestamp_utc="không phải ngày giờ"),
        lambda c: c.pop("timestamp_utc"),
    ],
)
def test_jpl_untrustworthy_shared_file_is_ignored(jpl_env, tamper):
    jpl.get_planet_positions()
    cached = json.loads(jpl.CACHE_PATH.read_text())
    tamper(cached)
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl_env["new_worker"]()
    result = jpl.get_planet_positions()
    assert jpl_env["calls"] == 16                     # phải tự lấy lại
    assert result["source"] == "NASA/JPL Horizons" and result["stale"] is False


def test_jpl_corrupt_shared_file_does_not_crash(jpl_env):
    jpl.CACHE_PATH.parent.mkdir(parents=True)
    jpl.CACHE_PATH.write_text("{ghi dở")
    assert jpl.get_planet_positions()["source"] == "NASA/JPL Horizons"


def test_jpl_explicit_timestamp_bypasses_cache_entirely(jpl_env):
    birth = datetime(1988, 6, 5, 16, 30, tzinfo=timezone.utc)
    result = jpl.get_planet_positions(birth)
    assert jpl_env["calls"] == 8
    assert result["timestamp_utc"] == "1988-06-05T16:30:00Z"
    assert not jpl.CACHE_PATH.exists()                # ngày sinh KHÔNG được ghi vào tệp đệm "bây giờ"
    jpl.get_planet_positions(birth)
    assert jpl_env["calls"] == 16                     # và không dùng bộ nhớ "bây giờ"

    now = jpl.get_planet_positions()
    assert jpl_env["calls"] == 24
    assert now["timestamp_utc"] != "1988-06-05T16:30:00Z"
    before = jpl.CACHE_PATH.read_text()
    jpl.get_planet_positions(birth)
    assert jpl.CACHE_PATH.read_text() == before       # vẫn không đụng tệp đệm


def test_jpl_outage_without_cache_uses_local_fallback_and_backs_off(jpl_env):
    jpl_env["down"] = True
    first = jpl.get_planet_positions()
    assert first["source"] == "LOCAL_FALLBACK" and first["stale"] is True
    assert jpl_env["calls"] == 1                      # hỏng ngay lời gọi đầu → dừng
    jpl.get_planet_positions()
    assert jpl_env["calls"] == 1                      # trong 1 phút không dội thêm
    jpl_env["clock"].now += jpl._FAIL_TTL_S + 1
    jpl_env["down"] = False
    recovered = jpl.get_planet_positions()
    assert recovered["source"] == "NASA/JPL Horizons" and recovered["stale"] is False


def test_jpl_outage_with_cache_serves_last_good_marked_stale(jpl_env):
    good = jpl.get_planet_positions()
    jpl_env["new_worker"]()
    cached = json.loads(jpl.CACHE_PATH.read_text())
    old = (jpl_env["utcnow"] - timedelta(hours=2)).replace(second=0, microsecond=0)
    cached["timestamp_utc"] = old.isoformat().replace("+00:00", "Z")   # quá hạn → không dùng thẳng
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl_env["down"] = True
    result = jpl.get_planet_positions()
    assert result["stale"] is True
    assert result["source"] == "NASA/JPL Horizons"    # số thật lần trước, gắn nhãn cũ
    assert result["planets"] == good["planets"]
    assert "cached_at" not in result                  # trường nội bộ của tệp đệm không lọt ra API


def test_jpl_outage_ignores_cache_holding_a_far_away_date(jpl_env):
    """Tệp do bản code cũ ghi có thể là bầu trời của một ngày sinh → không dùng làm "bây giờ"."""
    jpl.get_planet_positions()
    jpl_env["new_worker"]()
    cached = json.loads(jpl.CACHE_PATH.read_text())
    cached["timestamp_utc"] = "1988-06-05T16:30:00Z"
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl_env["down"] = True
    result = jpl.get_planet_positions()
    assert result["source"] == "LOCAL_FALLBACK" and result["stale"] is True
    assert result["timestamp_utc"] != "1988-06-05T16:30:00Z"


def test_jpl_outage_for_explicit_timestamp_never_returns_other_days_sky(jpl_env):
    jpl.get_planet_positions()                        # tệp đệm đang giữ bầu trời "bây giờ"
    jpl_env["down"] = True
    birth = datetime(1988, 6, 5, 16, 30, tzinfo=timezone.utc)
    result = jpl.get_planet_positions(birth)
    assert result["source"] == "LOCAL_FALLBACK" and result["stale"] is True
    assert result["timestamp_utc"] == "1988-06-05T16:30:00Z"


def test_jpl_unwritable_cache_dir_still_returns_result(jpl_env, monkeypatch):
    def refuse(_result):
        raise OSError("đĩa chỉ-đọc")

    monkeypatch.setattr(jpl, "_write_cache", refuse)
    assert jpl.get_planet_positions()["source"] == "NASA/JPL Horizons"


def test_jpl_slow_nasa_gives_up_after_the_round_deadline(jpl_env, monkeypatch):
    """Trước đây mỗi lời gọi được chờ 10 giây → NASA chậm thì một request giữ luồng tới 80 giây."""
    timeouts = []

    def slow_urlopen(_url, timeout=None):
        timeouts.append(timeout)
        jpl_env["clock"].now += 9.0                   # mỗi lời gọi mất 9 giây
        return _Resp({"result": _JPL_ROW})

    monkeypatch.setattr(jpl, "urlopen", slow_urlopen)
    result = jpl.get_planet_positions()
    assert result["source"] == "LOCAL_FALLBACK" and result["stale"] is True
    # 25 giây cho cả lượt: lời gọi thứ 3 chỉ còn được chờ 7 giây, và không có lời gọi thứ 4
    assert timeouts == [10.0, 10.0, 7.0]
    assert not jpl.CACHE_PATH.exists()                # lượt bỏ dở không được ghi thành "số thật"
    jpl.get_planet_positions()
    assert len(timeouts) == 3                         # đang trong 1 phút nghỉ, không dội thêm


def test_jpl_slow_nasa_for_explicit_timestamp_falls_back_to_that_moment(jpl_env, monkeypatch):
    def slow_urlopen(_url, timeout=None):
        jpl_env["clock"].now += 30.0
        return _Resp({"result": _JPL_ROW})

    monkeypatch.setattr(jpl, "urlopen", slow_urlopen)
    birth = datetime(1988, 6, 5, 16, 30, tzinfo=timezone.utc)
    result = jpl.get_planet_positions(birth)
    assert result["source"] == "LOCAL_FALLBACK" and result["timestamp_utc"] == "1988-06-05T16:30:00Z"


def test_jpl_normal_speed_round_gives_every_call_the_full_timeout(jpl_env, monkeypatch):
    timeouts = []

    def quick_urlopen(_url, timeout=None):
        timeouts.append(timeout)
        jpl_env["clock"].now += 0.7                   # tốc độ đo được trên máy chủ thật
        return _Resp({"result": _JPL_ROW})

    monkeypatch.setattr(jpl, "urlopen", quick_urlopen)
    assert jpl.get_planet_positions()["source"] == "NASA/JPL Horizons"
    assert timeouts == [10.0] * 8


# ═════════════════════════════ NOAA / Kp ═════════════════════════════

_NOAA_DICT_FEED = [
    {"time_tag": "2026-12-04T00:00:00", "Kp": 2.33, "a_running": 9, "station_count": 8},
    {"time_tag": "2026-12-04T03:00:00", "Kp": 3.33, "a_running": 18, "station_count": 8},
]
_NOAA_LIST_FEED = [
    ["time_tag", "Kp", "a_running", "station_count"],
    ["2026-12-04 00:00:00.000", "2.33", "9", "8"],
    ["2026-12-04 03:00:00.000", "3.33", "18", "8"],
]
_NOAA_LATEST_ROW_TIME = datetime(2026, 12, 4, 3, 0)   # mốc đo (UTC) của dòng mới nhất ở hai bảng trên


@pytest.fixture()
def noaa_env(tmp_path, monkeypatch):
    state = {"calls": 0, "feed": _NOAA_DICT_FEED, "down": False}

    def fake_urlopen(_url, timeout=None):
        state["calls"] += 1
        if state["down"]:
            raise OSError("NOAA không trả lời")
        return _Resp(state["feed"])

    clock = _Clock()
    monkeypatch.setattr(noaa, "urlopen", fake_urlopen)
    monkeypatch.setattr(noaa, "CACHE_PATH", tmp_path / "cache" / "noaa_kp.json")
    monkeypatch.setattr(noaa, "_kp_memo", None)
    monkeypatch.setattr(noaa, "_monotonic", clock)
    # "Bây giờ" của collector (để xét số đo còn mới không): 2 giờ sau dòng mới nhất của bảng mẫu.
    # Ghim lại để test không đổi kết quả theo ngày chạy.
    state["utcnow"] = _NOAA_LATEST_ROW_TIME + timedelta(hours=2)
    monkeypatch.setattr(noaa, "_utcnow", lambda: state["utcnow"])
    state["clock"] = clock
    state["new_worker"] = lambda: monkeypatch.setattr(noaa, "_kp_memo", None)
    return state


def test_noaa_current_dict_shape_is_parsed(noaa_env):
    """Dạng NOAA đang trả hiện nay — bản code cũ đọc `latest[1]` nên luôn rơi về 2.0."""
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33
    assert kp["observed_at"] == "2026-12-04T03:00:00"
    assert kp["source"] == "NOAA_SWPC" and kp["stale"] is False


def test_noaa_legacy_list_shape_still_parsed(noaa_env):
    noaa_env["feed"] = _NOAA_LIST_FEED
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33
    assert kp["observed_at"] == "2026-12-04 03:00:00.000"
    assert kp["source"] == "NOAA_SWPC"


def test_noaa_skips_trailing_row_without_a_number(noaa_env):
    noaa_env["feed"] = _NOAA_DICT_FEED + [{"time_tag": "2026-12-04T06:00:00", "Kp": None}]
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["observed_at"] == "2026-12-04T03:00:00"


def test_noaa_is_fetched_once_then_reused(noaa_env):
    first = noaa.get_current_kp()
    first["kp_index"] = 99                            # người gọi sửa bản của mình
    second = noaa.get_current_kp()
    assert noaa_env["calls"] == 1
    assert second["kp_index"] == 3.33                 # bộ nhớ không bị bẩn
    noaa_env["clock"].now += noaa._KP_TTL_S - 1
    noaa.get_current_kp()
    assert noaa_env["calls"] == 1


def test_noaa_other_worker_reuses_shared_file_until_it_ages_out(noaa_env):
    noaa.get_current_kp()
    noaa_env["new_worker"]()
    assert noaa.get_current_kp()["kp_index"] == 3.33
    assert noaa_env["calls"] == 1
    cached = json.loads(noaa.CACHE_PATH.read_text())
    cached["fetched_at"] -= noaa._KP_TTL_S + 60       # tệp đã quá 5 phút
    noaa.CACHE_PATH.write_text(json.dumps(cached))
    noaa_env["new_worker"]()
    noaa.get_current_kp()
    assert noaa_env["calls"] == 2


def test_noaa_outage_without_cache_falls_back_and_backs_off(noaa_env):
    noaa_env["down"] = True
    kp = noaa.get_current_kp()
    assert kp == {**kp, "kp_index": 2.0, "observed_at": None, "source": "NOAA_SWPC_FALLBACK", "stale": True}
    noaa.get_current_kp()
    assert noaa_env["calls"] == 1                     # trong 1 phút không dội thêm
    assert not noaa.CACHE_PATH.exists()               # giá trị dự phòng không được ghi thành "số thật"
    noaa_env["clock"].now += noaa._FAIL_TTL_S + 1
    noaa_env["down"] = False
    assert noaa.get_current_kp()["source"] == "NOAA_SWPC"


def test_noaa_outage_with_cache_serves_last_good_marked_stale(noaa_env):
    noaa.get_current_kp()
    noaa_env["new_worker"]()
    cached = json.loads(noaa.CACHE_PATH.read_text())
    cached["fetched_at"] -= 3 * 3600
    noaa.CACHE_PATH.write_text(json.dumps(cached))
    noaa_env["down"] = True
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["source"] == "NOAA_SWPC" and kp["stale"] is True


@pytest.mark.parametrize(
    "feed",
    [[], {}, [["time_tag", "Kp"]], [{"time_tag": "2026-12-04T03:00:00"}], "không phải JSON bảng", None],
)
def test_noaa_malformed_feed_never_raises(noaa_env, feed):
    noaa_env["feed"] = feed
    kp = noaa.get_current_kp()
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["kp_index"] == 2.0 and kp["stale"] is True


def test_noaa_cache_write_leaves_no_temp_files(noaa_env):
    noaa.get_current_kp()
    assert [p.name for p in noaa.CACHE_PATH.parent.iterdir()] == ["noaa_kp.json"]


@pytest.mark.parametrize("bad", [float("nan"), float("inf"), -1, 9.01, 42, "abc", "", True, None, [3.0]])
def test_noaa_row_with_impossible_kp_is_skipped(noaa_env, bad):
    """Kp chỉ có nghĩa trong thang 0–9 — số ngoài thang không được hiện lên trang như số thật."""
    noaa_env["feed"] = _NOAA_DICT_FEED + [{"time_tag": "2026-12-04T06:00:00", "Kp": bad}]
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["observed_at"] == "2026-12-04T03:00:00"
    assert kp["source"] == "NOAA_SWPC" and kp["stale"] is False


@pytest.mark.parametrize("edge", [0, 9, "0.00", "9.00"])
def test_noaa_both_ends_of_the_scale_are_real_values(noaa_env, edge):
    noaa_env["feed"] = _NOAA_DICT_FEED + [{"time_tag": "2026-12-04T06:00:00", "Kp": edge}]
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == float(edge) and kp["observed_at"] == "2026-12-04T06:00:00"


def test_noaa_only_impossible_rows_means_fallback(noaa_env):
    noaa_env["feed"] = [{"time_tag": "2026-12-04T03:00:00", "Kp": float("nan")}, {"time_tag": "x", "Kp": 3.0}]
    kp = noaa.get_current_kp()
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["kp_index"] == 2.0 and kp["stale"] is True
    assert not noaa.CACHE_PATH.exists()


@pytest.mark.parametrize("feed", [list(reversed(_NOAA_DICT_FEED)), [_NOAA_LIST_FEED[0], *reversed(_NOAA_LIST_FEED[1:])]])
def test_noaa_newest_row_wins_whatever_the_row_order(noaa_env, feed):
    """Chọn theo mốc đo — nếu NOAA xếp bảng mới-nhất-trước thì không được lấy nhầm dòng cũ nhất."""
    noaa_env["feed"] = feed
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["observed_at"].replace(" ", "T").startswith("2026-12-04T03:00:00")


def test_noaa_rows_with_and_without_timezone_are_compared_on_one_clock(noaa_env):
    noaa_env["feed"] = [
        {"time_tag": "2026-12-04T03:00:00Z", "Kp": 3.33},
        {"time_tag": "2026-12-04T09:00:00+07:00", "Kp": 1.0},      # = 02:00 UTC → cũ hơn dòng trên
        {"time_tag": "2026-12-04T00:00:00", "Kp": 2.33},
    ]
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["observed_at"] == "2026-12-04T03:00:00Z"


def test_noaa_row_without_a_readable_time_is_skipped(noaa_env):
    noaa_env["feed"] = _NOAA_DICT_FEED + [{"time_tag": "hôm nay", "Kp": 7.0}, {"Kp": 8.0}, [None, 6.0], "rác", 5]
    assert noaa.get_current_kp()["kp_index"] == 3.33


def test_noaa_outage_with_day_old_cache_falls_back(noaa_env):
    """Số thật cũ quá 1 ngày không còn là "hiện tại" → thà nói rõ là số dự phòng."""
    noaa.get_current_kp()
    noaa_env["new_worker"]()
    cached = json.loads(noaa.CACHE_PATH.read_text())
    cached["fetched_at"] -= noaa._LAST_GOOD_MAX_AGE_S + 60
    noaa.CACHE_PATH.write_text(json.dumps(cached))
    noaa_env["down"] = True
    kp = noaa.get_current_kp()
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["kp_index"] == 2.0 and kp["stale"] is True


@pytest.mark.parametrize("field, bad", [("kp_index", 99), ("kp_index", -1), ("kp_index", "abc"), ("kp_index", None),
                                        ("kp_index", float("nan")), ("fetched_at", "hôm qua"), ("fetched_at", None)])
def test_noaa_untrustworthy_cache_file_is_never_served(noaa_env, field, bad):
    """Tệp đệm hỏng/bị sửa: không dùng làm số thật lúc bình thường, cũng không dùng lúc NOAA lỗi."""
    noaa.get_current_kp()

    def corrupt():
        cached = json.loads(noaa.CACHE_PATH.read_text())
        cached[field] = bad
        noaa.CACHE_PATH.write_text(json.dumps(cached))

    corrupt()
    noaa_env["new_worker"]()
    assert noaa.get_current_kp()["kp_index"] == 3.33
    assert noaa_env["calls"] == 2                     # không tin tệp → tự hỏi NOAA lại

    corrupt()                                         # lượt hỏi lại vừa ghi đè tệp tốt → làm hỏng lần nữa
    noaa_env["new_worker"]()
    noaa_env["down"] = True
    kp = noaa.get_current_kp()
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["kp_index"] == 2.0


@pytest.mark.parametrize(
    "error",
    [http.client.IncompleteRead(b"[{"), http.client.BadStatusLine("???"), TimeoutError("chậm"), ConnectionResetError()],
)
def test_noaa_connection_cut_mid_response_never_raises(noaa_env, monkeypatch, error):
    """Lỗi tầng HTTP không thuộc OSError (đứt giữa chừng) từng lọt ra ngoài thành lỗi 500."""
    def broken_urlopen(_url, timeout=None):
        raise error

    monkeypatch.setattr(noaa, "urlopen", broken_urlopen)
    kp = noaa.get_current_kp()
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["kp_index"] == 2.0 and kp["stale"] is True


def test_noaa_unwritable_cache_dir_still_returns_result(noaa_env, monkeypatch):
    def refuse(_payload):
        raise OSError("đĩa chỉ-đọc")

    monkeypatch.setattr(noaa, "_write_cache", refuse)
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["source"] == "NOAA_SWPC"


# ═══════════════ Lớp bảo vệ chưa có test canh (soát độc lập 2026-12-04) ═══════════════
# Thử đột biến hai collector cho thấy các lớp dưới đây gỡ đi mà cổng vẫn xanh. Mỗi test canh
# đúng một lớp; tên test nói lớp đó chống điều gì.

import inspect
import os
import re
import threading
import time
from urllib.parse import parse_qs, urlsplit


def _run_in_threads(count, target):
    start = threading.Barrier(count)
    results, errors = [], []

    def worker():
        try:
            start.wait(timeout=5)
            results.append(target())
        except Exception as exc:   # noqa: BLE001 — gom lỗi của luồng về luồng chính để assert
            errors.append(exc)

    threads = [threading.Thread(target=worker) for _ in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=10)
    assert errors == []
    return results


# ── NOAA ──

def test_noaa_request_carries_the_timeout(noaa_env, monkeypatch):
    """Không có timeout thì một lượt NOAA không trả lời giữ luồng vô hạn."""
    seen = []

    def recording_urlopen(_url, timeout=None):
        seen.append(timeout)
        return _Resp(_NOAA_DICT_FEED)

    monkeypatch.setattr(noaa, "urlopen", recording_urlopen)
    noaa.get_current_kp()
    noaa_env["new_worker"]()
    noaa.CACHE_PATH.unlink()
    noaa.get_current_kp(timeout=1.25)
    assert seen == [2.5, 1.25]


def test_noaa_concurrent_requests_in_one_worker_make_a_single_call(noaa_env, monkeypatch):
    calls = []

    def slow_urlopen(_url, timeout=None):
        calls.append(1)
        time.sleep(0.05)                              # đủ lâu để mọi luồng cùng tới
        return _Resp(_NOAA_DICT_FEED)

    monkeypatch.setattr(noaa, "urlopen", slow_urlopen)
    results = _run_in_threads(8, noaa.get_current_kp)
    assert len(calls) == 1
    assert [r["kp_index"] for r in results] == [3.33] * 8


def test_noaa_cache_hit_hands_out_a_copy(noaa_env):
    noaa.get_current_kp()                             # lượt đi lấy
    hit = noaa.get_current_kp()                       # lượt trúng bộ nhớ
    hit["kp_index"] = 99
    hit["source"] = "bị sửa"
    again = noaa.get_current_kp()
    assert again["kp_index"] == 3.33 and again["source"] == "NOAA_SWPC"


def test_noaa_good_value_is_remembered_for_the_full_ttl_not_the_failure_ttl(noaa_env):
    noaa.get_current_kp()
    noaa.CACHE_PATH.unlink()                          # chỉ còn bộ nhớ của worker
    noaa_env["clock"].now += noaa._FAIL_TTL_S + 30    # quá hạn "đang lỗi" nhưng còn trong hạn số tốt
    noaa.get_current_kp()
    assert noaa_env["calls"] == 1


def test_noaa_cache_is_written_through_a_private_temp_file_then_renamed(noaa_env, monkeypatch):
    """Ghi thẳng vào tệp dùng chung thì worker khác đọc phải tệp ghi dở."""
    renames = []
    real_replace = os.replace

    def spy(src, dst):
        renames.append((str(src), str(dst)))
        real_replace(src, dst)

    monkeypatch.setattr(noaa.os, "replace", spy)
    noaa.get_current_kp()
    (src, dst), = renames
    assert dst == str(noaa.CACHE_PATH)
    assert src != dst
    assert str(os.getpid()) in os.path.basename(src)              # không trùng với tiến trình khác
    assert str(threading.get_ident()) in os.path.basename(src)    # …và với luồng khác


@pytest.mark.parametrize("content", ["{ghi dở", "[1, 2, 3]", '"chuỗi"', "null", ""])
def test_noaa_unreadable_cache_file_never_crashes(noaa_env, content):
    noaa.CACHE_PATH.parent.mkdir(parents=True)
    noaa.CACHE_PATH.write_text(content)
    assert noaa.get_current_kp()["kp_index"] == 3.33              # lúc bình thường: tự hỏi NOAA

    noaa.CACHE_PATH.write_text(content)
    noaa_env["new_worker"]()
    noaa_env["down"] = True
    kp = noaa.get_current_kp()                                    # lúc NOAA lỗi: về số dự phòng
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["stale"] is True


def test_noaa_shared_file_marked_stale_is_not_served_as_fresh(noaa_env):
    noaa.get_current_kp()
    cached = json.loads(noaa.CACHE_PATH.read_text())
    cached["stale"] = True
    noaa.CACHE_PATH.write_text(json.dumps(cached))
    noaa_env["new_worker"]()
    assert noaa.get_current_kp()["stale"] is False
    assert noaa_env["calls"] == 2


def test_noaa_shared_file_from_the_future_is_not_trusted(noaa_env):
    """Đồng hồ máy nhảy lùi (hoặc tệp bị sửa): mốc ở tương lai không được coi là "vừa lấy"."""
    noaa.get_current_kp()
    cached = json.loads(noaa.CACHE_PATH.read_text())
    cached["fetched_at"] += 3600
    noaa.CACHE_PATH.write_text(json.dumps(cached))
    noaa_env["new_worker"]()
    noaa.get_current_kp()
    assert noaa_env["calls"] == 2


def test_noaa_outage_does_not_serve_a_file_dated_days_into_the_future(noaa_env):
    noaa.get_current_kp()
    cached = json.loads(noaa.CACHE_PATH.read_text())
    cached["fetched_at"] += noaa._LAST_GOOD_MAX_AGE_S + 3600
    noaa.CACHE_PATH.write_text(json.dumps(cached))
    noaa_env["new_worker"]()
    noaa_env["down"] = True
    kp = noaa.get_current_kp()
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["kp_index"] == 2.0


def test_noaa_shared_file_is_reused_only_for_its_remaining_lifetime(noaa_env):
    """Tệp đã 4 phút 50 giây tuổi chỉ còn dùng được 10 giây — không phải thêm trọn 5 phút."""
    noaa.get_current_kp()
    cached = json.loads(noaa.CACHE_PATH.read_text())
    cached["fetched_at"] -= noaa._KP_TTL_S - 10
    noaa.CACHE_PATH.write_text(json.dumps(cached))
    noaa_env["new_worker"]()
    noaa.get_current_kp()
    assert noaa_env["calls"] == 1                     # còn hạn → dùng tệp

    noaa.CACHE_PATH.unlink()                          # từ đây chỉ bộ nhớ của worker quyết định
    noaa_env["clock"].now += 15                       # quá 10 giây còn lại
    noaa.get_current_kp()
    assert noaa_env["calls"] == 2


@pytest.mark.parametrize(
    "feed",
    [
        # số nguyên khổng lồ: float() ném OverflowError (không phải ValueError)
        [{"time_tag": "2026-12-04T03:00:00", "Kp": 3.33}, {"time_tag": "2026-12-04T06:00:00", "Kp": 10 ** 400}],
        # mốc thời gian sát năm 1 kèm múi giờ: đổi sang UTC ném OverflowError
        [{"time_tag": "2026-12-04T03:00:00", "Kp": 3.33}, {"time_tag": "0001-01-01T00:00:00+14:00", "Kp": 4.0}],
    ],
)
def test_noaa_freak_row_is_skipped_instead_of_becoming_a_500(noaa_env, feed):
    noaa_env["feed"] = feed
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["source"] == "NOAA_SWPC" and kp["stale"] is False


class _RawResp(_Resp):
    def __init__(self, body: bytes) -> None:
        self._body = body


@pytest.mark.parametrize(
    "broken_source",
    [
        lambda: (_ for _ in ()).throw(RuntimeError("lỗi không lường trước trong thư viện mạng")),
        lambda: (_ for _ in ()).throw(AttributeError("phản hồi không có .read")),
        lambda: _RawResp(b"[" * 100_000 + b"]" * 100_000),        # JSON lồng quá sâu → RecursionError
        lambda: _RawResp(b"\xff\xfe khong phai utf-8"),            # UnicodeDecodeError
    ],
)
def test_noaa_any_failure_of_the_source_becomes_the_fallback_not_a_500(noaa_env, monkeypatch, broken_source):
    monkeypatch.setattr(noaa, "urlopen", lambda _url, timeout=None: broken_source())
    kp = noaa.get_current_kp()
    assert kp == {**kp, "kp_index": 2.0, "source": "NOAA_SWPC_FALLBACK", "stale": True}
    assert not noaa.CACHE_PATH.exists()               # số dự phòng không được ghi thành "số tốt"


@pytest.mark.parametrize("bad_fetched_at", [10 ** 400, float("nan"), float("inf"), float("-inf"), None, "hôm qua", [1]])
def test_noaa_cache_file_with_a_non_finite_timestamp_is_never_used(noaa_env, bad_fetched_at):
    """Trước đây: số nguyên khổng lồ → lỗi 500 kéo dài tới khi có người xoá tệp; NaN → số từ
    nhiều năm trước lọt qua giới hạn 1 ngày (mọi phép so với NaN đều sai)."""
    noaa.get_current_kp()

    def corrupt():
        cached = json.loads(noaa.CACHE_PATH.read_text())
        cached["kp_index"] = 7.0
        cached["fetched_at"] = bad_fetched_at
        noaa.CACHE_PATH.write_text(json.dumps(cached))

    corrupt()
    noaa_env["new_worker"]()
    assert noaa.get_current_kp()["kp_index"] == 3.33              # không dùng tệp → hỏi NOAA
    assert noaa_env["calls"] == 2

    corrupt()
    noaa_env["new_worker"]()
    noaa_env["down"] = True
    kp = noaa.get_current_kp()
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["kp_index"] == 2.0


# NOAA vẫn trả lời bình thường (HTTP 200) nhưng bảng đứng yên: số đo cũ không được hiện như số mới.

@pytest.mark.parametrize(
    "age, expected_stale",
    [
        (timedelta(hours=-3), False),             # đồng hồ máy chủ chậm hơn NOAA: không coi là cũ
        (timedelta(hours=2), False),
        (timedelta(hours=12), False),             # đúng 12 giờ: vẫn tính là mới
        (timedelta(hours=12, seconds=1), True),
        (timedelta(days=40), True),
    ],
    ids=["mốc đo ở tương lai", "2 giờ", "đúng 12 giờ", "12 giờ 1 giây", "40 ngày"],
)
@pytest.mark.parametrize("feed", [_NOAA_DICT_FEED, _NOAA_LIST_FEED], ids=["dạng object", "dạng mảng"])
def test_noaa_reading_measured_long_ago_is_labelled_stale(noaa_env, feed, age, expected_stale):
    noaa_env["feed"] = feed
    noaa_env["utcnow"] = _NOAA_LATEST_ROW_TIME + age
    kp = noaa.get_current_kp()
    assert kp["stale"] is expected_stale
    assert kp["kp_index"] == 3.33 and kp["source"] == "NOAA_SWPC"      # vẫn là số của NOAA, chỉ gắn nhãn cũ


def test_noaa_stale_reading_is_rechecked_after_a_minute_not_five(noaa_env):
    noaa_env["utcnow"] = _NOAA_LATEST_ROW_TIME + timedelta(days=2)
    noaa.get_current_kp()
    noaa_env["clock"].now += noaa._FAIL_TTL_S - 1
    noaa.get_current_kp()
    assert noaa_env["calls"] == 1
    noaa_env["clock"].now += 2
    noaa.get_current_kp()
    assert noaa_env["calls"] == 2


def test_noaa_stale_reading_is_not_handed_to_other_workers_as_fresh(noaa_env):
    noaa_env["utcnow"] = _NOAA_LATEST_ROW_TIME + timedelta(days=2)
    assert noaa.get_current_kp()["stale"] is True
    noaa_env["new_worker"]()
    noaa_env["utcnow"] = _NOAA_LATEST_ROW_TIME + timedelta(hours=2)    # bảng của NOAA chạy lại
    assert noaa.get_current_kp()["stale"] is False
    assert noaa_env["calls"] == 2


# Dòng mang mốc đo ở tương lai là dòng hỏng của nguồn (mốc đo = giờ BẮT ĐẦU khung 3 giờ nên dòng
# thật không bao giờ đi trước đồng hồ): không được thắng dòng thật, không được hiện như số vừa đo.

def _noaa_row(moment: datetime, kp: float) -> dict:
    return {"time_tag": moment.isoformat(timespec="seconds"), "Kp": kp}


@pytest.mark.parametrize(
    "bogus_time",
    ["2026-12-05T03:00:00", "2031-01-01T00:00:00", "9999-12-31T21:00:00", "2026-12-05T10:00:00+07:00"],
    ids=["một ngày tới", "năm năm tới", "năm 9999", "ngày mai kèm múi giờ"],
)
def test_noaa_row_dated_in_the_future_never_beats_a_real_reading(noaa_env, bogus_time):
    noaa_env["feed"] = [{"time_tag": bogus_time, "Kp": 9.0}] + _NOAA_DICT_FEED + [{"time_tag": bogus_time, "Kp": 9.0}]
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["observed_at"] == "2026-12-04T03:00:00"
    assert kp["source"] == "NOAA_SWPC" and kp["stale"] is False


def test_noaa_future_row_in_the_legacy_shape_is_ignored_too(noaa_env):
    noaa_env["feed"] = _NOAA_LIST_FEED + [["2026-12-05 03:00:00.000", "9.00", "400", "8"]]
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["observed_at"] == "2026-12-04 03:00:00.000"


def test_noaa_future_row_does_not_hide_that_the_table_stopped_moving(noaa_env):
    """Bảng đứng yên 40 ngày + một dòng hỏng ở tương lai: số thật vẫn phải mang nhãn cũ."""
    noaa_env["utcnow"] = _NOAA_LATEST_ROW_TIME + timedelta(days=40)
    noaa_env["feed"] = _NOAA_DICT_FEED + [_noaa_row(noaa_env["utcnow"] + timedelta(days=2), 9.0)]
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 3.33 and kp["source"] == "NOAA_SWPC" and kp["stale"] is True


def test_noaa_table_holding_only_future_rows_means_fallback(noaa_env):
    noaa_env["feed"] = [_noaa_row(noaa_env["utcnow"] + timedelta(days=1), 9.0)]
    kp = noaa.get_current_kp()
    assert kp["source"] == "NOAA_SWPC_FALLBACK" and kp["stale"] is True and kp["kp_index"] == 2.0
    assert not noaa.CACHE_PATH.exists()                  # số dự phòng không được ghi thành tệp đệm


def test_noaa_future_tolerance_is_exactly_one_measurement_window(noaa_env):
    """Đồng hồ máy chủ chậm tối đa một khung 3 giờ thì dòng mới nhất vẫn được nhận; quá 1 giây là bỏ."""
    assert noaa._FUTURE_TOLERANCE_S == 3 * 3600
    edge = noaa_env["utcnow"] + timedelta(seconds=noaa._FUTURE_TOLERANCE_S)

    noaa_env["feed"] = _NOAA_DICT_FEED + [_noaa_row(edge, 5.0)]
    kp = noaa.get_current_kp()
    assert kp["kp_index"] == 5.0 and kp["stale"] is False

    noaa.CACHE_PATH.unlink()                             # lượt sau phải hỏi lại NOAA, không dùng tệp đệm
    noaa_env["new_worker"]()
    noaa_env["feed"] = _NOAA_DICT_FEED + [_noaa_row(edge + timedelta(seconds=1), 5.0)]
    assert noaa.get_current_kp()["kp_index"] == 3.33
    assert noaa_env["calls"] == 2


# ── NASA / JPL ──

def test_jpl_query_asks_nasa_for_exactly_this(jpl_env, monkeypatch):
    """Hợp đồng với NASA Horizons: sai một tham số là nhận về hệ quy chiếu/đơn vị khác."""
    urls = []

    def recording_urlopen(url, timeout=None):
        urls.append(url)
        return _Resp({"result": _JPL_ROW})

    monkeypatch.setattr(jpl, "urlopen", recording_urlopen)
    jpl.get_planet_positions(datetime(1988, 6, 5, 16, 30, 45, tzinfo=timezone.utc))

    assert len(urls) == 8
    assert all(url.startswith("https://ssd.jpl.nasa.gov/api/horizons.api?") for url in urls)
    queries = [{k: v[0] for k, v in parse_qs(urlsplit(url).query).items()} for url in urls]
    assert [q.pop("COMMAND") for q in queries] == ["199", "299", "399", "499", "599", "699", "799", "899"]
    assert all(
        q == {
            "format": "json", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES", "EPHEM_TYPE": "VECTORS",
            "CENTER": "500@10", "START_TIME": "'1988-Jun-05 16:30'", "STOP_TIME": "'1988-Jun-06 16:30'",
            "STEP_SIZE": "'1 d'", "REF_PLANE": "ECLIPTIC", "REF_SYSTEM": "J2000", "OUT_UNITS": "AU-D",
            "VEC_TABLE": "2", "CSV_FORMAT": "YES", "VEC_LABELS": "YES",
        }
        for q in queries
    )


def test_jpl_birth_moment_in_local_time_is_asked_in_utc_on_the_whole_minute(jpl_env, monkeypatch):
    """NASA hiểu START_TIME là giờ UTC: đưa thẳng giờ Việt Nam vào là lệch bầu trời 7 tiếng."""
    urls = []

    def recording_urlopen(url, timeout=None):
        urls.append(url)
        return _Resp({"result": _JPL_ROW})

    monkeypatch.setattr(jpl, "urlopen", recording_urlopen)
    vietnam_time = datetime(1988, 6, 5, 23, 30, 45, 123456, tzinfo=timezone(timedelta(hours=7)))
    result = jpl.get_planet_positions(vietnam_time)

    starts = {parse_qs(urlsplit(url).query)["START_TIME"][0] for url in urls}
    assert starts == {"'1988-Jun-05 16:30'"}
    assert result["timestamp_utc"] == "1988-06-05T16:30:00Z"

    jpl_env["down"] = True
    monkeypatch.setattr(jpl, "urlopen", lambda _url, timeout=None: (_ for _ in ()).throw(OSError("NASA lỗi")))
    assert jpl.get_planet_positions(vietnam_time)["timestamp_utc"] == "1988-06-05T16:30:00Z"


def test_jpl_now_is_asked_on_the_whole_minute(jpl_env):
    stamp = jpl.get_planet_positions()["timestamp_utc"]
    assert re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:00Z", stamp), stamp
    assert stamp == _JPL_THIS_MINUTE                  # 10:56:59,75 → cắt xuống đầu phút, không làm tròn lên


def test_jpl_collector_reads_the_real_utc_clock_unless_a_test_pins_it():
    """Không dùng `jpl_env`: hàm thật phải trả giờ UTC có múi giờ, khớp đồng hồ máy."""
    before = datetime.now(timezone.utc)
    moment = jpl._utcnow()
    assert moment.tzinfo is timezone.utc
    assert abs((moment - before).total_seconds()) < 5


def test_jpl_memo_outlives_the_wall_clock_minute(jpl_env):
    """Đồng hồ sang phút mới không làm bộ nhớ của worker hết hạn sớm — hạn tính theo đồng hồ đơn điệu."""
    first = jpl.get_planet_positions()
    jpl_env["utcnow"] += timedelta(seconds=1)         # 10:56:59,75 → 10:57:00,75
    assert jpl.get_planet_positions() == first
    assert jpl_env["calls"] == 8


def test_jpl_other_worker_reuses_a_file_from_the_previous_minute_under_its_own_stamp(jpl_env):
    first = jpl.get_planet_positions()
    jpl_env["utcnow"] += timedelta(seconds=1)
    jpl_env["new_worker"]()
    other = jpl.get_planet_positions()
    assert jpl_env["calls"] == 8                      # tệp mới 1 phút tuổi → dùng lại, không hỏi NASA
    assert other == first                             # mốc thời gian là mốc của chính số liệu…
    assert other["timestamp_utc"] == _JPL_THIS_MINUTE  # …chứ không phải phút worker này đọc tệp


def test_jpl_refetch_in_the_next_minute_is_stamped_with_that_minute(jpl_env):
    """Đúng tình huống từng làm test chập chờn: tệp hỏng → lấy lại, và lượt lấy lại rơi vào phút sau.

    Hai lượt mang hai mốc khác nhau là ĐÚNG (mỗi lượt hỏi NASA cho phút của nó); cái sai trước đây
    là test để đồng hồ thật quyết định hai lượt có cùng phút hay không.
    """
    good = jpl.get_planet_positions()
    jpl.CACHE_PATH.write_text("{ghi dở")
    jpl_env["new_worker"]()
    jpl_env["utcnow"] += timedelta(seconds=1)
    again = jpl.get_planet_positions()
    assert jpl_env["calls"] == 16
    assert (good["timestamp_utc"], again["timestamp_utc"]) == (_JPL_THIS_MINUTE, _JPL_NEXT_MINUTE)
    assert again["planets"] == good["planets"]
    assert json.loads(jpl.CACHE_PATH.read_text())["timestamp_utc"] == _JPL_NEXT_MINUTE


@pytest.mark.parametrize(
    "reply",
    [
        {"error": "Horizons đang bảo trì"},
        {"result": "không có khối dữ liệu"},
        {"result": "$$SOE\nchỉ, có, hai\n$$EOE"},
        {"khong": "co result"},
        ["không phải object"],
    ],
)
def test_jpl_error_reply_from_nasa_falls_back_instead_of_raising(jpl_env, monkeypatch, reply):
    monkeypatch.setattr(jpl, "urlopen", lambda _url, timeout=None: _Resp(reply))
    now = jpl.get_planet_positions()
    assert now["source"] == "LOCAL_FALLBACK" and now["stale"] is True
    assert not jpl.CACHE_PATH.exists()
    birth = jpl.get_planet_positions(datetime(1988, 6, 5, 16, 30, tzinfo=timezone.utc))
    assert birth["source"] == "LOCAL_FALLBACK" and birth["timestamp_utc"] == "1988-06-05T16:30:00Z"


@pytest.mark.parametrize("bad", ["nan", "inf", "-inf"])
def test_jpl_non_finite_coordinate_from_nasa_is_never_served(jpl_env, monkeypatch, bad):
    """NaN/vô cực không ghi được ra JSON hợp lệ: lọt ra endpoint là lỗi 500, lọt vào tệp đệm là
    tệp hỏng cho mọi worker."""
    row = _JPL_ROW.replace(" 0.1,", f" {bad},")
    assert row != _JPL_ROW
    monkeypatch.setattr(jpl, "urlopen", lambda _url, timeout=None: _Resp({"result": row}))
    result = jpl.get_planet_positions()
    assert result["source"] == "LOCAL_FALLBACK" and result["stale"] is True
    assert not jpl.CACHE_PATH.exists()
    json.dumps(result, allow_nan=False)               # trả ra được dưới dạng JSON chuẩn


def test_jpl_concurrent_requests_in_one_worker_make_a_single_round(jpl_env, monkeypatch):
    calls = []

    def slow_urlopen(_url, timeout=None):
        calls.append(1)
        time.sleep(0.01)
        return _Resp({"result": _JPL_ROW})

    monkeypatch.setattr(jpl, "urlopen", slow_urlopen)
    results = _run_in_threads(8, jpl.get_planet_positions)
    assert len(calls) == 8                            # đúng 1 lượt 8 hành tinh cho cả 8 luồng
    assert all(r == results[0] for r in results)


def test_jpl_cache_hit_hands_out_a_copy(jpl_env):
    jpl.get_planet_positions()                        # lượt đi lấy
    hit = jpl.get_planet_positions()                  # lượt trúng bộ nhớ
    hit["planets"][0]["x_au"] = -999
    hit["planets"].pop()
    again = jpl.get_planet_positions()
    assert len(again["planets"]) == 8 and again["planets"][0]["x_au"] == 1.0


def test_jpl_cache_is_written_through_a_private_temp_file_then_renamed(jpl_env, monkeypatch):
    renames = []
    real_replace = os.replace

    def spy(src, dst):
        renames.append((str(src), str(dst)))
        real_replace(src, dst)

    monkeypatch.setattr(jpl.os, "replace", spy)
    jpl.get_planet_positions()
    (src, dst), = renames
    assert dst == str(jpl.CACHE_PATH)
    assert src != dst
    assert str(os.getpid()) in os.path.basename(src)
    assert str(threading.get_ident()) in os.path.basename(src)


@pytest.mark.parametrize("content", ["[1, 2, 3]", '"chuỗi"', "null", ""])
def test_jpl_cache_file_that_is_not_an_object_never_crashes(jpl_env, content):
    jpl.CACHE_PATH.parent.mkdir(parents=True)
    jpl.CACHE_PATH.write_text(content)
    assert jpl.get_planet_positions()["source"] == "NASA/JPL Horizons"

    jpl.CACHE_PATH.write_text(content)
    jpl_env["new_worker"]()
    jpl_env["clock"].now += jpl._NOW_TTL_S + 1
    jpl_env["down"] = True
    assert jpl.get_planet_positions()["source"] == "LOCAL_FALLBACK"


def test_jpl_shared_file_from_the_future_is_not_trusted(jpl_env):
    jpl.get_planet_positions()
    cached = json.loads(jpl.CACHE_PATH.read_text())
    ahead = (jpl_env["utcnow"] + timedelta(hours=1)).replace(second=0, microsecond=0)
    cached["timestamp_utc"] = ahead.isoformat().replace("+00:00", "Z")
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl_env["new_worker"]()
    jpl.get_planet_positions()
    assert jpl_env["calls"] == 16


def test_jpl_shared_file_is_reused_only_for_its_remaining_lifetime(jpl_env):
    jpl.get_planet_positions()
    cached = json.loads(jpl.CACHE_PATH.read_text())
    nearly_expired = (jpl_env["utcnow"] - timedelta(seconds=jpl._NOW_TTL_S - 60)).replace(microsecond=0)
    cached["timestamp_utc"] = nearly_expired.isoformat().replace("+00:00", "Z")
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl_env["new_worker"]()
    jpl.get_planet_positions()
    assert jpl_env["calls"] == 8                      # còn hạn → dùng tệp

    jpl.CACHE_PATH.unlink()
    jpl_env["clock"].now += 180                       # quá phần hạn còn lại (dưới 2 phút)
    jpl.get_planet_positions()
    assert jpl_env["calls"] == 16


_DAMAGED_FILE = {
    "mốc thời gian không đọc được": lambda c: c.update(timestamp_utc="không phải ngày giờ"),
    "mốc thời gian thiếu múi giờ": lambda c: c.update(timestamp_utc=c["timestamp_utc"].rstrip("Z")),
    "không có mốc thời gian": lambda c: c.pop("timestamp_utc"),
    "danh sách hành tinh rỗng": lambda c: c.update(planets=[]),
    "không có danh sách hành tinh": lambda c: c.pop("planets"),
    "hành tinh không phải danh sách": lambda c: c.update(planets="tám hành tinh"),
    "thiếu một hành tinh": lambda c: c["planets"].pop(),
    "thừa một hành tinh": lambda c: c["planets"].append(dict(c["planets"][0])),
    "sai thứ tự hành tinh": lambda c: c["planets"].reverse(),
    "một hành tinh không phải object": lambda c: c["planets"].__setitem__(3, "Sao Hỏa"),
    "thiếu toạ độ": lambda c: c["planets"][2].pop("x_au"),
    "thiếu kinh độ hoàng đạo": lambda c: c["planets"][2].pop("ecliptic_longitude_deg"),
    "toạ độ là chuỗi": lambda c: c["planets"][2].update(y_au="1.0"),
    "toạ độ là true/false": lambda c: c["planets"][2].update(y_au=True),
    "toạ độ là NaN": lambda c: c["planets"][2].update(z_au=float("nan")),
    "toạ độ vô cực": lambda c: c["planets"][2].update(distance_au=float("inf")),
    "toạ độ là số nguyên khổng lồ": lambda c: c["planets"][2].update(vx_au_per_day=10 ** 400),
}


@pytest.mark.parametrize("damage", _DAMAGED_FILE.values(), ids=_DAMAGED_FILE.keys())
def test_jpl_outage_never_serves_a_damaged_last_good_file(jpl_env, damage):
    jpl.get_planet_positions()
    cached = json.loads(jpl.CACHE_PATH.read_text())
    damage(cached)
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl_env["new_worker"]()
    jpl_env["down"] = True
    result = jpl.get_planet_positions()
    assert result["source"] == "LOCAL_FALLBACK" and result["stale"] is True
    assert len(result["planets"]) == 8
    json.dumps(result, allow_nan=False)


@pytest.mark.parametrize("damage", _DAMAGED_FILE.values(), ids=_DAMAGED_FILE.keys())
def test_jpl_fresh_but_damaged_shared_file_is_refetched_not_served(jpl_env, damage):
    """Tệp còn "mới" nhưng hỏng: worker tự hỏi NASA chứ không phát tệp hỏng dưới nhãn số thật."""
    good = jpl.get_planet_positions()
    cached = json.loads(jpl.CACHE_PATH.read_text())
    damage(cached)
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl_env["new_worker"]()
    result = jpl.get_planet_positions()
    assert jpl_env["calls"] == 16
    assert result == good
    assert json.loads(jpl.CACHE_PATH.read_text())["planets"] == good["planets"]   # tệp hỏng được ghi đè


@pytest.mark.parametrize(
    "days_old, expected_source",
    [(29, "NASA/JPL Horizons"), (31, "LOCAL_FALLBACK"), (-29, "NASA/JPL Horizons"), (-31, "LOCAL_FALLBACK")],
    ids=["29 ngày trước", "31 ngày trước", "29 ngày tới", "31 ngày tới"],
)
def test_jpl_outage_serves_last_good_only_within_thirty_days(jpl_env, days_old, expected_source):
    jpl.get_planet_positions()
    cached = json.loads(jpl.CACHE_PATH.read_text())
    old = (jpl_env["utcnow"] - timedelta(days=days_old)).replace(second=0, microsecond=0)
    cached["timestamp_utc"] = old.isoformat().replace("+00:00", "Z")
    jpl.CACHE_PATH.write_text(json.dumps(cached))
    jpl_env["new_worker"]()
    jpl_env["down"] = True
    result = jpl.get_planet_positions()
    assert result["source"] == expected_source and result["stale"] is True


def test_jpl_round_stops_exactly_at_the_deadline(jpl_env, monkeypatch):
    timeouts = []

    def steady_urlopen(_url, timeout=None):
        timeouts.append(timeout)
        jpl_env["clock"].now += 5.0                   # 5 lời gọi × 5 giây = đúng 25 giây
        return _Resp({"result": _JPL_ROW})

    monkeypatch.setattr(jpl, "urlopen", steady_urlopen)
    assert jpl.get_planet_positions()["source"] == "LOCAL_FALLBACK"
    assert timeouts == [10.0, 10.0, 10.0, 10.0, 5.0]  # hết hạn là dừng: không có lời gọi thứ 6 với timeout 0


# ═════════════════════════ Chỗ nối API ↔ collector ═════════════════════════
# 66 test phía trên chỉ gọi hàm của collector. Các test này đi qua đúng endpoint mà trang dùng,
# để việc đổi tên khoá, đổi chữ ký hàm hay đổi endpoint sang `async def` không lọt qua cổng.

@pytest.fixture()
def api(noaa_env, jpl_env):
    from fastapi.testclient import TestClient

    from api.main import app

    return TestClient(app)


def test_api_universe_now_carries_the_real_kp_reading(api, noaa_env):
    body = api.get("/api/universe-now").json()
    weather = body["space_weather"]
    assert weather["kp_index"] == 3.33
    assert weather["source"] == "NOAA_SWPC" and weather["stale"] is False
    assert weather["observed_at"] == "2026-12-04T03:00:00"
    assert noaa_env["calls"] == 1


def test_api_universe_now_survives_a_noaa_outage_and_says_so(api, noaa_env):
    noaa_env["down"] = True
    response = api.get("/api/universe-now")
    assert response.status_code == 200
    weather = response.json()["space_weather"]
    assert weather["source"] == "NOAA_SWPC_FALLBACK" and weather["stale"] is True


def test_api_universe_now_does_not_store_a_snapshot_unless_asked(api, monkeypatch):
    """Trước 2026-12-04 mỗi lượt xem trang ghi ~14 KB vào một bảng không ai đọc."""
    import api.main as main

    stored = []
    monkeypatch.setattr(main, "store_json", lambda table, *a, **kw: stored.append(table))

    monkeypatch.delenv("YI_STORE_UNIVERSE_SNAPSHOT", raising=False)
    assert api.get("/api/universe-now").status_code == 200
    assert "universe_snapshot" not in stored

    monkeypatch.setenv("YI_STORE_UNIVERSE_SNAPSHOT", "1")
    assert api.get("/api/universe-now").status_code == 200
    assert stored.count("universe_snapshot") == 1


def test_api_planet_positions_returns_the_eight_planets(api, jpl_env):
    response = api.get("/api/planet-positions")
    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "NASA/JPL Horizons" and body["stale"] is False
    assert [p["name_vi"] for p in body["planets"]] == [p["name_vi"] for p in jpl.PLANETS]
    assert body["timestamp_utc"] == _JPL_THIS_MINUTE  # endpoint đi qua đúng "bây giờ" của collector
    assert "cached_at" not in body
    api.get("/api/planet-positions")
    assert jpl_env["calls"] == 8                      # lượt thứ hai dùng bộ nhớ


def test_api_compare_basic_asks_nasa_for_the_birth_moment(api, monkeypatch):
    urls = []

    def recording_urlopen(url, timeout=None):
        urls.append(url)
        return _Resp({"result": _JPL_ROW})

    monkeypatch.setattr(jpl, "urlopen", recording_urlopen)
    response = api.post(
        "/api/compare-basic",
        json={"birth_datetime_local": "1988-06-05T23:30:00", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert response.status_code == 200, response.text
    starts = {parse_qs(urlsplit(url).query)["START_TIME"][0] for url in urls}
    assert starts == {"'1988-Jun-05 16:30'"}          # 23:30 giờ Việt Nam = 16:30 UTC
    assert len(urls) == 1 and parse_qs(urlsplit(urls[0]).query)["COMMAND"] == ["399"]
    assert "NASA/JPL Horizons" in response.json()["report_markdown"]
    assert not jpl.CACHE_PATH.exists()                # ngày sinh không được ghi vào tệp đệm "bây giờ"


def _earth_check(body: dict) -> dict:
    return next(check for check in body["checks"] if check["id"] == "earth_position")


def test_api_compare_basic_counts_the_earth_vector_only_when_nasa_answered(api, jpl_env):
    body = api.post("/api/compare-basic", json={"birth_datetime_local": "1988-06-05T23:30:00"}).json()
    assert _earth_check(body)["status"] == "matched"
    assert body["confidence"] == 1.0
    assert "- Nguồn thiên văn: NASA/JPL Horizons" in body["report_markdown"]


def test_api_compare_basic_does_not_call_an_approximation_a_match(api, jpl_env):
    """NASA lỗi → vị trí xấp xỉ cục bộ (Trái Đất lệch tới 13°, hành tinh khác lệch 67–157°):
    không được ghi "matched" và không được cộng điểm tin cậy."""
    jpl_env["down"] = True
    response = api.post("/api/compare-basic", json={"birth_datetime_local": "1988-06-05T23:30:00"})
    assert response.status_code == 200
    body = response.json()
    earth = _earth_check(body)
    assert earth["status"] == "unknown"
    assert "NASA" in earth["detail"] and "AU" not in earth["detail"]     # không in toạ độ xấp xỉ như số đo
    assert body["confidence"] == 0.75
    assert "- Nguồn thiên văn: LOCAL_FALLBACK" in body["report_markdown"]
    assert "- [Chưa rõ] Vector Trái Đất" in body["report_markdown"]


def test_api_universe_now_labels_a_reading_measured_long_ago(api, noaa_env):
    noaa_env["utcnow"] = _NOAA_LATEST_ROW_TIME + timedelta(days=3)
    weather = api.get("/api/universe-now").json()["space_weather"]
    assert weather["stale"] is True and weather["source"] == "NOAA_SWPC" and weather["kp_index"] == 3.33


@pytest.mark.parametrize("path", ["/api/universe-now", "/api/planet-positions", "/api/compare-basic", "/api/personal-profile"])
def test_api_endpoints_using_the_collectors_are_not_async(path):
    """Collector gọi mạng ĐỒNG BỘ (urlopen): trong `async def` nó khoá cứng vòng lặp sự kiện
    của cả worker, tới 25 giây mỗi lượt NASA chậm. Endpoint thường thì chạy trong nhóm luồng."""
    from api.main import app

    endpoints = [route.endpoint for route in app.routes if getattr(route, "path", None) == path]
    assert endpoints, f"không còn endpoint {path}"
    assert not any(inspect.iscoroutinefunction(endpoint) for endpoint in endpoints)
