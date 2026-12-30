"""Kiểm chứng Đợt 118 — Chuyên khảo 55: Phả hệ D12 (Z2×Z2 vs Tứ Mộ) trên đủ 5 bảng chính tinh
(TT_Q2, TT_Q3, TC, TB, LGCT) & cấu trúc đối xứng của 11 phụ tinh (46 ô) trong Tân Biên.

Chạy tái lập:
  PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_118.py
"""

from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.mieu_vuong_ham import (  # noqa: E402
    _bang_tan_bien,
    _bang_theo_hinh,
    _bang_trung_chau,
)
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-118.json"
DO_SANG_JSON = ROOT / "data/tu_dien_co_nguon/do_sang.json"
TT_Q3_JSON = ROOT / "data/tu_dien_co_nguon/do_sang_toan_thu_zh_quyen3.json"
LGCT_JSON = ROOT / "data/tu_dien_co_nguon/do_sang_luan_giai_chinh_tinh.json"

CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
CHI_VN = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
CHI_MAP = dict(zip(CHI_VN, CHI, strict=True))
MAIN14 = {
    "Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh", "Thiên Phủ",
    "Thái Âm", "Tham Lang", "Cự Môn", "Thiên Tướng", "Thiên Lương", "Thất Sát", "Phá Quân",
}

N_PERM = 50_000
SEED = 118
# Bonferroni families across 5 tables
ALPHA_180_5 = 0.05 / 5          # test chính 180° × 5 bảng
ALPHA_K2_5 = 0.05 / (12 * 5)    # 12 phản xạ × 5 bảng (α₆₀ = 0,000833)
ALPHA_AP_150 = 0.05 / (15 * 2 * 5)  # 15 cặp trục × 2 chiều × 5 bảng (α₁₅₀ = 0,000333)
# Targeted 2-table replication family (chỉ kiểm chứng lại TT_Q3 & LGCT cho đúng 2 giả thuyết từ CK 54: k=2, Tứ Mộ)
ALPHA_REPL_6 = 0.05 / 6  # 2 bảng bổ sung (TT_Q3, LGCT) × 3 kiểm định (k=2, Tứ Mộ same, Tứ Mộ flip)


def _load_v2(path: Path) -> dict[str, dict[str, str]]:
    d = json.loads(path.read_text(encoding="utf-8"))
    ten_muc = {m["ma"]: m["ten"] for m in d["muc"]}
    chu = d["chu_viet_tat"]
    chinh = set(d["chinh_tinh"])
    bo = {(g["sao"], g["chi"]) for g in d.get("ghi_chu_ban_in", [])}
    bang: dict[str, dict[str, str]] = {}
    for ma_muc, cot in d["hinh"].items():
        for chi, cac_chu in cot.items():
            for c in cac_chu:
                sao = chu.get(c, c)
                if sao in chinh and (sao, chi) not in bo:
                    bang.setdefault(sao, {})[chi] = ten_muc[ma_muc]
    return bang


def _encode(tbl: dict[str, dict[str, str]]) -> tuple[list[str], list[list[int]]]:
    stars = sorted(tbl.keys())
    vocab = sorted({v for d in tbl.values() for v in d.values()})
    v2i = {v: i + 1 for i, v in enumerate(vocab)}
    return stars, [[v2i.get(tbl[s].get(c, ""), 0) for c in CHI] for s in stars]


def _rate(m: int, t: int) -> float:
    return m / t if t else 0.0


def _analyze_5(name: str, tbl: dict[str, dict[str, str]], rng: random.Random) -> dict:
    stars, enc = _encode(tbl)
    n_cells = sum(len(v) for v in tbl.values())
    idx12 = [i for i, s in enumerate(stars) if s not in ("Thái Dương", "Thái Âm")]
    rows12 = [enc[i] for i in idx12]
    stars12 = [stars[i] for i in idx12]
    rows_axes = [[(r[i], r[i + 6]) for i in range(6)] for r in rows12]

    pairs_180 = [(i, i + 6) for i in range(6)]
    pairs_k2 = [(i, (2 - i) % 12) for i in range(12) if i < (2 - i) % 12]
    pairs_k8 = [(i, (8 - i) % 12) for i in range(12) if i < (8 - i) % 12]
    pairs_k2_nott = [(0, 2), (3, 11), (5, 9), (6, 8)]
    pairs_tm_same = [(1, 4), (7, 10)]
    pairs_tm_flip = [(1, 10), (7, 4)]

    def count_pairs(rows: list[list[int]], pairs: list[tuple[int, int]]) -> tuple[int, int]:
        m = t = 0
        for r in rows:
            for u, v in pairs:
                a, b = r[u], r[v]
                if a and b:
                    t += 1
                    if a == b:
                        m += 1
        return m, t

    m180, t180 = count_pairs(rows12, pairs_180)
    mk2, tk2 = count_pairs(rows12, pairs_k2)
    mk8, tk8 = count_pairs(rows12, pairs_k8)
    m_nott, t_nott = count_pairs(rows12, pairs_k2_nott)
    m_tms, t_tms = count_pairs(rows12, pairs_tm_same)
    m_tmf, t_tmf = count_pairs(rows12, pairs_tm_flip)

    r180 = _rate(m180, t180)
    rk2 = _rate(mk2, tk2)
    rk8 = _rate(mk8, tk8)
    r_nott = _rate(m_nott, t_nott)
    r_tms = _rate(m_tms, t_tms)
    r_tmf = _rate(m_tmf, t_tmf)

    ge180 = ge_k2_raw = ge_k2_rate = ge_k8_rate = ge_nott_rate = ge_tms_raw = ge_tms_rate = ge_tmf_raw = ge_tmf_rate = 0
    shuffle = rng.shuffle
    getrandbits = rng.getrandbits

    for _ in range(N_PERM):
        # Free within-star permutation (dùng cho 180° rate)
        cm = ct = 0
        for r in rows12:
            p = r[:]
            shuffle(p)
            for u, v in pairs_180:
                a, b = p[u], p[v]
                if a and b:
                    ct += 1
                    if a == b:
                        cm += 1
        if _rate(cm, ct) >= r180 - 1e-12:
            ge180 += 1

        # Axis-preserving permutation + random orientation flip (điều kiện 180°)
        c_k2 = pt_k2 = c_k8 = pt_k8 = c_tms = pt_tms = c_tmf = pt_tmf = c_nt = pt_nt = 0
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
            for u, v in pairs_k2:
                a, b = p[u], p[v]
                if a and b:
                    pt_k2 += 1
                    if a == b:
                        c_k2 += 1
            for u, v in pairs_k8:
                a, b = p[u], p[v]
                if a and b:
                    pt_k8 += 1
                    if a == b:
                        c_k8 += 1
            for u, v in pairs_tm_same:
                a, b = p[u], p[v]
                if a and b:
                    pt_tms += 1
                    if a == b:
                        c_tms += 1
            for u, v in pairs_tm_flip:
                a, b = p[u], p[v]
                if a and b:
                    pt_tmf += 1
                    if a == b:
                        c_tmf += 1
            # Test excl Thìn–Tuất (4, 10)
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
            for u, v in pairs_k2_nott:
                a, b = q5[u], q5[v]
                if a and b:
                    pt_nt += 1
                    if a == b:
                        c_nt += 1

        if c_k2 >= mk2:
            ge_k2_raw += 1
        if _rate(c_k2, pt_k2) >= rk2 - 1e-12:
            ge_k2_rate += 1
        if _rate(c_k8, pt_k8) >= rk8 - 1e-12:
            ge_k8_rate += 1
        if _rate(c_nt, pt_nt) >= r_nott - 1e-12:
            ge_nott_rate += 1
        if c_tms >= m_tms:
            ge_tms_raw += 1
        if _rate(c_tms, pt_tms) >= r_tms - 1e-12:
            ge_tms_rate += 1
        if c_tmf >= m_tmf:
            ge_tmf_raw += 1
        if _rate(c_tmf, pt_tmf) >= r_tmf - 1e-12:
            ge_tmf_rate += 1

    lt_k2 = None
    if "Liêm Trinh" in stars12:
        lr = rows12[stars12.index("Liêm Trinh")]
        lm = sum(1 for u, v in pairs_k2 if lr[u] and lr[v] and lr[u] == lr[v])
        lt = sum(1 for u, v in pairs_k2 if lr[u] and lr[v])
        lt_k2 = f"{lm}/{lt}"

    return {
        "n_stars": len(stars),
        "n_non_lum_stars": len(stars12),
        "n_cells": n_cells,
        "exact_180": {
            "match": m180,
            "total": t180,
            "pct": round(100 * r180, 2),
            "p_free_rate": round((ge180 + 1) / (N_PERM + 1), 6),
            "survives_bonf5": (ge180 + 1) / (N_PERM + 1) < ALPHA_180_5,
        },
        "k2_suu_mui": {
            "match": mk2,
            "total": tk2,
            "pct": round(100 * rk2, 2),
            "p_cond_180_raw": round((ge_k2_raw + 1) / (N_PERM + 1), 6),
            "p_cond_180_rate": round((ge_k2_rate + 1) / (N_PERM + 1), 6),
            "survives_bonf60_rate": (ge_k2_rate + 1) / (N_PERM + 1) < ALPHA_K2_5,
            **({"survives_repl6_rate": (ge_k2_rate + 1) / (N_PERM + 1) < ALPHA_REPL_6} if name in ("TT_Q3", "LGCT") else {}),
        },
        "k8_thin_tuat": {
            "match": mk8,
            "total": tk8,
            "pct": round(100 * rk8, 2),
            "p_cond_180_rate": round((ge_k8_rate + 1) / (N_PERM + 1), 6),
            "survives_bonf60_rate": (ge_k8_rate + 1) / (N_PERM + 1) < ALPHA_K2_5,
        },
        "k2_excl_thin_tuat": {
            "match": m_nott,
            "total": t_nott,
            "pct": round(100 * r_nott, 2),
            "p_cond_180_5axes_rate": round((ge_nott_rate + 1) / (N_PERM + 1), 6),
            "survives_bonf60_rate": (ge_nott_rate + 1) / (N_PERM + 1) < ALPHA_K2_5,
        },
        "tu_mo_pair": {
            "same": {
                "match": m_tms,
                "total": t_tms,
                "pct": round(100 * r_tms, 2),
                "p_cond_180_raw": round((ge_tms_raw + 1) / (N_PERM + 1), 6),
                "p_cond_180_rate": round((ge_tms_rate + 1) / (N_PERM + 1), 6),
                "survives_bonf150_rate": (ge_tms_rate + 1) / (N_PERM + 1) < ALPHA_AP_150,
                **({"survives_repl6_rate": (ge_tms_rate + 1) / (N_PERM + 1) < ALPHA_REPL_6} if name in ("TT_Q3", "LGCT") else {}),
            },
            "flip": {
                "match": m_tmf,
                "total": t_tmf,
                "pct": round(100 * r_tmf, 2),
                "p_cond_180_raw": round((ge_tmf_raw + 1) / (N_PERM + 1), 6),
                "p_cond_180_rate": round((ge_tmf_rate + 1) / (N_PERM + 1), 6),
                "survives_bonf150_rate": (ge_tmf_rate + 1) / (N_PERM + 1) < ALPHA_AP_150,
                **({"survives_repl6_rate": (ge_tmf_rate + 1) / (N_PERM + 1) < ALPHA_REPL_6} if name in ("TT_Q3", "LGCT") else {}),
            },
        },
        "liem_trinh_k2": lt_k2,
    }


def _analyze_aux_tan_bien() -> dict:
    raw = json.loads(DO_SANG_JSON.read_text(encoding="utf-8"))
    tb = raw["sach"]["tu-vi-dau-so-tan-bienphan2"]["bang"]
    aux = {}
    tot_cells = sym_stars = sym_cells = 0
    tu_mo = {"Thìn", "Tuất", "Sửu", "Mùi"}
    tu_sinh = {"Dần", "Thân", "Tỵ", "Hợi"}
    for star in sorted(tb):
        if star in MAIN14:
            continue
        for c_name, info in tb[star].items():
            assert info["muc"] == "đắc", f"Phụ tinh {star}@{c_name} có mức khác đắc: {info['muc']}"
        branches = {CHI_MAP[c] for c in tb[star]}
        is_180 = all(CHI[(CHI.index(b) + 6) % 12] in branches for b in branches)
        vn_set = set(tb[star].keys())
        group = (
            "Tứ Mộ (4 cung Thổ)" if vn_set == tu_mo
            else "Tứ Sinh" if vn_set == tu_sinh
            else "Tứ Mộ + Tỵ/Hợi" if vn_set == (tu_mo | {"Tỵ", "Hợi"})
            else "Đông–Tây (Dần/Mão–Thân/Dậu)" if vn_set == {"Dần", "Thân", "Mão", "Dậu"}
            else "Đối xứng 6 cung (Tý–Ngọ/Mão–Dậu/Sửu–Mùi)" if vn_set == {"Tý", "Ngọ", "Mão", "Dậu", "Sửu", "Mùi"}
            else "Bất đối xứng 180°"
        )
        n = len(branches)
        tot_cells += n
        if is_180:
            sym_stars += 1
            sym_cells += n
        aux[star] = {"count": n, "branches": list(tb[star].keys()), "sym_180": is_180, "pattern": group}
    return {
        "n_aux_stars": len(aux),
        "total_cells": tot_cells,
        "sym_180_stars": sym_stars,
        "sym_180_cells": sym_cells,
        "sym_180_cell_pct": round(100 * sym_cells / tot_cells, 2),
        "stars": aux,
    }


def main() -> None:
    t0 = time.perf_counter()
    rng = random.Random(SEED)
    tables = {
        "TT_Q2": _bang_theo_hinh(),
        "TT_Q3": _load_v2(TT_Q3_JSON),
        "TC": _bang_trung_chau(),
        "TB": _bang_tan_bien(),
        "LGCT": _load_v2(LGCT_JSON),
    }
    res_5 = {name: _analyze_5(name, tbl, rng) for name, tbl in tables.items()}
    aux_res = _analyze_aux_tan_bien()

    out = {
        "meta": {
            "script": "scripts/tu_vi_lab/kiem_chung_dot_118.py",
            "seed": SEED,
            "n_perm": N_PERM,
            "bonferroni": {
                "alpha_180_5": round(ALPHA_180_5, 6),
                "alpha_k2_60": round(ALPHA_K2_5, 6),
                "alpha_ap_150": round(ALPHA_AP_150, 6),
                "alpha_repl_6": round(ALPHA_REPL_6, 6),
            },
            "runtime_sec": round(time.perf_counter() - t0, 2),
        },
        "five_tables": res_5,
        "aux_tan_bien_46": aux_res,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {out['meta']['runtime_sec']} s -> {OUT_JSON}")
    for nm, d in res_5.items():
        print(
            f"[{nm:5s}] n={d['n_cells']:3d} | 180°={d['exact_180']['match']}/{d['exact_180']['total']}({d['exact_180']['pct']}%, p={d['exact_180']['p_free_rate']}) | "
            f"k2={d['k2_suu_mui']['match']}/{d['k2_suu_mui']['total']}({d['k2_suu_mui']['pct']}%, p_rate={d['k2_suu_mui']['p_cond_180_rate']}, b60={d['k2_suu_mui']['survives_bonf60_rate']}) | "
            f"TuMo_same={d['tu_mo_pair']['same']['match']}/{d['tu_mo_pair']['same']['total']}({d['tu_mo_pair']['same']['pct']}%, p_rate={d['tu_mo_pair']['same']['p_cond_180_rate']}) | "
            f"TuMo_flip={d['tu_mo_pair']['flip']['match']}/{d['tu_mo_pair']['flip']['total']}({d['tu_mo_pair']['flip']['pct']}%, p_rate={d['tu_mo_pair']['flip']['p_cond_180_rate']}) | LT_k2={d['liem_trinh_k2']}"
        )
    print(f"AUX: {aux_res['sym_180_stars']}/{aux_res['n_aux_stars']} stars, {aux_res['sym_180_cells']}/{aux_res['total_cells']} ({aux_res['sym_180_cell_pct']}%) 180° symmetric")


if __name__ == "__main__":
    main()
