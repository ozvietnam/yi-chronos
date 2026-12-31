# -*- coding: utf-8 -*-
"""Đợt 129 — Chuyên khảo 26 (TN59–TN60):
Giải phẫu cơ chế tín hiệu `Lục Xung` giữa Đại Vận và bản mệnh trên 386 lời bình
*Trích Thiên Tủy Xiển Vi* (353 dòng có Địa chi Đại Vận, 283 dòng đơn chi):
- TN59: Phân tách `van_xung_natal` theo:
  1) 3 vùng cường độ bản mệnh (`<40%`, `40–80%`, `>=80%`) kèm kiểm định phân tầng
     Cochran–Mantel–Haenszel (CMH) khử nhiễu cường độ lá số.
  2) 3 nhóm cặp xung (Tứ Chính, Tứ Sinh, Tứ Khố) và chi tiết cả 6 cặp Lục Xung.
  3) Độ lặp chi bị xung (1 vs >=2 chi bản mệnh).
  4) Thử bác bỏ giả thuyết *"xung khứ Kỵ thần là tốt"* theo cả `Phù ức` (`353`/`283` dòng)
     lẫn nhãn *Dụng thần* gốc của Nhậm Thiết Tiều (`85` dòng khớp `vi_du_trich_thien_tuy.py`).
- TN60: Đối chiếu trực tiếp bằng `Leave-One-Chart-Out CV` (chống học vẹt) và kiểm định
  `McNemar` chính xác giữa:
  - Luật `Phù ức` tuyến tính (`50%`),
  - Luật lật ngưỡng `80%` (`Flip80`),
  - Luật đơn giản chỉ dựa trên `Lục Xung` (`0` nếu xung, `1` nếu không xung),
  - Hồi quy logistic `LOOCV` kết hợp (`Lục Xung` + `Phù ức`) so với chỉ `Lục Xung`.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import EARTHLY_BRANCHES, ELEMENT_GENERATES, STEM_ELEMENT
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG, TANG_CAN_DO, tinh_do_vuong
from engine.bat_tu.nguyen_ly_do import doc_bo_do
from engine.bat_tu.vi_du_trich_thien_tuy import DUNG_THAN as TTT_DT

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-26.json"

_TU_CHINH = frozenset({frozenset({"Tý", "Ngọ"}), frozenset({"Mão", "Dậu"})})
_TU_SINH = frozenset({frozenset({"Dần", "Thân"}), frozenset({"Tỵ", "Hợi"})})
_TU_KHO = frozenset({frozenset({"Thìn", "Tuất"}), frozenset({"Sửu", "Mùi"})})
_SIX_PAIRS = (
    ("Tý", "Ngọ"), ("Mão", "Dậu"),
    ("Dần", "Thân"), ("Tỵ", "Hợi"),
    ("Thìn", "Tuất"), ("Sửu", "Mùi"),
)


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _van_minh_share(moc: list[str], dm_el: str) -> float:
    tot_w = 0.0
    mw = 0.0
    for tok in moc:
        parts = tok.split()
        for ch in parts:
            if ch in STEM_ELEMENT:
                tot_w += 1.0
                el = STEM_ELEMENT[ch]
                if el == dm_el or ELEMENT_GENERATES[el] == dm_el:
                    mw += 1.0
            else:
                tang = TANG_CAN_DO[ch]
                td = sum(d for _, d in tang)
                wb = 1.5 if len(parts) == 2 else 1.0
                for can, d in tang:
                    w = wb * d / td
                    tot_w += w
                    el = STEM_ELEMENT[can]
                    if el == dm_el or ELEMENT_GENERATES[el] == dm_el:
                        mw += w
    return mw / tot_w if tot_w else 0.5


def _group_stat(sub: list[dict[str, Any]]) -> dict[str, Any]:
    k = sum(r["tot"] for r in sub)
    n = len(sub)
    return {"fav": k, "n": n, "pct": _pct(k, n)}


def _pair_fisher(a: list[dict[str, Any]], b: list[dict[str, Any]]) -> dict[str, Any]:
    ka, na = sum(r["tot"] for r in a), len(a)
    kb, nb = sum(r["tot"] for r in b), len(b)
    p = float(stats.fisher_exact([[ka, na - ka], [kb, nb - kb]])[1]) if (na and nb) else 1.0
    return {
        "fav_1": ka, "n_1": na, "pct_1": _pct(ka, na),
        "fav_0": kb, "n_0": nb, "pct_0": _pct(kb, nb),
        "diff_pp": round(100.0 * (ka / na - kb / nb), 2) if (na and nb) else 0.0,
        "fisher_p_two_sided": round(p, 6),
    }


def _cmh_test(strata: list[tuple[int, int, int, int]]) -> dict[str, Any]:
    """Kiểm định Cochran–Mantel–Haenszel (2×2×K) với hiệu chỉnh liên tục."""
    num = 0.0
    var = 0.0
    or_num = 0.0
    or_den = 0.0
    for a, b, c, d in strata:
        n = a + b + c + d
        if n <= 1:
            continue
        r1 = a + b
        r0 = c + d
        c1 = a + c
        c0 = b + d
        num += a - (r1 * c1) / n
        var += (r1 * r0 * c1 * c0) / (n * n * (n - 1))
        or_num += (a * d) / n
        or_den += (b * c) / n
    chi2 = ((abs(num) - 0.5) ** 2 / var) if var > 0 else 0.0
    p = float(stats.chi2.sf(chi2, 1)) if var > 0 else 1.0
    common_or = (or_num / or_den) if or_den > 0 else 0.0
    return {
        "cmh_chi2_cc": round(chi2, 4),
        "cmh_p_two_sided": round(p, 6),
        "common_odds_ratio": round(common_or, 4),
    }


def _mcnemar_exact(ok_a: list[bool], ok_b: list[bool]) -> dict[str, Any]:
    a_only = sum(1 for x, y in zip(ok_a, ok_b) if x and not y)
    b_only = sum(1 for x, y in zip(ok_a, ok_b) if y and not x)
    disc = a_only + b_only
    p = float(stats.binomtest(a_only, disc, 0.5, alternative="two-sided").pvalue) if disc else 1.0
    return {
        "a_only_correct": a_only,
        "b_only_correct": b_only,
        "discordant_n": disc,
        "mcnemar_p_two_sided": round(p, 6),
    }


def _fit_logreg_newton(X: np.ndarray, y: np.ndarray, l2: float = 0.5, steps: int = 25) -> np.ndarray:
    """Hồi quy logistic L2 chuẩn Newton–Raphson (0 phụ thuộc sklearn)."""
    w = np.zeros(X.shape[1], dtype=np.float64)
    reg = np.eye(X.shape[1], dtype=np.float64) * l2
    reg[0, 0] = 0.0  # không phạt hệ số chặn
    for _ in range(steps):
        z = np.clip(X @ w, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        g = X.T @ (p - y) + reg @ w
        W = p * (1.0 - p)
        H = (X.T * W) @ X + reg
        step = np.linalg.solve(H, g)
        w -= step
        if float(np.max(np.abs(step))) < 1e-8:
            break
    return w


def _build_rows() -> list[dict[str, Any]]:
    dt_map = {tru: el for _pg, tru, el in TTT_DT}
    rows: list[dict[str, Any]] = []
    for tru, moc, tot, _trich in doc_bo_do():
        vbr = [c for t in moc for c in t.split() if c in EARTHLY_BRANCHES]
        if not vbr:
            continue
        parts = [p.strip().split() for p in tru.split("|")]
        p = {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}
        nbr = [b for _, b in parts]
        dv = tinh_do_vuong(p)
        phe = float(dv["ty_le_phe_minh"])
        dm_el = STEM_ELEMENT[p["day"]["stem"]]
        vm = _van_minh_share(moc, dm_el)
        clashed = [n for n in nbr if any(frozenset((v, n)) in LUC_XUNG for v in vbr)]
        pairs_hit = {frozenset((v, n)) for v in vbr for n in nbr if frozenset((v, n)) in LUC_XUNG}

        def _is_minh(el: str) -> bool:
            return el == dm_el or ELEMENT_GENERATES[el] == dm_el

        hit_ky = any(_is_minh(STEM_ELEMENT[TANG_CAN_DO[n][0][0]]) == (phe >= 50.0) for n in clashed)
        hit_dung = any(_is_minh(STEM_ELEMENT[TANG_CAN_DO[n][0][0]]) != (phe >= 50.0) for n in clashed)
        ttt_dt_el = dt_map.get(tru)
        hit_ttt_dt = (
            any(STEM_ELEMENT[TANG_CAN_DO[n][0][0]] == ttt_dt_el for n in clashed)
            if (ttt_dt_el and clashed) else None
        )
        band = "lt40" if phe < 40.0 else ("40_80" if phe < 80.0 else "ge80")
        rows.append({
            "tru": tru,
            "nv": len(vbr),
            "tot": int(tot),
            "phe": phe,
            "band": band,
            "van_minh": vm,
            "xung": len(clashed) > 0,
            "n_clashed": len(clashed),
            "pairs_hit": pairs_hit,
            "tu_chinh": bool(pairs_hit & _TU_CHINH),
            "tu_sinh": bool(pairs_hit & _TU_SINH),
            "tu_kho": bool(pairs_hit & _TU_KHO),
            "hit_ky_only": hit_ky and not hit_dung,
            "hit_dung_only": hit_dung and not hit_ky,
            "hit_ttt_dt": hit_ttt_dt,
            "pred_phu_uc": bool((50.0 - phe) * (vm - 0.5) > 0),
            "pred_flip80": bool(((50.0 - phe) * (vm - 0.5) > 0) if phe < 80.0 else (vm > 0.5)),
            "pred_no_xung": len(clashed) == 0,
        })
    return rows


def _tn59_decompose(rows: list[dict[str, Any]], label: str) -> dict[str, Any]:
    bands_out: dict[str, Any] = {}
    cmh_strata: list[tuple[int, int, int, int]] = []
    for b_key in ("lt40", "40_80", "ge80"):
        x1 = [r for r in rows if r["band"] == b_key and r["xung"]]
        x0 = [r for r in rows if r["band"] == b_key and not r["xung"]]
        bands_out[b_key] = _pair_fisher(x1, x0)
        a, b = sum(r["tot"] for r in x1), len(x1) - sum(r["tot"] for r in x1)
        c, d = sum(r["tot"] for r in x0), len(x0) - sum(r["tot"] for r in x0)
        cmh_strata.append((a, b, c, d))

    six_pairs = {}
    for s1, s2 in _SIX_PAIRS:
        fs = frozenset((s1, s2))
        sub = [r for r in rows if fs in r["pairs_hit"]]
        six_pairs[f"{s1}-{s2}"] = _group_stat(sub)

    ttt_sub = [r for r in rows if r["hit_ttt_dt"] is not None]
    ttt_hit_dt = [r for r in ttt_sub if r["hit_ttt_dt"] is True]
    ttt_hit_other = [r for r in ttt_sub if r["hit_ttt_dt"] is False]

    return {
        "scope": label,
        "n_rows": len(rows),
        "no_xung": _group_stat([r for r in rows if not r["xung"]]),
        "any_xung": _group_stat([r for r in rows if r["xung"]]),
        "by_strength_band": bands_out,
        "cmh_stratified_by_band": _cmh_test(cmh_strata),
        "by_clash_class": {
            "tu_chinh": _group_stat([r for r in rows if r["tu_chinh"]]),
            "tu_sinh": _group_stat([r for r in rows if r["tu_sinh"]]),
            "tu_kho": _group_stat([r for r in rows if r["tu_kho"]]),
        },
        "six_clash_pairs": six_pairs,
        "by_multiplicity": {
            "clashes_1_natal": _group_stat([r for r in rows if r["n_clashed"] == 1]),
            "clashes_ge2_natal": _group_stat([r for r in rows if r["n_clashed"] >= 2]),
        },
        "phu_uc_ky_vs_dung": _pair_fisher(
            [r for r in rows if r["hit_ky_only"]],
            [r for r in rows if r["hit_dung_only"]],
        ),
        "ttt_own_dung_than_clash_small_n": _pair_fisher(ttt_hit_dt, ttt_hit_other),
    }


def _tn60_loocv_models(rows: list[dict[str, Any]], label: str) -> dict[str, Any]:
    y = np.array([r["tot"] for r in rows], dtype=np.float64)
    charts = np.array([r["tru"] for r in rows])
    uniq_charts = sorted(set(charts.tolist()))

    # Các quy tắc không tham số
    ok_pu = [r["pred_phu_uc"] == bool(r["tot"]) for r in rows]
    ok_80 = [r["pred_flip80"] == bool(r["tot"]) for r in rows]
    ok_nx = [r["pred_no_xung"] == bool(r["tot"]) for r in rows]

    # Hồi quy logistic ngoài mẫu theo lá (Leave-One-Chart-Out CV)
    pu_feat = np.array([(50.0 - r["phe"]) * (r["van_minh"] - 0.5) / 50.0 for r in rows], dtype=np.float64)
    x_feat = np.array([1.0 if r["xung"] else 0.0 for r in rows], dtype=np.float64)
    X_xung = np.column_stack([np.ones(len(rows)), x_feat])
    X_both = np.column_stack([np.ones(len(rows)), x_feat, pu_feat])
    X_pu = np.column_stack([np.ones(len(rows)), pu_feat])

    preds_xung = np.zeros(len(rows), dtype=np.float64)
    preds_both = np.zeros(len(rows), dtype=np.float64)
    preds_pu = np.zeros(len(rows), dtype=np.float64)

    for c in uniq_charts:
        te = charts == c
        tr = ~te
        preds_xung[te] = 1.0 / (1.0 + np.exp(-np.clip(X_xung[te] @ _fit_logreg_newton(X_xung[tr], y[tr]), -30, 30)))
        preds_both[te] = 1.0 / (1.0 + np.exp(-np.clip(X_both[te] @ _fit_logreg_newton(X_both[tr], y[tr]), -30, 30)))
        preds_pu[te] = 1.0 / (1.0 + np.exp(-np.clip(X_pu[te] @ _fit_logreg_newton(X_pu[tr], y[tr]), -30, 30)))

    def _metrics(probs: np.ndarray) -> dict[str, Any]:
        eps = 1e-12
        pc = np.clip(probs, eps, 1.0 - eps)
        ll = float(-np.mean(y * np.log(pc) + (1.0 - y) * np.log(1.0 - pc)))
        brier = float(np.mean((probs - y) ** 2))
        ok = (probs >= 0.5) == (y == 1.0)
        # Mann–Whitney U -> AUROC chính xác
        pos_p = probs[y == 1.0]
        neg_p = probs[y == 0.0]
        u = float(stats.mannwhitneyu(pos_p, neg_p, alternative="two-sided").statistic)
        auroc = u / (len(pos_p) * len(neg_p))
        return {
            "correct": int(ok.sum()),
            "n": len(rows),
            "acc_pct": _pct(int(ok.sum()), len(rows)),
            "auroc": round(auroc, 4),
            "log_loss": round(ll, 4),
            "brier": round(brier, 4),
        }

    # 5-fold GroupKFold (cố định hạt giống) để khử hiệu ứng đảo hạng tie-inversion của LOOCV trên đặc trưng nhị phân
    rng = np.random.default_rng(20261231)
    shuffled_charts = list(uniq_charts)
    rng.shuffle(shuffled_charts)
    chart_fold = {c: idx % 5 for idx, c in enumerate(shuffled_charts)}
    folds = np.array([chart_fold[c] for c in charts], dtype=np.int32)
    gk_xung = np.zeros(len(rows), dtype=np.float64)
    gk_pu = np.zeros(len(rows), dtype=np.float64)
    gk_both = np.zeros(len(rows), dtype=np.float64)
    for f in range(5):
        te = folds == f
        tr = ~te
        gk_xung[te] = 1.0 / (1.0 + np.exp(-np.clip(X_xung[te] @ _fit_logreg_newton(X_xung[tr], y[tr]), -30, 30)))
        gk_pu[te] = 1.0 / (1.0 + np.exp(-np.clip(X_pu[te] @ _fit_logreg_newton(X_pu[tr], y[tr]), -30, 30)))
        gk_both[te] = 1.0 / (1.0 + np.exp(-np.clip(X_both[te] @ _fit_logreg_newton(X_both[tr], y[tr]), -30, 30)))

    # Phân tách hiệu ứng `phe >= 80%` khi không xung vs có xung
    hi_nx = [r for r in rows if r["phe"] >= 80.0 and not r["xung"]]
    hi_x = [r for r in rows if r["phe"] >= 80.0 and r["xung"]]

    return {
        "scope": label,
        "n_charts": len(uniq_charts),
        "n_rows": len(rows),
        "rule_accuracy": {
            "phu_uc_50": {"correct": sum(ok_pu), "n": len(rows), "pct": _pct(sum(ok_pu), len(rows))},
            "flip_80": {"correct": sum(ok_80), "n": len(rows), "pct": _pct(sum(ok_80), len(rows))},
            "no_xung_only": {"correct": sum(ok_nx), "n": len(rows), "pct": _pct(sum(ok_nx), len(rows))},
        },
        "mcnemar_no_xung_vs_phu_uc": _mcnemar_exact(ok_nx, ok_pu),
        "mcnemar_no_xung_vs_flip80": _mcnemar_exact(ok_nx, ok_80),
        "loocv_logistic": {
            "xung_only": _metrics(preds_xung),
            "phu_uc_only": _metrics(preds_pu),
            "xung_plus_phu_uc": _metrics(preds_both),
        },
        "group_kfold_5_logistic": {
            "xung_only": _metrics(gk_xung),
            "phu_uc_only": _metrics(gk_pu),
            "xung_plus_phu_uc": _metrics(gk_both),
        },
        "in_sample_xung_auroc": round(
            float(stats.mannwhitneyu(x_feat[y == 1.0], x_feat[y == 0.0], alternative="two-sided").statistic)
            / (float((y == 1.0).sum()) * float((y == 0.0).sum())) * -1.0 + 1.0,
            4,
        ),
        "phe_ge_80_breakdown": {
            "no_xung_fav": _group_stat(hi_nx),
            "xung_fav": _group_stat(hi_x),
            "no_xung_tong_acc": {"correct": sum(1 for r in hi_nx if (r["van_minh"] > 0.5) == bool(r["tot"])), "n": len(hi_nx)},
            "xung_tong_acc": {"correct": sum(1 for r in hi_x if (r["van_minh"] > 0.5) == bool(r["tot"])), "n": len(hi_x)},
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    rows = _build_rows()
    single = [r for r in rows if r["nv"] == 1]
    out: dict[str, Any] = {
        "dot": 26,
        "scope": "Giải phẫu cơ chế tín hiệu Lục Xung Đại Vận trên 353 dòng (283 đơn chi) Trích Thiên Tủy Xiển Vi: phân tầng CMH theo độ vượng, 3 nhóm/6 cặp xung, Phù ức & nhãn Dụng thần gốc, đối chiếu LOOCV",
        "zero_pii": True,
        "zero_llm": True,
        "tn59_all_branch_rows": _tn59_decompose(rows, "all_353_branch_rows"),
        "tn59_single_decade_rows": _tn59_decompose(single, "single_decade_283_rows"),
        "tn60_all_branch_rows": _tn60_loocv_models(rows, "all_353_branch_rows"),
        "tn60_single_decade_rows": _tn60_loocv_models(single, "single_decade_283_rows"),
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = run_all(write=True)
    m60 = res["tn60_single_decade_rows"]
    print(
        f"OK dot 26: all={res['tn59_all_branch_rows']['n_rows']} "
        f"single={res['tn59_single_decade_rows']['n_rows']} "
        f"CMH_single_p={res['tn59_single_decade_rows']['cmh_stratified_by_band']['cmh_p_two_sided']} "
        f"LOOCV_single_no_xung={m60['rule_accuracy']['no_xung_only']['pct']}% "
        f"vs_PhuUc={m60['rule_accuracy']['phu_uc_50']['pct']}%"
    )
