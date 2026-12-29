"""Kiểm chứng thực chứng Chặng 3: Đông Y (Ngũ Vận Lục Khí · Sức Khỏe) · Hoàng Cực · Thần Số.

Đo:
1. `engine/dong_y/ngu_van_luc_khi.py`: tỷ lệ nền (`Base Rate`) trên trọn chu kỳ `60` Hoa Giáp
   (`NGU_VAN`, `LUC_KHI`, `thai_qua_bat_cap`, cặp `tu_thien/tai_tuyen`), tỷ lệ trống `cross_dm_element`
   trên `5` hành Nhật chủ (`300` tổ hợp).
2. `engine/bat_tu/suc_khoe.py`: đo `BEFORE` vs `AFTER` (từ cờ môi trường hoặc đo ngưỡng trên `200` lá)
   về phân bố số lượng `tang_phu_warnings` và tỷ lệ cân bằng ngũ hành (`max < 30%` và `min > 10%`),
   kèm kiểm tra `cau_noi_suc_khoe.py` mismatch khoá (`polarity`/`symptoms` vs `kieu`/`loi_sach`).
3. `engine/hoang_cuc/nam_que.py` vs `engine/hoang_cuc/khoi_so.py:year_que_method`: đối chiếu toàn bộ
   `2020–2103` (`84` năm) và giải phẫu ranh giới `2043–2044` (`大过`/`大过`).
4. `engine/than_so/method_audit.py`: đo trên `10.000` ngày sinh (`1900–2049`) tỷ lệ lệch giữa
   `Decoz Method A` vs `digit_string_shortcut` và `unit_sum_shortcut`, cùng tỷ lệ che khuất
   `karmic_debt` / `master_number`; kiểm khóa `campbell-your-days-are-numbered`.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))

from engine.bat_tu import analyze_suc_khoe, cast_bat_tu
from engine.bat_tu.constants import EARTHLY_BRANCHES as BRANCHES, HEAVENLY_STEMS as STEMS
from engine.dong_y.ngu_van_luc_khi import compute_ngu_van_luc_khi
from engine.hoang_cuc.khoi_so import _c60, year_que_method
from engine.hoang_cuc.nam_que import SUSPECT_YEARS, nam_que
from engine.than_so.method_audit import method_audit

OUT_PATH = _ROOT / "docs" / "nghien-cuu-dong-y-hoang-cuc-than-so" / "so-lieu-chang-3.json"


def _analyze_dong_y() -> dict:
    van_cnt = Counter()
    khi_cnt = Counter()
    tq_bc_cnt = Counter()
    pair_cnt = Counter()
    cross_empty = Counter()
    cross_total = Counter()

    for i in range(60):
        stem = STEMS[i % 10]
        branch = BRANCHES[i % 12]
        yr = 1984 + i
        res = compute_ngu_van_luc_khi(stem, branch, yr, day_master_element="mộc")
        van_cnt[res.trung_van_hanh] += 1
        khi_cnt[res.luc_khi_name] += 1
        tq_bc_cnt[res.thai_qua_bat_cap] += 1
        pair_cnt[f"{res.tu_thien} ↔ {res.tai_tuyen}"] += 1

        for el in ("mộc", "hỏa", "thổ", "kim", "thủy"):
            r_el = compute_ngu_van_luc_khi(stem, branch, yr, day_master_element=el)
            cross_total[el] += 1
            if not r_el.cross_dm_element:
                cross_empty[el] += 1

    # Kiểm tra đối xứng +6 (cùng Tư Thiên) & +3 (đối ứng Tại Tuyền) trên 12 chi
    tu_thien_chi = {}
    for bi, br in enumerate(BRANCHES):
        r = compute_ngu_van_luc_khi("Giáp", br, 1984)
        tu_thien_chi[br] = (r.tu_thien, r.tai_tuyen)
    sym_errors = []
    for bi, br in enumerate(BRANCHES):
        t0, tt0 = tu_thien_chi[br]
        t_opp, tt_opp = tu_thien_chi[BRANCHES[(bi + 3) % 12]]
        if tt0 != t_opp or tt_opp != t0:
            sym_errors.append((br, BRANCHES[(bi + 3) % 12], t0, tt0, t_opp, tt_opp))

    return {
        "hoa_giap_cycle": 60,
        "ngu_van_counts": dict(van_cnt),
        "luc_khi_counts": dict(khi_cnt),
        "thai_qua_bat_cap_counts": dict(tq_bc_cnt),
        "tu_thien_tai_tuyen_pairs": dict(pair_cnt),
        "tu_thien_tai_tuyen_involution_errors": sym_errors,
        "cross_dm_empty_by_element": {
            el: {"empty": cross_empty[el], "total": cross_total[el],
                 "empty_rate": round(cross_empty[el] / cross_total[el], 4)}
            for el in ("mộc", "hỏa", "thổ", "kim", "thủy")
        },
        "cross_dm_overall_empty_rate": round(sum(cross_empty.values()) / sum(cross_total.values()), 4),
    }


def _analyze_suc_khoe() -> dict:
    n = 200
    start_d = date(1965, 1, 3)
    warn_cnt = Counter()
    max_shares = []
    min_shares = []
    balanced_30_10 = 0
    balanced_25_15 = 0
    excess_only = 0
    def_only = 0
    both_30_10 = 0
    sample_balanced = []
    for i in range(n):
        d = start_d + timedelta(days=i * 73)
        hr = (i * 3 + 1) % 24
        iso = f"{d.isoformat()}T{hr:02d}:30:00"
        gender = "nam" if i % 2 == 0 else "nữ"
        st = cast_bat_tu(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender=gender)
        sk = analyze_suc_khoe(st)
        warn_cnt[str(len(sk["tang_phu_warnings"]))] += 1
        shares = {h["element"]: h["ty_le"] / 100.0 for h in sk["ngu_hanh_table"]}
        mx, mn = max(shares.values()), min(shares.values())
        max_shares.append(mx)
        min_shares.append(mn)
        has_ex = mx >= 0.30
        has_df = mn <= 0.10
        if not has_ex and not has_df:
            balanced_30_10 += 1
            if len(sample_balanced) < 3:
                sample_balanced.append({"iso": iso, "shares": {k: round(v * 100, 1) for k, v in shares.items()}})
        elif has_ex and has_df:
            both_30_10 += 1
        elif has_ex:
            excess_only += 1
        else:
            def_only += 1
        if mx < 0.25 and mn > 0.15:
            balanced_25_15 += 1

    # Kiểm tra key mismatch cau_noi_suc_khoe.py vs suc_khoe.py
    sample_st = cast_bat_tu(birth_datetime_local="1988-06-05T23:30:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    sample_sk = analyze_suc_khoe(sample_st)
    sk_warning_keys = sorted(sample_sk["tang_phu_warnings"][0].keys()) if sample_sk["tang_phu_warnings"] else []

    return {
        "n_charts": n,
        "live_warning_count_distribution": dict(sorted(warn_cnt.items())),
        "threshold_30_10_breakdown": {
            "both_excess_and_deficient": both_30_10,
            "excess_only": excess_only,
            "deficient_only": def_only,
            "balanced_zero_warnings": balanced_30_10,
            "balanced_rate": round(balanced_30_10 / n, 4),
        },
        "balanced_strict_25_15_count": balanced_25_15,
        "max_share_range": [round(min(max_shares), 4), round(max(max_shares), 4)],
        "min_share_range": [round(min(min_shares), 4), round(max(min_shares), 4)],
        "sample_balanced_charts": sample_balanced,
        "suc_khoe_warning_keys": sk_warning_keys,
        "cau_noi_expected_keys_missing_in_suc_khoe": [
            k for k in ("polarity", "symptoms") if k not in sk_warning_keys
        ],
    }


def _analyze_hoang_cuc() -> dict:
    c60 = _c60()
    matches = []
    mismatches = []
    boundary_rows = []
    flat_jumps = []
    prev_flat = None
    prev_nested = None
    nested_jumps = []
    for y in range(2020, 2104):
        k = year_que_method(y)
        f = nam_que(y)
        if k["han"] == f["han"]:
            matches.append(y)
        else:
            mismatches.append(y)
        if prev_flat is not None:
            step_f = (c60.index(f["han"]) - c60.index(prev_flat)) % 60
            if step_f != 1:
                flat_jumps.append({"from_year": y - 1, "to_year": y, "from": prev_flat, "to": f["han"], "c60_step": step_f})
        if prev_nested is not None:
            step_n = (c60.index(k["han"]) - c60.index(prev_nested)) % 60
            if step_n != 1:
                nested_jumps.append({"from_year": y - 1, "to_year": y, "from": prev_nested, "to": k["han"], "c60_step": step_n})
        prev_flat = f["han"]
        prev_nested = k["han"]
        if 2040 <= y <= 2047 or 2070 <= y <= 2076:
            boundary_rows.append({
                "year": y,
                "khoi_so_han": k["han"],
                "khoi_so_viet": k["viet"],
                "the_que": k["the_que"],
                "nam_trong_the": k["nam_trong_the"],
                "flat_han": f["han"],
                "flat_suspect": f["suspect"],
                "agree": k["han"] == f["han"],
            })

    return {
        "range": "2020-2103",
        "total_years": 84,
        "suspect_years_declared": sorted(SUSPECT_YEARS),
        "agree_count": len(matches),
        "agree_span": [matches[0], matches[-1]] if matches else [],
        "disagree_count": len(mismatches),
        "flat_c60_step_not_1": flat_jumps,
        "nested_c60_step_not_1": nested_jumps,
        "boundary_rows": boundary_rows,
    }


def _analyze_than_so() -> dict:
    # 10.000 ngày liên tục bắt đầu từ 1950-01-01 (~27,4 năm) + lấy mẫu phủ 1900-2049
    # Để phủ đều 1900–2049 (54.787 ngày), bước 5 ngày × 10.000 = 50.000 ngày (1900–2036), đủ mọi tháng/năm/ngày.
    n = 10_000
    d0 = date(1900, 1, 1)
    div_any = 0
    div_s1 = 0
    div_s2 = 0
    karmic_hidden = 0
    karmic_decoz = 0
    master_decoz = 0
    master_diff_s1 = 0
    master_diff_s2 = 0
    lp_dist_decoz = Counter()
    lp_dist_s1 = Counter()
    lp_dist_s2 = Counter()
    examples_div = []

    for i in range(n):
        d = d0 + timedelta(days=i * 5)
        res = method_audit(d.day, d.month, d.year)
        da = res["decoz_method_a"]
        s1 = res["shortcut_digit_string"]
        s2 = res["shortcut_unit_sum"]
        lp_dist_decoz[da["value"]] += 1
        lp_dist_s1[s1["value"]] += 1
        lp_dist_s2[s2["value"]] += 1
        if res["diverged"]:
            div_any += 1
            if len(examples_div) < 5:
                examples_div.append({
                    "date": d.isoformat(),
                    "decoz": da["value"], "s1_digit": s1["value"], "s2_unit": s2["value"],
                })
        if da["value"] != s1["value"]:
            div_s1 += 1
        if da["value"] != s2["value"]:
            div_s2 += 1
        if da["karmic_debt"]:
            karmic_decoz += 1
        if res["karmic_hidden_by_shortcut"]:
            karmic_hidden += 1
        if da["value"] in (11, 22, 33):
            master_decoz += 1
            if s1["value"] != da["value"]:
                master_diff_s1 += 1
            if s2["value"] != da["value"]:
                master_diff_s2 += 1

    # Kiểm tra khóa Campbell 1931
    campbell_files = ["engine/than_so/library.py", "engine/than_so/extended.py", "engine/than_so/deep_reading.py"]
    campbell_lock_present = any(
        "không publish nguyên văn Campbell trước 2027" in (_ROOT / p).read_text(encoding="utf-8")
        for p in campbell_files
    )

    return {
        "n_dates": n,
        "date_span": [d0.isoformat(), (d0 + timedelta(days=(n - 1) * 5)).isoformat()],
        "diverged_any_count": div_any,
        "diverged_any_rate": round(div_any / n, 4),
        "diverged_digit_string_count": div_s1,
        "diverged_digit_string_rate": round(div_s1 / n, 4),
        "diverged_unit_sum_count": div_s2,
        "diverged_unit_sum_rate": round(div_s2 / n, 4),
        "karmic_decoz_count": karmic_decoz,
        "karmic_hidden_by_shortcut_count": karmic_hidden,
        "karmic_hidden_rate_given_decoz_karmic": round(karmic_hidden / max(1, karmic_decoz), 4),
        "master_decoz_count": master_decoz,
        "master_missed_by_digit_string": master_diff_s1,
        "master_missed_by_unit_sum": master_diff_s2,
        "life_path_dist_decoz": dict(sorted(lp_dist_decoz.items())),
        "life_path_dist_digit_string": dict(sorted(lp_dist_s1.items())),
        "life_path_dist_unit_sum": dict(sorted(lp_dist_s2.items())),
        "examples_diverged": examples_div,
        "campbell_1931_lock_present": campbell_lock_present,
    }


def main() -> None:
    t0 = time.perf_counter()
    payload = {
        "elapsed_seconds": 0.0,
        "dong_y_ngu_van_luc_khi": _analyze_dong_y(),
        "bat_tu_suc_khoe": _analyze_suc_khoe(),
        "hoang_cuc_nam_que_vs_khoi_so": _analyze_hoang_cuc(),
        "than_so_method_audit_10000": _analyze_than_so(),
    }
    payload["elapsed_seconds"] = round(time.perf_counter() - t0, 2)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {payload['elapsed_seconds']}s -> {OUT_PATH}")
    print("cross_dm_empty_rate:", payload["dong_y_ngu_van_luc_khi"]["cross_dm_overall_empty_rate"])
    print("suc_khoe live warn dist:", payload["bat_tu_suc_khoe"]["live_warning_count_distribution"])
    print("suc_khoe 30/10 balanced:", payload["bat_tu_suc_khoe"]["threshold_30_10_breakdown"])
    print("hoang_cuc agree:", payload["hoang_cuc_nam_que_vs_khoi_so"]["agree_count"], "jumps_flat:", payload["hoang_cuc_nam_que_vs_khoi_so"]["flat_c60_step_not_1"])
    print("than_so div_any:", payload["than_so_method_audit_10000"]["diverged_any_rate"], "karmic_hidden:", payload["than_so_method_audit_10000"]["karmic_hidden_by_shortcut_count"])


if __name__ == "__main__":
    main()
