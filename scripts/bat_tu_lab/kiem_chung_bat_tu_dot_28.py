# -*- coding: utf-8 -*-
"""Đợt 134 — Chuyên khảo 28 (TN63–TN64):
- TN63: Kiểm định bác bỏ (Monte Carlo 20.000 hoán vị CẤP LÁ, Bonferroni m = 8, α = 0,00625)
  cho 8 sao *Thần Sát* phổ biến nhất (4 cát: Thiên Ất Quý Nhân, Thiên Đức, Văn Xương,
  Lộc Thần; 4 trung/hung: Kình Dương, Kiếp Sát, Đào Hoa, Cô Thần) trên 219 lá / 386 lời bình
  *Trích Thiên Tủy Xiển Vi* — tái sử dụng trực tiếp `engine.bat_tu.than_sat.detect_than_sat`.
  Đồng thời đo số sao trung bình (trên 36 sao phi giới tính) giữa lá vận tốt và vận xấu.
- TN64: Tỷ lệ nền chính xác trên TOÀN BỘ 518.400 bộ hợp lệ cho *Thông Căn* của Nhật chủ
  (`THONG_CAN_TABLE`: Lộc, Trường Sinh, Kho Mộ, hay hoàn toàn vô căn), kèm kiểm định trên
  386 lời bình (có Lộc/vô căn) và kiểm tra xem trên 283 vận đơn chi *Lục Xung*, việc
  **xung trúng chi gốc (Lộc/Trường Sinh/Kho Mộ) của Nhật chủ** có tệ hơn xung chi thường hay không.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG
from engine.bat_tu.nguyen_ly_do import doc_bo_do
from engine.bat_tu.than_sat import detect_than_sat
from engine.bat_tu.thong_can import THONG_CAN_TABLE

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-28.json"

SEED = 20261231
MC_PERMS = 20_000
M_BONF = 8

_STARS_8 = (
    "thien_at",
    "thien_duc",
    "van_xuong",
    "loc_than",
    "kinh_duong",
    "kiep_sat",
    "dao_hoa",
    "co_than",
)


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _month_stem_idx(year_stem_idx: int, month_pos_from_dan: int) -> int:
    return ((year_stem_idx % 5) * 2 + 2 + month_pos_from_dan) % 10


def _hour_stem_idx(day_stem_idx: int, hour_branch_idx: int) -> int:
    return ((day_stem_idx % 5) * 2 + hour_branch_idx) % 10


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _mc_chart_binary(
    chart_flags: np.ndarray,
    chart_ids: np.ndarray,
    tot: np.ndarray,
    rng: np.random.Generator,
    *,
    bonf_m: int = M_BONF,
) -> dict[str, Any]:
    row_f = chart_flags[chart_ids]
    n1 = int(row_f.sum())
    n0 = int(len(tot) - n1)
    k1 = int(tot[row_f == 1].sum())
    k0 = int(tot[row_f == 0].sum())
    obs_diff = (k1 / n1 - k0 / n0) if (n1 and n0) else 0.0
    _, fp = stats.fisher_exact([[k1, n1 - k1], [k0, n0 - k0]]) if (n1 and n0) else (1.0, 1.0)
    tot_sum = int(tot.sum())
    n_all = len(tot)
    abs_d = abs(obs_diff)
    hits = 0
    for _ in range(MC_PERMS):
        pf = rng.permutation(chart_flags)[chart_ids]
        c1 = int(pf.sum())
        c0 = n_all - c1
        s1 = int(tot[pf == 1].sum())
        s0 = tot_sum - s1
        d = (s1 / c1 - s0 / c0) if (c1 and c0) else 0.0
        if abs(d) >= abs_d - 1e-12:
            hits += 1
    mc_p = (hits + 1) / (MC_PERMS + 1)
    return {
        "n_charts_with": int(chart_flags.sum()),
        "pct_charts_with": _pct(int(chart_flags.sum()), len(chart_flags)),
        "fav_1": k1, "n_1": n1, "pct_1": _pct(k1, n1),
        "fav_0": k0, "n_0": n0, "pct_0": _pct(k0, n0),
        "diff_pp": round(100.0 * obs_diff, 2),
        "fisher_p_two_sided": round(float(fp), 6),
        "mc_p_two_sided": round(float(mc_p), 6),
        "bonf_p": round(min(1.0, float(mc_p) * bonf_m), 6),
        "significant_bonf_005": bool(mc_p * bonf_m < 0.05),
    }


def _tn63_and_tn64_ttt() -> tuple[dict[str, Any], dict[str, Any]]:
    raw = doc_bo_do()
    chart_cache: dict[str, dict[str, Any]] = {}
    records: list[dict[str, Any]] = []
    for tru, moc, tot, _trich in raw:
        if tru not in chart_cache:
            p = _pillars_from_str(tru)
            ts = detect_than_sat(p)
            ma_set = {item["ma"] for item in ts}
            dm = p["day"]["stem"]
            tc = THONG_CAN_TABLE[dm]
            branches = tuple(p[k]["branch"] for k in CAC_TRU)
            root_branches = {tc["loc"], tc["truong_sinh"], tc["kho_mo"]}
            chart_cache[tru] = {
                "ma_set": ma_set,
                "n_unique_stars": len(ma_set),
                "n_cat": len({item["ma"] for item in ts if item["polarity"] == "lành"}),
                "n_hung": len({item["ma"] for item in ts if item["polarity"] == "dữ"}),
                "branches": branches,
                "loc_branch": tc["loc"],
                "ts_branch": tc["truong_sinh"],
                "mo_branch": tc["kho_mo"],
                "root_branches": root_branches,
                "has_loc": tc["loc"] in branches,
                "has_ts": tc["truong_sinh"] in branches,
                "has_mo": tc["kho_mo"] in branches,
                "has_any_root": any(b in root_branches for b in branches),
            }
        vbr = [c for t in moc for c in t.split() if c in EARTHLY_BRANCHES]
        ci = chart_cache[tru]
        clashed_natal = [nb for nb in ci["branches"] if any(frozenset((vb, nb)) in LUC_XUNG for vb in vbr)]
        records.append({
            "tru": tru,
            "tot": int(tot),
            "nv": len(vbr),
            "has_xung": len(clashed_natal) > 0,
            "xung_hits_root": any(nb in ci["root_branches"] for nb in clashed_natal),
            "xung_hits_loc": ci["loc_branch"] in clashed_natal,
        })

    charts = sorted(chart_cache.keys())
    c_map = {t: i for i, t in enumerate(charts)}
    c_ids = np.array([c_map[r["tru"]] for r in records], dtype=np.int32)
    tot = np.array([r["tot"] for r in records], dtype=np.int32)
    rng = np.random.default_rng(SEED)

    star_results = {}
    for ma in _STARS_8:
        c_flag = np.array([int(ma in chart_cache[t]["ma_set"]) for t in charts], dtype=np.int32)
        star_results[ma] = _mc_chart_binary(c_flag, c_ids, tot, rng, bonf_m=M_BONF)

    # So sánh trung bình số sao cát / hung / tổng giữa nhóm dòng tốt và xấu
    cat_good = [chart_cache[r["tru"]]["n_cat"] for r in records if r["tot"] == 1]
    cat_bad = [chart_cache[r["tru"]]["n_cat"] for r in records if r["tot"] == 0]
    hung_good = [chart_cache[r["tru"]]["n_hung"] for r in records if r["tot"] == 1]
    hung_bad = [chart_cache[r["tru"]]["n_hung"] for r in records if r["tot"] == 0]

    tn63 = {
        "n_charts": len(charts),
        "n_rows": len(records),
        "bonferroni_m": M_BONF,
        "alpha_bonf": round(0.05 / M_BONF, 6),
        "sig_raw_005": sum(int(v["mc_p_two_sided"] < 0.05) for v in star_results.values()),
        "sig_bonf_005": sum(int(v["significant_bonf_005"]) for v in star_results.values()),
        "stars_8": star_results,
        "mean_cat_stars_fav_vs_unfav": {
            "fav_mean": round(float(np.mean(cat_good)), 3),
            "unfav_mean": round(float(np.mean(cat_bad)), 3),
            "mwu_p_two_sided": round(float(stats.mannwhitneyu(cat_good, cat_bad, alternative="two-sided").pvalue), 6),
        },
        "mean_hung_stars_fav_vs_unfav": {
            "fav_mean": round(float(np.mean(hung_good)), 3),
            "unfav_mean": round(float(np.mean(hung_bad)), 3),
            "mwu_p_two_sided": round(float(stats.mannwhitneyu(hung_good, hung_bad, alternative="two-sided").pvalue), 6),
        },
    }

    # TN64 trên 386 lời bình: Thông Căn bản mệnh & xung trúng gốc Nhật chủ (đơn chi 283)
    rng64 = np.random.default_rng(SEED + 1)
    has_any_root_f = np.array([int(chart_cache[t]["has_any_root"]) for t in charts], dtype=np.int32)
    has_loc_f = np.array([int(chart_cache[t]["has_loc"]) for t in charts], dtype=np.int32)
    xung_n1 = [r for r in records if r["nv"] == 1 and r["has_xung"]]
    rt1 = [r["tot"] for r in xung_n1 if r["xung_hits_root"]]
    rt0 = [r["tot"] for r in xung_n1 if not r["xung_hits_root"]]
    lc1 = [r["tot"] for r in xung_n1 if r["xung_hits_loc"]]
    lc0 = [r["tot"] for r in xung_n1 if not r["xung_hits_loc"]]

    def _p_fisher(a: list[int], b: list[int]) -> dict[str, Any]:
        fp = float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]) if (a and b) else 1.0
        return {
            "fav_1": sum(a), "n_1": len(a), "pct_1": _pct(sum(a), len(a)),
            "fav_0": sum(b), "n_0": len(b), "pct_0": _pct(sum(b), len(b)),
            "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2) if (a and b) else 0.0,
            "fisher_p_two_sided": round(fp, 6),
        }

    tn64_ttt = {
        "natal_has_any_root": _mc_chart_binary(has_any_root_f, c_ids, tot, rng64, bonf_m=2),
        "natal_has_loc": _mc_chart_binary(has_loc_f, c_ids, tot, rng64, bonf_m=2),
        "single_decade_xung_hits_root_vs_other": _p_fisher(rt1, rt0),
        "single_decade_xung_hits_loc_vs_other": _p_fisher(lc1, lc0),
    }
    return tn63, tn64_ttt


def _tn64_thong_can_exact_518400() -> dict[str, Any]:
    # Với mỗi Nhật can (10 can), gom tần suất mặt nạ 3 bit (loc, truong_sinh, kho_mo) trên 4 chi.
    # Cặp (Năm, Tháng): 12 * 12 = 144 tổ hợp chi (mỗi tổ hợp có đúng 5 Niên can).
    # Cặp (Ngày, Giờ): cho mỗi Nhật can, có 6 Nhật chi × 12 Giờ chi = 72 tổ hợp chi.
    ym_br_hist: Counter[tuple[str, str]] = Counter()
    for y in range(60):
        yb = EARTHLY_BRANCHES[y % 12]
        for m_pos in range(12):
            mb = EARTHLY_BRANCHES[(2 + m_pos) % 12]
            ym_br_hist[(yb, mb)] += 1  # tổng 720

    total = 518400
    cnt_loc = 0
    cnt_ts = 0
    cnt_mo = 0
    cnt_any = 0
    cnt_all3 = 0
    by_stem: dict[str, dict[str, float]] = {}

    for dm_idx, dm in enumerate(HEAVENLY_STEMS):
        tc = THONG_CAN_TABLE[dm]
        lb, tb, mb_r = tc["loc"], tc["truong_sinh"], tc["kho_mo"]
        # Nén (yb, mb) thành bitmask 3 bit
        ym_m: Counter[int] = Counter()
        for (yb, mb), c in ym_br_hist.items():
            msk = 0
            for b in (yb, mb):
                if b == lb:
                    msk |= 1
                if b == tb:
                    msk |= 2
                if b == mb_r:
                    msk |= 4
            ym_m[msk] += c
        # (Ngày, Giờ) của đúng Nhật can `dm` (6 Nhật chi cùng cực × 12 Giờ chi = 72)
        dh_m: Counter[int] = Counter()
        for d in range(60):
            if d % 10 != dm_idx:
                continue
            db = EARTHLY_BRANCHES[d % 12]
            for h_idx in range(12):
                hb = EARTHLY_BRANCHES[h_idx]
                msk = 0
                for b in (db, hb):
                    if b == lb:
                        msk |= 1
                    if b == tb:
                        msk |= 2
                    if b == mb_r:
                        msk |= 4
                dh_m[msk] += 1
        s_tot = 720 * 72  # 51.840
        s_any = s_loc = s_ts = s_mo = s_all3 = 0
        for m1, c1 in ym_m.items():
            for m2, c2 in dh_m.items():
                w = c1 * c2
                mm = m1 | m2
                if mm & 1:
                    s_loc += w
                if mm & 2:
                    s_ts += w
                if mm & 4:
                    s_mo += w
                if mm != 0:
                    s_any += w
                if mm == 7:
                    s_all3 += w
        cnt_loc += s_loc
        cnt_ts += s_ts
        cnt_mo += s_mo
        cnt_any += s_any
        cnt_all3 += s_all3
        by_stem[dm] = {
            "has_any_root_pct": _pct(s_any, s_tot),
            "vo_can_pct": _pct(s_tot - s_any, s_tot),
            "has_loc_pct": _pct(s_loc, s_tot),
        }

    return {
        "total_charts": total,
        "has_loc": {"charts": cnt_loc, "pct": _pct(cnt_loc, total)},
        "has_truong_sinh": {"charts": cnt_ts, "pct": _pct(cnt_ts, total)},
        "has_kho_mo": {"charts": cnt_mo, "pct": _pct(cnt_mo, total)},
        "has_any_root": {"charts": cnt_any, "pct": _pct(cnt_any, total)},
        "vo_can_no_root": {"charts": total - cnt_any, "pct": _pct(total - cnt_any, total)},
        "has_all_3_roots": {"charts": cnt_all3, "pct": _pct(cnt_all3, total)},
        "expected_uniform_1_of_12_pct": round(100.0 * (1.0 - (11.0 / 12.0) ** 4), 2),
        "expected_uniform_3_of_12_pct": round(100.0 * (1.0 - (9.0 / 12.0) ** 4), 2),
        "by_day_master": by_stem,
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    tn63, tn64_ttt = _tn63_and_tn64_ttt()
    tn64_pop = _tn64_thong_can_exact_518400()
    out: dict[str, Any] = {
        "dot": 28,
        "scope": "Kiểm định 8 sao Thần Sát (MC 20.000, Bonferroni m=8) & Thông Căn (Lộc/Trường Sinh/Kho Mộ) trên 518.400 bộ hợp lệ cùng 386 lời bình Trích Thiên Tủy Xiển Vi",
        "zero_pii": True,
        "zero_llm": True,
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "tn63_than_sat_8_stars": tn63,
        "tn64_thong_can": {
            "exact_518400_base_rate": tn64_pop,
            "ttt_empirical_tests": tn64_ttt,
        },
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    t63 = r["tn63_than_sat_8_stars"]
    p64 = r["tn64_thong_can"]["exact_518400_base_rate"]
    print(
        f"OK dot 28: stars_sig_raw={t63['sig_raw_005']}/8 stars_sig_bonf={t63['sig_bonf_005']}/8 "
        f"vo_can={p64['vo_can_no_root']['pct']}% has_any_root={p64['has_any_root']['pct']}%"
    )
