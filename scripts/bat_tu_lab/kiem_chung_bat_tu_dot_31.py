# -*- coding: utf-8 -*-
"""Đợt 142 — Chuyên khảo 31 (TN69–TN70):
Kiểm định cụm lá (chart-level permutation, bootstrap B=10.000, CMH, signed test nội lá,
5-hướng sinh khắc, loại từ mất mát & 5-fold GroupKFold) cho giả thuyết mở
`Nạp Âm Năm – Đại Vận tương khắc` từ Chuyên khảo 30 — đối sánh sòng phẳng với `Lục Xung Đại Vận`
trên cùng tập `269` / `199` / `144` dòng đủ trụ Can–Chi trong *Trích Thiên Tủy Xiển Vi*.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa bất kỳ mã sản phẩm nào.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import EARTHLY_BRANCHES, ELEMENT_CONTROLS, ELEMENT_GENERATES, HEAVENLY_STEMS
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG
from engine.bat_tu.lay_cung import nap_am
from engine.bat_tu.nguyen_ly_do import doc_bo_do

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-31.json"

SEED = 20261231
MC_PERMS = 20_000
BOOT_B = 10_000
_DEATH_WORDS = ("亡", "死", "卒", "不禄")


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _nap_am_dir(h_year: str, h_van: str) -> str:
    if h_year == h_van:
        return "ty_hoa"
    if ELEMENT_CONTROLS[h_year] == h_van:
        return "nam_khac_van"
    if ELEMENT_CONTROLS[h_van] == h_year:
        return "van_khac_nam"
    if ELEMENT_GENERATES[h_year] == h_van:
        return "nam_sinh_van"
    if ELEMENT_GENERATES[h_van] == h_year:
        return "van_sinh_nam"
    raise ValueError(f"Unknown pair: {h_year}, {h_van}")


def _cmh_2x2(strata_tables: list[tuple[int, int, int, int]]) -> dict[str, Any]:
    """Cochran-Mantel-Haenszel test for list of (a=k1, b=n1-k1, c=k0, d=n0-k0)."""
    num = var = or_num = or_den = 0.0
    for a, b, c, d in strata_tables:
        n = a + b + c + d
        if n <= 1:
            continue
        r1, r0, c1, c0 = a + b, c + d, a + c, b + d
        num += a - (r1 * c1) / n
        var += (r1 * r0 * c1 * c0) / (n * n * (n - 1))
        or_num += (a * d) / n
        or_den += (b * c) / n
    chi2 = (num * num) / var if var > 0 else 0.0
    p_val = float(stats.chi2.sf(chi2, 1)) if var > 0 else 1.0
    or_mh = (or_num / or_den) if or_den > 0 else 0.0
    return {"chi2": round(chi2, 4), "or_mh": round(or_mh, 4), "p_two_sided": round(p_val, 6)}


def _mc_chart_y_na_perm(
    sub: list[dict[str, Any]],
    rng: np.random.Generator,
    *,
    bonf_m: int = 3,
) -> dict[str, Any]:
    """Hoán vị phần tử Nạp Âm trụ Năm cấp lá (giữ nguyên tương quan nội lá và dãy Đại Vận)."""
    charts = sorted({r["tru"] for r in sub})
    c_idx = {c: i for i, c in enumerate(charts)}
    y_na_by_chart = [None] * len(charts)
    for r in sub:
        y_na_by_chart[c_idx[r["tru"]]] = r["y_na"]
    el_to_i = {"mộc": 0, "hỏa": 1, "thổ": 2, "kim": 3, "thủy": 4}
    # Ma trận tương khắc 5x5 (đối xứng 2 chiều)
    khac_mat = np.zeros((5, 5), dtype=np.int32)
    for h1, i1 in el_to_i.items():
        for h2, i2 in el_to_i.items():
            if ELEMENT_CONTROLS[h1] == h2 or ELEMENT_CONTROLS[h2] == h1:
                khac_mat[i1, i2] = 1
    y_codes = np.array([el_to_i[x] for x in y_na_by_chart], dtype=np.int32)
    row_c = np.array([c_idx[r["tru"]] for r in sub], dtype=np.int32)
    tot = np.array([r["tot"] for r in sub], dtype=np.int32)
    # Mỗi dòng có thể có >=1 trụ Đại Vận đủ can–chi (nhưng ở tập đơn chi len==1)
    max_v = max(len(r["van_na_codes"]) for r in sub)
    v_mat = np.full((len(sub), max_v), -1, dtype=np.int32)
    for i, r in enumerate(sub):
        for j, vc in enumerate(r["van_na_codes"]):
            v_mat[i, j] = vc

    def _flag_for(perm_y: np.ndarray) -> np.ndarray:
        ry = perm_y[row_c]
        if max_v == 1:
            return khac_mat[ry, v_mat[:, 0]]
        f = np.zeros(len(sub), dtype=np.int32)
        for j in range(max_v):
            valid = v_mat[:, j] >= 0
            f[valid] |= khac_mat[ry[valid], v_mat[valid, j]]
        return f

    obs_f = _flag_for(y_codes)
    n1 = int(obs_f.sum())
    n0 = len(tot) - n1
    k1 = int(tot[obs_f == 1].sum())
    k0 = int(tot[obs_f == 0].sum())
    obs_diff = (k1 / n1 - k0 / n0) if (n1 and n0) else 0.0
    abs_d = abs(obs_diff)
    tot_sum = int(tot.sum())
    n_all = len(tot)
    hits = 0
    for _ in range(MC_PERMS):
        pf = _flag_for(rng.permutation(y_codes))
        c1 = int(pf.sum())
        c0 = n_all - c1
        s1 = int(tot[pf == 1].sum())
        d = (s1 / c1 - (tot_sum - s1) / c0) if (c1 and c0) else 0.0
        if abs(d) >= abs_d - 1e-12:
            hits += 1
    mc_p = (hits + 1) / (MC_PERMS + 1)
    return {
        "n_charts": len(charts),
        "n_rows": len(sub),
        "fav_1": k1, "n_1": n1, "pct_1": _pct(k1, n1),
        "fav_0": k0, "n_0": n0, "pct_0": _pct(k0, n0),
        "diff_pp": round(100.0 * obs_diff, 2),
        "mc_chart_perm_p": round(float(mc_p), 6),
        "bonf_p": round(min(1.0, float(mc_p) * bonf_m), 6),
        "significant_bonf_005": bool(mc_p * bonf_m < 0.05),
    }


def _cluster_bootstrap_diff(sub: list[dict[str, Any]], key: str, rng: np.random.Generator) -> dict[str, Any]:
    by_chart: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for r in sub:
        by_chart[r["tru"]].append((int(r[key]), int(r["tot"])))
    charts = sorted(by_chart.keys())
    c_k1 = np.array([sum(t for f, t in by_chart[c] if f == 1) for c in charts], dtype=np.float64)
    c_n1 = np.array([sum(1 for f, _ in by_chart[c] if f == 1) for c in charts], dtype=np.float64)
    c_k0 = np.array([sum(t for f, t in by_chart[c] if f == 0) for c in charts], dtype=np.float64)
    c_n0 = np.array([sum(1 for f, _ in by_chart[c] if f == 0) for c in charts], dtype=np.float64)
    m = len(charts)
    obs = (c_k1.sum() / c_n1.sum() - c_k0.sum() / c_n0.sum()) * 100.0
    diffs = np.empty(BOOT_B, dtype=np.float64)
    for i in range(BOOT_B):
        idx = rng.integers(0, m, size=m)
        s_n1 = c_n1[idx].sum()
        s_n0 = c_n0[idx].sum()
        if s_n1 > 0 and s_n0 > 0:
            diffs[i] = (c_k1[idx].sum() / s_n1 - c_k0[idx].sum() / s_n0) * 100.0
        else:
            diffs[i] = np.nan
    valid = diffs[~np.isnan(diffs)]
    lo, hi = np.percentile(valid, [2.5, 97.5])
    p_cross_zero = 2.0 * min((valid >= 0).mean(), (valid <= 0).mean())
    return {
        "n_charts": m,
        "obs_diff_pp": round(float(obs), 2),
        "ci95_low_pp": round(float(lo), 2),
        "ci95_high_pp": round(float(hi), 2),
        "boot_p_two_sided": round(float(min(1.0, p_cross_zero)), 6),
    }


def _paired_sign_test(sub: list[dict[str, Any]], key: str) -> dict[str, Any]:
    by_chart: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for r in sub:
        by_chart[r["tru"]].append((int(r[key]), int(r["tot"])))
    mixed = win_non = win_hit = tie = 0
    deltas = []
    for rows in by_chart.values():
        a = [t for f, t in rows if f == 1]
        b = [t for f, t in rows if f == 0]
        if not a or not b:
            continue
        mixed += 1
        d = sum(b) / len(b) - sum(a) / len(a)
        deltas.append(d)
        if d > 1e-12:
            win_non += 1
        elif d < -1e-12:
            win_hit += 1
        else:
            tie += 1
    non_tie = win_non + win_hit
    sign_p = float(stats.binomtest(win_non, non_tie, 0.5).pvalue) if non_tie else 1.0
    return {
        "n_mixed_charts": mixed,
        "win_no_khac": win_non,
        "win_khac": win_hit,
        "ties": tie,
        "mean_paired_diff_pp": round(float(-100.0 * np.mean(deltas)), 2) if deltas else 0.0,
        "sign_p_two_sided": round(sign_p, 6),
    }


def _logistic_fit_predict(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, l2: float = 0.5) -> np.ndarray:
    """Hồi quy logistic L2 tất định bằng Newton–Raphson (0 phụ thuộc sklearn)."""
    n, d = X_tr.shape
    Xa = np.hstack([np.ones((n, 1)), X_tr])
    Xb = np.hstack([np.ones((len(X_te), 1)), X_te])
    w = np.zeros(d + 1, dtype=np.float64)
    reg = np.eye(d + 1, dtype=np.float64) * l2
    reg[0, 0] = 0.0
    for _ in range(40):
        z = np.clip(Xa @ w, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        grad = Xa.T @ (p - y_tr) + reg @ w
        W = p * (1.0 - p) + 1e-8
        H = Xa.T @ (Xa * W[:, None]) + reg
        step = np.linalg.solve(H, grad)
        w -= step
        if np.max(np.abs(step)) < 1e-8:
            break
    return 1.0 / (1.0 + np.exp(-np.clip(Xb @ w, -30.0, 30.0)))


def _auroc(y: np.ndarray, p: np.ndarray) -> float:
    pos = p[y == 1]
    neg = p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    wins = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(wins / (len(pos) * len(neg)))


def _group_kfold_eval(sub: list[dict[str, Any]], cols: list[str], k: int = 5) -> dict[str, Any]:
    charts = sorted({r["tru"] for r in sub})
    fold_of = {c: i % k for i, c in enumerate(charts)}
    X = np.array([[float(r[c]) for c in cols] for r in sub], dtype=np.float64)
    y = np.array([int(r["tot"]) for r in sub], dtype=np.float64)
    folds = np.array([fold_of[r["tru"]] for r in sub], dtype=np.int32)
    oof = np.zeros(len(sub), dtype=np.float64)
    for f in range(k):
        tr = folds != f
        te = folds == f
        if te.any():
            oof[te] = _logistic_fit_predict(X[tr], y[tr], X[te], l2=0.5)
    oof_c = np.clip(oof, 1e-9, 1.0 - 1e-9)
    logloss = -float(np.mean(y * np.log(oof_c) + (1.0 - y) * np.log(1.0 - oof_c)))
    acc = float(np.mean((oof >= 0.5) == (y == 1)))
    return {
        "features": cols,
        "n_charts": len(charts),
        "n_rows": len(sub),
        "auroc": round(_auroc(y, oof), 4),
        "log_loss": round(logloss, 4),
        "accuracy_pct": round(100.0 * acc, 2),
    }


def _fisher_pair(sub: list[dict[str, Any]], key: str) -> dict[str, Any]:
    a = [r["tot"] for r in sub if r[key]]
    b = [r["tot"] for r in sub if not r[key]]
    fp = float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]) if (a and b) else 1.0
    return {
        "fav_1": sum(a), "n_1": len(a), "pct_1": _pct(sum(a), len(a)),
        "fav_0": sum(b), "n_0": len(b), "pct_0": _pct(sum(b), len(b)),
        "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2) if (a and b) else 0.0,
        "fisher_p": round(fp, 6),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    raw = doc_bo_do()
    el_to_i = {"mộc": 0, "hỏa": 1, "thổ": 2, "kim": 3, "thủy": 4}
    records: list[dict[str, Any]] = []
    for tru, moc, tot, trich in raw:
        p = _pillars_from_str(tru)
        y_na = nap_am(p["year"]["stem"], p["year"]["branch"])["hanh"]
        van_full = []
        for tok in moc:
            parts = tok.split()
            if len(parts) == 2 and parts[0] in HEAVENLY_STEMS and parts[1] in EARTHLY_BRANCHES:
                van_full.append((parts[0], parts[1]))
        if not van_full:
            continue
        van_na = [nap_am(s, b)["hanh"] for s, b in van_full]
        xung_any = any(
            frozet in LUC_XUNG
            for _, vb in van_full
            for frozet in (frozenset((vb, p[k]["branch"])) for k in CAC_TRU)
        )
        dirs = [_nap_am_dir(y_na, h) for h in van_na]
        na_y_khac = int(any(d in ("nam_khac_van", "van_khac_nam") for d in dirs))
        has_death = any(w in trich for w in _DEATH_WORDS)
        records.append({
            "tru": tru,
            "tot": int(tot),
            "n_full": len(van_full),
            "y_na": y_na,
            "van_na_codes": [el_to_i[h] for h in van_na],
            "dir_single": dirs[0] if len(dirs) == 1 else "multi",
            "na_y_khac": na_y_khac,
            "xung_any": int(xung_any),
            "has_death": int(has_death),
        })

    all_269 = records
    single_199 = [r for r in records if r["n_full"] == 1]
    no_xung_144 = [r for r in single_199 if r["xung_any"] == 0]
    with_xung_55 = [r for r in single_199 if r["xung_any"] == 1]
    no_death_199 = [r for r in single_199 if r["has_death"] == 0]

    rng = np.random.default_rng(SEED)
    tn69 = {
        "chart_perm_all_269": _mc_chart_y_na_perm(all_269, rng, bonf_m=3),
        "chart_perm_single_199": _mc_chart_y_na_perm(single_199, rng, bonf_m=3),
        "chart_perm_no_xung_144": _mc_chart_y_na_perm(no_xung_144, rng, bonf_m=3),
        "bootstrap_na_all_269": _cluster_bootstrap_diff(all_269, "na_y_khac", rng),
        "bootstrap_na_single_199": _cluster_bootstrap_diff(single_199, "na_y_khac", rng),
        "bootstrap_na_no_xung_144": _cluster_bootstrap_diff(no_xung_144, "na_y_khac", rng),
        "bootstrap_xung_single_199": _cluster_bootstrap_diff(single_199, "xung_any", rng),
        "paired_sign_na_all_269": _paired_sign_test(all_269, "na_y_khac"),
        "paired_sign_na_single_199": _paired_sign_test(single_199, "na_y_khac"),
        "paired_sign_na_no_xung_144": _paired_sign_test(no_xung_144, "na_y_khac"),
        "paired_sign_xung_single_199": _paired_sign_test(single_199, "xung_any"),
        "cmh_na_stratified_by_xung_199": _cmh_2x2([
            (
                sum(r["tot"] for r in grp if r["na_y_khac"] == 1),
                sum(1 - r["tot"] for r in grp if r["na_y_khac"] == 1),
                sum(r["tot"] for r in grp if r["na_y_khac"] == 0),
                sum(1 - r["tot"] for r in grp if r["na_y_khac"] == 0),
            )
            for grp in (no_xung_144, with_xung_55)
        ]),
        "direction_5way_single_199": {
            d: {
                "fav": sum(r["tot"] for r in single_199 if r["dir_single"] == d),
                "n": sum(1 for r in single_199 if r["dir_single"] == d),
                "pct": _pct(
                    sum(r["tot"] for r in single_199 if r["dir_single"] == d),
                    sum(1 for r in single_199 if r["dir_single"] == d),
                ),
            }
            for d in ("ty_hoa", "nam_sinh_van", "van_sinh_nam", "nam_khac_van", "van_khac_nam")
        },
        "no_death_single_199": _fisher_pair(no_death_199, "na_y_khac"),
        "no_death_no_xung": _fisher_pair([r for r in no_xung_144 if r["has_death"] == 0], "na_y_khac"),
    }

    # TN70: 5-fold GroupKFold (nhóm theo mã lá `tru`, tuyệt đối không rò cùng lá giữa train/test)
    # Kiểm chứng chéo 2x2 và so sánh apples-to-apples giữa Lục Xung vs Nạp Âm Năm–Đại Vận
    tn70 = {
        "single_199": {
            "xung_only": _group_kfold_eval(single_199, ["xung_any"]),
            "na_year_van_khac": _group_kfold_eval(single_199, ["na_y_khac"]),
            "xung_plus_na": _group_kfold_eval(single_199, ["xung_any", "na_y_khac"]),
        },
        "all_269": {
            "xung_only": _group_kfold_eval(all_269, ["xung_any"]),
            "na_year_van_khac": _group_kfold_eval(all_269, ["na_y_khac"]),
            "xung_plus_na": _group_kfold_eval(all_269, ["xung_any", "na_y_khac"]),
        },
        "interaction_2x2_single_199": {
            f"xung={x}_na={n}": {
                "fav": sum(r["tot"] for r in single_199 if r["xung_any"] == x and r["na_y_khac"] == n),
                "n": sum(1 for r in single_199 if r["xung_any"] == x and r["na_y_khac"] == n),
                "pct": _pct(
                    sum(r["tot"] for r in single_199 if r["xung_any"] == x and r["na_y_khac"] == n),
                    sum(1 for r in single_199 if r["xung_any"] == x and r["na_y_khac"] == n),
                ),
            }
            for x in (0, 1)
            for n in (0, 1)
        },
    }

    out = {
        "dot": 31,
        "scope": "Kiểm định cụm lá (chart-level permutation MC=20.000, cluster bootstrap B=10.000, CMH, paired sign test nội lá, 5 hướng sinh khắc, loại từ mất mát & 5-fold GroupKFold) cho Nạp Âm Năm–Đại Vận vs Lục Xung trên 269/199/144 dòng đủ trụ Can–Chi Trích Thiên Tủy",
        "zero_pii": True,
        "zero_llm": True,
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "boot_b": BOOT_B,
        "tn69_cluster_robust_nap_am": tn69,
        "tn70_group_kfold_comparison": tn70,
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all(write=True)
    t69 = res["tn69_cluster_robust_nap_am"]
    print(
        f"OK dot 31: perm199 p={t69['chart_perm_single_199']['mc_chart_perm_p']} "
        f"bonf={t69['chart_perm_single_199']['bonf_p']} "
        f"cmh p={t69['cmh_na_stratified_by_xung_199']['p_two_sided']}"
    )
