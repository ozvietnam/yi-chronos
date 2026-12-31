"""Kiểm chứng đại số chuyên sâu Tam Thức đợt 2: Sơ Truyền/va chạm Đại Lục Nhâm & chu kỳ Thái Ất 360 năm (Đợt 204)."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.tam_thuc.dai_luc_nham import BRANCHES, STEMS, audit_720_khoa, cast_dai_luc_nham
from engine.tam_thuc.thai_at import audit_thai_at_360_cycle, tinh_thai_at_nien_gia

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tam-thuc" / "so-lieu-tam-thuc-dot2.json"


def _build_payload() -> dict[str, Any]:
    # 1. Đại Lục Nhâm: kiểm bất biến 720 khóa theo cả 12 Nguyệt Tướng & va chạm (Tứ Khóa, Tam Truyền)
    so_truyen_by_nt_identical = True
    base_dln = audit_720_khoa("Hợi")
    base_st = base_dln["so_truyen_branch_counts"]
    for nt in BRANCHES:
        cur = audit_720_khoa(nt)
        if cur["so_truyen_branch_counts"] != base_st:
            so_truyen_by_nt_identical = False

    # Đếm phân bố Sơ / Trung / Mạt Truyền và độ bội va chạm (Tứ Khóa, Tam Truyền) trên 720 khóa
    st_cnt: Counter[str] = Counter()
    trung_cnt: Counter[str] = Counter()
    mat_cnt: Counter[str] = Counter()
    sig_groups: Counter[tuple[Any, ...]] = Counter()
    for idx in range(60):
        stem = STEMS[idx % 10]
        branch = BRANCHES[idx % 12]
        for hour in BRANCHES:
            r = cast_dai_luc_nham(stem, branch, hour, "Hợi")
            tt = r["tam_truyen"]
            st_cnt[tt[0]["chi"]] += 1
            trung_cnt[tt[1]["chi"]] += 1
            mat_cnt[tt[2]["chi"]] += 1
            sig = (
                tuple((k["duoi"], k["tren"]) for k in r["tu_khoa"]),
                tuple(x["chi"] for x in tt),
            )
            sig_groups[sig] += 1

    mult_dist = dict(sorted(Counter(sig_groups.values()).items()))
    max_st = max(st_cnt.items(), key=lambda kv: (kv[1], kv[0]))
    min_st = min(st_cnt.items(), key=lambda kv: (kv[1], kv[0]))
    max_tt = max(trung_cnt.items(), key=lambda kv: (kv[1], kv[0]))
    min_tt = min(trung_cnt.items(), key=lambda kv: (kv[1], kv[0]))
    max_mt = max(mat_cnt.items(), key=lambda kv: (kv[1], kv[0]))
    min_mt = min(mat_cnt.items(), key=lambda kv: (kv[1], kv[0]))

    # 2. Thái Ất Thần Số: phân bố tương quan, loại toán trên 72 cục & 360 năm (1864–2223)
    ta_cycle = audit_thai_at_360_cycle(1864)
    tq_360: Counter[str] = Counter()
    chu_loai_360: Counter[str] = Counter()
    khach_loai_360: Counter[str] = Counter()
    tq_72: Counter[str] = Counter()
    for off in range(360):
        r = tinh_thai_at_nien_gia(1864 + off)
        ts = r["toan_so"]
        tq_360[ts["tuong_quan"]] += 1
        chu_loai_360[ts["chu_loai"]] += 1
        khach_loai_360[ts["khach_loai"]] += 1
        if off < 72:
            tq_72[ts["tuong_quan"]] += 1

    ta_2027 = tinh_thai_at_nien_gia(2027)

    return {
        "schema_version": "dot204_tam_thuc_dot2_v1",
        "dai_luc_nham_720": {
            "total_khoa": 720,
            "unique_signatures": len(sig_groups),
            "collision_count": 720 - len(sig_groups),
            "collision_pct": round(100.0 * (720 - len(sig_groups)) / 720, 2),
            "signature_multiplicity": {str(k): v for k, v in mult_dist.items()},
            "so_truyen_invariant_all_12_nguyet_tuong": so_truyen_by_nt_identical,
            "so_truyen": {
                "counts": {b: st_cnt[b] for b in BRANCHES},
                "max": {"chi": max_st[0], "count": max_st[1], "pct": round(100.0 * max_st[1] / 720, 2)},
                "min": {"chi": min_st[0], "count": min_st[1], "pct": round(100.0 * min_st[1] / 720, 2)},
                "ratio": round(max_st[1] / min_st[1], 4),
            },
            "trung_truyen": {
                "counts": {b: trung_cnt[b] for b in BRANCHES},
                "max": {"chi": max_tt[0], "count": max_tt[1]},
                "min": {"chi": min_tt[0], "count": min_tt[1]},
                "ratio": round(max_tt[1] / min_tt[1], 4),
            },
            "mat_truyen": {
                "counts": {b: mat_cnt[b] for b in BRANCHES},
                "max": {"chi": max_mt[0], "count": max_mt[1]},
                "min": {"chi": min_mt[0], "count": min_mt[1]},
                "ratio": round(max_mt[1] / min_mt[1], 4),
            },
        },
        "thai_at_360": {
            "range": [1864, 2223],
            "total_years": ta_cycle["total_years"],
            "distinct_cuc_72": ta_cycle["distinct_cuc_72"],
            "balanced_45_years_per_palace": ta_cycle["balanced_45_years_per_palace"],
            "period_72_exact": ta_cycle["period_72_exact"],
            "tuong_quan_72": dict(sorted(tq_72.items(), key=lambda kv: (-kv[1], kv[0]))),
            "tuong_quan_360": dict(sorted(tq_360.items(), key=lambda kv: (-kv[1], kv[0]))),
            "tuong_quan_360_pct": {
                k: round(100.0 * v / 360, 2)
                for k, v in sorted(tq_360.items(), key=lambda kv: (-kv[1], kv[0]))
            },
            "chu_loai_360": dict(sorted(chu_loai_360.items(), key=lambda kv: (-kv[1], kv[0]))),
            "khach_loai_360": dict(sorted(khach_loai_360.items(), key=lambda kv: (-kv[1], kv[0]))),
            "exact_5x_72": all(tq_360[k] == 5 * tq_72[k] for k in tq_360),
            "snapshot_2027": {
                "can_chi_nam": ta_2027["can_chi_nam"],
                "cuc_72": ta_2027["cuc_72"],
                "nguyen_5": ta_2027["nguyen_5"],
                "thai_at_cung": ta_2027["thai_at"]["cung"],
                "thai_at_ten": ta_2027["thai_at"]["ten"],
                "thai_at_huong": ta_2027["thai_at"]["huong"],
                "van_xuong_than": ta_2027["van_xuong"]["than"],
                "van_xuong_cung": ta_2027["van_xuong"]["cung"],
                "ke_than_than": ta_2027["ke_than"]["than"],
                "ke_than_cung": ta_2027["ke_than"]["cung"],
                "thuy_kich_than": ta_2027["thuy_kich"]["than"],
                "thuy_kich_cung": ta_2027["thuy_kich"]["cung"],
                "chu_toan": ta_2027["toan_so"]["chu_toan"],
                "khach_toan": ta_2027["toan_so"]["khach_toan"],
                "dinh_toan": ta_2027["toan_so"]["dinh_toan"],
                "tuong_quan": ta_2027["toan_so"]["tuong_quan"],
            },
        },
    }


def run_all(*, write: bool = False) -> dict[str, Any]:
    payload = _build_payload()
    if write:
        OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
        OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run_all(write=args.write), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
