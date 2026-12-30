"""Kiểm chứng Đợt 115 — Chuyên khảo 54: Nhóm đối xứng D12 (Tứ Klein Z2×Z2),
15 cặp trục đối cung & trục Thìn–Tuất của Thái Âm trên 3 bảng Độ Sáng (168 ô).

Chạy tái lập:
  PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_115.py
"""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

from engine.tu_vi.mieu_vuong_ham import (
    _bang_tan_bien,
    _bang_theo_hinh,
    _bang_trung_chau,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-115.json"

CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
CHI_VN = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
SCORE = {
    "miếu": 4.0,
    "vượng": 3.0,
    "đắc": 2.0,
    "lợi": 1.5,
    "bình": 1.0,
    "nhàn": 0.5,
    "bất đắc": 0.0,
    "lạc": -1.0,
    "hãm": -2.0,
}

N_PERM = 50_000
SEED = 115

ALPHA_SHIFT_18 = 0.05 / 18
ALPHA_REFL_36 = 0.05 / 36
ALPHA_AXISPAIR_90 = 0.05 / 90
ALPHA_LUM_CROSS_72 = 0.05 / 72


def _axis_name(k: int) -> str:
    """Tên trục phản xạ i + j ≡ k (mod 12)."""
    if k % 2 == 0:
        a, b = (k // 2) % 12, (k // 2 + 6) % 12
        return f"{CHI_VN[a]}–{CHI_VN[b]}"
    a1, a2 = (k // 2) % 12, (k // 2 + 1) % 12
    b1, b2 = (a1 + 6) % 12, (a2 + 6) % 12
    return f"{CHI_VN[a1]}/{CHI_VN[a2]}–{CHI_VN[b1]}/{CHI_VN[b2]}"


def _encode_table(tbl: dict[str, dict[str, str]]) -> tuple[list[str], list[list[int]], list[list[float | None]]]:
    stars = list(tbl.keys())
    vocab = sorted({v for d in tbl.values() for v in d.values()})
    v2i = {v: idx + 1 for idx, v in enumerate(vocab)}
    enc: list[list[int]] = []
    sc: list[list[float | None]] = []
    for s in stars:
        enc.append([v2i.get(tbl[s].get(c, ""), 0) for c in CHI])
        sc.append([SCORE[tbl[s][c]] if c in tbl[s] else None for c in CHI])
    return stars, enc, sc


def _count_shift(enc_rows: list[list[int]], d: int) -> tuple[int, int]:
    """Đếm cặp (i, (i+d)%12) trùng mức sáng chính xác (với d=6 lấy i=0..5 tránh lặp đôi)."""
    m = tot = 0
    lim = 6 if d == 6 else 12
    for row in enc_rows:
        for i in range(lim):
            a, b = row[i], row[(i + d) % 12]
            if a and b:
                tot += 1
                if a == b:
                    m += 1
    return m, tot


def _count_refl(enc_rows: list[list[int]], k: int, excl: set[tuple[int, int]] | None = None) -> tuple[int, int]:
    pairs = [(i, (k - i) % 12) for i in range(12) if i < (k - i) % 12]
    if excl:
        pairs = [p for p in pairs if p not in excl]
    m = tot = 0
    for row in enc_rows:
        for i, j in pairs:
            a, b = row[i], row[j]
            if a and b:
                tot += 1
                if a == b:
                    m += 1
    return m, tot


def _count_axis_pair(enc_rows: list[list[int]], i: int, j: int, flip: bool) -> tuple[int, int]:
    p1 = (i, j + 6) if flip else (i, j)
    p2 = (i + 6, j) if flip else (i + 6, j + 6)
    m = tot = 0
    for row in enc_rows:
        for u, v in (p1, p2):
            a, b = row[u], row[v]
            if a and b:
                tot += 1
                if a == b:
                    m += 1
    return m, tot


def _analyze_book(name: str, tbl: dict[str, dict[str, str]], rng: random.Random) -> dict:
    stars, enc, sc = _encode_table(tbl)
    idx12 = [idx for idx, s in enumerate(stars) if s not in ("Thái Dương", "Thái Âm")]
    rows12 = [enc[idx] for idx in idx12]
    sc12 = [sc[idx] for idx in idx12]
    stars12 = [stars[idx] for idx in idx12]

    # 1. Exact 180° stats + per-axis breakdown
    m180, t180 = _count_shift(rows12, 6)
    diffs180 = [
        abs(r[i] - r[i + 6])
        for r in sc12
        for i in range(6)
        if r[i] is not None and r[i + 6] is not None
    ]
    adj180 = sum(1 for d in diffs180 if d <= 1.0)
    per_axis_180 = {}
    for i in range(6):
        ma = ta = 0
        for r in rows12:
            if r[i] and r[i + 6]:
                ta += 1
                if r[i] == r[i + 6]:
                    ma += 1
        per_axis_180[f"{CHI_VN[i]}–{CHI_VN[i + 6]}"] = {"match": ma, "total": ta, "pct": round(100 * ma / ta, 2)}

    # 2. Observed shifts d=1..6 and reflections k=0..11
    obs_shifts = {d: _count_shift(rows12, d) for d in range(1, 7)}
    obs_refls = {k: _count_refl(rows12, k) for k in range(12)}
    refl_pairs = [[(i, (k - i) % 12) for i in range(12) if i < (k - i) % 12] for k in range(12)]
    shift_pairs = [[(i, (i + d) % 12) for i in range(6 if d == 6 else 12)] for d in range(1, 7)]

    # 3. Observed 15 axis-pairs × 2 orientations
    axis_pair_defs = [(i, j, fl) for i in range(6) for j in range(i + 1, 6) for fl in (False, True)]
    obs_ap = {(i, j, fl): _count_axis_pair(rows12, i, j, fl) for i, j, fl in axis_pair_defs}

    # Precompute permutation counters (free within-star + 180°-preserving axis-perm + flip)
    ge_shift = {d: 0 for d in range(1, 7)}
    ge_refl_free = {k: 0 for k in range(12)}
    ge_refl_cond = {k: 0 for k in range(12)}
    ge_ap_cond = {key: 0 for key in axis_pair_defs}

    # Special test for k=2 excluding Thìn–Tuất (4,10)
    k2_no_tt_pairs = [(0, 2), (3, 11), (5, 9), (6, 8)]
    obs_k2_no_tt = sum(
        1 for r in rows12 for u, v in k2_no_tt_pairs if r[u] and r[v] and r[u] == r[v]
    )
    tot_k2_no_tt = sum(
        1 for r in rows12 for u, v in k2_no_tt_pairs if r[u] and r[v]
    )
    ge_k2_no_tt_5axes = 0
    ge_k2_no_tt_4axes = 0

    rows_axes = [[(r[i], r[i + 6]) for i in range(6)] for r in rows12]
    shuffle = rng.shuffle
    getrandbits = rng.getrandbits

    for _ in range(N_PERM):
        # Free within-star permutation of all 12 branches
        s_cnt = [0] * 6
        r_cnt = [0] * 12
        for r in rows12:
            p = r[:]
            shuffle(p)
            for di in range(6):
                c = 0
                for u, v in shift_pairs[di]:
                    a, b = p[u], p[v]
                    if a and a == b:
                        c += 1
                s_cnt[di] += c
            for k in range(12):
                c = 0
                for u, v in refl_pairs[k]:
                    a, b = p[u], p[v]
                    if a and a == b:
                        c += 1
                r_cnt[k] += c
        for d in range(1, 7):
            if s_cnt[d - 1] >= obs_shifts[d][0]:
                ge_shift[d] += 1
        for k in range(12):
            if r_cnt[k] >= obs_refls[k][0]:
                ge_refl_free[k] += 1

        # 180°-preserving permutation: shuffle the 6 opposite axes & flip orientation 50/50
        rc_cnt = [0] * 12
        ap_cnt = [0] * len(axis_pair_defs)
        c_k2_5 = 0
        c_k2_4 = 0
        for ax in rows_axes:
            pa = ax[:]
            shuffle(pa)
            bits = getrandbits(6)
            p = [0] * 12
            for i in range(6):
                a, b = pa[i]
                if (bits >> i) & 1:
                    p[i], p[i + 6] = b, a
                else:
                    p[i], p[i + 6] = a, b
            for k in range(12):
                c = 0
                for u, v in refl_pairs[k]:
                    a, b = p[u], p[v]
                    if a and a == b:
                        c += 1
                rc_cnt[k] += c
            for ai, (i, j, fl) in enumerate(axis_pair_defs):
                u1, v1 = (i, j + 6) if fl else (i, j)
                u2, v2 = (i + 6, j) if fl else (i + 6, j + 6)
                a1, b1, a2, b2 = p[u1], p[v1], p[u2], p[v2]
                if a1 and a1 == b1:
                    ap_cnt[ai] += 1
                if a2 and a2 == b2:
                    ap_cnt[ai] += 1

            # Test excl Thìn–Tuất (4,10): shuffle 5 axes [0,1,2,3,5]
            a5 = [ax[0], ax[1], ax[2], ax[3], ax[5]]
            shuffle(a5)
            bits5 = getrandbits(5)
            q5 = [0] * 12
            for idx_s, slot in enumerate((0, 1, 2, 3, 5)):
                a, b = a5[idx_s]
                if (bits5 >> idx_s) & 1:
                    q5[slot], q5[slot + 6] = b, a
                else:
                    q5[slot], q5[slot + 6] = a, b
            for u, v in k2_no_tt_pairs:
                if q5[u] and q5[u] == q5[v]:
                    c_k2_5 += 1

            # Test excl Thìn–Tuất & Sửu–Mùi: shuffle 4 axes [0,2,3,5]
            a4 = [ax[0], ax[2], ax[3], ax[5]]
            shuffle(a4)
            bits4 = getrandbits(4)
            q4 = [0] * 12
            for idx_s, slot in enumerate((0, 2, 3, 5)):
                a, b = a4[idx_s]
                if (bits4 >> idx_s) & 1:
                    q4[slot], q4[slot + 6] = b, a
                else:
                    q4[slot], q4[slot + 6] = a, b
            for u, v in k2_no_tt_pairs:
                if q4[u] and q4[u] == q4[v]:
                    c_k2_4 += 1

        for k in range(12):
            if rc_cnt[k] >= obs_refls[k][0]:
                ge_refl_cond[k] += 1
        for ai, key in enumerate(axis_pair_defs):
            if ap_cnt[ai] >= obs_ap[key][0]:
                ge_ap_cond[key] += 1
        if c_k2_5 >= obs_k2_no_tt:
            ge_k2_no_tt_5axes += 1
        if c_k2_4 >= obs_k2_no_tt:
            ge_k2_no_tt_4axes += 1

    # Format shifts & reflections
    shifts_out = []
    for d in range(1, 7):
        m, t = obs_shifts[d]
        p = (ge_shift[d] + 1) / (N_PERM + 1)
        shifts_out.append({
            "d": d,
            "match": m,
            "total": t,
            "pct": round(100 * m / t, 2),
            "p_free": round(p, 6),
            "survives_bonf18": p < ALPHA_SHIFT_18,
        })
    shifts_out.sort(key=lambda x: (-x["pct"], x["d"]))

    refls_out = []
    for k in range(12):
        m, t = obs_refls[k]
        pf = (ge_refl_free[k] + 1) / (N_PERM + 1)
        pc = (ge_refl_cond[k] + 1) / (N_PERM + 1)
        refls_out.append({
            "k": k,
            "axis": _axis_name(k),
            "match": m,
            "total": t,
            "pct": round(100 * m / t, 2),
            "p_free": round(pf, 6),
            "p_cond_180": round(pc, 6),
            "survives_free_bonf36": pf < ALPHA_REFL_36,
            "survives_cond_bonf36": pc < ALPHA_REFL_36,
        })
    refls_out.sort(key=lambda x: (-x["pct"], x["k"]))

    ap_out = []
    for i, j, fl in axis_pair_defs:
        m, t = obs_ap[(i, j, fl)]
        pc = (ge_ap_cond[(i, j, fl)] + 1) / (N_PERM + 1)
        ap_out.append({
            "pair": f"{CHI_VN[i]}–{CHI_VN[i + 6]} vs {CHI_VN[j]}–{CHI_VN[j + 6]}",
            "orientation": "flip" if fl else "same",
            "match": m,
            "total": t,
            "pct": round(100 * m / t, 2),
            "p_cond_180": round(pc, 6),
            "survives_bonf90": pc < ALPHA_AXISPAIR_90,
        })
    ap_out.sort(key=lambda x: (-x["pct"], x["p_cond_180"]))

    # Per-star Z2×Z2 summary (180°, k=2, k=8)
    per_star = {}
    for s, r in zip(stars12, rows12):
        m_180 = sum(1 for i in range(6) if r[i] and r[i + 6] and r[i] == r[i + 6])
        t_180 = sum(1 for i in range(6) if r[i] and r[i + 6])
        m_k2 = sum(1 for u, v in refl_pairs[2] if r[u] and r[v] and r[u] == r[v])
        t_k2 = sum(1 for u, v in refl_pairs[2] if r[u] and r[v])
        m_k8 = sum(1 for u, v in refl_pairs[8] if r[u] and r[v] and r[u] == r[v])
        t_k8 = sum(1 for u, v in refl_pairs[8] if r[u] and r[v])
        per_star[s] = {
            "match_180": f"{m_180}/{t_180}",
            "match_k2": f"{m_k2}/{t_k2}",
            "match_k8": f"{m_k8}/{t_k8}",
            "exact_klein4": (m_180 == t_180 == 6 and m_k2 == t_k2 == 5 and m_k8 == t_k8 == 5),
        }

    # 4. Luminaries (Thái Dương, Thái Âm) mirror & cross-star symmetry
    td_row = enc[stars.index("Thái Dương")]
    ta_row = enc[stars.index("Thái Âm")]
    lum_mirrors = {}
    for sname, srow in (("Thái Dương", td_row), ("Thái Âm", ta_row)):
        best_k = None
        res_k = []
        for k in range(12):
            m = sum(1 for u, v in refl_pairs[k] if srow[u] and srow[v] and srow[u] == srow[v])
            t = sum(1 for u, v in refl_pairs[k] if srow[u] and srow[v])
            ge = 0
            for _ in range(N_PERM):
                p = srow[:]
                shuffle(p)
                c = sum(1 for u, v in refl_pairs[k] if p[u] and p[v] and p[u] == p[v])
                if c >= m:
                    ge += 1
            res_k.append({
                "k": k,
                "axis": _axis_name(k),
                "match": m,
                "total": t,
                "pct": round(100 * m / t, 2) if t else 0.0,
                "p_within_star": round((ge + 1) / (N_PERM + 1), 6),
            })
        res_k.sort(key=lambda x: (-x["pct"], x["p_within_star"]))
        best_k = res_k[0]
        lum_mirrors[sname] = {"best": best_k, "top3": res_k[:3]}

    # Cross-star Dương(i) == Âm((i+d)%12) and Dương(i) == Âm((k-i)%12)
    cross_shift_obs = []
    for d in range(12):
        m = sum(1 for i in range(12) if td_row[i] and ta_row[(i + d) % 12] and td_row[i] == ta_row[(i + d) % 12])
        t = sum(1 for i in range(12) if td_row[i] and ta_row[(i + d) % 12])
        cross_shift_obs.append((d, m, t))
    cross_refl_obs = []
    for k in range(12):
        m = sum(1 for i in range(12) if td_row[i] and ta_row[(k - i) % 12] and td_row[i] == ta_row[(k - i) % 12])
        t = sum(1 for i in range(12) if td_row[i] and ta_row[(k - i) % 12])
        cross_refl_obs.append((k, m, t))
    ge_cs = [0] * 12
    ge_cr = [0] * 12
    for _ in range(N_PERM):
        pa = ta_row[:]
        shuffle(pa)
        for d in range(12):
            c = sum(1 for i in range(12) if td_row[i] and pa[(i + d) % 12] and td_row[i] == pa[(i + d) % 12])
            if c >= cross_shift_obs[d][1]:
                ge_cs[d] += 1
        for k in range(12):
            c = sum(1 for i in range(12) if td_row[i] and pa[(k - i) % 12] and td_row[i] == pa[(k - i) % 12])
            if c >= cross_refl_obs[k][1]:
                ge_cr[k] += 1
    cs_out = [
        {
            "d": d,
            "match": m,
            "total": t,
            "pct": round(100 * m / t, 2),
            "p_within_star": round((ge_cs[d] + 1) / (N_PERM + 1), 6),
            "survives_bonf72": (ge_cs[d] + 1) / (N_PERM + 1) < ALPHA_LUM_CROSS_72,
        }
        for d, m, t in cross_shift_obs
    ]
    cs_out.sort(key=lambda x: (-x["pct"], x["p_within_star"]))
    cr_out = [
        {
            "k": k,
            "axis": _axis_name(k),
            "match": m,
            "total": t,
            "pct": round(100 * m / t, 2),
            "p_within_star": round((ge_cr[k] + 1) / (N_PERM + 1), 6),
            "survives_bonf72": (ge_cr[k] + 1) / (N_PERM + 1) < ALPHA_LUM_CROSS_72,
        }
        for k, m, t in cross_refl_obs
    ]
    cr_out.sort(key=lambda x: (-x["pct"], x["p_within_star"]))

    return {
        "n_tiers": len({v for d in tbl.values() for v in d.values()}),
        "tiers": sorted({v for d in tbl.values() for v in d.values()}),
        "exact_180_summary": {
            "match": m180,
            "total": t180,
            "pct": round(100 * m180 / t180, 2),
            "within_1_score": adj180,
            "mean_abs_diff": round(sum(diffs180) / len(diffs180), 4),
            "per_axis": per_axis_180,
        },
        "k2_excluding_thin_tuat": {
            "match": obs_k2_no_tt,
            "total": tot_k2_no_tt,
            "pct": round(100 * obs_k2_no_tt / tot_k2_no_tt, 2),
            "p_cond_180_shuffle_5_axes": round((ge_k2_no_tt_5axes + 1) / (N_PERM + 1), 6),
            "p_cond_180_fix_suu_mui_shuffle_4_axes": round((ge_k2_no_tt_4axes + 1) / (N_PERM + 1), 6),
            "survives_bonf36_5axes": (ge_k2_no_tt_5axes + 1) / (N_PERM + 1) < ALPHA_REFL_36,
            "survives_bonf36_4axes": (ge_k2_no_tt_4axes + 1) / (N_PERM + 1) < ALPHA_REFL_36,
        },
        "cyclic_shifts": shifts_out,
        "reflections_top5": refls_out[:5],
        "reflections_all": refls_out,
        "axis_pairs_top6": ap_out[:6],
        "per_star_klein4": per_star,
        "luminaries_self_mirror": lum_mirrors,
        "luminaries_cross_shift_top3": cs_out[:3],
        "luminaries_cross_refl_top3": cr_out[:3],
    }


def main() -> None:
    t0 = time.perf_counter()
    rng = random.Random(SEED)
    books = {
        "toan_thu": _bang_theo_hinh(),
        "tan_bien": _bang_tan_bien(),
        "trung_chau": _bang_trung_chau(),
    }
    res_books = {k: _analyze_book(k, v, rng) for k, v in books.items()}

    # Kiểm chứng đồng nhất đại số của Thái Âm Tân Biên: Âm(2-i) == Âm(i+6) ∀ i
    ta_tb = books["tan_bien"]["Thái Âm"]
    ta_algebraic = sum(1 for i in range(12) if ta_tb[CHI[(2 - i) % 12]] == ta_tb[CHI[(i + 6) % 12]])

    out = {
        "meta": {
            "script": "scripts/tu_vi_lab/kiem_chung_dot_115.py",
            "seed": SEED,
            "n_perm": N_PERM,
            "bonferroni": {
                "shift_18": round(ALPHA_SHIFT_18, 6),
                "refl_36": round(ALPHA_REFL_36, 6),
                "axis_pair_90": round(ALPHA_AXISPAIR_90, 6),
                "lum_cross_72": round(ALPHA_LUM_CROSS_72, 6),
            },
            "runtime_sec": round(time.perf_counter() - t0, 2),
        },
        "tan_bien_thai_am_identity_am_2mi_eq_am_ip6": f"{ta_algebraic}/12",
        "books": res_books,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {out['meta']['runtime_sec']} s -> {OUT_JSON}")
    for bk, data in res_books.items():
        e = data["exact_180_summary"]
        k2e = data["k2_excluding_thin_tuat"]
        top_ap = data["axis_pairs_top6"][0]
        print(
            f"[{bk}] 180°={e['match']}/{e['total']} ({e['pct']}%) | "
            f"top_refl=k={data['reflections_top5'][0]['k']}({data['reflections_top5'][0]['match']}/{data['reflections_top5'][0]['total']}, p_free={data['reflections_top5'][0]['p_free']}, p_c180={data['reflections_top5'][0]['p_cond_180']}) | "
            f"k2_no_tt={k2e['match']}/{k2e['total']} (p5={k2e['p_cond_180_shuffle_5_axes']}, p4={k2e['p_cond_180_fix_suu_mui_shuffle_4_axes']}) | "
            f"top_ap={top_ap['pair']} ({top_ap['orientation']}): {top_ap['match']}/{top_ap['total']} p={top_ap['p_cond_180']} bonf90={top_ap['survives_bonf90']}"
        )
        lm = data["luminaries_self_mirror"]
        cs = data["luminaries_cross_shift_top3"][0]
        cr = data["luminaries_cross_refl_top3"][0]
        print(
            f"  lum: TD_best=k={lm['Thái Dương']['best']['k']}({lm['Thái Dương']['best']['match']}/{lm['Thái Dương']['best']['total']}, p={lm['Thái Dương']['best']['p_within_star']}), "
            f"TA_best=k={lm['Thái Âm']['best']['k']}({lm['Thái Âm']['best']['match']}/{lm['Thái Âm']['best']['total']}, p={lm['Thái Âm']['best']['p_within_star']}) | "
            f"cross_shift=d={cs['d']}({cs['match']}/{cs['total']}, p={cs['p_within_star']}, bonf72={cs['survives_bonf72']}) | "
            f"cross_refl=k={cr['k']}({cr['match']}/{cr['total']}, p={cr['p_within_star']}, bonf72={cr['survives_bonf72']})"
        )


if __name__ == "__main__":
    main()
