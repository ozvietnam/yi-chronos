from __future__ import annotations

import json
import math
import os
import threading
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import urlopen

NOAA_KP_URL = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json"
CACHE_PATH = Path("data/cache/noaa_kp.json")

# Kp là chỉ số 3 giờ/lần → hỏi NOAA mỗi lượt xem trang là thừa (trước 2026-12-04: mỗi lượt
# /api/universe-now và /api/personal-profile là 1 lời gọi ra ngoài, tới 2,5 giây nếu NOAA chậm).
_KP_TTL_S = 300       # kết quả tốt: dùng lại 5 phút
_FAIL_TTL_S = 60      # NOAA đang lỗi: 1 phút sau mới thử lại
_LAST_GOOD_MAX_AGE_S = 24 * 3600   # NOAA lỗi kéo dài: số thật cũ quá 1 ngày không còn là "hiện tại"
# Kp ra 3 giờ/lần. Dòng mới nhất mà đo từ hơn 12 giờ trước nghĩa là bảng của NOAA đang đứng yên
# (NOAA vẫn trả HTTP 200) — vẫn là số của NOAA nhưng phải gắn nhãn cũ, không hiện như số hiện tại.
_OBSERVED_MAX_AGE_S = 12 * 3600
# Mốc đo của một dòng là giờ BẮT ĐẦU khung 3 giờ, nên dòng thật không bao giờ nằm ở tương lai. Cho
# lệch tối đa một khung (đồng hồ máy chủ chậm); dòng vượt quá mức đó là dòng hỏng của nguồn, bỏ qua —
# không thì nó thắng mọi dòng thật ("mới nhất") và còn được coi là số vừa đo (tuổi âm = "chưa cũ").
_FUTURE_TOLERANCE_S = 3 * 3600
_kp_memo: tuple[float, dict[str, object]] | None = None   # (hạn theo đồng hồ đơn điệu, kết quả) — riêng từng worker
_kp_lock = threading.Lock()
_monotonic = time.monotonic   # gọi qua tên riêng để test tua đồng hồ mà không đụng `time` của cả tiến trình


def _utcnow() -> datetime:
    """Giờ UTC hiện tại, không kèm múi giờ — cùng dạng với mốc đo trong bảng của NOAA."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _read_cache() -> dict[str, object] | None:
    try:
        cached = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return cached if isinstance(cached, dict) else None


def _write_cache(payload: dict[str, object]) -> None:
    """Ghi qua tệp tạm rồi đổi tên — worker khác không bao giờ đọc phải tệp ghi dở."""
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = CACHE_PATH.with_name(f"{CACHE_PATH.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    os.replace(tmp, CACHE_PATH)


def _valid_kp(value: object) -> float | None:
    """Kp hợp lệ là số hữu hạn trong thang 0–9; NaN, vô cực, số âm, số ngoài thang → None."""
    if isinstance(value, bool):
        return None
    try:
        kp = float(value)
    except (TypeError, ValueError, OverflowError):   # OverflowError: số nguyên quá lớn để đổi sang số thực
        return None
    return kp if math.isfinite(kp) and 0.0 <= kp <= 9.0 else None


def _observed_time(value: object) -> datetime | None:
    """Mốc đo của một dòng (giờ UTC, không kèm múi giờ) — chỉ dùng để chọn dòng MỚI NHẤT."""
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        if parsed.tzinfo is not None:
            # mốc sát năm 1 hoặc năm 9999 kèm múi giờ: đổi sang UTC ném OverflowError
            parsed = parsed.astimezone(timezone.utc).replace(tzinfo=None)
    except (ValueError, OverflowError):
        return None
    return parsed


def _parse_latest(rows: object) -> tuple[float, str]:
    """(Kp, thời điểm đo) của dòng hợp lệ MỚI NHẤT trong bảng.

    NOAA đã đổi dạng dữ liệu: nay mỗi dòng là một object `{"time_tag": ..., "Kp": ...}`;
    trước là mảng `[time_tag, Kp, ...]` với dòng đầu là tiêu đề. Bản code cũ chỉ đọc dạng mảng
    nên với dạng mới luôn rơi về tệp đệm, hoặc về số dự phòng 2.0 khi chưa có tệp đệm — máy
    chủ thật chưa từng có tệp đệm nên luôn hiện 2.0 (phát hiện 2026-12-04).

    Chọn theo mốc đo chứ không tin thứ tự dòng (bảng xếp ngược vẫn ra đúng số mới nhất), và bỏ
    qua dòng không đọc được: dòng tiêu đề, khung 3 giờ đang đo chưa có số, số ngoài thang 0–9,
    dòng mang mốc ở tương lai (quá _FUTURE_TOLERANCE_S so với đồng hồ máy chủ).
    """
    if not isinstance(rows, list) or not rows:
        raise ValueError("bảng Kp của NOAA rỗng hoặc sai dạng")
    newest_allowed = _utcnow() + timedelta(seconds=_FUTURE_TOLERANCE_S)
    best: tuple[datetime, int, float, str] | None = None
    for index, row in enumerate(rows):
        if isinstance(row, dict):
            raw_time, raw_kp = row.get("time_tag"), row.get("Kp")
        elif isinstance(row, (list, tuple)) and len(row) >= 2:
            raw_time, raw_kp = row[0], row[1]
        else:
            continue
        kp, observed = _valid_kp(raw_kp), _observed_time(raw_time)
        if kp is None or observed is None or observed > newest_allowed:
            continue
        if best is None or (observed, index) > best[:2]:
            best = (observed, index, kp, str(raw_time))
    if best is None:
        raise ValueError("không dòng nào trong bảng Kp của NOAA đọc được")
    return best[2], best[3]


def _age_seconds(cached: dict[str, object]) -> float | None:
    """Tuổi của tệp đệm (giây) theo mốc `fetched_at` của nó; mốc thiếu hoặc hỏng → None.

    Tệp đệm là dữ liệu đọc từ đĩa nên không được tin: số nguyên khổng lồ làm `float()` ném
    OverflowError (trước đây thành lỗi 500 kéo dài tới khi có người xoá tệp), còn NaN thì lọt
    qua mọi phép so sánh (số từ nhiều năm trước vẫn được coi là "chưa quá 1 ngày").
    """
    try:
        fetched_at = float(cached.get("fetched_at"))
    except (TypeError, ValueError, OverflowError):
        return None
    return time.time() - fetched_at if math.isfinite(fetched_at) else None


def _last_good() -> dict[str, object] | None:
    """Số thật lần gần nhất (gắn nhãn cũ) để dùng tạm khi NOAA lỗi — nếu chưa quá 1 ngày."""
    cached = _read_cache()
    if not cached or _valid_kp(cached.get("kp_index")) is None:
        return None
    age = _age_seconds(cached)
    if age is None or abs(age) > _LAST_GOOD_MAX_AGE_S:
        return None
    cached["stale"] = True
    return cached


def _fetch_current_kp(timeout: float) -> dict[str, object]:
    try:
        with urlopen(NOAA_KP_URL, timeout=timeout) as response:
            rows = json.loads(response.read().decode("utf-8"))
        kp_index, observed_at = _parse_latest(rows)
    except Exception:
        # Bắt rộng có chủ ý: Kp chỉ là một ô phụ trên trang, không lỗi nào của nguồn ngoài (mạng,
        # NOAA ngắt giữa chừng, JSON lồng quá sâu, dạng dữ liệu lạ…) được phép thành lỗi 500.
        return _last_good() or {
            "kp_index": 2.0,
            "observed_at": None,
            "source": "NOAA_SWPC_FALLBACK",
            "stale": True,
            "fetched_at": int(time.time()),
        }
    measured = _observed_time(observed_at)
    payload: dict[str, object] = {
        "kp_index": kp_index,
        "observed_at": observed_at,
        "source": "NOAA_SWPC",
        "stale": measured is not None and (_utcnow() - measured).total_seconds() > _OBSERVED_MAX_AGE_S,
        "fetched_at": int(time.time()),
    }
    try:
        _write_cache(payload)
    except (OSError, ValueError):
        pass   # không ghi được tệp đệm thì vẫn trả kết quả; worker khác tự lấy
    return payload


def _shared_cache() -> tuple[dict[str, object], float] | None:
    """Kết quả tốt do worker khác vừa lấy (tệp dùng chung) + số giây còn hạn."""
    cached = _read_cache()
    if not cached or cached.get("stale") is not False or _valid_kp(cached.get("kp_index")) is None:
        return None
    age = _age_seconds(cached)
    if age is None or not 0 <= age < _KP_TTL_S:
        return None
    return cached, _KP_TTL_S - age


def get_current_kp(timeout: float = 2.5) -> dict[str, object]:
    global _kp_memo
    memo = _kp_memo
    if memo is not None and _monotonic() < memo[0]:
        return dict(memo[1])
    with _kp_lock:   # nhiều request cùng lúc trong 1 worker: chỉ 1 cái đi lấy
        memo = _kp_memo
        if memo is not None and _monotonic() < memo[0]:
            return dict(memo[1])
        shared = _shared_cache()
        if shared is not None:
            payload, ttl = shared
        else:
            payload = _fetch_current_kp(timeout)
            ttl = _FAIL_TTL_S if payload.get("stale") else _KP_TTL_S
        _kp_memo = (_monotonic() + ttl, payload)
        return dict(payload)
