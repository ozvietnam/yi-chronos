"""Kiểm toán 150 Mùng 1 Tết Nguyên Đán (1901–2050) theo Trạch Nhật Hiệp Kỷ (`TN1–TN2`).

Hoàn toàn Zero-PII, 0 LLM, chỉ dùng lịch thiên văn chuẩn và bộ quy tắc Trạch Nhật phạm vi công cộng.
Chạy kiểm không ghi đĩa qua `run_all(write=False)`.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.phong_thuy.tet_xuat_hanh import _find_lunar_new_year_date, evaluate_tet_day
from engine.phong_thuy.trach_nhat import analyze_trach_nhat_day

ROOT = Path(__file__).resolve().parents[2]
OUT_PATH = ROOT / "docs" / "nghien-cuu-tet-2027" / "so-lieu-tet-150y.json"


def _pct(count: int, total: int) -> float:
    return round(count / total * 100.0, 2)


def run_all(*, write: bool = False) -> dict[str, Any]:
    start_year, end_year = 1901, 2050
    total = end_year - start_year + 1
    hd_count = 0
    ky_count = 0
    clean_hd_count = 0
    hd_and_ky_count = 0
    hac_heaven_count = 0
    hac_overlap_count = 0

    flag_counts: Counter[str] = Counter()
    truc_counts: Counter[str] = Counter()
    label_counts: Counter[str] = Counter()
    hoang_hac_counts: Counter[str] = Counter()
    flagged_years: list[dict[str, Any]] = []
    window_2024_2035: list[dict[str, Any]] = []

    cur_streak = 0
    cur_start: int | None = None
    best_len = 0
    all_clean_streaks: list[dict[str, int]] = []

    for y in range(start_year, end_year + 1):
        iso = _find_lunar_new_year_date(y)
        tn = analyze_trach_nhat_day(iso)
        ev = evaluate_tet_day(iso, purpose="xuat_hanh")
        is_hd = bool(tn["hoang_hac"]["is_hoang_dao"])
        fks = list(tn["flags_ky"])
        ht = ev["directions"]["hac_than"]
        has_overlap = bool(ev["directions"].get("hac_than_overlap_note_vi"))

        if is_hd:
            hd_count += 1
        if fks:
            ky_count += 1
            for f in fks:
                flag_counts[f] += 1
            flagged_years.append(
                {
                    "year": y,
                    "solar_date": iso,
                    "day_pillar": tn["can_chi"]["day"],
                    "solar_month_branch": tn["tiet_khi"]["month_branch"],
                    "truc": tn["truc"]["ten"],
                    "hoang_hac": tn["hoang_hac"]["ten"],
                    "flags_ky": fks,
                }
            )
        if is_hd and fks:
            hd_and_ky_count += 1
        if is_hd and not fks:
            clean_hd_count += 1
            if cur_streak == 0:
                cur_start = y
            cur_streak += 1
            if cur_streak > best_len:
                best_len = cur_streak
            if y == end_year:
                all_clean_streaks.append(
                    {"length": cur_streak, "start_year": cur_start, "end_year": y}
                )
        else:
            if cur_streak > 0 and cur_start is not None:
                all_clean_streaks.append(
                    {"length": cur_streak, "start_year": cur_start, "end_year": y - 1}
                )
            cur_streak = 0
            cur_start = None

        if ht.get("in_heaven"):
            hac_heaven_count += 1
        if has_overlap:
            hac_overlap_count += 1

        truc_counts[tn["truc"]["ten"]] += 1
        hoang_hac_counts[tn["hoang_hac"]["ten"]] += 1
        label_counts[ev["label_vi"]] += 1

        if 2024 <= y <= 2035:
            window_2024_2035.append(
                {
                    "year": y,
                    "solar_date": iso,
                    "day_pillar": tn["can_chi"]["day"],
                    "truc": tn["truc"]["ten"],
                    "hoang_hac": tn["hoang_hac"]["ten"],
                    "is_hoang_dao": is_hd,
                    "flags_ky": fks,
                    "hy_than": ev["directions"]["hy_than"],
                    "tai_than": ev["directions"]["tai_than"],
                    "hac_in_heaven": bool(ht.get("in_heaven")),
                    "hac_overlap": has_overlap,
                    "label_vi": ev["label_vi"],
                }
            )

    tied_longest = [s for s in all_clean_streaks if s["length"] == best_len]
    best_streak = tied_longest[0]

    payload = {
        "dot": 171,
        "experiments": ["TET150"],
        "zero_pii": True,
        "zero_llm": True,
        "years": [start_year, end_year],
        "total_tet_days": total,
        "summary": {
            "hoang_dao": {"count": hd_count, "pct": _pct(hd_count, total)},
            "flagged_ky": {"count": ky_count, "pct": _pct(ky_count, total)},
            "clean_hoang_dao": {"count": clean_hd_count, "pct": _pct(clean_hd_count, total)},
            "hoang_dao_and_ky": hd_and_ky_count,
            "hac_in_heaven": {"count": hac_heaven_count, "pct": _pct(hac_heaven_count, total)},
            "hac_overlap_hy_tai": {"count": hac_overlap_count, "pct": _pct(hac_overlap_count, total)},
            "longest_clean_hd_streak": best_streak,
            "tied_longest_clean_hd_streaks": tied_longest,
        },
        "comparison_vs_baseline": {
            "normal_year_2027_flagged_pct": 37.57,
            "normal_151y_clean_hd_pct": 30.98,
            "tet_ky_reduction_factor": round(37.57 / _pct(ky_count, total), 2),
            "tet_clean_hd_ratio": round(_pct(clean_hd_count, total) / 30.98, 2),
        },
        "flag_counts": dict(flag_counts),
        "truc_distribution": dict(truc_counts.most_common()),
        "hoang_hac_distribution": dict(hoang_hac_counts.most_common()),
        "label_distribution": dict(label_counts),
        "flagged_years": flagged_years,
        "window_2024_2035": window_2024_2035,
    }
    if write:
        OUT_PATH.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    return payload


if __name__ == "__main__":
    out = run_all(write=True)
    print("SUMMARY:", out["summary"])
    print("COMPARE:", out["comparison_vs_baseline"])
    print("FLAGS:", out["flag_counts"])
