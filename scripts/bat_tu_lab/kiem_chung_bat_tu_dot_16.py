# -*- coding: utf-8 -*-
"""Đợt 102 — Chuyên khảo 16 (TN38–TN39):
- TN38: Quét trọn 151 năm (1900–2050, 55.152 ngày) bằng engine/phong_thuy/trach_nhat.py:
  tỷ lệ nền chính xác của Hoàng Đạo, 4 cờ kỵ truyền thống, Hoàng Đạo sạch cờ,
  phân bố 12 Trực, 28 Tú, summary_score — và đối chiếu năm Đinh Mùi 2027 (354 ngày)
  xem có lệch bất thường so với nền 151 năm hay không.
- TN39: Kiểm định độc lập thống kê (chi-bình phương / tương quan) giữa Hoàng Đạo với
  (a) cờ kỵ truyền thống, (b) 28 Tú loại Cát/Hung, (c) 12 Trực trên toàn bộ 55.152 ngày.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập 100%.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from engine.phong_thuy.trach_nhat import analyze_trach_nhat_day

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-16.json"
_DOT13_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-13.json"


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _chi2_2x2(a: int, b: int, c: int, d: int) -> float:
    n = a + b + c + d
    if n == 0:
        return 0.0
    r1, r2 = a + b, c + d
    c1, c2 = a + c, b + d
    denom = r1 * r2 * c1 * c2
    if denom == 0:
        return 0.0
    return n * (a * d - b * c) ** 2 / denom


def _z_prop(k: int, n: int, p0: float) -> float:
    se = math.sqrt(p0 * (1.0 - p0) / n)
    return (k / n - p0) / se if se > 0 else 0.0


def run_tn38_tn39_trach_nhat_151y() -> tuple[dict[str, Any], dict[str, Any]]:
    start = date(1900, 1, 1)
    end = date(2050, 12, 31)
    n_days = (end - start).days + 1

    hoang_dao = 0
    flagged_any = 0
    clean_hd = 0
    clean_hd_pos = 0
    flag_counts: Counter[str] = Counter()
    truc_counts: Counter[str] = Counter()
    tu_loai_counts: Counter[str] = Counter()
    score_counts: Counter[int] = Counter()
    score_sum = 0
    label_counts: Counter[str] = Counter()

    # Cross-tabs for TN39
    hd_vs_flag = [[0, 0], [0, 0]]  # [hd][flagged]
    hd_vs_tu_cat = [[0, 0], [0, 0]]  # [hd][tu_is_cat]
    hd_vs_truc: dict[str, list[int]] = {}  # truc -> [hac, hoang]

    for i in range(n_days):
        d = start + timedelta(days=i)
        res = analyze_trach_nhat_day(d)
        is_hd = 1 if res["hoang_hac"]["is_hoang_dao"] else 0
        flags = res["flags_ky"]
        is_flag = 1 if flags else 0
        score = int(res["summary_score"])
        truc = res["truc"]["ten"]
        tu_loai = res["nhi_thap_bat_tu"]["loai"]
        tu_is_cat = 1 if tu_loai.lower() == "cat" else 0

        hoang_dao += is_hd
        flagged_any += is_flag
        if is_hd and not is_flag:
            clean_hd += 1
            if score > 0:
                clean_hd_pos += 1
        for fl in flags:
            flag_counts[fl] += 1
        truc_counts[truc] += 1
        tu_loai_counts[tu_loai] += 1
        score_counts[score] += 1
        score_sum += score
        label_counts[res["summary_label"]] += 1

        hd_vs_flag[is_hd][is_flag] += 1
        hd_vs_tu_cat[is_hd][tu_is_cat] += 1
        if truc not in hd_vs_truc:
            hd_vs_truc[truc] = [0, 0]
        hd_vs_truc[truc][is_hd] += 1

    # Compare against lunar year Đinh Mùi 2027 (Ch. 13: 354 days)
    d13 = json.loads(_DOT13_JSON.read_text(encoding="utf-8"))["tn32_lunar_year_2027"]
    n_2027 = d13["n_days"]
    p_hd = hoang_dao / n_days
    p_fl = flagged_any / n_days
    p_cl = clean_hd / n_days

    tn38 = {
        "range": "1900-01-01..2050-12-31",
        "n_days": n_days,
        "hoang_dao_total": hoang_dao,
        "hoang_dao_pct": _pct(hoang_dao, n_days),
        "flagged_any_total": flagged_any,
        "flagged_any_pct": _pct(flagged_any, n_days),
        "clean_hoang_dao_total": clean_hd,
        "clean_hoang_dao_pct": _pct(clean_hd, n_days),
        "clean_hoang_dao_score_pos": clean_hd_pos,
        "clean_hoang_dao_score_pos_pct": _pct(clean_hd_pos, n_days),
        "flag_counts": dict(sorted(flag_counts.items())),
        "truc_counts": dict(sorted(truc_counts.items())),
        "tu_loai_counts": dict(sorted(tu_loai_counts.items())),
        "summary_score_min": min(score_counts),
        "summary_score_max": max(score_counts),
        "summary_score_mean": round(score_sum / n_days, 4),
        "summary_score_pos_pct": _pct(sum(v for k, v in score_counts.items() if k > 0), n_days),
        "summary_score_zero_pct": _pct(score_counts.get(0, 0), n_days),
        "summary_score_neg_pct": _pct(sum(v for k, v in score_counts.items() if k < 0), n_days),
        "summary_label_counts": dict(sorted(label_counts.items())),
        "compare_2027_vs_151y": {
            "n_days_2027": n_2027,
            "hoang_dao_2027_pct": d13["hoang_dao_pct"],
            "hoang_dao_z": round(_z_prop(d13["hoang_dao_total"], n_2027, p_hd), 3),
            "flagged_2027_pct": d13["flagged_any_pct"],
            "flagged_z": round(_z_prop(d13["flagged_any_total"], n_2027, p_fl), 3),
            "clean_hd_2027_pct": d13["clean_hoang_dao_pct"],
            "clean_hd_z": round(_z_prop(d13["clean_hoang_dao_total"], n_2027, p_cl), 3),
        },
    }

    # TN39: Chi-square independence tests
    chi2_flag = _chi2_2x2(hd_vs_flag[0][0], hd_vs_flag[0][1], hd_vs_flag[1][0], hd_vs_flag[1][1])
    chi2_tu = _chi2_2x2(hd_vs_tu_cat[0][0], hd_vs_tu_cat[0][1], hd_vs_tu_cat[1][0], hd_vs_tu_cat[1][1])
    phi_flag = (
        (hd_vs_flag[1][1] * hd_vs_flag[0][0] - hd_vs_flag[1][0] * hd_vs_flag[0][1])
        / math.sqrt(
            (hd_vs_flag[1][0] + hd_vs_flag[1][1])
            * (hd_vs_flag[0][0] + hd_vs_flag[0][1])
            * (hd_vs_flag[0][1] + hd_vs_flag[1][1])
            * (hd_vs_flag[0][0] + hd_vs_flag[1][0])
        )
    )
    phi_tu = (
        (hd_vs_tu_cat[1][1] * hd_vs_tu_cat[0][0] - hd_vs_tu_cat[1][0] * hd_vs_tu_cat[0][1])
        / math.sqrt(
            (hd_vs_tu_cat[1][0] + hd_vs_tu_cat[1][1])
            * (hd_vs_tu_cat[0][0] + hd_vs_tu_cat[0][1])
            * (hd_vs_tu_cat[0][1] + hd_vs_tu_cat[1][1])
            * (hd_vs_tu_cat[0][0] + hd_vs_tu_cat[1][0])
        )
    )

    truc_hd_rates: dict[str, dict[str, Any]] = {}
    chi2_truc = 0.0
    for truc in sorted(hd_vs_truc):
        hac, hoang = hd_vs_truc[truc]
        tot = hac + hoang
        e_hac = tot * (1.0 - p_hd)
        e_hoang = tot * p_hd
        chi2_truc += (hac - e_hac) ** 2 / e_hac + (hoang - e_hoang) ** 2 / e_hoang
        truc_hd_rates[truc] = {
            "total": tot,
            "hoang_dao": hoang,
            "hoang_dao_pct": _pct(hoang, tot),
        }

    tn39 = {
        "n_days": n_days,
        "hoang_dao_vs_flagged_ky": {
            "table_hac_clean_hac_flag_hd_clean_hd_flag": [
                hd_vs_flag[0][0],
                hd_vs_flag[0][1],
                hd_vs_flag[1][0],
                hd_vs_flag[1][1],
            ],
            "flagged_rate_on_hoang_dao_pct": _pct(hd_vs_flag[1][1], hd_vs_flag[1][0] + hd_vs_flag[1][1]),
            "flagged_rate_on_hac_dao_pct": _pct(hd_vs_flag[0][1], hd_vs_flag[0][0] + hd_vs_flag[0][1]),
            "chi2_df1": round(chi2_flag, 3),
            "phi": round(phi_flag, 4),
        },
        "hoang_dao_vs_28tu_cat": {
            "table_hac_noncat_hac_cat_hd_noncat_hd_cat": [
                hd_vs_tu_cat[0][0],
                hd_vs_tu_cat[0][1],
                hd_vs_tu_cat[1][0],
                hd_vs_tu_cat[1][1],
            ],
            "tu_cat_rate_on_hoang_dao_pct": _pct(hd_vs_tu_cat[1][1], hd_vs_tu_cat[1][0] + hd_vs_tu_cat[1][1]),
            "tu_cat_rate_on_hac_dao_pct": _pct(hd_vs_tu_cat[0][1], hd_vs_tu_cat[0][0] + hd_vs_tu_cat[0][1]),
            "chi2_df1": round(chi2_tu, 3),
            "phi": round(phi_tu, 4),
        },
        "hoang_dao_vs_12_truc": {
            "chi2_df11": round(chi2_truc, 2),
            "by_truc": truc_hd_rates,
        },
    }
    return tn38, tn39


def main() -> int:
    tn38, tn39 = run_tn38_tn39_trach_nhat_151y()
    payload = {
        "dot": 16,
        "scope": "Tỷ lệ nền Trạch Nhật Hiệp Kỷ trên 151 năm (1900–2050, 55.152 ngày) & kiểm định độc lập",
        "zero_pii": True,
        "zero_llm": True,
        "tn38_base_rates_151y": tn38,
        "tn39_independence_tests": tn39,
    }
    _OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    _OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK JSON: {_OUT_JSON} ({_OUT_JSON.stat().st_size} B)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
