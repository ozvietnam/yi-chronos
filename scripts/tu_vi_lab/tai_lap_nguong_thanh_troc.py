"""Tái lập tất định ngưỡng nền Phổ Thanh–Trọc Tử Vi (`0-LLM`, Zero-PII).

Sinh mẫu ngẫu nhiên có hạt giống cố định trên giai đoạn 1950–2020 để kiểm chứng
`_BASELINE_MEAN = 0.59`, `_P25 = 0.49`, `_P75 = 0.70` trong `engine/tu_vi/holistic_verifier.py`.
"""
from __future__ import annotations

import json
import random
import statistics
from datetime import date, timedelta

from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth

START_DATE = date(1950, 1, 1)
END_DATE = date(2020, 12, 31)
TOTAL_DAYS = (END_DATE - START_DATE).days


def compute_population_baseline(*, n: int = 1000, seed: int = 2027) -> dict:
    """Chạy `verify_holistic_tu_vi_from_birth` trên `n` ngày giờ sinh giả ngẫu nhiên tất định."""
    if n < 50:
        raise ValueError("Cần tối thiểu n >= 50 để ước lượng tứ phân vị ổn định.")
    rng = random.Random(seed)
    ratios: list[float] = []
    counter_n = 0
    vcd_n = 0
    tuan_triet_n = 0

    for _ in range(n):
        d = START_DATE + timedelta(days=rng.randint(0, TOTAL_DAYS))
        hh = rng.randint(0, 23)
        mm = rng.randint(0, 59)
        gender = "nam" if rng.random() < 0.5 else "nữ"
        out = verify_holistic_tu_vi_from_birth(
            birth_datetime_local=f"{d.isoformat()}T{hh:02d}:{mm:02d}",
            gender=gender,
        )
        tt = out["thanh_troc"]
        ratios.append(float(tt["thanh_ratio"]))
        if tt["has_counterbalance"]:
            counter_n += 1
        if tt["vo_chinh_dieu_menh"]:
            vcd_n += 1
        if tt["has_tuan_triet_menh"]:
            tuan_triet_n += 1

    ratios_sorted = sorted(ratios)
    q = statistics.quantiles(ratios_sorted, n=4, method="inclusive")
    return {
        "n": n,
        "seed": seed,
        "range": f"{START_DATE.isoformat()}..{END_DATE.isoformat()}",
        "longitude_assumption": "default_none_for_cast_105.85E_display (birth_longitude=None keeps civil clock after gio_chuan for cast_la_so_from_birth; 105.85E is used for gio_mat_troi_that display only)",
        "mean_thanh_ratio": round(statistics.mean(ratios_sorted), 4),
        "sd_thanh_ratio": round(statistics.stdev(ratios_sorted), 4),
        "p25": round(q[0], 4),
        "p50": round(q[1], 4),
        "p75": round(q[2], 4),
        "counterbalance_pct": round(counter_n / n * 100, 1),
        "vo_chinh_dieu_menh_pct": round(vcd_n / n * 100, 1),
        "tuan_triet_menh_pct": round(tuan_triet_n / n * 100, 1),
    }


if __name__ == "__main__":
    print(json.dumps(compute_population_baseline(), ensure_ascii=False, indent=2))
