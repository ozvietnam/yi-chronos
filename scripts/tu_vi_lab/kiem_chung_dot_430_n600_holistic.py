#!/usr/bin/env python3
"""Đợt 430 — Kiểm định đa biến `holistic_verifier` trên `N = 600` nhân vật lịch sử Wikidata.

Khóa khoa học (`0-LLM`, `Zero-PII`, `SEED = 20270102`, `MC_PERMS = 20_000`):
1. Dùng nguyên tập công cộng `docs/nghien-cuu-tu-vi/cohort-lich-su-600-wikidata.json`
   (300 `van_nghe` vs 300 `quan_chinh_khoa`, cân bằng 5 thời kỳ × 10 Thiên Can `year % 10`,
   tách biệt khỏi Cohort 100, loại bỏ placeholder 01/01).
2. M1 — Độ đa dạng chống Barnum (Jaccard trên cả `179.700` cặp duy nhất = `600×599/2`):
   đo tách biệt (a) chữ ký cấu trúc rời rạc `holistic_verifier` và (b) văn bản `tier1_plain_vi.lines`.
   Báo cáo trung thực cả khi văn bản chung cao (phát hiện thật, không che giấu).
3. M2 — Phân bố tỷ lệ nền (`mode`, `thanh_ratio`, `troc_ratio`, `vo_chinh_dieu_menh`,
   `has_counterbalance`, 5 trục khí chất) trên `N = 600` ở mốc neo chuẩn `Ngọ (12:00)`.
4. M3 — Kiểm định phân biệt miền (`quan_chinh_khoa` vs `van_nghe`) so với `20.000` hoán vị
   khóa tầng `era × year_mod_10` kèm hiệu chỉnh Benjamini–Hochberg FDR (`q < 0.05`):
   6 chỉ tiêu đơn biến + 1 mô hình đa biến 5 trục (leave-one-era-out unit-centroid margin,
   **refit hoàn toàn bên trong từng vòng hoán vị**).
5. M4 — Vét cạn độ nhạy ẩn giờ sinh (`12` địa chi giờ × `600` = `7.200` lá số):
   tỷ lệ đổi `primary_style`, phương sai nội cá nhân / liên cá nhân (`ICC`-like), và
   biên độ `AUROC` qua đủ `12` giờ.

Xuất: `docs/nghien-cuu-tu-vi/so-lieu-dot-430-n600-holistic.json`.
"""
from __future__ import annotations

import json
import math
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import sxtwl

from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so
from engine.tu_vi.from_birth import nam_can_chi_am_lich, thang_an_sao
from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi

SEED = 20270102
MC_PERMS = 20_000
ROOT = Path(__file__).resolve().parents[2]
COHORT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "cohort-lich-su-600-wikidata.json"
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-430-n600-holistic.json"
AXES = ("tu_chu", "muu_luoc", "hanh_dong", "thuc_te", "ket_noi")
_WORD_RE = re.compile(r"\w+", flags=re.UNICODE)


def _solar_to_lunar_1750(birth_date: str) -> tuple[int, int, int, bool]:
    y, m, d = (int(x) for x in birth_date.split("-"))
    day = sxtwl.fromSolar(y, m, d)
    return int(day.getLunarYear()), int(day.getLunarMonth()), int(day.getLunarDay()), bool(day.isLunarLeap())


def _cast_and_verify(lunar_year: int, lunar_month: int, lunar_day: int, is_leap: bool, hour_br: str, gender: str) -> dict[str, Any]:
    ys, yb = nam_can_chi_am_lich(lunar_year)
    ls = cast_la_so(
        lunar_month=thang_an_sao(lunar_month, lunar_day, is_leap),
        lunar_day=lunar_day,
        hour_branch=hour_br,
        year_stem=ys,
        year_branch=yb,
        gender=gender,
    )
    return verify_holistic_tu_vi(ls)


def _auroc_rank(y_true: np.ndarray, scores: np.ndarray) -> float:
    from scipy.stats import rankdata

    pos = y_true == 1
    n1 = int(pos.sum())
    n0 = len(y_true) - n1
    if n1 == 0 or n0 == 0:
        return 0.5
    ranks = rankdata(scores)
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def _strata_perm_p(
    y: np.ndarray,
    scores: np.ndarray,
    strata_indices: list[np.ndarray],
    obs_auroc: float,
    rng: np.random.Generator,
    n_perms: int,
) -> float:
    """Two-sided stratified permutation p-value on |AUROC - 0.5|."""
    from scipy.stats import rankdata

    ranks = rankdata(scores)
    n1 = int(y.sum())
    n0 = len(y) - n1
    denom = float(n1 * n0)
    offset = n1 * (n1 + 1) / 2.0
    obs_dev = abs(obs_auroc - 0.5)
    ge = 0
    perm_y = y.copy()
    for _ in range(n_perms):
        for idx in strata_indices:
            perm_y[idx] = rng.permutation(y[idx])
        auc = (float(ranks[perm_y == 1].sum()) - offset) / denom
        if abs(auc - 0.5) >= obs_dev - 1e-12:
            ge += 1
    return (ge + 1.0) / (n_perms + 1.0)


def _bh_fdr(pvals: list[float]) -> list[float]:
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    q = [1.0] * m
    running = 1.0
    for rank_rev, idx in enumerate(reversed(order)):
        rank = m - rank_rev
        val = min(running, pvals[idx] * m / rank)
        running = val
        q[idx] = round(float(val), 6)
    return q


def _mean_pairwise_jaccard(sets: list[frozenset[str]]) -> dict[str, float]:
    n = len(sets)
    vocab: dict[str, int] = {}
    for s in sets:
        for tok in s:
            if tok not in vocab:
                vocab[tok] = len(vocab)
    mat = np.zeros((n, len(vocab)), dtype=np.float32)
    for i, s in enumerate(sets):
        for tok in s:
            mat[i, vocab[tok]] = 1.0
    inter = mat @ mat.T
    sizes = mat.sum(axis=1, keepdims=True)
    union = sizes + sizes.T - inter
    iu = np.triu_indices(n, k=1)
    u_vals = union[iu]
    j_vals = np.where(u_vals > 0, inter[iu] / np.maximum(u_vals, 1e-9), 0.0)
    return {
        "n_pairs": int(len(j_vals)),
        "mean_jaccard": round(float(j_vals.mean()), 4),
        "median_jaccard": round(float(np.median(j_vals)), 4),
        "p90_jaccard": round(float(np.percentile(j_vals, 90)), 4),
        "max_jaccard": round(float(j_vals.max()), 4),
        "min_jaccard": round(float(j_vals.min()), 4),
        "exact_duplicate_pair_pct": round(float((j_vals >= 1.0 - 1e-9).mean() * 100.0), 4),
        "vocab_size": int(len(vocab)),
    }


def _prepare_loeo_folds(X: np.ndarray, eras: list[str]) -> list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]]:
    era_arr = np.array(eras)
    folds = []
    for er in sorted(set(eras)):
        test_mask = era_arr == er
        train_mask = ~test_mask
        mu = X[train_mask].mean(axis=0)
        sd_raw = X[train_mask].std(axis=0)
        sd = np.where(sd_raw > 1e-9, sd_raw, 1.0)
        folds.append(((X[train_mask] - mu) / sd, (X[test_mask] - mu) / sd, train_mask, test_mask))
    return folds


def _loeo_centroid_scores(
    folds: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
    y: np.ndarray,
) -> np.ndarray:
    """Leave-one-era-out unit-normalized standardized centroid margin (0 tuning hyperparameters)."""
    out = np.zeros(len(y), dtype=np.float64)
    for Xtr, Xte, train_mask, test_mask in folds:
        ytr = y[train_mask]
        w = Xtr[ytr == 1].mean(axis=0) - Xtr[ytr == 0].mean(axis=0)
        norm = float(np.linalg.norm(w))
        if norm > 1e-12:
            w = w / norm
        out[test_mask] = Xte @ w
    return out


def _strata_perm_p_loeo_refit(
    y: np.ndarray,
    folds: list[tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]],
    strata_indices: list[np.ndarray],
    obs_auroc: float,
    rng: np.random.Generator,
    n_perms: int,
) -> float:
    """Two-sided stratified permutation p-value refitting LOEO unit-centroid inside every permutation."""
    obs_dev = abs(obs_auroc - 0.5)
    ge = 0
    perm_y = y.copy()
    for _ in range(n_perms):
        for idx in strata_indices:
            perm_y[idx] = rng.permutation(y[idx])
        sc = _loeo_centroid_scores(folds, perm_y)
        auc = _auroc_rank(perm_y, sc)
        if abs(auc - 0.5) >= obs_dev - 1e-12:
            ge += 1
    return (ge + 1.0) / (n_perms + 1.0)


def _entropy_bits(counter: Counter[str]) -> float:
    total = sum(counter.values())
    if total == 0:
        return 0.0
    return round(float(-sum((v / total) * math.log2(v / total) for v in counter.values() if v > 0)), 4)


def run() -> dict[str, Any]:
    t0 = time.perf_counter()
    cohort = json.loads(COHORT_JSON.read_text(encoding="utf-8"))
    people = cohort["people"]
    assert len(people) == 600, len(people)
    rng = np.random.default_rng(SEED)

    # Precompute lunar dates once (validates sxtwl coverage for 1750-1949)
    lunar_dates = [_solar_to_lunar_1750(p["birth_date"]) for p in people]
    y = np.array([1 if p["domain"] == "quan_chinh_khoa" else 0 for p in people], dtype=np.int32)
    eras = [str(p["era"]) for p in people]

    strata_map: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, p in enumerate(people):
        strata_map[(str(p["era"]), int(p["year_mod_10"]))].append(i)
    strata_indices = [np.array(v, dtype=np.int32) for _, v in sorted(strata_map.items())]

    # Anchor hour: Ngọ (12:00) — deterministic neutral midday anchor
    anchor_hr = "Ngọ"
    results_anchor = [
        _cast_and_verify(*lunar_dates[i], anchor_hr, people[i]["gender"])
        for i in range(600)
    ]

    # M1: Anti-Barnum pairwise Jaccard (179,700 pairs)
    sig_sets: list[frozenset[str]] = []
    txt_sets: list[frozenset[str]] = []
    for r in results_anchor:
        tt = r["thanh_troc"]
        pk = r["pho_khi_chat"]
        toks = {
            f"MODE:{tt['mode']}",
            f"VCD:{int(tt['vo_chinh_dieu_menh'])}",
            f"TT_MENH:{int(tt['has_tuan_triet_menh'])}",
            f"THAN_TP:{int(tt['than_in_tam_phuong'])}",
            f"P1:{pk['primary_style_vi']}",
            f"P2:{pk['secondary_style_vi']}",
            *[f"TH:{h['sao']}" for h in tt["thanh_hits"]],
            *[f"TR:{h['sao']}" for h in tt["troc_hits"]],
        }
        sig_sets.append(frozenset(toks))
        words = set(_WORD_RE.findall(" ".join(r["tier1_plain_vi"]["lines"]).lower()))
        txt_sets.append(frozenset(words))

    m1_sig = _mean_pairwise_jaccard(sig_sets)
    m1_txt = _mean_pairwise_jaccard(txt_sets)

    # M2: Base-rate distribution
    modes = Counter(r["thanh_troc"]["mode"] for r in results_anchor)
    prim_styles = Counter(r["pho_khi_chat"]["primary_style_vi"] for r in results_anchor)
    thanh_ratio = np.array([float(r["thanh_troc"]["thanh_ratio"]) for r in results_anchor], dtype=np.float64)
    troc_ratio = np.array([float(r["thanh_troc"]["troc_ratio"]) for r in results_anchor], dtype=np.float64)
    axis_mat = np.zeros((600, len(AXES)), dtype=np.float64)
    for i, r in enumerate(results_anchor):
        by_k = {ax["key"]: float(ax["share_pct"]) for ax in r["pho_khi_chat"]["axes"]}
        for j, ak in enumerate(AXES):
            axis_mat[i, j] = by_k[ak]

    m2_base = {
        "anchor_hour_branch": anchor_hr,
        "mode_counts": dict(modes),
        "mode_entropy_bits": _entropy_bits(modes),
        "primary_style_counts": dict(prim_styles),
        "primary_style_entropy_bits": _entropy_bits(prim_styles),
        "thanh_ratio_mean": round(float(thanh_ratio.mean()), 4),
        "thanh_ratio_sd": round(float(thanh_ratio.std(ddof=1)), 4),
        "troc_ratio_mean": round(float(troc_ratio.mean()), 4),
        "vo_chinh_dieu_menh_pct": round(float(np.mean([r["thanh_troc"]["vo_chinh_dieu_menh"] for r in results_anchor]) * 100), 2),
        "has_counterbalance_pct": round(float(np.mean([r["thanh_troc"]["has_counterbalance"] for r in results_anchor]) * 100), 2),
        "axes_mean_pct": {AXES[j]: round(float(axis_mat[:, j].mean()), 2) for j in range(len(AXES))},
        "axes_sd_pct": {AXES[j]: round(float(axis_mat[:, j].std(ddof=1)), 2) for j in range(len(AXES))},
    }

    # M3: Domain association (quan_chinh_khoa vs van_nghe) vs 20,000 stratified permutations + BH-FDR
    tests_spec: list[tuple[str, np.ndarray]] = [("thanh_ratio", thanh_ratio)]
    for j, ak in enumerate(AXES):
        tests_spec.append((f"axis_{ak}", axis_mat[:, j]))

    raw_rows: list[dict[str, Any]] = []
    raw_ps: list[float] = []
    for name, sc in tests_spec:
        auc = _auroc_rank(y, sc)
        pval = _strata_perm_p(y, sc, strata_indices, auc, rng, MC_PERMS)
        raw_ps.append(pval)
        raw_rows.append(
            {
                "feature": name,
                "auroc": round(auc, 4),
                "mean_quan_chinh_khoa": round(float(sc[y == 1].mean()), 4),
                "mean_van_nghe": round(float(sc[y == 0].mean()), 4),
                "perm_p_two_sided": round(pval, 6),
            }
        )
    # Multivariate 5-axis LOEO unit-centroid: MUST refit inside every permutation to prevent nominal inflation
    loeo_folds = _prepare_loeo_folds(axis_mat, eras)
    loeo_scores = _loeo_centroid_scores(loeo_folds, y)
    loeo_auc = _auroc_rank(y, loeo_scores)
    loeo_p = _strata_perm_p_loeo_refit(y, loeo_folds, strata_indices, loeo_auc, rng, MC_PERMS)
    raw_ps.append(loeo_p)
    raw_rows.append(
        {
            "feature": "multivariate_5axis_loeo_centroid",
            "auroc": round(loeo_auc, 4),
            "mean_quan_chinh_khoa": round(float(loeo_scores[y == 1].mean()), 4),
            "mean_van_nghe": round(float(loeo_scores[y == 0].mean()), 4),
            "perm_p_two_sided": round(loeo_p, 6),
        }
    )
    qvals = _bh_fdr(raw_ps)
    for row, q in zip(raw_rows, qvals):
        row["bh_fdr_q"] = q
        row["sig_fdr_005"] = bool(q < 0.05)

    # Peak year check (optional descriptive Spearman on n=566 with peak_year)
    from scipy.stats import spearmanr

    pk_idx = [i for i, p in enumerate(people) if p.get("peak_year") is not None]
    pk_ages = np.array([int(people[i]["peak_year"]) - int(people[i]["birth_date"][:4]) for i in pk_idx], dtype=np.float64)
    rho_pk, p_pk = spearmanr(thanh_ratio[pk_idx], pk_ages)

    # M4: 12-hour robustness sweep (7,200 charts)
    hr_thanh = np.zeros((600, 12), dtype=np.float64)
    hr_styles: list[list[str]] = [[] for _ in range(600)]
    hr_aurocs_thanh: dict[str, float] = {}
    hr_aurocs_primary_axis: dict[str, dict[str, float]] = {}
    for hi, hbr in enumerate(BRANCHES_TVI):
        h_res = [
            _cast_and_verify(*lunar_dates[i], hbr, people[i]["gender"])
            for i in range(600)
        ]
        t_vec = np.array([float(r["thanh_troc"]["thanh_ratio"]) for r in h_res], dtype=np.float64)
        hr_thanh[:, hi] = t_vec
        hr_aurocs_thanh[hbr] = round(_auroc_rank(y, t_vec), 4)
        ax_aucs: dict[str, float] = {}
        for ak in AXES:
            v = np.array([next(a["share_pct"] for a in r["pho_khi_chat"]["axes"] if a["key"] == ak) for r in h_res], dtype=np.float64)
            ax_aucs[ak] = round(_auroc_rank(y, v), 4)
        hr_aurocs_primary_axis[hbr] = ax_aucs
        for i, r in enumerate(h_res):
            hr_styles[i].append(r["pho_khi_chat"]["primary_style_vi"])

    within_sd = float(np.mean(hr_thanh.std(axis=1, ddof=1)))
    between_sd = float(np.std(hr_thanh.mean(axis=1), ddof=1))
    style_flip_pct = float(np.mean([len(set(s)) > 1 for s in hr_styles]) * 100.0)
    mean_unique_styles = float(np.mean([len(set(s)) for s in hr_styles]))
    thanh_hr_vals = list(hr_aurocs_thanh.values())

    m4_hour = {
        "n_charts_swept": 600 * 12,
        "within_person_thanh_sd": round(within_sd, 4),
        "between_person_thanh_mean_sd": round(between_sd, 4),
        "signal_to_hour_noise_ratio": round(between_sd / within_sd if within_sd > 1e-9 else 0.0, 4),
        "primary_style_flips_pct": round(style_flip_pct, 2),
        "mean_unique_primary_styles_per_person": round(mean_unique_styles, 3),
        "thanh_auroc_by_hour": hr_aurocs_thanh,
        "thanh_auroc_min": min(thanh_hr_vals),
        "thanh_auroc_max": max(thanh_hr_vals),
        "thanh_auroc_mean": round(float(np.mean(thanh_hr_vals)), 4),
        "axis_auroc_by_hour": hr_aurocs_primary_axis,
    }

    any_sig = any(r["sig_fdr_005"] for r in raw_rows)
    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "schema_version": "tu_vi_dot430_n600_holistic.v1",
        "zero_llm": True,
        "zero_pii": True,
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "elapsed_s": elapsed,
        "cohort_meta": {
            "source_file": "docs/nghien-cuu-tu-vi/cohort-lich-su-600-wikidata.json",
            "n_total": 600,
            "n_quan_chinh_khoa": int(y.sum()),
            "n_van_nghe": int((y == 0).sum()),
            "n_with_peak_year": len(pk_idx),
            "disjoint_from_cohort_100": bool(cohort["meta"]["disjoint_from_cohort_100"]),
            "excludes_jan1_placeholders": bool(cohort["meta"]["excludes_jan1_placeholders"]),
            "year_stem_count": len({nam_can_chi_am_lich(ld[0])[0] for ld in lunar_dates}),
        },
        "m1_anti_barnum_jaccard": {
            "structural_signature": m1_sig,
            "tier1_plain_text_words": m1_txt,
        },
        "m2_base_rate": m2_base,
        "m3_domain_permutation_fdr": {
            "strata": "era x year_mod_10 (50 strata)",
            "results": raw_rows,
            "any_sig_fdr_005": any_sig,
            "peak_age_spearman_thanh": {
                "n": len(pk_idx),
                "rho": round(float(rho_pk), 4),
                "p_two_sided": round(float(p_pk), 6),
            },
        },
        "m4_hour_uncertainty_sweep": m4_hour,
    }


def main() -> None:
    out = run()
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {OUT_JSON} ({out['elapsed_s']}s)")
    print("M1_SIG_MEAN_J:", out["m1_anti_barnum_jaccard"]["structural_signature"]["mean_jaccard"])
    print("M1_TXT_MEAN_J:", out["m1_anti_barnum_jaccard"]["tier1_plain_text_words"]["mean_jaccard"])
    print("M3_ANY_SIG:", out["m3_domain_permutation_fdr"]["any_sig_fdr_005"])
    for r in out["m3_domain_permutation_fdr"]["results"]:
        print(f"  {r['feature']}: auc={r['auroc']} p={r['perm_p_two_sided']} q={r['bh_fdr_q']}")
    print("M4_STYLE_FLIP_PCT:", out["m4_hour_uncertainty_sweep"]["primary_style_flips_pct"])
    print("M4_SNR:", out["m4_hour_uncertainty_sweep"]["signal_to_hour_noise_ratio"])


if __name__ == "__main__":
    main()
