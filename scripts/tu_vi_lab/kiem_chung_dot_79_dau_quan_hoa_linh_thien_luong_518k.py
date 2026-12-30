#!/usr/bin/env python3
"""Đợt 79 — Chứng minh 3 định lý đại số trên `518.400` lá: `Đẩu Quân` (`dau_quan.py`), `Hỏa/Linh` `3` lối an (`hoa_linh_phai.py`) & `Thiên Lương` (`thien_luong.py`).

Không dùng mô hình ngôn ngữ, không đường dẫn cá nhân, không dữ liệu đời tư.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao as an
from engine.tu_vi.dau_quan import BRANCHES, compute_dau_quan
from engine.tu_vi.hoa_linh_phai import cac_loi
from engine.tu_vi.thien_luong import CHI, luan_thien_luong

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-79-dau-quan-hoa-linh-thien-luong-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CAN_KEYS = ["giap", "at", "binh", "dinh", "mau", "ky", "canh", "tan", "nham", "quy"]
PALACE_ORDER = [
    "Mệnh", "Huynh Đệ", "Phu Thê", "Tử Tức", "Tài Bạch", "Tật Ách",
    "Thiên Di", "Nô Bộc", "Quan Lộc", "Điền Trạch", "Phúc Đức", "Phụ Mẫu",
]


def main() -> int:
    t0 = time.time()

    # 1. Dau Quan parity theorem (all 12 luu_nien x 12 months x 12 hours = 1,728 combos)
    dq_sums: set[int] = set()
    even_year_palaces: set[str] = set()
    odd_year_palaces: set[str] = set()
    tu_tuc_in_ngo = 0
    for ln_i, ln in enumerate(BRANCHES):
        for m_num in range(1, 13):
            for hi, hb in enumerate(BRANCHES):
                dq_i = compute_dau_quan(ln, m_num, hb)["dau_quan_branch_index"]
                menh_i = an.cung_menh_index(m_num, hi + 1)
                dq_sums.add((dq_i + menh_i - ln_i) % 12)
                pal_name = PALACE_ORDER[(menh_i - dq_i) % 12]
                if ln_i % 2 == 0:
                    even_year_palaces.add(pal_name)
                else:
                    odd_year_palaces.add(pal_name)
                if ln == "Ngọ" and pal_name == "Tử Tức":
                    tu_tuc_in_ngo += 1
    assert sorted(dq_sums) == [2]
    assert len(even_year_palaces) == 6 and len(odd_year_palaces) == 6
    assert not (even_year_palaces & odd_year_palaces)

    # Verify with live an.cast_la_so palace index ordering
    ls_test = an.cast_la_so(lunar_month=4, lunar_day=10, hour_branch="Mão", year_stem="Bính", year_branch="Dần", gender="nam")
    m_test = next(p["branch_index"] for p in ls_test["palaces"] if p["name"] == "Mệnh")
    b2n = {p["branch_index"]: p["name"] for p in ls_test["palaces"]}
    assert all(b2n[(m_test - k) % 12] == PALACE_ORDER[k] for k in range(12))

    # 2. Hoa Tinh / Linh Tinh 3 placement schools (1,440 unique x 360 = 518,400 charts)
    hl_agree = Counter()
    hl_collide = Counter()
    tc_vn_both_hours: set[str] = set()
    tc_tt_both_hours: set[str] = set()
    unique_hl = 0
    for si, st in enumerate(STEMS):
        for bi in range(6):
            yb = BRANCHES[(si % 2) + 2 * bi]
            for hb in BRANCHES:
                for g_vi in ("nam", "nữ"):
                    unique_hl += 1
                    laws = cac_loi(st, yb, hb, g_vi)
                    tc, tt, vn = laws[0], laws[1], laws[2]
                    if tc["hoa"] == tt["hoa"] and tc["linh"] == tt["linh"]:
                        hl_agree["tc_tt_both"] += 360
                        tc_tt_both_hours.add(hb)
                    if tc["hoa"] == tt["hoa"]:
                        hl_agree["tc_tt_hoa"] += 360
                    if tc["linh"] == tt["linh"]:
                        hl_agree["tc_tt_linh"] += 360
                    if tc["hoa"] == vn["hoa"] and tc["linh"] == vn["linh"]:
                        hl_agree["tc_vn_both"] += 360
                        tc_vn_both_hours.add(hb)
                    if tc["hoa"] == vn["hoa"]:
                        hl_agree["tc_vn_hoa"] += 360
                    if tc["linh"] == vn["linh"]:
                        hl_agree["tc_vn_linh"] += 360
                    if tt["hoa"] == vn["hoa"] and tt["linh"] == vn["linh"]:
                        hl_agree["tt_vn_both"] += 360
                    if tt["hoa"] == vn["hoa"]:
                        hl_agree["tt_vn_hoa"] += 360
                    if tt["linh"] == vn["linh"]:
                        hl_agree["tt_vn_linh"] += 360
                    for law in laws:
                        if law["hoa"] == law["linh"]:
                            hl_collide[law["ten"]] += 360
    assert unique_hl * 360 == 518400

    # 3. Thien Luong (60 x 12 x 12 = 8,640 unique x 60 = 518,400 charts)
    bac_cnt = Counter()
    ad_cnt = Counter()
    dong_luc_detail = Counter()
    pair_vong = Counter()
    total_tl = 0
    for cc in range(60):
        can_k = CAN_KEYS[cc % 10]
        chi_k = CHI[cc % 12]
        for m_num in range(1, 13):
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                than_i = (2 + m_num - 1 + hi) % 12
                r = luan_thien_luong(can_k, chi_k, CHI[menh_i], CHI[than_i])
                w = 60  # 30 days x 2 genders
                total_tl += w
                bac_cnt[str(r["bac_tuoi"]["bac"])] += w
                ad_cnt[str(r["am_duong_menh"]["thuan_ly"])] += w
                mv, tv = r["tu_cach_menh"]["vong"], r["tu_cach_than"]["vong"]
                pair_vong[f"{mv} -> {tv}"] += w
                if r["dong_luc_doi_nguoi"] is not None:
                    dong_luc_detail[f"{mv} -> {tv}"] += w
    assert total_tl == 518400

    all_vongs = ["Thái Tuế", "Thiếu Dương", "Tuế Phá", "Thiếu Âm"]
    impossible_pairs = [
        f"{a} -> {b}" for a in all_vongs for b in all_vongs
        if f"{a} -> {b}" not in pair_vong
    ]

    report = {
        "dot": 79,
        "total_charts": 518400,
        "dau_quan": {
            "sum_dq_plus_menh_minus_ln_mod12": sorted(dq_sums),
            "yang_year_palaces": sorted(even_year_palaces),
            "yin_year_palaces": sorted(odd_year_palaces),
            "tu_tuc_hits_in_ngo_year": tu_tuc_in_ngo,
        },
        "hoa_linh_3_schools": {
            "unique_combos": unique_hl,
            "agreements": {
                k: {"count": v, "pct": round(v * 100.0 / 518400, 4)}
                for k, v in sorted(hl_agree.items())
            },
            "tc_tt_both_hours": sorted(tc_tt_both_hours),
            "tc_vn_both_hours": sorted(tc_vn_both_hours),
            "collisions": {
                "Trung Châu": hl_collide["Trung Châu"],
                "Toàn Thư": hl_collide["Toàn Thư"],
                "Phần lớn sách Việt": hl_collide["Phần lớn sách Việt"],
                "sach_viet_pct": round(hl_collide["Phần lớn sách Việt"] * 100.0 / 518400, 4),
            },
        },
        "thien_luong": {
            "bac_tuoi_counts": dict(sorted(bac_cnt.items())),
            "bac_tuoi_years_out_of_60": {k: v // 8640 for k, v in sorted(bac_cnt.items())},
            "am_duong_thuan_ly_true": ad_cnt["True"],
            "am_duong_thuan_ly_false": ad_cnt["False"],
            "pair_vong_distinct": len(pair_vong),
            "pair_vong_counts": dict(sorted(pair_vong.items())),
            "impossible_pairs": impossible_pairs,
            "dong_luc_doi_nguoi_total": sum(dong_luc_detail.values()),
            "dong_luc_doi_nguoi_pct": round(sum(dong_luc_detail.values()) * 100.0 / 518400, 4),
            "dong_luc_detail": dict(sorted(dong_luc_detail.items())),
        },
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s")
    print("  dau_quan yang:", report["dau_quan"]["yang_year_palaces"])
    print("  dau_quan yin :", report["dau_quan"]["yin_year_palaces"])
    print("  tu_tuc in Ngo:", tu_tuc_in_ngo)
    print("  hl_agree tc_tt_both:", report["hoa_linh_3_schools"]["agreements"]["tc_tt_both"], report["hoa_linh_3_schools"]["tc_tt_both_hours"])
    print("  hl_agree tc_vn_both:", report["hoa_linh_3_schools"]["agreements"]["tc_vn_both"], report["hoa_linh_3_schools"]["tc_vn_both_hours"])
    print("  hl_collide:", report["hoa_linh_3_schools"]["collisions"])
    print("  tl bac_tuoi:", report["thien_luong"]["bac_tuoi_years_out_of_60"], "pairs:", len(pair_vong), "dong_luc:", report["thien_luong"]["dong_luc_doi_nguoi_total"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
