"""Đợt 98 — Kiểm chứng vét cạn: hop_tuoi_dau_nam (3.600 cặp Hoa Giáp), trục Cương–Nhu (518.400 lá) & hop_hon.py (Cục/Phu Thê).

Lưu kết quả tại docs/nghien-cuu-tu-vi/so-lieu-dot-98-hop-hon-6phai-3600.json.
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import (  # noqa: E402
    TU_HOA_TABLE,
    cast_la_so,
    cuc_so,
    cung_menh_index,
    place_14_chinh_tinh,
    tu_vi_position,
    van_khuc,
    van_xuong,
)
from engine.tu_vi.hop_hon import (  # noqa: E402
    CUC_NH,
    SAO_CUONG,
    SAO_NHU,
    _KHAC,
    _SINH,
    _tu_vi_compat,
)
from engine.tu_vi.la_so_input_builder import (  # noqa: E402
    CUC_NAME_TO_CANON,
    STAR_VI_TO_CANON,
    build_la_so_input,
)
from engine.tu_vi.sao_q3 import BRANCHES, STEMS  # noqa: E402
from engine.tu_vi.so_sanh_6_phai_hop_tuoi import hop_tuoi_dau_nam  # noqa: E402


def run_sweep() -> dict:
    t0 = time.perf_counter()

    # 1. Exhaustive 60 × 60 = 3.600 Hoa Giáp pairs for hop_tuoi_dau_nam
    total_pairs = 0
    asym_pairs = 0
    chi_rel_dist: Counter[str] = Counter()
    band_dist: Counter[str] = Counter()
    idx_dist: Counter[int] = Counter()
    can_ngu_hop = 0
    idx_sum = 0

    for y1 in range(1984, 2044):
        for y2 in range(1984, 2044):
            r12 = hop_tuoi_dau_nam(y1, y2, nam_tet=2027)
            r21 = hop_tuoi_dau_nam(y2, y1, nam_tet=2027)
            if r12 != r21:
                asym_pairs += 1
            total_pairs += 1
            chi_rel_dist[r12["chi_rel"]] += 1
            band_dist[r12["band"]] += 1
            idx_dist[r12["symmetry_index"]] += 1
            idx_sum += r12["symmetry_index"]
            if r12["can_ngu_hop"]:
                can_ngu_hop += 1

    # 2. 144 Địa Chi pairs for _tu_vi_compat Phu Thê delta (18 / -12 / -6 / 0)
    # 5 × 5 = 25 Cục pairs for _tu_vi_compat Cục sinh/khắc/cùng
    cuc_vals = list(CUC_NH.values())
    cuc_pair_dist: Counter[str] = Counter()
    for c1 in cuc_vals:
        for c2 in cuc_vals:
            if _SINH.get(c1) == c2 or _SINH.get(c2) == c1:
                cuc_pair_dist["sinh"] += 1
            elif _KHAC.get(c1) == c2 or _KHAC.get(c2) == c1:
                cuc_pair_dist["khac"] += 1
            else:
                cuc_pair_dist["cung"] += 1

    # 3. Exhaustive 518.400 charts: Mệnh Cương–Nhu & Hóa Lộc tại Phu Thê (default table)
    chinh_by_tv = [place_14_chinh_tinh(tv) for tv in range(12)]
    cuong_nhu_by_tv_menh: dict[tuple[int, int], str] = {}
    for tv in range(12):
        chinh = chinh_by_tv[tv]
        for mi in range(12):
            stars = [STAR_VI_TO_CANON[s] for s, bi in chinh.items() if bi == mi]
            if not stars:
                cuong_nhu_by_tv_menh[(tv, mi)] = "vcd"
            else:
                has_c = any(s in SAO_CUONG for s in stars)
                has_n = any(s in SAO_NHU for s in stars)
                if has_c and has_n:
                    cuong_nhu_by_tv_menh[(tv, mi)] = "hon_hop"
                elif has_c:
                    cuong_nhu_by_tv_menh[(tv, mi)] = "cuong"
                else:
                    cuong_nhu_by_tv_menh[(tv, mi)] = "nhu"

    mh_pairs = [(m, h, cung_menh_index(m, h)) for m in range(1, 13) for h in range(1, 13)]
    hoa_giap = [(STEMS[n % 10], BRANCHES[n % 12]) for n in range(60)]
    cn_dist: Counter[str] = Counter()
    phu_the_hoa_loc = 0
    total_charts = 0

    for ys, _yb in hoa_giap:
        loc_star = TU_HOA_TABLE[ys]["Lộc"]
        cuc_by_menh = [cuc_so(ys, BRANCHES[mi]) for mi in range(12)]
        tv_by_menh_day = [[tu_vi_position(cuc_by_menh[mi], d) for d in range(1, 31)] for mi in range(12)]
        for _m, h, mi in mh_pairs:
            pt_i = (mi - 2) % 12  # Phu Thê (CCW -2)
            vx_i = van_xuong(h)
            vk_i = van_khuc(h)
            for tv in tv_by_menh_day[mi]:
                total_charts += 2
                cn_dist[cuong_nhu_by_tv_menh[(tv, mi)]] += 2
                chinh = chinh_by_tv[tv]
                if loc_star in chinh:
                    lbi = chinh[loc_star]
                elif loc_star == "Văn Xương":
                    lbi = vx_i
                elif loc_star == "Văn Khúc":
                    lbi = vk_i
                else:
                    raise ValueError(f"Unexpected loc_star: {loc_star}")
                if lbi == pt_i:
                    phu_the_hoa_loc += 2

    # Double-check: build_la_so_input lacks "cuc" key, causing hop_hon._tu_vi_compat to skip Cục rule
    c1 = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Canh", year_branch="Ngọ", gender="nam")
    c2 = cast_la_so(lunar_month=2, lunar_day=10, hour_branch="Mão", year_stem="Ất", year_branch="Sửu", gender="nữ")
    i1 = build_la_so_input(c1, "nam")
    i2 = build_la_so_input(c2, "nữ")
    r_missing = _tu_vi_compat(i1, i2)
    i1_with_cuc = {**i1, "cuc": CUC_NAME_TO_CANON[i1["cuc_name"]]}
    i2_with_cuc = {**i2, "cuc": CUC_NAME_TO_CANON[i2["cuc_name"]]}
    r_with = _tu_vi_compat(i1_with_cuc, i2_with_cuc)

    def pct(x: int, denom: int) -> float:
        return round(100.0 * x / denom, 4)

    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "elapsed_sec": elapsed,
        "hop_tuoi_3600_pairs": {
            "total_pairs": total_pairs,
            "asymmetric_pairs": asym_pairs,
            "mean_symmetry_index": round(idx_sum / total_pairs, 4),
            "can_ngu_hop": {"count": can_ngu_hop, "pct": pct(can_ngu_hop, total_pairs)},
            "chi_rel": {k: {"count": v, "pct": pct(v, total_pairs)} for k, v in sorted(chi_rel_dist.items())},
            "band": {k: {"count": v, "pct": pct(v, total_pairs)} for k, v in sorted(band_dist.items())},
            "symmetry_index_hist": {str(k): {"count": v, "pct": pct(v, total_pairs)} for k, v in sorted(idx_dist.items())},
        },
        "hop_hon_cuc_25_pairs": {k: {"count": v, "pct": pct(v, 25)} for k, v in sorted(cuc_pair_dist.items())},
        "cuong_nhu_518k": {
            "total_charts": total_charts,
            "sao_cuong_count": len(SAO_CUONG),
            "sao_nhu_count": len(SAO_NHU),
            "menh_classification": {k: {"count": v, "pct": pct(v, total_charts)} for k, v in sorted(cn_dist.items())},
            "phu_the_hoa_loc": {"count": phu_the_hoa_loc, "pct": pct(phu_the_hoa_loc, total_charts)},
        },
        "build_la_so_input_cuc_gap_demo": {
            "build_la_so_input_has_cuc_key": "cuc" in i1,
            "build_la_so_input_has_cuc_name_key": "cuc_name" in i1,
            "score_without_cuc_key": r_missing["diem"],
            "score_with_cuc_key": r_with["diem"],
            "cuc_delta_missed": r_with["diem"] - r_missing["diem"],
        },
    }


def main() -> None:
    res = run_sweep()
    out = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-98-hop-hon-6phai-3600.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
