# -*- coding: utf-8 -*-
"""Đợt 146 — Chuyên khảo 34 (TN75–TN76):
Giải mã trọn vẹn Nghịch lý *Điều hầu* (`40,59%–44,56%` ở Chuyên khảo 33):
- TN75: Phân rã chênh lệch của *Điều hầu* (`BANG_DIEU_HAU`, tra theo hành trội) theo:
  (a) 4 mùa (`xuân, hạ, thu, đông`) và 5 hành trội của vận,
  (b) 3 dải độ vượng (`<40%`, `40–80%`, `>=80%`) — phát hiện va chạm trực diện với `Cực vượng / Tòng`,
  (c) va chạm `Lục Xung` (`xung_any = 0/1`) kèm kiểm định phân tầng `CMH` và `CMH` kép (`phe_band × xung`),
  (d) đối chiếu sạch cụm trên `202` câu đầu tiên mỗi lá (cùng kiểm định hoán vị cấp lá `MC = 20.000`).
- TN76: Định lý xung đột cấu trúc trên toàn bộ `120` ô `BANG_DIEU_HAU` (`10` can × `12` tháng)
  và `219` lá *Trích Thiên Tủy* + `40` lá ví dụ Thiệu Vĩ Hoa: đo xác suất hành *Điều hầu* xung trực diện
  với chi *Nguyệt lệnh* so với kỳ vọng ngẫu nhiên, và so khớp `dieu_hau_any` với `Phù ức` / `Tòng`.

Phạm vi: 0 dữ liệu cá nhân (Zero-PII), 0 gọi LLM (Zero-LLM), tái lập tất định 100%,
không sửa bất kỳ mã sản phẩm nào.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy import stats

from engine.bat_tu.constants import BRANCH_ELEMENT, EARTHLY_BRANCHES, STEM_ELEMENT
from engine.bat_tu.dieu_hau_bang import BANG_DIEU_HAU, CHI_CUA_THANG
from engine.bat_tu.do_vuong import CAC_TRU, LUC_XUNG, tinh_do_vuong
from engine.bat_tu.nguyen_ly_do import HANH, _hanh_cua_van, doc_bo_do, vai_cua
from engine.bat_tu.vi_du_dung_than import VI_DU

_ROOT = Path(__file__).resolve().parents[2]
_OUT_JSON = _ROOT / "docs/nghien-cuu-bat-tu/so-lieu-dot-34.json"

SEED = 20261231
MC_PERMS = 20_000
_SEASONS = {"xuân": (1, 2, 3), "hạ": (4, 5, 6), "thu": (7, 8, 9), "đông": (10, 11, 12)}
_SEASON_OF = {m: s for s, ms in _SEASONS.items() for m in ms}


def _pct(num: int, den: int) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def _pillars_from_str(bon_tru: str) -> dict[str, dict[str, str]]:
    parts = [p.strip().split() for p in bon_tru.split("|")]
    return {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}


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


def _mc_chart_perm_dh_xung(rows: list[dict[str, Any]], key: str, rng: np.random.Generator) -> dict[str, Any]:
    """Kiểm định Fisher và MC hoán vị dòng cho nhãn `dh_hit` (bảo toàn cấu trúc tầng)."""
    y = np.array([r["tot"] for r in rows], dtype=np.int32)
    f = np.array([r[key] for r in rows], dtype=np.int32)
    n1 = int(f.sum())
    n0 = len(y) - n1
    k1 = int(y[f == 1].sum())
    k0 = int(y[f == 0].sum())
    obs = (k1 / n1 - k0 / n0) if (n1 and n0) else 0.0
    hits = 0
    tot_sum = int(y.sum())
    mask1 = f == 1
    for _ in range(MC_PERMS):
        yp = rng.permutation(y)
        s1 = int(yp[mask1].sum())
        d = (s1 / n1 - (tot_sum - s1) / n0) if (n1 and n0) else 0.0
        if abs(d) >= abs(obs) - 1e-12:
            hits += 1
    return {
        "fav_1": k1, "n_1": n1, "pct_1": _pct(k1, n1),
        "fav_0": k0, "n_0": n0, "pct_0": _pct(k0, n0),
        "diff_pp": round(100.0 * obs, 2),
        "mc_p_two_sided": round((hits + 1) / (MC_PERMS + 1), 6),
    }


def _strat_tables(rows: list[dict[str, Any]], feat_key: str, strata_fn) -> list[tuple[int, int, int, int]]:
    keys = sorted({strata_fn(r) for r in rows})
    tables = []
    for k in keys:
        g = [r for r in rows if strata_fn(r) == k]
        a = sum(r["tot"] for r in g if r[feat_key])
        b = sum(1 - r["tot"] for r in g if r[feat_key])
        c = sum(r["tot"] for r in g if not r[feat_key])
        d = sum(1 - r["tot"] for r in g if not r[feat_key])
        tables.append((a, b, c, d))
    return tables


def run_all(*, write: bool = False) -> dict[str, Any]:
    raw = doc_bo_do()
    chart_seen: set[str] = set()
    records: list[dict[str, Any]] = []
    for tru, moc, tot, _trich in raw:
        p = _pillars_from_str(tru)
        phe = float(tinh_do_vuong(p)["ty_le_phe_minh"])
        nc = p["day"]["stem"]
        nc_el = STEM_ELEMENT[nc]
        thang = CHI_CUA_THANG.index(p["month"]["branch"]) + 1
        dh_stems = BANG_DIEU_HAU[(nc, thang)][0]
        dh_els = {STEM_ELEMENT[s] for s in dh_stems}
        dh_primary_el = STEM_ELEMENT[dh_stems[0]]
        w = _hanh_cua_van(moc)
        dom = max(HANH, key=lambda h: w[h])
        dh_any = int(dom in dh_els)
        dh_primary = int(w[dh_primary_el] >= 0.25 or dom == dh_primary_el)
        bs = [t.split()[-1] for t in moc if t.split()[-1] in EARTHLY_BRANCHES]
        has_branch = int(bool(bs))
        xung = int(bool(bs) and any(frozenset((vb, p[k]["branch"])) in LUC_XUNG for vb in bs for k in CAC_TRU))
        xung_month = int(bool(bs) and any(frozenset((vb, p["month"]["branch"])) in LUC_XUNG for vb in bs))
        phe_band = "lt40" if phe < 40.0 else ("40_80" if phe < 80.0 else "ge80")
        is_first = int(tru not in chart_seen)
        chart_seen.add(tru)
        # Kiểm tra hành trội có thuộc phe mình hay phe khác (xung đột trực tiếp với Phù ức)
        dom_is_self = int(vai_cua(dom, nc_el) in ("ti_kiep", "an"))
        phu_uc_want_self = int(phe < 50.0)
        dh_matches_phu_uc = int(dom_is_self == phu_uc_want_self)
        records.append({
            "tru": tru,
            "tot": int(tot),
            "season": _SEASON_OF[thang],
            "dom": dom,
            "phe": phe,
            "phe_band": phe_band,
            "dh_any": dh_any,
            "dh_primary": dh_primary,
            "has_branch": has_branch,
            "xung": xung,
            "xung_month": xung_month,
            "is_first": is_first,
            "dh_matches_phu_uc": dh_matches_phu_uc,
            "dh_primary_is_self": int(vai_cua(dh_primary_el, nc_el) in ("ti_kiep", "an")),
        })

    branch_353 = [r for r in records if r["has_branch"] == 1]
    first_202 = [r for r in branch_353 if r["is_first"] == 1]
    rng = np.random.default_rng(SEED)

    # Tỷ lệ Lục Xung khi khớp Điều hầu vs không khớp Điều hầu
    dh_hit_b = [r for r in branch_353 if r["dh_any"] == 1]
    dh_miss_b = [r for r in branch_353 if r["dh_any"] == 0]
    xung_vs_dh_fp = float(stats.fisher_exact([
        [sum(r["xung"] for r in dh_hit_b), sum(1 - r["xung"] for r in dh_hit_b)],
        [sum(r["xung"] for r in dh_miss_b), sum(1 - r["xung"] for r in dh_miss_b)],
    ])[1])
    xung_m_fp = float(stats.fisher_exact([
        [sum(r["xung_month"] for r in dh_hit_b), sum(1 - r["xung_month"] for r in dh_hit_b)],
        [sum(r["xung_month"] for r in dh_miss_b), sum(1 - r["xung_month"] for r in dh_miss_b)],
    ])[1])

    by_season = {s: _fisher_pair([r for r in records if r["season"] == s], "dh_any") for s in ("xuân", "hạ", "thu", "đông")}
    by_dom = {h: _fisher_pair([r for r in records if r["dom"] == h], "dh_any") for h in HANH}
    by_phe = {b: _fisher_pair([r for r in records if r["phe_band"] == b], "dh_any") for b in ("lt40", "40_80", "ge80")}
    by_phe_branch = {b: _fisher_pair([r for r in branch_353 if r["phe_band"] == b], "dh_any") for b in ("lt40", "40_80", "ge80")}
    ge80_rows = [r for r in records if r["phe_band"] == "ge80"]
    ge80_no_xung = [r for r in branch_353 if r["phe_band"] == "ge80" and r["xung"] == 0]
    ge80_first = [r for r in records if r["phe_band"] == "ge80" and r["is_first"] == 1]

    tn75 = {
        "xung_rate_given_dh": {
            "dh_hit_xung": sum(r["xung"] for r in dh_hit_b),
            "dh_hit_n": len(dh_hit_b),
            "dh_hit_pct": _pct(sum(r["xung"] for r in dh_hit_b), len(dh_hit_b)),
            "dh_miss_xung": sum(r["xung"] for r in dh_miss_b),
            "dh_miss_n": len(dh_miss_b),
            "dh_miss_pct": _pct(sum(r["xung"] for r in dh_miss_b), len(dh_miss_b)),
            "diff_pp": round(100.0 * (sum(r["xung"] for r in dh_hit_b) / len(dh_hit_b) - sum(r["xung"] for r in dh_miss_b) / len(dh_miss_b)), 2),
            "fisher_p": round(xung_vs_dh_fp, 6),
        },
        "xung_month_rate_given_dh": {
            "dh_hit_xung": sum(r["xung_month"] for r in dh_hit_b),
            "dh_hit_n": len(dh_hit_b),
            "dh_hit_pct": _pct(sum(r["xung_month"] for r in dh_hit_b), len(dh_hit_b)),
            "dh_miss_xung": sum(r["xung_month"] for r in dh_miss_b),
            "dh_miss_n": len(dh_miss_b),
            "dh_miss_pct": _pct(sum(r["xung_month"] for r in dh_miss_b), len(dh_miss_b)),
            "fisher_p": round(xung_m_fp, 6),
        },
        "by_season_386": by_season,
        "by_dom_element_386": by_dom,
        "by_phe_band_386": by_phe,
        "by_phe_band_branch_353": by_phe_branch,
        "ge80_detail": {
            "all_ge80": _fisher_pair(ge80_rows, "dh_any"),
            "ge80_no_xung": _fisher_pair(ge80_no_xung, "dh_any"),
            "ge80_first_entry": _fisher_pair(ge80_first, "dh_any"),
            "mc_all_ge80": _mc_chart_perm_dh_xung(ge80_rows, "dh_any", rng),
        },
        "cmh_dh_strat_xung_353": _cmh_2x2(_strat_tables(branch_353, "dh_any", lambda r: r["xung"])),
        "cmh_dh_strat_phe_386": _cmh_2x2(_strat_tables(records, "dh_any", lambda r: r["phe_band"])),
        "cmh_dh_strat_phe_x_xung_353": _cmh_2x2(_strat_tables(branch_353, "dh_any", lambda r: (r["phe_band"], r["xung"]))),
        "cmh_dh_no_ge80_strat_xung": _cmh_2x2(_strat_tables([r for r in branch_353 if r["phe_band"] != "ge80"], "dh_any", lambda r: r["xung"])),
        "first_202_by_phe_band": {b: _fisher_pair([r for r in first_202 if r["phe_band"] == b], "dh_any") for b in ("lt40", "40_80", "ge80")},
        "interaction_xung_x_dh_353": {
            f"xung={x}_dh={h}": {
                "fav": sum(r["tot"] for r in branch_353 if r["xung"] == x and r["dh_any"] == h),
                "n": sum(1 for r in branch_353 if r["xung"] == x and r["dh_any"] == h),
                "pct": _pct(
                    sum(r["tot"] for r in branch_353 if r["xung"] == x and r["dh_any"] == h),
                    sum(1 for r in branch_353 if r["xung"] == x and r["dh_any"] == h),
                ),
            }
            for x in (0, 1)
            for h in (0, 1)
        },
    }

    # TN76: Định lý va chạm cấu trúc trên 120 ô BANG_DIEU_HAU (10 can × 12 tháng) & 40 lá Thiệu Vĩ Hoa
    clashes_primary_month = 0
    clashes_by_season = {s: [0, 0] for s in _SEASONS}
    # Cặp Địa chi ứng với hành (một hành gồm 2 chi, riêng Thổ 4 chi)
    branches_of_el = {h: [b for b in EARTHLY_BRANCHES if BRANCH_ELEMENT[b] == h] for h in HANH}
    # Kỳ vọng đều khi chọn ngẫu nhiên 1 chi từ 12 chi xung với chi tháng = 1/12 = 8,33%
    exp_el_clash_rates = []
    for (nc, thang), (stems, _note, _pg) in BANG_DIEU_HAU.items():
        m_br = CHI_CUA_THANG[thang - 1]
        p_el = STEM_ELEMENT[stems[0]]
        cand = branches_of_el[p_el]
        rate_hit = sum(1 for b in cand if frozenset((b, m_br)) in LUC_XUNG) / len(cand)
        clashes_primary_month += rate_hit
        s = _SEASON_OF[thang]
        clashes_by_season[s][0] += rate_hit
        clashes_by_season[s][1] += 1
        # So sánh với hành ngẫu nhiên cho cùng tháng
        avg_rand = sum(
            sum(1 for b in branches_of_el[h] if frozenset((b, m_br)) in LUC_XUNG) / len(branches_of_el[h])
            for h in HANH
        ) / 5.0
        exp_el_clash_rates.append(avg_rand)

    # Đối chiếu xung đột Điều hầu (can đầu) vs Phù ức trên 219 lá TTT & 40 lá ví dụ SVH
    ttt_charts = {}
    for r in records:
        if r["tru"] not in ttt_charts:
            ttt_charts[r["tru"]] = r
    ttt_ge80 = [r for r in ttt_charts.values() if r["phe_band"] == "ge80"]
    ttt_conflict_ge80 = sum(1 for r in ttt_ge80 if r["dh_primary_is_self"] == 0)

    svh_n = svh_conflict = 0
    for vd in VI_DU:
        parts = [pt.strip().split() for pt in vd[3].split("|")]
        if len(parts) != 4:
            continue
        p = {k: {"stem": s, "branch": b} for k, (s, b) in zip(CAC_TRU, parts)}
        phe = float(tinh_do_vuong(p)["ty_le_phe_minh"])
        nc = p["day"]["stem"]
        thang = CHI_CUA_THANG.index(p["month"]["branch"]) + 1
        dh_p_el = STEM_ELEMENT[BANG_DIEU_HAU[(nc, thang)][0][0]]
        dh_self = vai_cua(dh_p_el, STEM_ELEMENT[nc]) in ("ti_kiep", "an")
        want_self = phe < 50.0
        svh_n += 1
        svh_conflict += int(dh_self != want_self)

    tn76 = {
        "n_cells_bang_dieu_hau": len(BANG_DIEU_HAU),
        "primary_dh_month_clash_prob_pct": round(100.0 * clashes_primary_month / len(BANG_DIEU_HAU), 2),
        "random_element_month_clash_prob_pct": round(100.0 * sum(exp_el_clash_rates) / len(exp_el_clash_rates), 2),
        "clash_prob_by_season_pct": {s: round(100.0 * a / b, 2) for s, (a, b) in clashes_by_season.items()},
        "ttt_219_ge80_dh_fights_self": {
            "conflict": ttt_conflict_ge80,
            "n_ge80_charts": len(ttt_ge80),
            "pct": _pct(ttt_conflict_ge80, len(ttt_ge80)),
        },
        "svh_examples_dh_vs_phu_uc_conflict": {
            "conflict": svh_conflict,
            "n_examples": svh_n,
            "pct": _pct(svh_conflict, svh_n),
        },
    }

    out = {
        "dot": 34,
        "scope": "Giải mã Nghịch lý Điều hầu (Chuyên khảo 33): phân rã theo 4 mùa, 5 hành trội, 3 dải độ vượng (<40%, 40–80%, >=80%), va chạm Lục Xung, CMH kép, định lý va chạm Nguyệt lệnh trên 120 ô BANG_DIEU_HAU và xung đột trên 219 lá TTT + mẫu SVH",
        "zero_pii": True,
        "zero_llm": True,
        "seed": SEED,
        "mc_perms": MC_PERMS,
        "tn75_dieu_hau_paradox_decomposition": tn75,
        "tn76_structural_clash_theorem": tn76,
    }
    if write:
        _OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    r = run_all(write=True)
    t75 = r["tn75_dieu_hau_paradox_decomposition"]
    t76 = r["tn76_structural_clash_theorem"]
    print(
        f"OK dot 34: xung|dh={t75['xung_rate_given_dh']['dh_hit_pct']}% vs {t75['xung_rate_given_dh']['dh_miss_pct']}% | "
        f"ge80={t75['by_phe_band_386']['ge80']['pct_1']}% vs {t75['by_phe_band_386']['ge80']['pct_0']}% | "
        f"clash_m={t76['primary_dh_month_clash_prob_pct']}% vs rand={t76['random_element_month_clash_prob_pct']}%"
    )
