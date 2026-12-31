# -*- coding: utf-8 -*-
"""Đợt 135 — Chuyên khảo 29 (TN65–TN66):
Kiểm toán toàn diện 249 luật của `engine/bat_tu/so_doi_song_ty_le.py` (sinh từ
`scripts/do_ty_le_so_doi_song.py` với N = 3.000 lá/giới và bỏ ngày 29–31):
- TN65: Đếm lại trên N = 10.000 ngày giờ sinh phân bố đều TOÀN BỘ lịch thật
  1930-01-01..2020-12-31 (gồm đủ ngày 29, 30, 31 và năm nhuận) để đo:
  (1) Phân bố rủi ro hiệu ứng chung chung (Barnum) và phân biệt rõ 5 câu `chia_nhom=True`.
  (2) Độ lệch tuyệt đối |Δ|, số luật lệch >= 1,5 / >= 2,0 điểm % và |z| >= 3,0 so với `TY_LE`.
  (3) Sai số tương đối của khoảng tin cậy Wilson 95% trên 15 luật hiếm (< 1%) ở N=3.000 vs N=10.000.
  (4) Các cặp luật trùng điều kiện 100% trên mẫu lớn.
- TN66: Đo chính xác tỷ lệ ngày bị bỏ sót (`day >= 29` trong `1930–2020`) và kiểm tra
  liệu bỏ ngày 29–31 có làm lệch có ý nghĩa bất kỳ luật nào trong 249 câu hay không.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%.
"""
from __future__ import annotations

import json
import math
import random
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from scipy import stats

from engine.bat_tu import cast_bat_tu
from engine.bat_tu.so_doi_song import SO, BoiCanh
from engine.bat_tu.so_doi_song_ty_le import TY_LE, TY_LE_VE

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-29.json"

SEED = 20261231
N_CAL = 10_000
START_DATE = date(1930, 1, 1)
END_DATE = date(2020, 12, 31)
TOTAL_CAL_DAYS = (END_DATE - START_DATE).days + 1


def _wilson_ci_pct(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    p = k / n
    denom = 1.0 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denom
    return round(100.0 * max(0.0, center - half), 2), round(100.0 * min(1.0, center + half), 2)


def _exact_days_29_31() -> dict[str, Any]:
    ge29 = 0
    for i in range(TOTAL_CAL_DAYS):
        if (START_DATE + timedelta(days=i)).day >= 29:
            ge29 += 1
    return {
        "start": START_DATE.isoformat(),
        "end": END_DATE.isoformat(),
        "total_days": TOTAL_CAL_DAYS,
        "days_le_28": TOTAL_CAL_DAYS - ge29,
        "days_ge_29": ge29,
        "omitted_pct": round(100.0 * ge29 / TOTAL_CAL_DAYS, 2),
    }


def _two_prop_z(k1: int, n1: int, k2: int, n2: int) -> float:
    p_pool = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n1 + 1.0 / n2))
    if se == 0.0:
        return 0.0
    return (k1 / n1 - k2 / n2) / se


def run_sample(n_cal: int = N_CAL, seed: int = SEED) -> dict[str, Any]:
    rd = random.Random(seed)
    n_nam_ge29 = 0
    n_nam_le28 = 0
    hits_all: dict[tuple[str, str], int] = defaultdict(int)
    hits_ge29: dict[tuple[str, str], int] = defaultdict(int)
    hits_le28: dict[tuple[str, str], int] = defaultdict(int)
    # Lưu chữ ký bit (dạng int) cho từng luật để phát hiện cặp luật trùng điều kiện 100%
    sigs_nam: dict[str, int] = {l.ma: 0 for l in SO if not l.gioi or l.gioi == "nam"}
    sigs_nu: dict[str, int] = {l.ma: 0 for l in SO if l.gioi == "nữ"}
    # Đếm phân nhánh TY_LE_VE cho các câu chia_nhom=True
    ve_counts: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))

    for idx in range(n_cal):
        d = START_DATE + timedelta(days=rd.randint(0, TOTAL_CAL_DAYS - 1))
        hh = rd.randint(0, 23)
        mm = rd.randint(0, 59)
        is_ge29 = d.day >= 29
        if is_ge29:
            n_nam_ge29 += 1
        else:
            n_nam_le28 += 1
        dt_str = datetime(d.year, d.month, d.day, hh, mm).isoformat(timespec="minutes")
        bit = 1 << idx
        for gioi in ("nam", "nữ"):
            b = BoiCanh(cast_bat_tu(birth_datetime_local=dt_str, gender=gioi))
            for l in SO:
                if l.gioi and l.gioi != gioi:
                    continue
                if l.xet(b):
                    hits_all[(l.ma, gioi)] += 1
                    if is_ge29:
                        hits_ge29[(l.ma, gioi)] += 1
                    else:
                        hits_le28[(l.ma, gioi)] += 1
                    if gioi == "nam" and l.ma in sigs_nam:
                        sigs_nam[l.ma] |= bit
                    elif gioi == "nữ" and l.ma in sigs_nu:
                        sigs_nu[l.ma] |= bit
                    if l.ve:
                        ve_counts[l.ma][gioi][l.ve(b)] += 1

    # Gom so sánh với TY_LE
    rule_diffs: list[dict[str, Any]] = []
    rare_rules: list[dict[str, Any]] = []
    ge29_shifts: list[dict[str, Any]] = []
    ve_ma = {l.ma for l in SO if l.ve}

    for l in SO:
        # Dùng giới "nam" nếu dùng chung cả 2 giới, hoặc giới riêng của luật
        g = l.gioi if l.gioi else "nam"
        old_pct = float(TY_LE[l.ma][g])
        k_new = hits_all[(l.ma, g)]
        new_pct = round(100.0 * k_new / n_cal, 2)
        k_old_est = round(old_pct / 100.0 * 3000)
        z = _two_prop_z(k_new, n_cal, k_old_est, 3000)
        diff = round(new_pct - old_pct, 2)
        entry = {
            "ma": l.ma, "gender_checked": g, "is_grouped_ve": l.ma in ve_ma,
            "old_3000_pct": old_pct, "new_10000_pct": new_pct,
            "diff_pp": diff, "z_score": round(z, 3),
        }
        rule_diffs.append(entry)

        if old_pct < 1.0:
            lo3, hi3 = _wilson_ci_pct(k_old_est, 3000)
            lo10, hi10 = _wilson_ci_pct(k_new, n_cal)
            rare_rules.append({
                "ma": l.ma, "old_3000_pct": old_pct, "old_k_est": k_old_est,
                "ci95_3000": [lo3, hi3], "new_10000_pct": new_pct,
                "new_k": k_new, "ci95_10000": [lo10, hi10],
                "rel_ratio_3000": round(hi3 / lo3, 2) if lo3 > 0 else None,
            })

        # TN66: so ngày 29–31 vs ngày 1–28
        kg = hits_ge29[(l.ma, g)]
        kl = hits_le28[(l.ma, g)]
        _, fp = stats.fisher_exact([[kg, n_nam_ge29 - kg], [kl, n_nam_le28 - kl]])
        ge29_shifts.append({
            "ma": l.ma, "pct_ge29": round(100.0 * kg / n_nam_ge29, 2),
            "pct_le28": round(100.0 * kl / n_nam_le28, 2),
            "diff_pp": round(100.0 * (kg / n_nam_ge29 - kl / n_nam_le28), 2),
            "fisher_p": round(float(fp), 6),
        })

    # Phân nhóm Barnum dựa trên số đo mới N = 10.000 (ghi rõ tách 5 câu chia_nhom)
    non_ve = [r for r in rule_diffs if not r["is_grouped_ve"]]
    buckets = {
        "ge_50": sum(r["new_10000_pct"] >= 50.0 for r in non_ve),
        "30_to_49_9": sum(30.0 <= r["new_10000_pct"] < 50.0 for r in non_ve),
        "10_to_29_9": sum(10.0 <= r["new_10000_pct"] < 30.0 for r in non_ve),
        "1_to_9_9": sum(1.0 <= r["new_10000_pct"] < 10.0 for r in non_ve),
        "lt_1": sum(r["new_10000_pct"] < 1.0 for r in non_ve),
    }

    # Tìm các cặp luật trùng chữ ký bit 100%
    by_sig_nam: dict[int, list[str]] = defaultdict(list)
    for ma, sig in sigs_nam.items():
        by_sig_nam[sig].append(ma)
    dup_groups_nam = [sorted(v) for v in by_sig_nam.values() if len(v) > 1]

    by_sig_nu: dict[int, list[str]] = defaultdict(list)
    for ma, sig in sigs_nu.items():
        by_sig_nu[sig].append(ma)
    dup_groups_nu = [sorted(v) for v in by_sig_nu.values() if len(v) > 1]

    # Top 10 lệch lớn nhất |Δ|
    top_diffs = sorted(rule_diffs, key=lambda x: abs(x["diff_pp"]), reverse=True)[:10]
    top_ge29 = sorted(ge29_shifts, key=lambda x: x["fisher_p"])[:10]
    alpha_bonf_249 = 0.05 / len(SO)
    n_ge29_bonf = sum(1 for x in ge29_shifts if x["fisher_p"] < alpha_bonf_249)
    n_ge29_raw05 = sum(1 for x in ge29_shifts if x["fisher_p"] < 0.05)

    # Kiểm tra phân bố lệch chuẩn hóa giữa TY_LE (N=3.000) và mẫu toàn lịch (N=10.000)
    n_diff_ge_1_5 = sum(1 for r in rule_diffs if abs(r["diff_pp"]) >= 1.5)
    n_diff_ge_2_0 = sum(1 for r in rule_diffs if abs(r["diff_pp"]) >= 2.0)
    n_z_ge_3 = sum(1 for r in rule_diffs if abs(r["z_score"]) >= 3.0)
    n_z_ge_2 = sum(1 for r in rule_diffs if abs(r["z_score"]) >= 2.0)
    max_abs_diff = max(abs(r["diff_pp"]) for r in rule_diffs)
    max_abs_z = max(abs(r["z_score"]) for r in rule_diffs)

    # Xác nhận kiểm tra lệch giới tính giữa nam & nữ trên các luật không phân giới
    gender_diffs = []
    for l in SO:
        if not l.gioi:
            pn = round(100.0 * hits_all[(l.ma, "nam")] / n_cal, 2)
            pf = round(100.0 * hits_all[(l.ma, "nữ")] / n_cal, 2)
            if pn != pf:
                gender_diffs.append({"ma": l.ma, "nam_pct": pn, "nu_pct": pf})

    # Kiểm tra TY_LE_VE chi tiết cho 5 câu chia nhóm
    ve_summary = {}
    for ma in sorted(ve_ma):
        g = "nam" if "nam" in TY_LE_VE[ma] else "nữ"
        ve_summary[ma] = {
            "old_3000": TY_LE_VE[ma][g],
            "new_10000": {k: round(100.0 * v / n_cal, 2) for k, v in sorted(ve_counts[ma][g].items())},
        }

    return {
        "n_cal": n_cal,
        "seed": seed,
        "n_rules_total": len(SO),
        "n_grouped_ve_rules": len(ve_ma),
        "n_non_ve_rules": len(non_ve),
        "n_sample_ge29": n_nam_ge29,
        "n_sample_le28": n_nam_le28,
        "tn65_calibration_audit": {
            "barnum_buckets_non_ve": buckets,
            "top_10_highest_non_ve": sorted(non_ve, key=lambda x: x["new_10000_pct"], reverse=True)[:10],
            "n_diff_ge_1_5_pp": n_diff_ge_1_5,
            "n_diff_ge_2_0_pp": n_diff_ge_2_0,
            "n_abs_z_ge_2": n_z_ge_2,
            "n_abs_z_ge_3": n_z_ge_3,
            "max_abs_diff_pp": round(max_abs_diff, 2),
            "max_abs_z": round(max_abs_z, 3),
            "top_10_largest_diffs": top_diffs,
            "rare_rules_lt_1pct_old": sorted(rare_rules, key=lambda x: x["old_3000_pct"]),
            "exact_duplicate_groups_nam": dup_groups_nam,
            "exact_duplicate_groups_nu": dup_groups_nu,
            "gender_diffs_on_shared_rules": gender_diffs,
            "grouped_ve_5_rules": ve_summary,
        },
        "tn66_days_29_31_omission_bias": {
            "calendar_days_1930_2020": _exact_days_29_31(),
            "n_raw_p_lt_005": n_ge29_raw05,
            "expected_false_positives_at_005": round(0.05 * len(SO), 2),
            "alpha_bonf": round(alpha_bonf_249, 6),
            "n_bonf_significant": n_ge29_bonf,
            "top_10_smallest_p": top_ge29,
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    out = {
        "dot": 29,
        "scope": "Kiểm toán 249 luật Sổ Đời Sống (so_doi_song_ty_le.py, N=3.000 bỏ ngày 29–31) so với N=10.000 ngày giờ sinh toàn bộ lịch thật 1930–2020",
        "zero_pii": True,
        "zero_llm": True,
        **run_sample(N_CAL, SEED),
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    t65 = r["tn65_calibration_audit"]
    t66 = r["tn66_days_29_31_omission_bias"]
    print(
        f"OK dot 29: rules={r['n_rules_total']} dup_nam={len(t65['exact_duplicate_groups_nam'])} "
        f"diff>=1.5={t65['n_diff_ge_1_5_pp']} diff>=2.0={t65['n_diff_ge_2_0_pp']} "
        f"z>=3={t65['n_abs_z_ge_3']} max_diff={t65['max_abs_diff_pp']}pp "
        f"omitted={t66['calendar_days_1930_2020']['omitted_pct']}% ge29_bonf={t66['n_bonf_significant']}"
    )
