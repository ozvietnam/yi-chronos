from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

NOAA_KP_URL = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"
CACHE_PATH = Path("data/cache/noaa_kp.json")

# Kp là chỉ số 3 giờ/lần → hỏi NOAA mỗi lượt xem trang là thừa (trước 2026-12-04: mỗi lượt
# /api/universe-now và /api/personal-profile là 1 lời gọi ra ngoài, tới 2,5 giây nếu NOAA chậm).
_KP_TTL_S = 300       # kết quả tốt: dùng lại 5 phút
_FAIL_TTL_S = 60      # NOAA đang lỗi: 1 phút sau mới thử lại
_kp_memo: tuple[float, dict[str, object]] | None = None   # (hạn theo time.monotonic, kết quả) — riêng từng worker
_kp_lock = threading.Lock()


def _read_cache() -> dict[str, object] | None:
    try:
        cached = json.loads(CACHE_PATH.read_text())
    except (OSError, ValueError):
        return None
    return cached if isinstance(cached, dict) else None


def _write_cache(payload: dict[str, object]) -> None:
    """Ghi qua tệp tạm rồi đổi tên — worker khác không bao giờ đọc phải tệp ghi dở."""
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = CACHE_PATH.with_name(f"{CACHE_PATH.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(payload, indent=2))
    os.replace(tmp, CACHE_PATH)


def _parse_latest(rows: object) -> tuple[float, str]:
    """(Kp, thời điểm đo) của dòng mới nhất.

    NOAA đã đổi dạng dữ liệu: nay mỗi dòng là một object `{"time_tag": ..., "Kp": ...}`;
    trước là mảng `[time_tag, Kp, ...]` với dòng đầu là tiêu đề. Bản code cũ chỉ đọc dạng
    mảng nên với dạng mới luôn rơi xuống giá trị dự phòng 2.0 (phát hiện 2026-12-04).
    """
    if not isinstance(rows, list) or not rows:
        raise ValueError("bảng Kp của NOAA rỗng hoặc sai dạng")
    for row in reversed(rows[-8:]):   # dòng cuối có thể chưa có số (khung 3 giờ đang đo) → lùi dần
        try:
            if isinstance(row, dict):
                return float(row["Kp"]), str(row["time_tag"])
            return float(row[1]), str(row[0])
        except (KeyError, IndexError, TypeError, ValueError):
            continue
    raise ValueError("không dòng nào trong bảng Kp của NOAA đọc được")


def _fetch_current_kp(timeout: float) -> dict[str, object]:
    try:
        with urlopen(NOAA_KP_URL, timeout=timeout) as response:
            rows = json.loads(response.read().decode("utf-8"))
        kp_index, observed_at = _parse_latest(rows)
    except (OSError, URLError, ValueError, IndexError, KeyError, TypeError):
        cached = _read_cache()
        if cached and "kp_index" in cached:
            cached["stale"] = True
            return cached
        return {
            "kp_index": 2.0,
            "observed_at": None,
            "source": "NOAA_SWPC_FALLBACK",
            "stale": True,
            "fetched_at": int(time.time()),
        }
    payload: dict[str, object] = {
        "kp_index": kp_index,
        "observed_at": observed_at,
        "source": "NOAA_SWPC",
        "stale": False,
        "fetched_at": int(time.time()),
    }
    try:
        _write_cache(payload)
    except OSError:
        pass   # không ghi được tệp đệm thì vẫn trả kết quả; worker khác tự lấy
    return payload


def _shared_cache() -> tuple[dict[str, object], float] | None:
    """Kết quả tốt do worker khác vừa lấy (tệp dùng chung) + số giây còn hạn."""
    cached = _read_cache()
    if not cached or cached.get("stale") is not False or "kp_index" not in cached:
        return None
    try:
        age = time.time() - float(cached["fetched_at"])
    except (KeyError, ValueError, TypeError):
        return None
    if not 0 <= age < _KP_TTL_S:
        return None
    return cached, _KP_TTL_S - age


def get_current_kp(timeout: float = 2.5) -> dict[str, object]:
    global _kp_memo
    memo = _kp_memo
    if memo is not None and time.monotonic() < memo[0]:
        return dict(memo[1])
    with _kp_lock:   # nhiều request cùng lúc trong 1 worker: chỉ 1 cái đi lấy
        memo = _kp_memo
        if memo is not None and time.monotonic() < memo[0]:
            return dict(memo[1])
        shared = _shared_cache()
        if shared is not None:
            payload, ttl = shared
        else:
            payload = _fetch_current_kp(timeout)
            ttl = _FAIL_TTL_S if payload.get("stale") else _KP_TTL_S
        _kp_memo = (time.monotonic() + ttl, payload)
        return dict(payload)
