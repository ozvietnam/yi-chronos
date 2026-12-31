# -*- coding: utf-8 -*-
"""Đợt 144 — Chuyên khảo 33 (TN73–TN74):
Đấu trường 4 quy tắc cổ điển trên tập SẠCH CỤM (`219` câu đầu tiên mỗi lá, `202` có Địa chi)
và phân tầng độ dài ghi chép (`n_full = 0, 1, 2+`) trong *Trích Thiên Tủy Xiển Vi*:
- TN73: Đối sánh trực diện 4 quy tắc (`Phù ức` tuyến tính, `Cực vượng / Tòng >= 80%`,
  `Điều hầu` phần tử đầu `BANG_DIEU_HAU`, và `Lục Xung` thuần túy) kèm kiểm định `McNemar`
  trên `386/353`, `first_219/202`, `n_full == 0`, `n_full == 1`, `n_full >= 2`.
- TN74: Kiểm chứng thứ tự thời gian tiểu sử của `doc_bo_do()` (`death_word%` ở `entry_idx == 0`
  so với `entry_idx >= 1`, `entry_idx == 2+`) và phân rã `n_full` theo thứ tự câu.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa bất kỳ mã sản phẩm nào.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from scipy import stats

from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS, STEM_ELEMENT
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU, CHI_CUA_THANG
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG, tinh_do_vuong
from engine.bat_tu.nguyen_ly_do import HANH, _hanh_cua_van, doc_bo_do, vai_cua

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-33.json"

_DEATH_WORDS = ("亡", "死", "卒", "不禄")


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


def _mcnemar_exact(pred_a: list[int], pred_b: list[int], y: list[int]) -> dict[str, Any]:
    a_only = sum(1 for a, b, t in zip(pred_a, pred_b, y) if (a == t) and (b != t))
    b_only = sum(1 for a, b, t in zip(pred_a, pred_b, y) if (b == t) and (a != t))
    n_disc = a_only + b_only
    p_val = float(stats.binomtest(a_only, n_disc, 0.5).pvalue) if n_disc else 1.0
    return {"a_only": a_only, "b_only": b_only, "p_two_sided": round(p_val, 6)}


def _eval_rule(sub: list[dict[str, Any]], key: str) -> dict[str, Any]:
    n = len(sub)
    preds = [r[key] for r in sub]
    ys = [r["tot"] for r in sub]
    corr = sum(int(p == y) for p, y in zip(preds, ys))
    a = [y for p, y in zip(preds, ys) if p == 1]
    b = [y for p, y in zip(preds, ys) if p == 0]
    fp = float(stats.fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]])[1]) if (a and b) else 1.0
    return {
        "n": n,
        "correct": corr,
        "acc_pct": _pct(corr, n),
        "fav_pred1_pct": _pct(sum(a), len(a)),
        "fav_pred0_pct": _pct(sum(b), len(b)),
        "diff_pp": round(100.0 * (sum(a) / len(a) - sum(b) / len(b)), 2) if (a and b) else 0.0,
        "fisher_p": round(fp, 6),
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    raw = doc_bo_do()
    chart_seq: Counter[str] = Counter()
    chart_cache: dict[str, tuple[float, str, tuple[str, ...]]] = {}
    records: list[dict[str, Any]] = []
    for tru, moc, tot, trich in raw:
        if tru not in chart_cache:
            p = _pillars_from_str(tru)
            phe = float(tinh_do_vuong(p)["ty_le_phe_minh"])
            nc = p["day"]["stem"]
            thang = CHI_CUA_THANG.index(p["month"]["branch"]) + 1
            dh_stems = BANG_DIEU_HAU[(nc, thang)][0]
            chart_cache[tru] = (phe, nc, dh_stems)
        phe, nc, dh_stems = chart_cache[tru]
        nc_el = STEM_ELEMENT[nc]
        w_el = _hanh_cua_van(moc)
        w_phe = sum(v for h, v in w_el.items() if vai_cua(h, nc_el) in ("ti_kiep", "an"))
        # Quy tắc 1: Phù ức tuyến tính (<50% yếu -> thích phe mình; >=50% mạnh -> thích phe khác)
        pred_phu_uc = int(w_phe >= 0.5) if phe < 50.0 else int(w_phe < 0.5)
        # Quy tắc 2: Lật pha Cực vượng >= 80% (từ Vòng 8)
        pred_tong80 = int(w_phe >= 0.5) if (phe < 50.0 or phe >= 80.0) else int(w_phe < 0.5)
        # Quy tắc 3: Điều hầu (so khớp phần tử đầu tiên của bảng điều hầu vs bất kỳ can nào trong bảng)
        dh_primary_el = STEM_ELEMENT[dh_stems[0]]
        dh_any_els = {STEM_ELEMENT[s] for s in dh_stems}
        dom_el = max(HANH, key=lambda h: w_el[h])
        pred_dh_primary = int(w_el[dh_primary_el] >= 0.25 or dom_el == dh_primary_el)
        pred_dh_any = int(dom_el in dh_any_els)

        p = _pillars_from_str(tru)
        natal_branches = [p[k]["branch"] for k in CAC_TRU]
        van_branches = []
        n_full = 0
        for tok in moc:
            parts = tok.split()
            if len(parts) == 2 and parts[0] in HEAVENLY_STEMS and parts[1] in EARTHLY_BRANCHES:
                n_full += 1
                van_branches.append(parts[1])
            elif len(parts) == 1 and parts[0] in EARTHLY_BRANCHES:
                van_branches.append(parts[0])
        has_branch = int(bool(van_branches))
        xung_any = int(any(frozenset((vb, nb)) in LUC_XUNG for vb in van_branches for nb in natal_branches))
        pred_no_xung = 1 - xung_any

        entry_idx = chart_seq[tru]
        chart_seq[tru] += 1
        records.append({
            "tru": tru,
            "tot": int(tot),
            "has_death": int(any(w in trich for w in _DEATH_WORDS)),
            "phe": phe,
            "is_tong80": int(phe >= 80.0),
            "has_branch": has_branch,
            "n_full": n_full,
            "n_full_bin": n_full if n_full < 2 else 2,
            "entry_idx": entry_idx,
            "entry_bin": entry_idx if entry_idx < 2 else 2,
            "pred_phu_uc": pred_phu_uc,
            "pred_tong80": pred_tong80,
            "pred_dh_primary": pred_dh_primary,
            "pred_dh_any": pred_dh_any,
            "pred_no_xung": pred_no_xung,
        })

    def _arena(sub: list[dict[str, Any]], include_xung: bool = True) -> dict[str, Any]:
        out_a: dict[str, Any] = {
            "n": len(sub),
            "phu_uc": _eval_rule(sub, "pred_phu_uc"),
            "tong80": _eval_rule(sub, "pred_tong80"),
            "dieu_hau_primary": _eval_rule(sub, "pred_dh_primary"),
            "dieu_hau_any": _eval_rule(sub, "pred_dh_any"),
        }
        ys = [r["tot"] for r in sub]
        out_a["mcnemar_tong80_vs_phu_uc"] = _mcnemar_exact(
            [r["pred_tong80"] for r in sub], [r["pred_phu_uc"] for r in sub], ys
        )
        if include_xung:
            out_a["no_xung"] = _eval_rule(sub, "pred_no_xung")
            out_a["mcnemar_no_xung_vs_phu_uc"] = _mcnemar_exact(
                [r["pred_no_xung"] for r in sub], [r["pred_phu_uc"] for r in sub], ys
            )
            out_a["mcnemar_no_xung_vs_tong80"] = _mcnemar_exact(
                [r["pred_no_xung"] for r in sub], [r["pred_tong80"] for r in sub], ys
            )
        return out_a

    all_386 = records
    branch_353 = [r for r in records if r["has_branch"] == 1]
    first_219 = [r for r in records if r["entry_idx"] == 0]
    first_202 = [r for r in branch_353 if r["entry_idx"] == 0]
    b_nf0 = [r for r in branch_353 if r["n_full_bin"] == 0]
    b_nf1 = [r for r in branch_353 if r["n_full_bin"] == 1]
    b_nf2 = [r for r in branch_353 if r["n_full_bin"] == 2]
    tong80_rows = [r for r in records if r["is_tong80"] == 1]

    tn73 = {
        "all_386": _arena(all_386, include_xung=False),
        "branch_353": _arena(branch_353, include_xung=True),
        "first_219_clean_cluster": _arena(first_219, include_xung=False),
        "first_202_branch_clean_cluster": _arena(first_202, include_xung=True),
        "branch_n_full_0_84": _arena(b_nf0, include_xung=True),
        "branch_n_full_1_199": _arena(b_nf1, include_xung=True),
        "branch_n_full_ge2_70": _arena(b_nf2, include_xung=True),
        "tong80_subset_only": {
            "n_all": len(tong80_rows),
            "n_first_entry": sum(r["entry_idx"] == 0 for r in tong80_rows),
            "phu_uc_all": _eval_rule(tong80_rows, "pred_phu_uc"),
            "tong80_all": _eval_rule(tong80_rows, "pred_tong80"),
            "tong80_first_only": _eval_rule([r for r in tong80_rows if r["entry_idx"] == 0], "pred_tong80"),
        },
    }

    # TN74: Xác thực thứ tự thời gian tiểu sử của doc_bo_do() (tỷ lệ tử vong & độ dài n_full theo entry_idx)
    by_entry = {}
    for eb, label in ((0, "0"), (1, "1"), (2, "2+")):
        sub = [r for r in records if r["entry_bin"] == eb]
        by_entry[label] = {
            "n": len(sub),
            "fav": sum(r["tot"] for r in sub),
            "fav_pct": _pct(sum(r["tot"] for r in sub), len(sub)),
            "death": sum(r["has_death"] for r in sub),
            "death_pct": _pct(sum(r["has_death"] for r in sub), len(sub)),
            "n_full_ge2": sum(r["n_full"] >= 2 for r in sub),
            "n_full_ge2_pct": _pct(sum(r["n_full"] >= 2 for r in sub), len(sub)),
        }
    e0 = [r for r in records if r["entry_idx"] == 0]
    e1p = [r for r in records if r["entry_idx"] >= 1]
    death_fp = float(stats.fisher_exact([
        [sum(r["has_death"] for r in e0), sum(1 - r["has_death"] for r in e0)],
        [sum(r["has_death"] for r in e1p), sum(1 - r["has_death"] for r in e1p)],
    ])[1])
    nf2_fp = float(stats.fisher_exact([
        [sum(r["n_full"] >= 2 for r in e0), sum(r["n_full"] < 2 for r in e0)],
        [sum(r["n_full"] >= 2 for r in e1p), sum(r["n_full"] < 2 for r in e1p)],
    ])[1])

    tn74 = {
        "by_entry_idx": by_entry,
        "entry_0_vs_ge1_death_diff_pp": round(
            100.0 * (sum(r["has_death"] for r in e1p) / len(e1p) - sum(r["has_death"] for r in e0) / len(e0)), 2
        ),
        "entry_0_vs_ge1_death_fisher_p": round(death_fp, 6),
        "entry_0_vs_ge1_n_full_ge2_diff_pp": round(
            100.0 * (sum(r["n_full"] >= 2 for r in e0) / len(e0) - sum(r["n_full"] >= 2 for r in e1p) / len(e1p)), 2
        ),
        "entry_0_vs_ge1_n_full_ge2_fisher_p": round(nf2_fp, 6),
    }

    out = {
        "dot": 33,
        "scope": "Đấu trường 4 quy tắc cổ điển (Phù ức, Tòng >=80%, Điều hầu, Lục Xung) trên tập sạch cụm (219/202 câu đầu tiên mỗi lá) và từng tầng độ dài n_full (0/1/2+), cùng xác thực thứ tự tiểu sử doc_bo_do()",
        "zero_pii": True,
        "zero_llm": True,
        "tn73_four_rule_arena": tn73,
        "tn74_entry_order_biography_check": tn74,
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    f = r["tn73_four_rule_arena"]["first_202_branch_clean_cluster"]
    print(
        f"OK dot 33: first_202 acc — phu_uc={f['phu_uc']['acc_pct']}% "
        f"tong80={f['tong80']['acc_pct']}% dh={f['dieu_hau_primary']['acc_pct']}% "
        f"no_xung={f['no_xung']['acc_pct']}% | death_p={r['tn74_entry_order_biography_check']['entry_0_vs_ge1_death_fisher_p']}"
    )
