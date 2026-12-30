#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đợt 10 (Viện Bát Tự Thực Chứng) — Ma trận năm 2027: Thần Số 11/2, Lập Xuân vs Tết & 10 Nhật Chủ × 30 ngày Giêng.

Hoàn toàn tất định, 0 dữ liệu cá nhân, 0 mô hình ngôn ngữ trả phí.
Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/bat_tu_lab/kiem_chung_bat_tu_dot_10.py
"""
from __future__ import annotations

import json
import math
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from core.tiet_khi import LAP_XUAN, tiet_khi_trong_nam
from engine.bat_tu.constants import STEM_ELEMENT
from engine.bat_tu.thap_than import thap_than_of
from engine.phong_thuy.tet_xuat_hanh import _find_lunar_new_year_date, evaluate_tet_day
from engine.than_so.core_numbers import reduce_number
from engine.than_so.cycles import personal_year

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-10.json"


def _measure_than_so_2027() -> dict:
    """Đo toàn bộ 366 ngày sinh (năm nhuận 2024) và đối chiếu 1900..1999 (36.524 ngày) cho target_year=2027."""
    # Quét đủ 366 tổ hợp (month, day)
    days_366: list[tuple[int, int]] = []
    d = date(2024, 1, 1)
    while d.year == 2024:
        days_366.append((d.month, d.day))
        d += timedelta(days=1)

    py_engine_dist: Counter[int] = Counter()
    py_master_kept_dist: Counter[int] = Counter()
    raw_master_hidden = 0
    master_breakdown: Counter[int] = Counter()
    for month, day in days_366:
        res = personal_year(day, month, 2027)
        val_engine = res["value"]
        val_master = reduce_number(res["raw"], keep_master=True)
        py_engine_dist[val_engine] += 1
        py_master_kept_dist[val_master] += 1
        if val_master in (11, 22, 33) and val_master != val_engine:
            raw_master_hidden += 1
            master_breakdown[val_master] += 1

    # Kiểm chứng trên 100 năm không phải năm sinh thật: 1900-01-01..1999-12-31
    cur = date(1900, 1, 1)
    end = date(1999, 12, 31)
    n_century = 0
    hidden_century = 0
    while cur <= end:
        res = personal_year(cur.day, cur.month, 2027)
        vm = reduce_number(res["raw"], keep_master=True)
        n_century += 1
        if vm in (11, 22, 33) and vm != res["value"]:
            hidden_century += 1
        cur += timedelta(days=1)

    return {
        "target_year": 2027,
        "universal_year_keep_master": reduce_number(2027, keep_master=True),
        "universal_year_single": reduce_number(2027, keep_master=False),
        "n_month_day_combos": len(days_366),
        "engine_single_digit_dist": {str(k): py_engine_dist[k] for k in sorted(py_engine_dist)},
        "keep_master_dist": {str(k): py_master_kept_dist[k] for k in sorted(py_master_kept_dist)},
        "hidden_master_count_366": raw_master_hidden,
        "hidden_master_pct_366": round(raw_master_hidden * 100.0 / len(days_366), 2),
        "hidden_master_breakdown_366": {str(k): master_breakdown[k] for k in sorted(master_breakdown)},
        "century_1900_1999_n": n_century,
        "century_1900_1999_hidden_master_count": hidden_century,
        "century_1900_1999_hidden_master_pct": round(hidden_century * 100.0 / n_century, 2),
    }


def _measure_lap_xuan_vs_tet_2020_2030() -> dict:
    """Đo khoảng lệch Lập Xuân (kinh độ Mặt Trời 315°) và Mùng 1 Tết âm lịch giai đoạn 2020–2030."""
    rows: list[dict] = []
    lap_xuan_before = 0
    for yr in range(2020, 2031):
        terms = dict(tiet_khi_trong_nam(yr))
        # Chỉ số LAP_XUAN (= 3) trong core/tiet_khi.py; xác nhận thêm bằng tháng 2 (1..7)
        lx_dt: datetime | None = terms.get(LAP_XUAN)
        if lx_dt is None or lx_dt.month != 2:
            for idx, dt in terms.items():
                if dt.month == 2 and 1 <= dt.day <= 7:
                    lx_dt = dt
                    break
        assert lx_dt is not None, f"Không thấy Lập Xuân năm {yr}"
        tet_iso = _find_lunar_new_year_date(yr)
        tet_d = date.fromisoformat(tet_iso)
        gap_days = (tet_d - lx_dt.astimezone(timezone(timedelta(hours=7))).date()).days
        if gap_days > 0:
            lap_xuan_before += 1
        rows.append({
            "year": yr,
            "lap_xuan_iso": lx_dt.isoformat(),
            "tet_date": tet_iso,
            "tet_minus_lap_xuan_days": gap_days,
            "lap_xuan_before_tet": gap_days > 0,
        })
    return {
        "years": "2020-2030",
        "n_years": len(rows),
        "lap_xuan_before_tet_count": lap_xuan_before,
        "year_2027": next(r for r in rows if r["year"] == 2027),
        "rows": rows,
    }


def _measure_10_nhat_chu_thang_gieng_2027() -> dict:
    """Ma trận 10 Nhật Chủ (Giáp..Quý) × 30 ngày Tháng Giêng Đinh Mùi 2027 (2027-02-06..2027-03-07)."""
    start = date(2027, 2, 6)
    days = [evaluate_tet_day((start + timedelta(days=i)).isoformat(), purpose="xuat_hanh") for i in range(30)]

    n_hd = sum(1 for d in days if d["hoang_hac"]["is_hoang_dao"])
    n_ky = sum(1 for d in days if d["flags_ky"])
    stems_dist = Counter(d["can_chi"]["day"].split()[0] for d in days)

    # Do 30 ngày liên tiếp đi đúng 3 vòng 10 Thiên Can -> mỗi Nhật Chủ nhận chính xác 3 lần mỗi Thập Thần!
    stems = tuple(STEM_ELEMENT.keys())
    matrix: dict[str, dict] = {}
    for dm in stems:
        tt_all: Counter[str] = Counter()
        tt_hd: Counter[str] = Counter()
        tt_clean_hd: Counter[str] = Counter()
        for d in days:
            day_stem = d["can_chi"]["day"].split()[0]
            tt = thap_than_of(dm, day_stem)
            tt_all[tt] += 1
            if d["hoang_hac"]["is_hoang_dao"]:
                tt_hd[tt] += 1
                if not d["flags_ky"]:
                    tt_clean_hd[tt] += 1
        matrix[dm] = {
            "total_days": 30,
            "unique_thap_than_count": len(tt_all),
            "per_thap_than_total": dict(sorted(tt_all.items())),
            "hoang_dao_total": sum(tt_hd.values()),
            "clean_hoang_dao_total": sum(tt_clean_hd.values()),
            "clean_hoang_dao_by_thap_than": dict(sorted(tt_clean_hd.items())),
        }

    # Kiểm định chi-bình phương sơ bộ cho tính độc lập giữa Thiên Can (nhóm ngũ hành) và Hoàng Đạo
    # 5 hành × 2 trạng thái (Hoàng Đạo / Hắc Đạo), kỳ vọng mỗi hành 6 ngày -> HD kỳ vọng = 6 * n_hd / 30
    elem_total: Counter[str] = Counter()
    elem_hd: Counter[str] = Counter()
    for d in days:
        el = STEM_ELEMENT[d["can_chi"]["day"].split()[0]]
        elem_total[el] += 1
        if d["hoang_hac"]["is_hoang_dao"]:
            elem_hd[el] += 1
    chi2 = 0.0
    for el in ("mộc", "hỏa", "thổ", "kim", "thủy"):
        tot = elem_total[el]
        exp_hd = tot * (n_hd / 30.0)
        exp_hac = tot - exp_hd
        obs_hd = elem_hd[el]
        obs_hac = tot - obs_hd
        chi2 += ((obs_hd - exp_hd) ** 2) / exp_hd + ((obs_hac - exp_hac) ** 2) / exp_hac

    return {
        "window": "2027-02-06..2027-03-07",
        "n_days": len(days),
        "n_hoang_dao": n_hd,
        "n_flagged_ky": n_ky,
        "stem_counts": {s: stems_dist[s] for s in stems},
        "exact_3_days_per_stem": all(stems_dist[s] == 3 for s in stems),
        "element_hoang_dao_counts": {el: {"total": elem_total[el], "hoang_dao": elem_hd[el]} for el in ("mộc", "hỏa", "thổ", "kim", "thủy")},
        "element_vs_hoang_dao_chi2_df4": round(chi2, 4),
        "element_vs_hoang_dao_p_approx": round(math.exp(-chi2 / 2.0) * (1.0 + chi2 / 2.0), 4),  # exact survival for df=4
        "by_day_master": matrix,
    }


def run_dot_10() -> dict:
    return {
        "dot": 10,
        "scope": "Thần Số 2027 (Master 11/2), Lập Xuân vs Tết 2020–2030 & Ma trận 10 Nhật Chủ × 30 ngày Giêng 2027",
        "zero_pii": True,
        "zero_llm": True,
        "than_so_2027": _measure_than_so_2027(),
        "lap_xuan_vs_tet_2020_2030": _measure_lap_xuan_vs_tet_2020_2030(),
        "nhat_chu_thang_gieng_2027": _measure_10_nhat_chu_thang_gieng_2027(),
    }


def main() -> int:
    data = run_dot_10()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {OUT_JSON} ({OUT_JSON.stat().st_size} B)")
    print("THAN_SO_2027:", json.dumps(data["than_so_2027"], ensure_ascii=False))
    print("LX_2027:", json.dumps(data["lap_xuan_vs_tet_2020_2030"]["year_2027"], ensure_ascii=False))
    print("LX_BEFORE_TET:", data["lap_xuan_vs_tet_2020_2030"]["lap_xuan_before_tet_count"], "/ 11")
    nc = data["nhat_chu_thang_gieng_2027"]
    print("THANG_GIENG:", nc["n_days"], "HD:", nc["n_hoang_dao"], "KY:", nc["n_flagged_ky"], "chi2:", nc["element_vs_hoang_dao_chi2_df4"], "p:", nc["element_vs_hoang_dao_p_approx"])
    print("ELEM_HD:", json.dumps(nc["element_hoang_dao_counts"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
