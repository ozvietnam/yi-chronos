# -*- coding: utf-8 -*-
"""Đợt 114 — Chuyên khảo 18 (TN42–TN43):
- TN42: Định luật Kepler 2 trên 600 khoảng 12 Tiết (節) giai đoạn 2000–2049
  (core.tiet_khi / sxtwl), biên độ tuổi khởi đại vận cực đại mùa Hạ vs mùa Đông,
  tần suất chạm trần min(10, age) / sàn max(1, age) và tỷ lệ lệch giữa hai lối
  đếm (trọn giờ tr. 277 vs cả hai đầu tr. 120) trên 8.760 lượt năm 2027.
- TN43: Đối chiếu 55 lá sách in sẵn (engine/bat_tu/vi_du_khoi_van.py) dưới hai
  múi giờ (Việt Nam ADR-0040 vs Bắc Kinh UTC+8) và kiểm định chính xác McNemar
  hai phía trên các cặp bất đồng.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from core import doi_gio
from core.tiet_khi import LAP_XUAN, TEN_TIET_KHI, tiet_khi_trong_nam
from engine.bat_tu import vi_du_khoi_van as KV
from engine.bat_tu.starting_age import (
    NGAY_MOT_TUOI,
    compute_starting_age,
    quy_doi_chinh_xac,
)

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-18.json"
_ODD_SEQUENCE = tuple((LAP_XUAN + 2 * i) % 24 for i in range(12))
_BRANCH_NAMES = (
    "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi",
    "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu",
)


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _mcnemar_exact_two_sided(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k_max = min(b, c)
    tail = sum(math.comb(n, k) for k in range(k_max + 1)) * (0.5 ** n)
    return round(min(1.0, 2.0 * tail), 6)


def _tiet_intervals_50y(start_year: int = 2000, end_year: int = 2049) -> dict[str, Any]:
    all_tiet: list[tuple[int, datetime]] = []
    for yr in range(start_year - 1, end_year + 2):
        for so_tiet, dt in tiet_khi_trong_nam(yr):
            if so_tiet % 2 == 1:
                all_tiet.append((so_tiet, dt))
    all_tiet.sort(key=lambda x: x[1])

    by_tiet: dict[int, list[float]] = {idx: [] for idx in _ODD_SEQUENCE}
    n_years = end_year - start_year + 1
    for i in range(len(all_tiet) - 1):
        so_a, dt_a = all_tiet[i]
        so_b, dt_b = all_tiet[i + 1]
        if start_year <= dt_a.year <= end_year and (so_a + 2) % 24 == so_b:
            days = (dt_b - dt_a).total_seconds() / 86400.0
            by_tiet[so_a].append(days)

    rows: list[dict[str, Any]] = []
    all_means: list[float] = []
    for pos, so_tiet in enumerate(_ODD_SEQUENCE):
        vals = by_tiet[so_tiet]
        assert len(vals) == n_years, (so_tiet, len(vals))
        nxt = (so_tiet + 2) % 24
        mean_d = sum(vals) / len(vals)
        max_d = max(vals)
        min_d = min(vals)
        exact_max = quy_doi_chinh_xac(max_d)
        all_means.append(mean_d)
        rows.append({
            "month_index": pos + 1,
            "month_branch": _BRANCH_NAMES[pos],
            "from_tiet": TEN_TIET_KHI[so_tiet],
            "to_tiet": TEN_TIET_KHI[nxt],
            "n_intervals": len(vals),
            "min_days": round(min_d, 4),
            "mean_days": round(mean_d, 4),
            "max_days": round(max_d, 4),
            "max_unclipped_age_div3": round(max_d / NGAY_MOT_TUOI, 4),
            "max_exact": exact_max,
            "max_exact_total_months": round(exact_max["tuoi"] * 12 + exact_max["thang"] + exact_max["ngay"] / 30.0, 2),
        })

    longest = max(rows, key=lambda r: r["mean_days"])
    shortest = min(rows, key=lambda r: r["mean_days"])
    return {
        "years": f"{start_year}–{end_year}",
        "n_years": n_years,
        "n_intervals": sum(r["n_intervals"] for r in rows),
        "sum_mean_days_year": round(sum(all_means), 4),
        "longest_month": {
            "month_branch": longest["month_branch"],
            "span": f"{longest['from_tiet']} → {longest['to_tiet']}",
            "mean_days": longest["mean_days"],
            "max_days": longest["max_days"],
            "max_exact_total_months": longest["max_exact_total_months"],
        },
        "shortest_month": {
            "month_branch": shortest["month_branch"],
            "span": f"{shortest['from_tiet']} → {shortest['to_tiet']}",
            "mean_days": shortest["mean_days"],
            "min_days": shortest["min_days"],
            "max_days": shortest["max_days"],
            "max_exact_total_months": shortest["max_exact_total_months"],
        },
        "mean_gap_days": round(longest["mean_days"] - shortest["mean_days"], 4),
        "mean_gap_pct": round(100.0 * (longest["mean_days"] - shortest["mean_days"]) / shortest["mean_days"], 2),
        "max_starting_age_gap_months": round(
            longest["max_exact_total_months"] - shortest["max_exact_total_months"], 2
        ),
        "months": rows,
    }


def _scan_2027_starting_age(year: int = 2027) -> dict[str, Any]:
    start = date(year, 1, 1)
    n_days = (date(year + 1, 1, 1) - start).days
    hours = tuple(range(0, 24, 2))  # 12 mốc giữa canh giờ, tránh ranh Dạ Tý 23:00

    total = 0
    raw_zero = 0
    raw_ge11 = 0
    two_end_ge11 = 0
    differ_count = 0
    by_diff_gap: Counter[int] = Counter()
    by_dir_differ: Counter[str] = Counter()
    by_month_total: Counter[int] = Counter()
    by_month_differ: Counter[int] = Counter()
    by_month_max_raw: dict[int, float] = {m: 0.0 for m in range(1, 13)}
    age_dist_tron: Counter[int] = Counter()
    age_dist_hai_dau: Counter[int] = Counter()

    for d_off in range(n_days):
        cur = start + timedelta(days=d_off)
        for h in hours:
            dt = datetime(cur.year, cur.month, cur.day, h, 0, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
            for direction in (+1, -1):
                res = compute_starting_age(dt, direction)
                dist = float(res["distance_days"])
                raw_age = math.floor(dist / NGAY_MOT_TUOI + 0.5)
                tron = int(res["starting_age"])
                hai_dau = int(res["dem_ca_hai_dau"]["tuoi"])
                total += 1
                by_month_total[cur.month] += 1
                if dist > by_month_max_raw[cur.month]:
                    by_month_max_raw[cur.month] = dist
                if raw_age == 0:
                    raw_zero += 1
                if raw_age >= 11:
                    raw_ge11 += 1
                if hai_dau >= 11:
                    two_end_ge11 += 1
                age_dist_tron[tron] += 1
                age_dist_hai_dau[hai_dau] += 1
                gap = hai_dau - tron
                by_diff_gap[gap] += 1
                if tron != hai_dau:
                    differ_count += 1
                    by_month_differ[cur.month] += 1
                    by_dir_differ["thuan" if direction > 0 else "nghich"] += 1

    return {
        "year": year,
        "timezone": "Asia/Ho_Chi_Minh",
        "n_days": n_days,
        "n_slots_per_day": len(hours),
        "n_cases": total,
        "raw_age_eq_0_raised_to_1": raw_zero,
        "raw_age_eq_0_pct": _pct(raw_zero, total),
        "raw_age_ge_11_capped_to_10": raw_ge11,
        "raw_age_ge_11_pct": _pct(raw_ge11, total),
        "two_end_age_ge_11_uncapped": two_end_ge11,
        "two_end_age_ge_11_pct": _pct(two_end_ge11, total),
        "tron_vs_hai_dau_differ_count": differ_count,
        "tron_vs_hai_dau_differ_pct": _pct(differ_count, total),
        "gap_distribution_hai_minus_tron": {str(k): v for k, v in sorted(by_diff_gap.items())},
        "differ_by_direction": {
            "thuan_count": by_dir_differ["thuan"],
            "thuan_pct": _pct(by_dir_differ["thuan"], total // 2),
            "nghich_count": by_dir_differ["nghich"],
            "nghich_pct": _pct(by_dir_differ["nghich"], total // 2),
        },
        "age_distribution_tron_gio": {str(k): v for k, v in sorted(age_dist_tron.items())},
        "age_distribution_hai_dau": {str(k): v for k, v in sorted(age_dist_hai_dau.items())},
        "by_solar_month": [
            {
                "month": m,
                "n_cases": by_month_total[m],
                "differ_count": by_month_differ[m],
                "differ_pct": _pct(by_month_differ[m], by_month_total[m]),
                "max_distance_days": round(by_month_max_raw[m], 2),
            }
            for m in range(1, 13)
        ],
    }


def _eval_textbook_55(tz_name: str, use_adr0040: bool) -> dict[str, Any]:
    n = 0
    tron_ok = 0
    hai_ok = 0
    both_ok = 0
    neither_ok = 0
    tron_only = 0
    hai_only = 0
    differ_methods = 0
    tron_within_1 = 0
    hai_within_1 = 0
    abs_err_tron: list[int] = []
    abs_err_hai: list[int] = []
    age_signatures: list[tuple[int, int, int]] = []

    for _nguon, _so, _trang, gioi, ngay_gio, sach in KV.TUOI_KHOI_VAN_SACH:
        naive = datetime.fromisoformat(ngay_gio)
        if use_adr0040:
            chuan = datetime.fromisoformat(doi_gio.gio_chuan(ngay_gio, tz_name))
            dt = chuan if chuan.tzinfo else chuan.replace(tzinfo=ZoneInfo(doi_gio.mui_dung(chuan, tz_name)))
        else:
            dt = naive.replace(tzinfo=ZoneInfo(tz_name))
        from core.tiet_khi import can_chi_nam_thang
        nam_cc, _ = can_chi_nam_thang(dt)
        year_can = nam_cc % 10
        is_yang_year = (year_can % 2 == 0)
        direction = +1 if ((is_yang_year and gioi == "nam") or (not is_yang_year and gioi == "nữ")) else -1

        res = compute_starting_age(dt, direction)
        tron = int(res["starting_age"])
        hai = int(res["dem_ca_hai_dau"]["tuoi"])
        n += 1
        t_hit = (tron == sach)
        h_hit = (hai == sach)
        tron_ok += int(t_hit)
        hai_ok += int(h_hit)
        if t_hit and h_hit:
            both_ok += 1
        elif t_hit and not h_hit:
            tron_only += 1
        elif h_hit and not t_hit:
            hai_only += 1
        else:
            neither_ok += 1
        if tron != hai:
            differ_methods += 1
        et = abs(tron - sach)
        eh = abs(hai - sach)
        abs_err_tron.append(et)
        abs_err_hai.append(eh)
        tron_within_1 += int(et <= 1)
        hai_within_1 += int(eh <= 1)
        age_signatures.append((tron, hai, direction))

    return {
        "timezone": tz_name,
        "use_adr0040": use_adr0040,
        "n_cases": n,
        "tron_gio_exact": tron_ok,
        "tron_gio_exact_pct": _pct(tron_ok, n),
        "hai_dau_exact": hai_ok,
        "hai_dau_exact_pct": _pct(hai_ok, n),
        "both_exact": both_ok,
        "tron_only_exact": tron_only,
        "hai_only_exact": hai_only,
        "neither_exact": neither_ok,
        "methods_differ_count": differ_methods,
        "methods_differ_pct": _pct(differ_methods, n),
        "tron_within_1y": tron_within_1,
        "tron_within_1y_pct": _pct(tron_within_1, n),
        "hai_within_1y": hai_within_1,
        "hai_within_1y_pct": _pct(hai_within_1, n),
        "mae_tron_gio_years": round(sum(abs_err_tron) / n, 4),
        "mae_hai_dau_years": round(sum(abs_err_hai) / n, 4),
        "mcnemar_exact_p_two_sided": _mcnemar_exact_two_sided(tron_only, hai_only),
        "_signatures": age_signatures,
    }


def _run_tn43() -> dict[str, Any]:
    vn = _eval_textbook_55("Asia/Ho_Chi_Minh", use_adr0040=True)
    sh = _eval_textbook_55("Asia/Shanghai", use_adr0040=False)
    vn_sig = vn.pop("_signatures")
    sh_sig = sh.pop("_signatures")

    tz_shift_tron = sum(1 for a, b in zip(vn_sig, sh_sig) if a[0] != b[0])
    tz_shift_hai = sum(1 for a, b in zip(vn_sig, sh_sig) if a[1] != b[1])
    tz_shift_dir = sum(1 for a, b in zip(vn_sig, sh_sig) if a[2] != b[2])
    return {
        "vn_adr0040": vn,
        "shanghai_utc8": sh,
        "vn_vs_shanghai_shifts": {
            "tron_gio_shift_count": tz_shift_tron,
            "hai_dau_shift_count": tz_shift_hai,
            "direction_shift_count": tz_shift_dir,
        },
        "repo_baseline_matches_vn": (
            vn["n_cases"] == KV.KET_QUA_KHOI_VAN["so_la"]
            and vn["tron_gio_exact"] == KV.KET_QUA_KHOI_VAN["tron_gio_trung"]
            and vn["hai_dau_exact"] == KV.KET_QUA_KHOI_VAN["hai_dau_trung"]
            and vn["methods_differ_count"] == KV.KET_QUA_KHOI_VAN["khac_nhau"]
        ),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    data = {
        "dot": 18,
        "scope": "Độ dài 12 Tiết Kepler (2000–2049), quét tuổi khởi vận 2027 (8.760 lượt) và kiểm định McNemar 55 lá sách",
        "zero_pii": True,
        "zero_llm": True,
        "tn42_tiet_50y": _tiet_intervals_50y(2000, 2049),
        "tn42_scan_2027": _scan_2027_starting_age(2027),
        "tn43_textbook_55": _run_tn43(),
    }
    if write:
        _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        _OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    res = run_all(write=True)
    print(json.dumps({
        "mean_gap_days": res["tn42_tiet_50y"]["mean_gap_days"],
        "max_starting_age_gap_months": res["tn42_tiet_50y"]["max_starting_age_gap_months"],
        "raw_age_eq_0": res["tn42_scan_2027"]["raw_age_eq_0_raised_to_1"],
        "raw_age_ge_11": res["tn42_scan_2027"]["raw_age_ge_11_capped_to_10"],
        "two_end_ge_11": res["tn42_scan_2027"]["two_end_age_ge_11_uncapped"],
        "differ_pct_2027": res["tn42_scan_2027"]["tron_vs_hai_dau_differ_pct"],
        "vn_p": res["tn43_textbook_55"]["vn_adr0040"]["mcnemar_exact_p_two_sided"],
        "sh_p": res["tn43_textbook_55"]["shanghai_utc8"]["mcnemar_exact_p_two_sided"],
        "repo_baseline_matches_vn": res["tn43_textbook_55"]["repo_baseline_matches_vn"],
    }, ensure_ascii=False))
