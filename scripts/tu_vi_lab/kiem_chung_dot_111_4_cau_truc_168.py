"""Chuyên khảo 52 (Đợt 111): Kiểm định 4 cấu trúc ẩn trong 3 bảng độ sáng (168 ô):
(S1) Đối xứng qua trục đối cung (bi <-> bi+6) cùng cực sáng/tối
(S2) Cùng Âm/Dương (sao == chi) tăng tỷ lệ sáng
(S3) Tứ Mộ (Thìn/Tuất/Sửu/Mùi) khác biệt tỷ lệ sáng so với Tứ Sinh/Tứ Chính
(S4) Đồng hành với Ngũ Hành Tam Hợp Cục của địa chi (Dần-Ngọ-Tuất=Hỏa, v.v.)

Kiểm định Monte Carlo 20.000 phép hoán vị phân tầng theo sao, Bonferroni 12 phép (α = 0,004167).
"""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.ngu_hanh_nen import _STAR_BY_NAME, HANH_CHI, _hanh_chinh
from engine.tu_vi.sao_q3 import BRANCHES

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-111-4-cau-truc-168.json"
BOOKS = ("toan_thu", "trung_chau", "tan_bien")
N_PERM = 20_000
SEED = 20261231
ALPHA_BONF = round(0.05 / (len(BOOKS) * 4), 6)

# Địa chi dương: Tý(0), Dần(2), Thìn(4), Ngọ(6), Thân(8), Tuất(10)
YANG_CHI = {BRANCHES[i] for i in (0, 2, 4, 6, 8, 10)}
TU_MO = {"Thìn", "Tuất", "Sửu", "Mùi"}
TU_CHINH = {"Tý", "Ngọ", "Mão", "Dậu"}
TU_SINH = {"Dần", "Thân", "Tỵ", "Hợi"}
TAM_HOP_EL = {
    "Thân": "thủy", "Tý": "thủy", "Thìn": "thủy",
    "Dần": "hỏa", "Ngọ": "hỏa", "Tuất": "hỏa",
    "Tỵ": "kim", "Dậu": "kim", "Sửu": "kim",
    "Hợi": "mộc", "Mão": "mộc", "Mùi": "mộc",
}


def _stat_s1_opposite(star_grps: dict[str, list[str]]) -> float:
    same = tot = 0
    for grps in star_grps.values():
        for i in range(6):
            a, b = grps[i], grps[i + 6]
            if a in ("sang", "toi") and b in ("sang", "toi"):
                tot += 1
                if a == b:
                    same += 1
    return (same / tot) if tot else 0.0


def _stat_binary_diff(pairs: list[tuple[bool, str]]) -> float:
    t_s = t_tot = f_s = f_tot = 0
    for flag, grp in pairs:
        if grp not in ("sang", "toi"):
            continue
        if flag:
            t_tot += 1
            if grp == "sang":
                t_s += 1
        else:
            f_tot += 1
            if grp == "sang":
                f_s += 1
    return (t_s / t_tot - f_s / f_tot) if (t_tot and f_tot) else 0.0


def _star_is_yang(raw: str) -> bool | None:
    s = str(raw).lower()
    if "dương" in s or "duong" in s:
        return True
    if "âm" in s or "am" in s:
        return False
    return None


def _test_book(book: str, stars: list[str], rng: random.Random) -> dict:
    grps_by_star = {s: [nhom_sang(s, c, book) for c in BRANCHES] for s in stars}
    # Precompute binary feature arrays per star (ordered by BRANCHES 0..11)
    s2_flags = {}
    s3_flags = [c in TU_MO for c in BRANCHES]
    s4_flags = {}
    for s in stars:
        sy = _star_is_yang(_STAR_BY_NAME[s].am_duong)
        assert sy is not None, f"Thiếu âm/dương cho {s}"
        s2_flags[s] = [(c in YANG_CHI) == sy for c in BRANCHES]
        hp, _ = _hanh_chinh(_STAR_BY_NAME[s].ngu_hanh)
        s4_flags[s] = [TAM_HOP_EL[c] == hp for c in BRANCHES]

    obs_s1 = _stat_s1_opposite(grps_by_star)
    obs_s2 = _stat_binary_diff([(f, g) for s in stars for f, g in zip(s2_flags[s], grps_by_star[s], strict=True)])
    obs_s3 = _stat_binary_diff([(f, g) for s in stars for f, g in zip(s3_flags, grps_by_star[s], strict=True)])
    obs_s4 = _stat_binary_diff([(f, g) for s in stars for f, g in zip(s4_flags[s], grps_by_star[s], strict=True)])

    # Check raw subgroup rates for S3 (Tứ Sinh / Tứ Chính / Tứ Mộ)
    tri_rates = {}
    for label, sset in (("tu_sinh", TU_SINH), ("tu_chinh", TU_CHINH), ("tu_mo", TU_MO)):
        sang = toi = trung = 0
        for s in stars:
            for c, g in zip(BRANCHES, grps_by_star[s], strict=True):
                if c in sset:
                    if g == "sang":
                        sang += 1
                    elif g == "toi":
                        toi += 1
                    else:
                        trung += 1
        tri_rates[label] = {"sang": sang, "toi": toi, "trung": trung, "sang_pct_polarized": round(sang / (sang + toi) * 100, 2) if (sang + toi) else 0.0}

    ge_s1 = ge_s2 = ge_s3_abs = ge_s4 = 0
    for _ in range(N_PERM):
        shuf = {}
        for s in stars:
            arr = grps_by_star[s][:]
            rng.shuffle(arr)
            shuf[s] = arr
        if _stat_s1_opposite(shuf) >= obs_s1 - 1e-12:
            ge_s1 += 1
        if _stat_binary_diff([(f, g) for s in stars for f, g in zip(s2_flags[s], shuf[s], strict=True)]) >= obs_s2 - 1e-12:
            ge_s2 += 1
        if abs(_stat_binary_diff([(f, g) for s in stars for f, g in zip(s3_flags, shuf[s], strict=True)])) >= abs(obs_s3) - 1e-12:
            ge_s3_abs += 1
        if _stat_binary_diff([(f, g) for s in stars for f, g in zip(s4_flags[s], shuf[s], strict=True)]) >= obs_s4 - 1e-12:
            ge_s4 += 1

    # Also compute exact same/opposite pair counts for S1
    s1_same = s1_tot = 0
    for grps in grps_by_star.values():
        for i in range(6):
            a, b = grps[i], grps[i + 6]
            if a in ("sang", "toi") and b in ("sang", "toi"):
                s1_tot += 1
                if a == b:
                    s1_same += 1

    return {
        "S1_doi_cung_cung_cuc": {
            "same_pairs": s1_same,
            "polarized_pairs": s1_tot,
            "same_pct": round(obs_s1 * 100, 2),
            "p_within_star_one_sided": round((ge_s1 + 1) / (N_PERM + 1), 6),
            "survives_bonf": ((ge_s1 + 1) / (N_PERM + 1)) < ALPHA_BONF,
        },
        "S2_cung_am_duong": {
            "obs_diff_pp": round(obs_s2 * 100, 2),
            "p_within_star_one_sided": round((ge_s2 + 1) / (N_PERM + 1), 6),
            "survives_bonf": ((ge_s2 + 1) / (N_PERM + 1)) < ALPHA_BONF,
        },
        "S3_tu_mo_vs_con_lai": {
            "obs_diff_pp": round(obs_s3 * 100, 2),
            "p_within_star_two_sided": round((ge_s3_abs + 1) / (N_PERM + 1), 6),
            "survives_bonf": ((ge_s3_abs + 1) / (N_PERM + 1)) < ALPHA_BONF,
            "by_group": tri_rates,
        },
        "S4_dong_hanh_tam_hop_cuc": {
            "obs_diff_pp": round(obs_s4 * 100, 2),
            "p_within_star_one_sided": round((ge_s4 + 1) / (N_PERM + 1), 6),
            "survives_bonf": ((ge_s4 + 1) / (N_PERM + 1)) < ALPHA_BONF,
        },
    }


def run_sweep() -> dict:
    t0 = time.perf_counter()
    assert set(BRANCHES) == set(HANH_CHI)
    stars = sorted(_STAR_BY_NAME)
    rng = random.Random(SEED)
    by_book = {b: _test_book(b, stars, rng) for b in BOOKS}
    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "elapsed_sec": elapsed,
        "seed": SEED,
        "n_perm": N_PERM,
        "alpha_bonferroni_12_tests": ALPHA_BONF,
        "by_book": by_book,
    }


def main() -> None:
    res = run_sweep()
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {OUT_JSON} in {res['elapsed_sec']}s | alpha_bonf={res['alpha_bonferroni_12_tests']}")
    for b in BOOKS:
        print(f"=== {b} ===")
        for k, v in res["by_book"][b].items():
            summary = {kk: vv for kk, vv in v.items() if kk != "by_group"}
            print(f"  {k}: {summary}")


if __name__ == "__main__":
    main()
