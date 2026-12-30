# -*- coding: utf-8 -*-
"""Đợt 7 — Đo nền khoa học cho Tương hợp Thần Số (9^8 chính xác), Tương hợp Bát Tự
(20.000 cặp nam–nữ vs cùng giới, 2 seed độc lập) & bảng 10 ngày Tết Đinh Mùi 2027.

Xuất kết quả tái lập 100% ra `docs/nghien-cuu-bat-tu/so-lieu-dot-7.json`.
Zero-PII, 0 LLM.
"""
from __future__ import annotations

import json
import random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from engine.bat_tu import analyze_compatibility, cast_bat_tu
from engine.phong_thuy.tet_xuat_hanh import evaluate_tet_day
from engine.than_so.compatibility import _exact_base_rate_summary

_ROOT = Path(__file__).resolve().parents[2]
_OUT = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-7.json"


def _sample_bat_tu_compat(*, seed: int, same_gender: bool, pool_size: int = 1500, n_pairs: int = 20000) -> dict:
    rng = random.Random(seed)
    start = date(1950, 1, 1)
    span = (date(2009, 12, 31) - start).days

    def _chart(gender: str) -> dict:
        d = start + timedelta(days=rng.randint(0, span))
        return cast_bat_tu(
            birth_datetime_local=f"{d.isoformat()}T{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}",
            timezone="Asia/Ho_Chi_Minh",
            gender=gender,
        )

    if same_gender:
        pool_a = [_chart("nam") for _ in range(pool_size)]
        pool_b = pool_a
        rel = "partner"
    else:
        pool_a = [_chart("nam") for _ in range(pool_size)]
        pool_b = [_chart("nữ") for _ in range(pool_size)]
        rel = "spouse"

    labels: Counter[str] = Counter()
    total_score = 0
    min_score = 999
    max_score = -999
    for _ in range(n_pairs):
        res = analyze_compatibility(rng.choice(pool_a), rng.choice(pool_b), rel)
        ov = res["overall"]
        labels[ov["label"]] += 1
        sc = int(ov["score"])
        total_score += sc
        min_score = min(min_score, sc)
        max_score = max(max_score, sc)

    order = ("rất thuận", "thuận", "trung bình", "thử thách")
    return {
        "seed": seed,
        "pool_size_per_side": pool_size,
        "n_pairs": n_pairs,
        "min_score": min_score,
        "max_score": max_score,
        "mean_score": round(total_score / n_pairs, 4),
        "labels_pct": {k: round(labels[k] / n_pairs * 100.0, 2) for k in order},
        "labels_count": {k: labels[k] for k in order},
    }


def _scan_tet_2027_ten_days() -> list[dict]:
    rows: list[dict] = []
    for offset in range(10):
        iso = (date(2027, 2, 6) + timedelta(days=offset)).isoformat()
        ev = evaluate_tet_day(iso, purpose="khai_truong")
        hac = ev["directions"]["hac_than"]
        rows.append(
            {
                "date": ev["date"],
                "lunar": ev["lunar"]["label"],
                "day_can_chi": ev["can_chi"]["day"],
                "truc": ev["truc"]["ten"],
                "hoang_hac": ev["hoang_hac"]["ten"],
                "is_hoang_dao": bool(ev["hoang_hac"]["is_hoang_dao"]),
                "label_vi": ev["label_vi"],
                "flags_ky": list(ev["flags_ky"]),
                "hy_than": ev["directions"]["hy_than"],
                "tai_than": ev["directions"]["tai_than"],
                "hac_than": "Trên trời" if hac["in_heaven"] else hac["direction_vi"],
                "n_auspicious_hours": len(ev["auspicious_hours"]),
            }
        )
    return rows


def run_all() -> dict:
    ts_exact = _exact_base_rate_summary()
    payload = {
        "wave": "dot-7",
        "than_so_exact_9_pow_8": {
            "total_combinations": ts_exact["total_combinations"],
            "min_pct": ts_exact["min_pct"],
            "max_pct": ts_exact["max_pct"],
            "mean_pct": round(ts_exact["mean_pct"], 4),
            "high_pct": round(ts_exact["high_pct"], 2),
            "medium_pct": round(ts_exact["medium_pct"], 2),
            "low_pct": round(ts_exact["low_pct"], 2),
        },
        "bat_tu_compat_1950_2009": {
            "nam_nu_seed_2027": _sample_bat_tu_compat(seed=2027, same_gender=False),
            "nam_nu_seed_42": _sample_bat_tu_compat(seed=42, same_gender=False),
            "cung_gioi_seed_2027": _sample_bat_tu_compat(seed=2027, same_gender=True),
            "cung_gioi_seed_42": _sample_bat_tu_compat(seed=42, same_gender=True),
        },
        "tet_dinh_mui_2027_khai_truong_10_days": _scan_tet_2027_ten_days(),
    }
    _OUT.parent.mkdir(parents=True, exist_ok=True)
    _OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    data = run_all()
    print(f"Wrote {_OUT} ({_OUT.stat().st_size} B)")
    print("TS 9^8:", data["than_so_exact_9_pow_8"])
    print("BT nam-nu 2027:", data["bat_tu_compat_1950_2009"]["nam_nu_seed_2027"]["labels_pct"])
    print("BT cung-gioi 2027:", data["bat_tu_compat_1950_2009"]["cung_gioi_seed_2027"]["labels_pct"])
    print("Tet 2027 days:", len(data["tet_dinh_mui_2027_khai_truong_10_days"]))
