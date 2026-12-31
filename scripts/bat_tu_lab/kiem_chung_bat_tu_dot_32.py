# -*- coding: utf-8 -*-
"""Đợt 143 — Chuyên khảo 32 (TN71–TN72):
Kiểm toán thiên lệch cấu trúc ghi chép trong 386 lời bình *Trích Thiên Tủy Xiển Vi*:
- TN71: Thiên lệch độ dài chuỗi Đại Vận (`n_full = 0, 1, 2, 3`, `n_moc = 1, 2, 3+`),
  loại mốc (`chi đơn` / `can đơn` / `đủ trụ`), tỷ lệ từ mất mát (`亡/死/卒/不禄`)
  theo `n_full`, và kiểm định CMH phân tầng theo `n_full` / `n_moc` cho `Lục Xung` & `Nạp Âm Năm–Đại Vận`.
- TN72: Kiểm tra đồng nhất `5` hành *Nạp Âm* trụ Năm / trụ Ngày (`χ²`), kiểm định bỏ-từng-hành
  (*leave-one-element-out*) trên `199` dòng đơn chi, so sánh `first_full_only` trên `70` dòng
  đa trụ (`n_full >= 2`), và độ nhạy thứ tự lời bình trong lá (`entry_idx = 0` vs `>= 1`).

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa bất kỳ mã sản phẩm nào.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import EARTHLY_BRANCHES, ELEMENT_CONTROLS, HEAVENLY_STEMS
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG
from engine.bat_tu.lay_cung import nap_am
from engine.bat_tu.nguyen_ly_do import doc_bo_do

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-32.json"

SEED = 20261231
MC_PERMS = 20_000
_DEATH_WORDS = ("亡", "死", "卒", "不禄")
_ELEMENTS = ("mộc", "hỏa", "thổ", "kim", "thủy")


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _is_khac(h1: str, h2: str) -> bool:
    return ELEMENT_CONTROLS[h1] == h2 or ELEMENT_CONTROLS[h2] == h1


def _cmh_2x2(tables: list[tuple[int, int, int, int]]) -> dict[str, Any]:
    num = var = or_num = or_den = 0.0
    for a, b, c, d in tables:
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


def _mc_spearman_row(x: np.ndarray, y: np.ndarray, rng: np.random.Generator) -> dict[str, Any]:
    obs_r, asym_p = stats.spearmanr(x, y)
    abs_r = abs(float(obs_r))
    hits = 0
    # Tối ưu Spearman bằng Pearson trên hạng (rank-transformed) không đổi qua hoán vị
    xr = stats.rankdata(x)
    yr = stats.rankdata(y)
    xc = xr - xr.mean()
    yc = yr - yr.mean()
    denom = float(np.sqrt((xc * xc).sum() * (yc * yc).sum()))
    for _ in range(MC_PERMS):
        yp = rng.permutation(yc)
        r = float((xc * yp).sum() / denom) if denom > 0 else 0.0
        if abs(r) >= abs_r - 1e-12:
            hits += 1
    return {
        "spearman_r": round(float(obs_r), 4),
        "asymptotic_p": round(float(asym_p), 6),
        "mc_p_two_sided": round((hits + 1) / (MC_PERMS + 1), 6),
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


def _strat_table(rows: list[dict[str, Any]], feat_key: str, strata_key: str, vals: list[Any]) -> list[tuple[int, int, int, int]]:
    tables = []
    for v in vals:
        g = [r for r in rows if r[strata_key] == v]
        a = sum(r["tot"] for r in g if r[feat_key])
        b = sum(1 - r["tot"] for r in g if r[feat_key])
        c = sum(r["tot"] for r in g if not r[feat_key])
        d = sum(1 - r["tot"] for r in g if not r[feat_key])
        tables.append((a, b, c, d))
    return tables


def run_all(*, write: bool = False) -> dict[str, Any]:
    raw = doc_bo_do()
    chart_seq: Counter[str] = Counter()
    records: list[dict[str, Any]] = []
    for tru, moc, tot, trich in raw:
        p = _pillars_from_str(tru)
        y_na = nap_am(p["year"]["stem"], p["year"]["branch"])["hanh"]
        d_na = nap_am(p["day"]["stem"], p["day"]["branch"])["hanh"]
        natal_branches = [p[k]["branch"] for k in CAC_TRU]
        van_full = []
        van_branches = []
        for tok in moc:
            parts = tok.split()
            if len(parts) == 2 and parts[0] in HEAVENLY_STEMS and parts[1] in EARTHLY_BRANCHES:
                van_full.append((parts[0], parts[1]))
                van_branches.append(parts[1])
            elif len(parts) == 1 and parts[0] in EARTHLY_BRANCHES:
                van_branches.append(parts[0])
        van_na = [nap_am(s, b)["hanh"] for s, b in van_full]
        xung_any = int(any(frozenset((vb, nb)) in LUC_XUNG for vb in van_branches for nb in natal_branches))
        xung_first_only = int(
            bool(van_branches) and any(frozenset((van_branches[0], nb)) in LUC_XUNG for nb in natal_branches)
        )
        na_y_any = int(any(_is_khac(y_na, vh) for vh in van_na))
        na_y_first_only = int(bool(van_na) and _is_khac(y_na, van_na[0]))
        entry_idx = chart_seq[tru]
        chart_seq[tru] += 1
        n_full = len(van_full)
        n_moc = len(moc)
        if n_full > 0:
            kind = "co_tru_day_du"
        elif van_branches:
            kind = "chi_co_dia_chi"
        else:
            kind = "chi_co_thien_can"
        records.append({
            "tru": tru,
            "tot": int(tot),
            "has_death": int(any(w in trich for w in _DEATH_WORDS)),
            "n_moc": n_moc,
            "n_moc_bin": n_moc if n_moc < 3 else 3,
            "n_full": n_full,
            "n_full_bin": n_full if n_full < 2 else 2,
            "n_branch": len(van_branches),
            "has_branch": int(bool(van_branches)),
            "kind": kind,
            "y_na": y_na,
            "d_na": d_na,
            "xung_any": xung_any,
            "xung_first_only": xung_first_only,
            "na_y_any": na_y_any,
            "na_y_first_only": na_y_first_only,
            "entry_idx": entry_idx,
            "is_first_entry": int(entry_idx == 0),
        })

    rng = np.random.default_rng(SEED)
    by_n_full = {}
    for nf in (0, 1, 2, 3):
        sub = [r for r in records if r["n_full"] == nf]
        by_n_full[str(nf)] = {
            "n": len(sub),
            "fav": sum(r["tot"] for r in sub),
            "fav_pct": _pct(sum(r["tot"] for r in sub), len(sub)),
            "death": sum(r["has_death"] for r in sub),
            "death_pct": _pct(sum(r["has_death"] for r in sub), len(sub)),
        }
    by_n_moc = {}
    for nm, label in ((1, "1"), (2, "2"), (3, "3+")):
        sub = [r for r in records if r["n_moc_bin"] == nm]
        by_n_moc[label] = {
            "n": len(sub),
            "fav": sum(r["tot"] for r in sub),
            "fav_pct": _pct(sum(r["tot"] for r in sub), len(sub)),
            "death": sum(r["has_death"] for r in sub),
            "death_pct": _pct(sum(r["has_death"] for r in sub), len(sub)),
        }
    by_kind = {}
    for k in ("chi_co_thien_can", "chi_co_dia_chi", "co_tru_day_du"):
        sub = [r for r in records if r["kind"] == k]
        by_kind[k] = {
            "n": len(sub),
            "fav": sum(r["tot"] for r in sub),
            "fav_pct": _pct(sum(r["tot"] for r in sub), len(sub)),
            "death": sum(r["has_death"] for r in sub),
            "death_pct": _pct(sum(r["has_death"] for r in sub), len(sub)),
        }

    arr_nf = np.array([r["n_full"] for r in records], dtype=np.float64)
    arr_nm = np.array([r["n_moc"] for r in records], dtype=np.float64)
    arr_tot = np.array([r["tot"] for r in records], dtype=np.float64)
    arr_death = np.array([r["has_death"] for r in records], dtype=np.float64)

    branch_353 = [r for r in records if r["has_branch"] == 1]
    full_269 = [r for r in records if r["n_full"] >= 1]
    single_199 = [r for r in records if r["n_full"] == 1]
    multi_70 = [r for r in records if r["n_full"] >= 2]

    tn71 = {
        "n_rows": len(records),
        "by_n_full": by_n_full,
        "by_n_moc": by_n_moc,
        "by_token_kind": by_kind,
        "trend_n_full_vs_fav": _mc_spearman_row(arr_nf, arr_tot, rng),
        "trend_n_full_vs_death": _mc_spearman_row(arr_nf, arr_death, rng),
        "trend_n_moc_vs_fav": _mc_spearman_row(arr_nm, arr_tot, rng),
        "n_full_ge2_vs_le1_fav": {
            "fav_1": sum(r["tot"] for r in multi_70),
            "n_1": len(multi_70),
            "pct_1": _pct(sum(r["tot"] for r in multi_70), len(multi_70)),
            "fav_0": sum(r["tot"] for r in records if r["n_full"] <= 1),
            "n_0": sum(1 for r in records if r["n_full"] <= 1),
            "pct_0": _pct(sum(r["tot"] for r in records if r["n_full"] <= 1), sum(1 for r in records if r["n_full"] <= 1)),
            "fisher_p": round(float(stats.fisher_exact([
                [sum(r["tot"] for r in multi_70), len(multi_70) - sum(r["tot"] for r in multi_70)],
                [sum(r["tot"] for r in records if r["n_full"] <= 1), sum(1 - r["tot"] for r in records if r["n_full"] <= 1)],
            ])[1]), 6),
        },
        "cmh_xung_353_strat_n_full": _cmh_2x2(_strat_table(branch_353, "xung_any", "n_full_bin", [0, 1, 2])),
        "cmh_xung_353_strat_n_moc": _cmh_2x2(_strat_table(branch_353, "xung_any", "n_moc_bin", [1, 2, 3])),
        "cmh_na_269_strat_n_full": _cmh_2x2(_strat_table(full_269, "na_y_any", "n_full_bin", [1, 2])),
        "cmh_na_269_strat_n_moc": _cmh_2x2(_strat_table(full_269, "na_y_any", "n_moc_bin", [1, 2, 3])),
        "xung_by_n_full": {str(nf): _fisher_pair([r for r in branch_353 if r["n_full_bin"] == nf], "xung_any") for nf in (0, 1, 2)},
        "na_by_n_full": {str(nf): _fisher_pair([r for r in full_269 if r["n_full_bin"] == nf], "na_y_any") for nf in (1, 2)},
    }

    # TN72: Đồng nhất 5 hành Nạp Âm, bỏ-từng-hành, first-pillar-only trên 70 dòng đa trụ, và thứ tự lời bình trong lá
    def _element_table(key: str) -> dict[str, Any]:
        out_el = {}
        cont = []
        for el in _ELEMENTS:
            g = [r["tot"] for r in records if r[key] == el]
            out_el[el] = {"fav": sum(g), "n": len(g), "pct": _pct(sum(g), len(g))}
            cont.append([sum(g), len(g) - sum(g)])
        chi2, p_val, _, _ = stats.chi2_contingency(cont)
        return {"by_element": out_el, "chi2": round(float(chi2), 4), "p_value": round(float(p_val), 6)}

    lomo_y_na = {}
    for drop_el in _ELEMENTS:
        sub = [r for r in single_199 if r["y_na"] != drop_el]
        lomo_y_na[f"bo_{drop_el}"] = _fisher_pair(sub, "na_y_any")

    tn72 = {
        "year_nap_am_386": _element_table("y_na"),
        "day_nap_am_386": _element_table("d_na"),
        "leave_one_year_element_out_199": lomo_y_na,
        "multi_70_na_any_vs_first": {
            "any_full_pillar": _fisher_pair(multi_70, "na_y_any"),
            "first_full_pillar_only": _fisher_pair(multi_70, "na_y_first_only"),
        },
        "multi_70_xung_any_vs_first": {
            "any_branch": _fisher_pair(multi_70, "xung_any"),
            "first_branch_only": _fisher_pair(multi_70, "xung_first_only"),
        },
        "entry_order_386": {
            "first_entry_per_chart": {
                "n": sum(1 for r in records if r["is_first_entry"] == 1),
                "fav": sum(r["tot"] for r in records if r["is_first_entry"] == 1),
                "pct": _pct(sum(r["tot"] for r in records if r["is_first_entry"] == 1), sum(1 for r in records if r["is_first_entry"] == 1)),
            },
            "later_entries_per_chart": {
                "n": sum(1 for r in records if r["is_first_entry"] == 0),
                "fav": sum(r["tot"] for r in records if r["is_first_entry"] == 0),
                "pct": _pct(sum(r["tot"] for r in records if r["is_first_entry"] == 0), sum(1 for r in records if r["is_first_entry"] == 0)),
            },
            "fisher_p": _fisher_pair(records, "is_first_entry")["fisher_p"],
        },
        "entry_order_first_219_only": {
            "xung_in_branch_rows": _fisher_pair([r for r in branch_353 if r["is_first_entry"] == 1], "xung_any"),
            "na_in_single_199": _fisher_pair([r for r in single_199 if r["is_first_entry"] == 1], "na_y_any"),
        },
    }

    out = {
        "dot": 32,
        "scope": "Kiểm toán thiên lệch độ dài ghi chép Đại Vận (n_full, n_moc, tỷ lệ từ mất mát), CMH phân tầng theo độ dài, tính đồng nhất 5 hành Nạp Âm, leave-one-element-out và thứ tự lời bình trên 386 dòng Trích Thiên Tủy",
        "zero_pii": True,
        "zero_llm": True,
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "tn71_truncation_and_length_bias": tn71,
        "tn72_element_and_order_sensitivity": tn72,
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    t71 = r["tn71_truncation_and_length_bias"]
    print(
        f"OK dot 32: n_full trend r={t71['trend_n_full_vs_fav']['spearman_r']} "
        f"p={t71['trend_n_full_vs_fav']['mc_p_two_sided']} | "
        f"cmh_xung p={t71['cmh_xung_353_strat_n_full']['p_two_sided']} | "
        f"cmh_na p={t71['cmh_na_269_strat_n_full']['p_two_sided']}"
    )
