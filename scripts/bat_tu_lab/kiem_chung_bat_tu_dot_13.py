#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đợt 13 (Viện Bát Tự Thực Chứng) — Toàn cảnh năm âm lịch Đinh Mùi 2027 (354 ngày) & 3.600 cặp xông đất.

TN32: Quét đủ 354 ngày năm âm lịch Đinh Mùi 2027 (2027-02-06..2028-01-25) qua bộ lịch pháp:
      độ dài từng tháng (đủ 30 / thiếu 29, có nhuận không), tỷ lệ Hoàng/Hắc Đạo,
      tỷ lệ cờ kỵ dân gian (Tam Nương, Nguyệt Kỵ, Nguyệt Phá, Dương Công...), và số ngày Hoàng Đạo sạch cờ từng tháng.
TN33: Đối xứng chính xác 60×60 = 3.600 cặp Hoa Giáp xông đất năm 2027 (audit_xong_dat_base_rates + 12 Địa chi).

Hoàn toàn tất định, 0 dữ liệu cá nhân, 0 mô hình ngôn ngữ trả phí.
Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/bat_tu_lab/kiem_chung_bat_tu_dot_13.py
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

from core.lunar_calendar import solar_to_lunar
from engine.phong_thuy.trach_nhat import BRANCHES, analyze_trach_nhat_day
from engine.phong_thuy.xong_dat import (
    audit_xong_dat_base_rates,
    evaluate_xong_dat_pair,
    jiazi_info,
    year_to_jiazi_index,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-13.json"


def _pct(hits: int, n: int) -> float:
    return round(hits * 100.0 / n, 2)


def _measure_tn32_full_lunar_year_2027() -> dict:
    d = date(2027, 2, 6)
    months: dict[int, dict] = {}
    hoang_dao_total = 0
    flagged_any_total = 0
    clean_hd_total = 0
    clean_hd_score_pos = 0
    flag_counts: Counter[str] = Counter()
    truc_counts: Counter[str] = Counter()
    total_days = 0
    leap_months = 0

    while True:
        ld = solar_to_lunar(d.day, d.month, d.year)
        if ld.year != 2027:
            next_tet = d.isoformat()
            break
        if ld.is_leap:
            leap_months += 1
        info = analyze_trach_nhat_day(d.isoformat())
        total_days += 1
        m = ld.month
        if m not in months:
            months[m] = {
                "month": m,
                "start_date": d.isoformat(),
                "end_date": d.isoformat(),
                "n_days": 0,
                "hoang_dao": 0,
                "flagged_any": 0,
                "clean_hoang_dao": 0,
                "best_clean_day": None,
                "best_clean_score": -999,
            }
        mb = months[m]
        mb["end_date"] = d.isoformat()
        mb["n_days"] += 1

        is_hd = bool(info["hoang_hac"]["is_hoang_dao"])
        flags = info["flags_ky"] or []
        truc_counts[info["truc"]["ten"]] += 1
        if is_hd:
            hoang_dao_total += 1
            mb["hoang_dao"] += 1
        if flags:
            flagged_any_total += 1
            mb["flagged_any"] += 1
            for f in flags:
                flag_counts[f] += 1
        if is_hd and not flags:
            clean_hd_total += 1
            mb["clean_hoang_dao"] += 1
            sc = int(info["summary_score"])
            if sc > 0:
                clean_hd_score_pos += 1
            if sc > mb["best_clean_score"]:
                mb["best_clean_score"] = sc
                mb["best_clean_day"] = d.isoformat()

        d += timedelta(days=1)

    months_list = []
    for m in sorted(months):
        mb = months[m]
        months_list.append({
            "month": mb["month"],
            "kind": "đủ" if mb["n_days"] == 30 else "thiếu",
            "n_days": mb["n_days"],
            "start_date": mb["start_date"],
            "end_date": mb["end_date"],
            "hoang_dao": mb["hoang_dao"],
            "flagged_any": mb["flagged_any"],
            "clean_hoang_dao": mb["clean_hoang_dao"],
            "best_clean_day": mb["best_clean_day"],
            "best_clean_score": mb["best_clean_score"],
        })

    return {
        "lunar_year": 2027,
        "can_chi": "Đinh Mùi",
        "start_date": "2027-02-06",
        "end_date": (d - timedelta(days=1)).isoformat(),
        "next_tet_2028": next_tet,
        "n_days": total_days,
        "n_leap_months": leap_months,
        "n_months_30": sum(1 for x in months_list if x["n_days"] == 30),
        "n_months_29": sum(1 for x in months_list if x["n_days"] == 29),
        "hoang_dao_total": hoang_dao_total,
        "hoang_dao_pct": _pct(hoang_dao_total, total_days),
        "flagged_any_total": flagged_any_total,
        "flagged_any_pct": _pct(flagged_any_total, total_days),
        "clean_hoang_dao_total": clean_hd_total,
        "clean_hoang_dao_pct": _pct(clean_hd_total, total_days),
        "clean_hoang_dao_score_pos": clean_hd_score_pos,
        "flag_counts": dict(flag_counts.most_common()),
        "truc_counts": dict(sorted(truc_counts.items())),
        "months": months_list,
    }


def _measure_tn33_xong_dat_3600() -> dict:
    base = audit_xong_dat_base_rates(target_year=2027)
    # Đo độ đối xứng điểm trung bình & số khách sạch xung theo 12 Địa chi gia chủ (mỗi chi 5 năm trong 60 Hoa Giáp)
    by_branch: dict[str, dict] = {}
    for br in BRANCHES:
        host_years = [1964 + i for i in range(60) if jiazi_info(year_to_jiazi_index(1964 + i))["branch"] == br]
        scores: list[int] = []
        no_clash = 0
        high_band = 0
        for hy in host_years:
            for gy in range(1964, 2024):
                res = evaluate_xong_dat_pair(hy, gy, target_year=2027)
                scores.append(int(res["total_score"]))
                if not res["has_clash"]:
                    no_clash += 1
                if int(res["total_score"]) >= 5:
                    high_band += 1
        n_pairs = len(scores)
        by_branch[br] = {
            "n_pairs": n_pairs,
            "no_clash_count": no_clash,
            "no_clash_pct": _pct(no_clash, n_pairs),
            "score_ge5_count": high_band,
            "score_ge5_pct": _pct(high_band, n_pairs),
            "mean_score": round(sum(scores) / n_pairs, 3),
        }

    means = [v["mean_score"] for v in by_branch.values()]
    no_clash_pcts = [v["no_clash_pct"] for v in by_branch.values()]
    return {
        "audit_base_rates": {
            "target_year": base["target_year"],
            "target_can_chi": base["target_can_chi"],
            "total_pairs": base["total_pairs"],
            "no_clash": base["no_clash"],
            "bands": base["bands"],
        },
        "branch_mean_score_min": min(means),
        "branch_mean_score_max": max(means),
        "branch_no_clash_pct_min": min(no_clash_pcts),
        "branch_no_clash_pct_max": max(no_clash_pcts),
        "by_host_branch": by_branch,
    }


def run_dot_13() -> dict:
    return {
        "dot": 13,
        "scope": "Toàn cảnh năm âm lịch Đinh Mùi 2027 (354 ngày) & đối xứng 3.600 cặp Hoa Giáp xông đất",
        "zero_pii": True,
        "zero_llm": True,
        "tn32_lunar_year_2027": _measure_tn32_full_lunar_year_2027(),
        "tn33_xong_dat_3600": _measure_tn33_xong_dat_3600(),
    }


def main() -> int:
    data = run_dot_13()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    t32 = data["tn32_lunar_year_2027"]
    t33 = data["tn33_xong_dat_3600"]
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size} B)")
    print("TN32:", t32["n_days"], "du=", t32["n_months_30"], "thieu=", t32["n_months_29"], "leap=", t32["n_leap_months"], "HD=", t32["hoang_dao_total"], t32["hoang_dao_pct"], "FLAG=", t32["flagged_any_total"], t32["flagged_any_pct"], "CLEAN_HD=", t32["clean_hoang_dao_total"], t32["clean_hoang_dao_pct"])
    print("TN32_FLAGS:", json.dumps(t32["flag_counts"], ensure_ascii=False))
    print("TN33:", json.dumps(t33["audit_base_rates"], ensure_ascii=False))
    print("TN33_RANGE: mean=", t33["branch_mean_score_min"], "..", t33["branch_mean_score_max"], "no_clash%=", t33["branch_no_clash_pct_min"], "..", t33["branch_no_clash_pct_max"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
