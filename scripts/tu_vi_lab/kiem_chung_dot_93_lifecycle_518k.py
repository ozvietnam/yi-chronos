"""Đợt 93 — Vét cạn 518.400 lá số: Vòng Trường Sinh (Thủy–Thổ vs Hỏa–Thổ), Đại Vận, Tiểu Hạn & Mệnh Chủ / Thân Chủ.

Lưu kết quả tại docs/nghien-cuu-tu-vi/so-lieu-dot-93-lifecycle-518k.json.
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
    _CUC_TRUONG_SINH_START,
    _MENH_CHU_BY_BRANCH,
    _THAN_CHU_BY_YEAR_BRANCH,
    _TRUONG_SINH_12,
    cast_la_so,
    cuc_so,
    cung_menh_index,
    cung_than_index,
    dai_van_direction,
    loc_ton,
    menh_chu,
    place_14_chinh_tinh,
    than_chu,
    tieu_han_for_age,
    tu_vi_position,
    van_khuc,
    van_xuong,
    vong_trang_sinh,
)
from engine.tu_vi.sao_q3 import BRANCHES, STEMS, triet, tuan  # noqa: E402


def run_sweep() -> dict:
    t0 = time.perf_counter()
    hoa_giap = [(STEMS[n % 10], BRANCHES[n % 12]) for n in range(60)]
    genders = ("nam", "nữ")

    mh_pairs = [(m, h, cung_menh_index(m, h), cung_than_index(m, h)) for m in range(1, 13) for h in range(1, 13)]
    # Cache VCD sets by tu_vi_idx
    chinh_by_tv = [place_14_chinh_tinh(tv) for tv in range(12)]
    vcd_by_tv = [frozenset(i for i in range(12) if i not in chinh_by_tv[tv].values()) for tv in range(12)]

    # Build lookup (cuc, direction) -> state_at_branch[0..11]
    ts_idx_by_cd: dict[tuple[int, int], list[int]] = {}
    for cuc in (2, 3, 4, 5, 6):
        start = BRANCHES.index(_CUC_TRUONG_SINH_START[cuc])
        for d in (1, -1):
            arr = [0] * 12
            for state_i in range(12):
                arr[(start + d * state_i) % 12] = state_i
            ts_idx_by_cd[(cuc, d)] = arr

    total_charts = 0
    cuc_dist: Counter[int] = Counter()
    dir_dist: Counter[str] = Counter()
    ts_at_menh: Counter[str] = Counter()
    ts_at_than: Counter[str] = Counter()
    tho_flip_charts = 0
    tho_state_flip_pairs: Counter[str] = Counter()

    # Đại vận VCD / Tuần / Triệt by cycle k=0..5 (tuổi bắt đầu: cục + 10k)
    dv_cycle_vcd = [0] * 6
    dv_cycle_tt = [0] * 6

    # Mệnh chủ / Thân chủ distributions + đồng cung Mệnh
    mc_dist: Counter[str] = Counter()
    tc_dist: Counter[str] = Counter()
    mc_in_menh = 0
    mc_not_in_chinh_tinh_table = sorted(set(_MENH_CHU_BY_BRANCH.values()))
    tc_stars_table = sorted(set(_THAN_CHU_BY_YEAR_BRANCH.values()))

    # Precompute Tiểu Hạn "Trùng Phùng Thái Tuế" (tieu_han == luu_nien_chi) over 120 years (12 chi × 2 giới × 12 tuổi)
    th_trung_thai_tue: dict[str, dict] = {}
    for g in genders:
        hits = 0
        total_slots = 0
        hit_branches: Counter[str] = Counter()
        for yb_i, yb in enumerate(BRANCHES):
            for age in range(1, 13):
                ln_i = (yb_i + age - 1) % 12
                th_i = tieu_han_for_age(yb, g, age)
                total_slots += 1
                if th_i == ln_i:
                    hits += 1
                    hit_branches[BRANCHES[th_i]] += 1
        th_trung_thai_tue[g] = {
            "total_year_slots": total_slots,
            "hits": hits,
            "pct": round(100.0 * hits / total_slots, 4),
            "hit_branches": dict(sorted(hit_branches.items())),
        }

    # Verify cross-check against live cast_la_so() across 60 Hoa Giáp × 2 = 120 charts
    cross_total = 0
    cross_mismatches = 0

    for idx_hg, (ys, yb) in enumerate(hoa_giap):
        tu_set = frozenset(tuan(ys, yb))
        tr_set = frozenset(triet(ys))
        tt_set = tu_set | tr_set
        lt_idx = loc_ton(ys)
        tc_name = than_chu(yb)
        cuc_by_menh = [cuc_so(ys, BRANCHES[mi]) for mi in range(12)]
        tv_by_menh_day = [[tu_vi_position(cuc_by_menh[mi], d) for d in range(1, 31)] for mi in range(12)]

        for g in genders:
            direction = dai_van_direction(ys, g)
            d_label = "thuan" if direction == 1 else "nghich"
            for m, h, menh_i, than_i in mh_pairs:
                cuc = cuc_by_menh[menh_i]
                ts_arr = ts_idx_by_cd[(cuc, direction)]
                mc_name = menh_chu(menh_i)
                vx_idx = van_xuong(h)
                vk_idx = van_khuc(h)
                tv_list = tv_by_menh_day[menh_i]

                cuc_dist[cuc] += 30
                dir_dist[d_label] += 30
                ts_m_state = ts_arr[menh_i]
                ts_t_state = ts_arr[than_i]
                ts_at_menh[_TRUONG_SINH_12[ts_m_state]] += 30
                ts_at_than[_TRUONG_SINH_12[ts_t_state]] += 30
                mc_dist[mc_name] += 30
                tc_dist[tc_name] += 30

                if cuc == 5:
                    tho_flip_charts += 30
                    opp_state = (ts_m_state + 6) % 12
                    tho_state_flip_pairs[f"{_TRUONG_SINH_12[ts_m_state]}↔{_TRUONG_SINH_12[opp_state]}"] += 30

                # Đại vận Tuần/Triệt depends only on (menh_i, direction, tt_set)
                for k in range(6):
                    dv_bi = (menh_i + direction * k) % 12
                    if dv_bi in tt_set:
                        dv_cycle_tt[k] += 30

                for d_i, tv in enumerate(tv_list, 1):
                    total_charts += 1
                    chinh = chinh_by_tv[tv]
                    vcd = vcd_by_tv[tv]

                    for k in range(6):
                        if (menh_i + direction * k) % 12 in vcd:
                            dv_cycle_vcd[k] += 1

                    # Mệnh Chủ sitting in Mệnh palace
                    if mc_name in chinh:
                        mc_bi = chinh[mc_name]
                    elif mc_name == "Lộc Tồn":
                        mc_bi = lt_idx
                    elif mc_name == "Văn Xương":
                        mc_bi = vx_idx
                    elif mc_name == "Văn Khúc":
                        mc_bi = vk_idx
                    else:
                        raise ValueError(f"Unknown menh_chu: {mc_name}")
                    if mc_bi == menh_i:
                        mc_in_menh += 1

                    # Live cross-check once per (Hoa Giáp, gender) -> 120 charts
                    if m == (idx_hg % 12) + 1 and h == ((idx_hg * 5) % 12) + 1 and d_i == ((idx_hg * 7) % 30) + 1:
                        c = cast_la_so(
                            lunar_month=m, lunar_day=d_i, hour_branch=BRANCHES[h - 1],
                            year_stem=ys, year_branch=yb, gender=g,
                        )
                        live_ts = vong_trang_sinh(c["cuc"], ys, g)
                        live_ts_menh = next(k for k, v in live_ts.items() if v == c["menh_index"])
                        if live_ts_menh != _TRUONG_SINH_12[ts_m_state]:
                            cross_mismatches += 1
                        if c["menh_chu"] != mc_name or c["than_chu"] != tc_name:
                            cross_mismatches += 1
                        if c["dai_van"][0]["branch_index"] != menh_i:
                            cross_mismatches += 1
                        cross_total += 1

    def pct(x: int, denom: int = total_charts) -> float:
        return round(100.0 * x / denom, 4)

    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "total_charts": total_charts,
        "elapsed_sec": elapsed,
        "cross_check": {"charts": cross_total, "mismatches": cross_mismatches},
        "cuc_distribution": {str(k): {"count": v, "pct": pct(v)} for k, v in sorted(cuc_dist.items())},
        "dai_van_direction": {k: {"count": v, "pct": pct(v)} for k, v in sorted(dir_dist.items())},
        "vong_truong_sinh": {
            "at_menh": {s: {"count": ts_at_menh[s], "pct": pct(ts_at_menh[s])} for s in _TRUONG_SINH_12},
            "at_than": {s: {"count": ts_at_than[s], "pct": pct(ts_at_than[s])} for s in _TRUONG_SINH_12},
            "tho_cuc_vs_bat_tu_flip": {
                "charts": tho_flip_charts,
                "pct": pct(tho_flip_charts),
                "note": "Thổ Ngũ Cục: Tử Vi khởi Thân (Thủy–Thổ đồng cung), Bát Tự khởi Dần (Hỏa–Thổ đồng cung) -> lệch đúng 6 cung (180°).",
                "menh_state_pairs": dict(tho_state_flip_pairs.most_common()),
            },
        },
        "dai_van_cycles_1_to_6": {
            f"cycle_{k + 1}": {
                "vcd": {"count": dv_cycle_vcd[k], "pct": pct(dv_cycle_vcd[k])},
                "tuan_or_triet": {"count": dv_cycle_tt[k], "pct": pct(dv_cycle_tt[k])},
            }
            for k in range(6)
        },
        "tieu_han_trung_phung_thai_tue": th_trung_thai_tue,
        "menh_chu": {
            "distinct_stars_in_table": mc_not_in_chinh_tinh_table,
            "distribution": {k: {"count": v, "pct": pct(v)} for k, v in mc_dist.most_common()},
            "in_menh_palace": {"count": mc_in_menh, "pct": pct(mc_in_menh)},
        },
        "than_chu": {
            "distinct_stars_in_table": tc_stars_table,
            "distribution": {k: {"count": v, "pct": pct(v)} for k, v in tc_dist.most_common()},
        },
    }


def main() -> None:
    res = run_sweep()
    out = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-93-lifecycle-518k.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
