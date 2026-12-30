# -*- coding: utf-8 -*-
"""Đợt 8 — Độ nhạy giờ Dạ Tý (`early_zi` vs `late_zi`) lên tương hợp Bát Tự
& quét trọn 30 ngày tháng Giêng Tết Đinh Mùi 2027.

Xuất số liệu tái lập 100% ra `docs/nghien-cuu-bat-tu/so-lieu-dot-8.json`.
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

_ROOT = Path(__file__).resolve().parents[2]
_OUT = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-8.json"


def _measure_da_ty_sensitivity(*, seed: int, pool_size: int = 1000, n_pairs: int = 10000) -> dict:
    rng = random.Random(seed)
    start = date(1950, 1, 1)
    span = (date(2009, 12, 31) - start).days

    early_a: list[dict] = []
    late_a: list[dict] = []
    day_changed = 0
    dt_changed = 0
    for _ in range(pool_size):
        d = start + timedelta(days=rng.randint(0, span))
        minute = rng.randint(0, 59)
        iso = f"{d.isoformat()}T23:{minute:02d}"
        ce = cast_bat_tu(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender="nam", day_pillar_convention="early_zi")
        cl = cast_bat_tu(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender="nam", day_pillar_convention="late_zi")
        early_a.append(ce)
        late_a.append(cl)
        dp_e = (ce["tu_tru"]["pillars"]["day"]["stem"], ce["tu_tru"]["pillars"]["day"]["branch"])
        dp_l = (cl["tu_tru"]["pillars"]["day"]["stem"], cl["tu_tru"]["pillars"]["day"]["branch"])
        if dp_e != dp_l:
            day_changed += 1
        if ce.get("dung_than", {}).get("dung_than_element") != cl.get("dung_than", {}).get("dung_than_element"):
            dt_changed += 1

    partners_b: list[dict] = []
    for _ in range(pool_size):
        d = start + timedelta(days=rng.randint(0, span))
        iso = f"{d.isoformat()}T{rng.randint(0, 22):02d}:{rng.randint(0, 59):02d}"
        partners_b.append(cast_bat_tu(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender="nữ"))

    label_flip = 0
    big_flip = 0  # nhảy >= 2 bậc nhãn (vd: rất thuận <-> trung bình hoặc thuận <-> thử thách)
    rank = {"thử thách": 0, "trung bình": 1, "thuận": 2, "rất thuận": 3}
    abs_deltas = 0
    max_delta = 0
    flip_pairs: Counter[str] = Counter()

    for _ in range(n_pairs):
        ia = rng.randrange(pool_size)
        ib = rng.randrange(pool_size)
        re_ = analyze_compatibility(early_a[ia], partners_b[ib], "spouse")["overall"]
        rl_ = analyze_compatibility(late_a[ia], partners_b[ib], "spouse")["overall"]
        le, ll = re_["label"], rl_["label"]
        if le != ll:
            label_flip += 1
            flip_pairs[f"{le} <-> {ll}"] += 1
            if abs(rank[le] - rank[ll]) >= 2:
                big_flip += 1
        dlt = abs(int(re_["score"]) - int(rl_["score"]))
        abs_deltas += dlt
        if dlt > max_delta:
            max_delta = dlt

    return {
        "seed": seed,
        "pool_size_per_side": pool_size,
        "n_pairs": n_pairs,
        "day_pillar_changed_pct": round(day_changed / pool_size * 100.0, 2),
        "dung_than_changed_pct": round(dt_changed / pool_size * 100.0, 2),
        "compat_label_flip_pct": round(label_flip / n_pairs * 100.0, 2),
        "compat_big_flip_2_steps_pct": round(big_flip / n_pairs * 100.0, 2),
        "mean_abs_score_delta": round(abs_deltas / n_pairs, 3),
        "max_abs_score_delta": max_delta,
        "top_flip_transitions": flip_pairs.most_common(5),
    }


def _scan_full_lunar_month_1_2027() -> dict:
    days: list[dict] = []
    hoang_dao = 0
    flagged = 0
    hac_in_heaven = 0
    hac_overlap_tai = 0
    hac_overlap_hy = 0
    for offset in range(30):
        iso = (date(2027, 2, 6) + timedelta(days=offset)).isoformat()
        ev = evaluate_tet_day(iso, purpose="khai_truong")
        if ev["lunar"]["label"].endswith("/01"):
            pass
        is_hd = bool(ev["hoang_hac"]["is_hoang_dao"])
        if is_hd:
            hoang_dao += 1
        if ev["flags_ky"]:
            flagged += 1
        hac = ev["directions"]["hac_than"]
        if hac["in_heaven"]:
            hac_in_heaven += 1
        else:
            if hac["direction_vi"] == ev["directions"]["tai_than"]:
                hac_overlap_tai += 1
            if hac["direction_vi"] == ev["directions"]["hy_than"]:
                hac_overlap_hy += 1
        days.append(
            {
                "date": ev["date"],
                "lunar": ev["lunar"]["label"],
                "day_can_chi": ev["can_chi"]["day"],
                "is_hoang_dao": is_hd,
                "flags_ky": list(ev["flags_ky"]),
                "label_vi": ev["label_vi"],
                "hac_than": "Trên trời" if hac["in_heaven"] else hac["direction_vi"],
            }
        )
    return {
        "n_days": len(days),
        "hoang_dao_count": hoang_dao,
        "hoang_dao_pct": round(hoang_dao / len(days) * 100.0, 2),
        "flagged_ky_count": flagged,
        "flagged_ky_pct": round(flagged / len(days) * 100.0, 2),
        "hac_in_heaven_days": hac_in_heaven,
        "hac_overlap_tai_days": hac_overlap_tai,
        "hac_overlap_hy_days": hac_overlap_hy,
        "first_day": days[0],
        "ram_thang_gieng": days[14],
        "last_day": days[-1],
    }


def run_all() -> dict:
    payload = {
        "wave": "dot-8",
        "da_ty_sensitivity_23h_1950_2009": {
            "seed_2027": _measure_da_ty_sensitivity(seed=2027),
            "seed_42": _measure_da_ty_sensitivity(seed=42),
        },
        "lunar_month_1_2027_summary": _scan_full_lunar_month_1_2027(),
    }
    _OUT.parent.mkdir(parents=True, exist_ok=True)
    _OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


if __name__ == "__main__":
    data = run_all()
    print(f"Wrote {_OUT} ({_OUT.stat().st_size} B)")
    print("Da Ty 2027:", data["da_ty_sensitivity_23h_1950_2009"]["seed_2027"])
    print("Month 1 2027:", {k: v for k, v in data["lunar_month_1_2027_summary"].items() if not isinstance(v, dict)})
