# -*- coding: utf-8 -*-
"""Đợt 9 — Bất đồng hai phái Kỳ Môn (`chabu` Sách Bổ vs `zhirun` Đặt Nhuận)
lên hướng tốt nhất & Ma trận `60` tuổi chủ × `10` ngày đầu Tết Đinh Mùi 2027.

Xuất số liệu tái lập 100% ra `docs/nghien-cuu-bat-tu/so-lieu-dot-9.json`.
Zero-PII, 0 LLM.
"""
from __future__ import annotations

import json
import random
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

from engine.ky_mon import cast
from engine.ky_mon.tasks import analyze_for_task
from engine.phong_thuy.tet_xuat_hanh import evaluate_tet_day

_ROOT = Path(__file__).resolve().parents[2]
_OUT = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-9.json"


def _top_cung(state: dict, task: str) -> str | None:
    res = analyze_for_task(state, task)
    ht = res.get("huong_tot") or []
    return ht[0]["cung"] if ht else None


def _compare_ky_mon_pair(dt: datetime) -> dict:
    a = cast(dt.year, dt.month, dt.day, dt.hour, dt.minute, method="chabu")
    b = cast(dt.year, dt.month, dt.day, dt.hour, dt.minute, method="zhirun")
    cuc_diff = a["bai_cuc"].get("raw_zh") != b["bai_cuc"].get("raw_zh")
    tp_diff = a.get("tri_phu_tri_su") != b.get("tri_phu_tri_su")
    top_di_xa_diff = _top_cung(a, "Đi xa") != _top_cung(b, "Đi xa")
    top_khoi_nghiep_diff = _top_cung(a, "Khởi nghiệp") != _top_cung(b, "Khởi nghiệp")
    return {
        "cuc_diff": cuc_diff,
        "tri_phu_diff": tp_diff,
        "top_di_xa_diff": top_di_xa_diff,
        "top_khoi_nghiep_diff": top_khoi_nghiep_diff,
    }


def _run_ky_mon_experiments() -> dict:
    rng = random.Random(20261231)
    start = date(2020, 1, 1)
    span = (date(2029, 12, 31) - start).days
    n_rand = 1000
    rand_counts = Counter()
    for _ in range(n_rand):
        d = start + timedelta(days=rng.randint(0, span))
        hr = rng.randrange(0, 24, 2)
        res = _compare_ky_mon_pair(datetime(d.year, d.month, d.day, hr, 30))
        for k, v in res.items():
            if v:
                rand_counts[k] += 1

    tet_days = []
    tet_counts = Counter()
    for offset in range(10):
        d = date(2027, 2, 6) + timedelta(days=offset)
        day_diff_cuc = 0
        day_diff_dx = 0
        day_diff_kn = 0
        for hr in range(1, 24, 2):
            res = _compare_ky_mon_pair(datetime(d.year, d.month, d.day, hr, 0))
            for k, v in res.items():
                if v:
                    tet_counts[k] += 1
            if res["cuc_diff"]:
                day_diff_cuc += 1
            if res["top_di_xa_diff"]:
                day_diff_dx += 1
            if res["top_khoi_nghiep_diff"]:
                day_diff_kn += 1
        tet_days.append({
            "date": d.isoformat(),
            "mung": f"Mùng {offset + 1}",
            "n_hours": 12,
            "cuc_diff_count": day_diff_cuc,
            "top_di_xa_diff_count": day_diff_dx,
            "top_khoi_nghiep_diff_count": day_diff_kn,
        })

    def _pct(num: int, den: int) -> float:
        return round(100.0 * num / den, 2)

    return {
        "random_2020_2029": {
            "seed": 20261231,
            "n": n_rand,
            "cuc_diff": rand_counts["cuc_diff"],
            "cuc_diff_pct": _pct(rand_counts["cuc_diff"], n_rand),
            "tri_phu_diff": rand_counts["tri_phu_diff"],
            "tri_phu_diff_pct": _pct(rand_counts["tri_phu_diff"], n_rand),
            "top_di_xa_diff": rand_counts["top_di_xa_diff"],
            "top_di_xa_diff_pct": _pct(rand_counts["top_di_xa_diff"], n_rand),
            "top_khoi_nghiep_diff": rand_counts["top_khoi_nghiep_diff"],
            "top_khoi_nghiep_diff_pct": _pct(rand_counts["top_khoi_nghiep_diff"], n_rand),
        },
        "tet_2027_mung_1_10": {
            "n_hours_total": 120,
            "cuc_diff": tet_counts["cuc_diff"],
            "cuc_diff_pct": _pct(tet_counts["cuc_diff"], 120),
            "tri_phu_diff": tet_counts["tri_phu_diff"],
            "tri_phu_diff_pct": _pct(tet_counts["tri_phu_diff"], 120),
            "top_di_xa_diff": tet_counts["top_di_xa_diff"],
            "top_di_xa_diff_pct": _pct(tet_counts["top_di_xa_diff"], 120),
            "top_khoi_nghiep_diff": tet_counts["top_khoi_nghiep_diff"],
            "top_khoi_nghiep_diff_pct": _pct(tet_counts["top_khoi_nghiep_diff"], 120),
            "days": tet_days,
        },
    }


def _run_tet_60_age_matrix() -> dict:
    years = list(range(1960, 2020))  # đúng 60 năm Hoa Giáp
    purposes = ("xuat_hanh", "khai_truong")
    matrix_summary = {}
    for purpose in purposes:
        days_out = []
        years_with_clean_hd: set[int] = set()
        owner_kinds = Counter()
        tier_totals = Counter()
        for offset in range(10):
            iso = (date(2027, 2, 6) + timedelta(days=offset)).isoformat()
            tiers = Counter()
            no_clash = 0
            clean_hd_no_clash = 0
            sample_ev = None
            for y in years:
                ev = evaluate_tet_day(iso, purpose=purpose, birth_year=y)
                sample_ev = ev
                tiers[ev["tier"]] += 1
                tier_totals[ev["tier"]] += 1
                oc = (ev.get("owner_compatibility") or {}).get("loai", "")
                owner_kinds[oc] += 1
                clashed = oc in {"xung", "ky_xung", "dai_xung"} or ("xung" in oc and "khong" not in oc and "binh" not in oc)
                if not clashed:
                    no_clash += 1
                    if ev["hoang_hac"]["is_hoang_dao"] and not ev["flags_ky"]:
                        clean_hd_no_clash += 1
                        years_with_clean_hd.add(y)
            days_out.append({
                "date": iso,
                "mung": f"Mùng {offset + 1}",
                "can_chi_day": sample_ev["can_chi"]["day"],
                "hoang_dao": bool(sample_ev["hoang_hac"]["is_hoang_dao"]),
                "hoang_hac_name": sample_ev["hoang_hac"]["ten"],
                "flags_ky": list(sample_ev["flags_ky"]),
                "tiers": dict(sorted(tiers.items())),
                "no_clash_years": no_clash,
                "clean_hd_no_clash_years": clean_hd_no_clash,
            })
        matrix_summary[purpose] = {
            "n_years": len(years),
            "n_days": 10,
            "n_evals": len(years) * 10,
            "owner_kind_counts": dict(sorted(owner_kinds.items())),
            "tier_totals": dict(sorted(tier_totals.items())),
            "years_with_at_least_1_clean_hd_no_clash": len(years_with_clean_hd),
            "years_with_at_least_1_clean_hd_no_clash_pct": round(100.0 * len(years_with_clean_hd) / len(years), 2),
            "days": days_out,
        }
    return matrix_summary


def main() -> None:
    payload = {
        "dot": 9,
        "scope": "ky_mon_chabu_vs_zhirun_and_tet_2027_60_age_matrix",
        "zero_pii": True,
        "zero_llm": True,
        "ky_mon_divergence": _run_ky_mon_experiments(),
        "tet_2027_60_age_matrix": _run_tet_60_age_matrix(),
    }
    _OUT.parent.mkdir(parents=True, exist_ok=True)
    _OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {_OUT} ({_OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
