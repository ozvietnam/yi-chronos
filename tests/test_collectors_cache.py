"""Bộ đệm cho hai nguồn dữ liệu bên ngoài: NASA/JPL (vị trí hành tinh) và NOAA (chỉ số Kp).

Rà 2026-12-04 trên máy chủ thật: mỗi lượt /api/planet-positions là 8 lời gọi nối tiếp sang
NASA (5,2–5,7 giây), mỗi lượt /api/universe-now là 1 lời gọi sang NOAA; còn bộ đọc Kp thì hỏng
từ khi NOAA đổi dạng dữ liệu (luôn trả giá trị dự phòng 2.0).

Không test nào ở đây gọi mạng thật: `urlopen` của từng module được thay bằng hàm giả, tệp đệm
trỏ vào thư mục tạm.
"""
from __future__ import annotations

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
    """Đồng hồ giả cho time.monotonic — tua thời gian mà không phải chờ."""

    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


# ═════════════════════════════ NASA / JPL ═════════════════════════════

_JPL_ROW = "header\n$$SOE\n2461378.5, A.D. 2026-Dec-04 00:00, 1.0, 2.0, 0.1, 0.01, 0.02, 0.0,\n$$EOE\nfooter"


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
    monkeypatch.setattr(jpl.time, "monotonic", clock)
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
    stale_time = (datetime.now(timezone.utc) - timedelta(seconds=jpl._NOW_TTL_S + 120)).replace(microsecond=0)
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
    old = (datetime.now(timezone.utc) - timedelta(hours=2)).replace(second=0, microsecond=0)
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
    monkeypatch.setattr(noaa.time, "monotonic", clock)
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
