from __future__ import annotations

import copy
import json
import math
import os
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

PLANETS = [
    {"id": "199", "name_vi": "Sao Thủy", "fallback_au": 0.39, "period_days": 88},
    {"id": "299", "name_vi": "Sao Kim", "fallback_au": 0.72, "period_days": 225},
    {"id": "399", "name_vi": "Trái Đất", "fallback_au": 1.0, "period_days": 365},
    {"id": "499", "name_vi": "Sao Hỏa", "fallback_au": 1.52, "period_days": 687},
    {"id": "599", "name_vi": "Sao Mộc", "fallback_au": 5.2, "period_days": 4333},
    {"id": "699", "name_vi": "Sao Thổ", "fallback_au": 9.58, "period_days": 10759},
    {"id": "799", "name_vi": "Sao Thiên Vương", "fallback_au": 19.2, "period_days": 30687},
    {"id": "899", "name_vi": "Sao Hải Vương", "fallback_au": 30.05, "period_days": 60190},
]

CACHE_PATH = Path("data/cache/jpl_planets.json")
HORIZONS_URL = "https://ssd.jpl.nasa.gov/api/horizons.api"


def _query_planet(planet_id: str, timestamp: datetime, timeout: float = 10.0) -> dict[str, float | str]:
    start = timestamp.strftime("'%Y-%b-%d %H:%M'")
    stop = (timestamp + timedelta(days=1)).strftime("'%Y-%b-%d %H:%M'")
    params = {
        "format": "json",
        "COMMAND": planet_id,
        "OBJ_DATA": "NO",
        "MAKE_EPHEM": "YES",
        "EPHEM_TYPE": "VECTORS",
        "CENTER": "500@10",
        "START_TIME": start,
        "STOP_TIME": stop,
        "STEP_SIZE": "'1 d'",
        "REF_PLANE": "ECLIPTIC",
        "REF_SYSTEM": "J2000",
        "OUT_UNITS": "AU-D",
        "VEC_TABLE": "2",
        "CSV_FORMAT": "YES",
        "VEC_LABELS": "YES",
    }
    with urlopen(f"{HORIZONS_URL}?{urlencode(params)}", timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if "error" in payload:
        raise RuntimeError(str(payload["error"]))
    result = payload["result"]
    rows = result.split("$$SOE", 1)[1].split("$$EOE", 1)[0].strip().splitlines()
    columns = [part.strip() for part in rows[0].split(",")]
    x, y, z = (float(columns[index]) for index in (2, 3, 4))
    vx, vy, vz = (float(columns[index]) for index in (5, 6, 7))
    if not all(math.isfinite(value) for value in (x, y, z, vx, vy, vz)):
        raise ValueError("NASA trả toạ độ không phải số hữu hạn")   # NaN/vô cực không ghi được ra JSON hợp lệ
    distance = math.sqrt(x * x + y * y + z * z)
    longitude = (math.degrees(math.atan2(y, x)) + 360) % 360
    latitude = math.degrees(math.atan2(z, math.sqrt(x * x + y * y)))
    return {
        "x_au": x,
        "y_au": y,
        "z_au": z,
        "vx_au_per_day": vx,
        "vy_au_per_day": vy,
        "vz_au_per_day": vz,
        "distance_au": distance,
        "ecliptic_longitude_deg": longitude,
        "ecliptic_latitude_deg": latitude,
    }


def _fallback_positions(timestamp: datetime) -> dict[str, object]:
    days = timestamp.timestamp() / 86400
    planets = []
    for index, spec in enumerate(PLANETS):
        angle = (days / spec["period_days"] + index * 0.137) * math.tau
        distance = spec["fallback_au"]
        planets.append(
            {
                **spec,
                "x_au": math.cos(angle) * distance,
                "y_au": math.sin(angle) * distance,
                "z_au": math.sin(angle * 0.37) * distance * 0.03,
                "vx_au_per_day": 0,
                "vy_au_per_day": 0,
                "vz_au_per_day": 0,
                "distance_au": distance,
                "ecliptic_longitude_deg": (math.degrees(angle) + 360) % 360,
                "ecliptic_latitude_deg": math.sin(angle * 0.37) * 1.7,
            }
        )
    return {
        "timestamp_utc": timestamp.replace(second=0, microsecond=0).isoformat().replace("+00:00", "Z"),
        "source": "LOCAL_FALLBACK",
        "reference_frame": "heliocentric ecliptic J2000 approximation",
        "stale": True,
        "planets": planets,
    }


# ── Bộ nhớ đệm cho lời gọi "bây giờ" ─────────────────────────────────────────
# Trước 2026-12-04 MỖI lượt gọi /api/planet-positions là 8 lời gọi nối tiếp sang NASA
# (đo trên máy chủ thật: 5,2–5,7 giây/lượt), trong khi 10 phút Sao Thủy mới đi ~0,03°.
_NOW_TTL_S = 600      # kết quả tốt: dùng lại 10 phút
_FAIL_TTL_S = 60      # NASA đang lỗi: 1 phút sau mới thử lại, không dội thêm
# Hạn MỀM cho cả lượt 8 lời gọi (bình thường ~5,5 s): quá hạn thì KHÔNG bắt đầu lời gọi mới, và
# lời gọi đang chạy chỉ được chờ phần hạn còn lại. Đây là hạn chờ của socket chứ không phải hạn
# cứng theo đồng hồ — NASA nhỏ giọt từng gói vẫn có thể kéo một lời gọi dài hơn. Trước đây mỗi lời
# gọi được chờ riêng 10 s → tệ nhất 80 s giữ luồng.
_ROUND_DEADLINE_S = 25.0
_now_memo: tuple[float, dict[str, object]] | None = None   # (hạn theo đồng hồ đơn điệu, kết quả) — riêng từng worker
_now_lock = threading.Lock()
_monotonic = time.monotonic   # gọi qua tên riêng để test tua đồng hồ mà không đụng `time` của cả tiến trình


def _utcnow() -> datetime:
    """Giờ UTC hiện tại — cũng gọi qua tên riêng, để test ghim được "bây giờ".

    Mốc `timestamp_utc` của kết quả và tuổi của tệp dùng chung đều tính từ đây. Khi test để hàm này
    đọc đồng hồ thật, hai lượt lấy số liền nhau mang hai mốc khác nhau mỗi khi đồng hồ vừa sang
    phút mới giữa hai lượt — test so hai lượt đó đỏ ngẫu nhiên (đã làm đỏ cổng kiểm tra 2026-12-04).
    """
    return datetime.now(timezone.utc)

# Giới hạn đã biết (chấp nhận ở mức tải hiện nay): mỗi worker tự làm mới khi tệp dùng chung hết
# hạn — nếu nhiều worker cùng nhận request trong ~5 giây đó thì mỗi worker gọi NASA một lượt; và
# trong lúc một luồng đang lấy số, các request khác của cùng worker chờ chứ không dùng tạm số cũ.


def _minute(timestamp: datetime) -> datetime:
    return timestamp.astimezone(timezone.utc).replace(second=0, microsecond=0)


def _write_cache(result: dict[str, object]) -> None:
    """Ghi qua tệp tạm rồi đổi tên — worker khác không bao giờ đọc phải tệp ghi dở."""
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = CACHE_PATH.with_name(f"{CACHE_PATH.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(
        json.dumps({**result, "cached_at": int(time.time())}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    os.replace(tmp, CACHE_PATH)


def _read_cache() -> dict[str, object] | None:
    try:
        cached = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return cached if isinstance(cached, dict) else None


_VECTOR_KEYS = (
    "x_au", "y_au", "z_au", "vx_au_per_day", "vy_au_per_day", "vz_au_per_day",
    "distance_au", "ecliptic_longitude_deg", "ecliptic_latitude_deg",
)


def _finite_number(value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:   # số nguyên khổng lồ trong tệp JSON
        return False


def _has_all_planets(cached: dict[str, object]) -> bool:
    """Tệp đệm là dữ liệu đọc từ đĩa: chỉ dùng khi đủ 8 hành tinh đúng thứ tự, mọi số đều hữu hạn.

    Thiếu kiểm tra này thì một tệp hỏng (rỗng danh sách, thiếu toạ độ) vẫn được phát ra như số
    thật của NASA trong suốt 10 phút nó còn "mới".
    """
    planets = cached.get("planets")
    if not isinstance(planets, list) or len(planets) != len(PLANETS):
        return False
    return all(
        isinstance(planet, dict)
        and planet.get("id") == spec["id"]
        and all(_finite_number(planet.get(key)) for key in _VECTOR_KEYS)
        for planet, spec in zip(planets, PLANETS)
    )


def _shared_now_cache(now: datetime) -> tuple[dict[str, object], float] | None:
    """Kết quả "bây giờ" do worker khác vừa lấy (tệp dùng chung) + số giây còn hạn.

    Chỉ tin khi là số liệu thật của NASA, chưa cũ, và MỐC THỜI GIAN CỦA CHÍNH NÓ nằm trong
    hạn — không dựa vào `cached_at`, vì tệp do bản code cũ ghi có thể chứa vị trí của một
    ngày sinh (xem ghi chú ở `get_planet_positions`).
    """
    cached = _read_cache()
    if not cached or cached.get("stale") is not False or cached.get("source") != "NASA/JPL Horizons":
        return None
    if not _has_all_planets(cached):
        return None
    try:
        own_time = datetime.fromisoformat(str(cached["timestamp_utc"]).replace("Z", "+00:00"))
        age = (now - own_time).total_seconds()
    except (KeyError, ValueError, TypeError):
        return None
    if not 0 <= age < _NOW_TTL_S:
        return None
    cached.pop("cached_at", None)
    return cached, _NOW_TTL_S - age


def _query_all(timestamp: datetime) -> dict[str, object]:
    deadline = _monotonic() + _ROUND_DEADLINE_S
    planets = []
    for spec in PLANETS:
        remaining = deadline - _monotonic()
        if remaining <= 0:
            raise TimeoutError("NASA trả lời quá chậm — bỏ cả lượt, dùng số dự phòng")
        vector = _query_planet(spec["id"], timestamp, timeout=min(10.0, remaining))
        planets.append({**spec, **vector})
    return {
        "timestamp_utc": timestamp.isoformat().replace("+00:00", "Z"),
        "source": "NASA/JPL Horizons",
        "reference_frame": "heliocentric ecliptic J2000, geometric vectors, AU-D",
        "stale": False,
        "planets": planets,
    }


_STALE_MAX_AGE_S = 30 * 86400   # số thật cũ quá 30 ngày thì thà dùng xấp xỉ cục bộ


def _last_good_now(now: datetime) -> dict[str, object] | None:
    """Số thật lần gần nhất (gắn nhãn cũ) để dùng tạm khi NASA lỗi — nếu còn đủ gần "bây giờ".

    Chặn theo mốc thời gian của chính dữ liệu: tệp do bản code trước 2026-12-04 ghi có thể là
    bầu trời của một ngày sinh cách đây hàng chục năm.
    """
    cached = _read_cache()
    if not cached or not _has_all_planets(cached):
        return None
    try:
        own_time = datetime.fromisoformat(str(cached["timestamp_utc"]).replace("Z", "+00:00"))
        if abs((now - own_time).total_seconds()) > _STALE_MAX_AGE_S:
            return None
    except (KeyError, ValueError, TypeError):
        return None
    cached.pop("cached_at", None)
    cached["stale"] = True
    return cached


def _fetch_now(now: datetime) -> dict[str, object]:
    try:
        result = _query_all(now)
    except Exception:
        return _last_good_now(now) or _fallback_positions(now)
    try:
        _write_cache(result)
    except (OSError, ValueError):
        pass   # không ghi được tệp đệm thì vẫn trả kết quả; worker khác tự lấy
    return result


def get_earth_position(timestamp: datetime) -> dict[str, object]:
    """Lấy riêng vector Trái Đất (COMMAND=399) cho `/api/compare-basic` (1 lời gọi NASA thay vì 8)."""
    moment = _minute(timestamp)
    earth_spec = next(spec for spec in PLANETS if spec["id"] == "399")
    try:
        vector = _query_planet(earth_spec["id"], moment, timeout=min(10.0, _ROUND_DEADLINE_S))
        return {
            "timestamp_utc": moment.isoformat().replace("+00:00", "Z"),
            "source": "NASA/JPL Horizons",
            "reference_frame": "heliocentric ecliptic J2000, geometric vectors, AU-D",
            "stale": False,
            "planets": [{**earth_spec, **vector}],
        }
    except Exception:
        fallback = _fallback_positions(moment)
        earth_fb = [p for p in fallback["planets"] if p.get("id") == "399"]
        return {**fallback, "planets": earth_fb}


def get_planet_positions(timestamp: datetime | None = None) -> dict[str, object]:
    """Vị trí 8 hành tinh. Không truyền `timestamp` = "bây giờ" (có đệm 10 phút).

    Truyền `timestamp` (vd ngày sinh ở /api/compare-basic) thì hỏi thẳng NASA và KHÔNG đụng
    tới bộ đệm: trước đây lời gọi kiểu này ghi đè tệp đệm bằng vị trí của ngày sinh, nên khi
    NASA lỗi thì "bây giờ" có thể nhận nhầm bầu trời của một ngày khác. NASA lỗi → trả xấp xỉ
    cục bộ đúng theo thời điểm được hỏi (`source: LOCAL_FALLBACK`, `stale: true`).
    """
    global _now_memo
    if timestamp is not None:
        moment = _minute(timestamp)
        try:
            return _query_all(moment)
        except Exception:
            return _fallback_positions(moment)

    memo = _now_memo
    if memo is not None and _monotonic() < memo[0]:
        return copy.deepcopy(memo[1])
    with _now_lock:   # nhiều request cùng lúc trong 1 worker: chỉ 1 cái đi lấy, số còn lại chờ rồi dùng chung
        memo = _now_memo
        if memo is not None and _monotonic() < memo[0]:
            return copy.deepcopy(memo[1])
        now = _minute(_utcnow())
        shared = _shared_now_cache(now)
        if shared is not None:
            result, ttl = shared
        else:
            result = _fetch_now(now)
            ttl = _FAIL_TTL_S if result.get("stale") else _NOW_TTL_S
        _now_memo = (_monotonic() + ttl, result)
        return copy.deepcopy(result)
