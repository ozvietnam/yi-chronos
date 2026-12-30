"""Đợt 155 — Chuyên khảo 66: Đại số song hành Lộc–Xương–Khúc trong `luu_tru.py`,
tỷ lệ rỗng `sao_noi_dung` trong `doc_tien_trinh.py`, và 76 sao bị bỏ sót ở `per_cung_reading.py`.

Chỉ đọc `data/yi_wiki/wiki.sqlite3` ở chế độ `?mode=ro` (nhận biến môi trường `YI_WIKI_DB`).
Không ghi bất kỳ dữ liệu riêng tư hay đường dẫn cục bộ nào vào JSON đầu ra.
"""

from __future__ import annotations

import json
import os
import sqlite3
from collections import Counter
from pathlib import Path

from engine.tu_vi import concept_dict, doc_tien_trinh, luu_tru, tu_hoa_phai
from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so, loc_ton, tu_hoa_assignments
from engine.tu_vi.sua_cung import ma_dong

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-155-luu-tru-doc-tien-trinh.json"
STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = BRANCHES_TVI


def _chieu(b1: str, b2: str) -> bool:
    return ((BRANCHES.index(b2) - BRANCHES.index(b1)) % 12) in (0, 4, 6, 8)


def audit_luu_tru() -> dict:
    # 1. Bijection check across 10 stems: luu_van_xuong vs loc_ton, luu_van_khuc vs luu_van_xuong
    stem_table = []
    xuong_eq_loc_plus_3 = 0
    khuc_eq_2_minus_xuong = 0
    for st in STEMS:
        lt = loc_ton(st)
        vx = luu_tru.luu_van_xuong(st)
        vk = luu_tru.luu_van_khuc(st)
        if vx == (lt + 3) % 12:
            xuong_eq_loc_plus_3 += 1
        if vk == (2 - vx) % 12:
            khuc_eq_2_minus_xuong += 1
        stem_table.append({
            "stem": st,
            "loc_ton": BRANCHES[lt],
            "luu_van_xuong": BRANCHES[vx],
            "luu_van_khuc": BRANCHES[vk],
        })

    # 2. Exact equivalence check on 10x10 = 100 stem pairs
    equiv_lt_vx = 0
    equiv_lt_vk = 0
    for s1 in STEMS:
        lt1, vx1, vk1 = BRANCHES[loc_ton(s1)], BRANCHES[luu_tru.luu_van_xuong(s1)], BRANCHES[luu_tru.luu_van_khuc(s1)]
        for s2 in STEMS:
            lt2, vx2, vk2 = BRANCHES[loc_ton(s2)], BRANCHES[luu_tru.luu_van_xuong(s2)], BRANCHES[luu_tru.luu_van_khuc(s2)]
            c_lt = _chieu(lt1, lt2)
            if c_lt == _chieu(vx1, vx2):
                equiv_lt_vx += 1
            if c_lt == _chieu(vk1, vk2):
                equiv_lt_vk += 1

    # 3. Exact 60x60 = 3.600 valid Hoa Giap (ĐV, LN) pairs across all 5 tu_hoa_phai schools
    pairs_60 = [(STEMS[i % 10], BRANCHES[i % 12]) for i in range(60)]
    per_school = {}
    for phai in tu_hoa_phai.PHAI:
        cnt = Counter()
        for s1, b1 in pairs_60:
            d1 = luu_tru.sao_luu_cho_can_chi(s1, b1, phai)
            for s2, b2 in pairs_60:
                d2 = luu_tru.sao_luu_cho_can_chi(s2, b2, phai)
                sl_lt = _chieu(d1["loc_ton"], d2["loc_ton"])
                sl_h = bool(d1["tu_hoa"].get("Lộc")) and (d1["tu_hoa"]["Lộc"] == d2["tu_hoa"]["Lộc"])
                sk = bool(d1["tu_hoa"].get("Kỵ")) and (d1["tu_hoa"]["Kỵ"] == d2["tu_hoa"]["Kỵ"])
                xk = _chieu(d1["luu_van_xuong"], d2["luu_van_xuong"]) or _chieu(d1["luu_van_khuc"], d2["luu_van_khuc"])
                ng = _chieu(d1["nien_giai"], d2["nien_giai"])
                cnt["song_loc_lt"] += sl_lt
                cnt["song_loc_hoa"] += sl_h
                cnt["song_loc_hoa_without_lt"] += (sl_h and not sl_lt)
                cnt["song_loc_any"] += (sl_lt or sl_h)
                cnt["song_ky"] += sk
                cnt["xuong_khuc_hoi"] += xk
                cnt["nien_giai_dong_chieu"] += ng
                cnt["any_hit"] += (sl_lt or sl_h or sk or xk or ng)
                cnt["ng_given_lt_true"] += (ng and sl_lt)
                cnt["ng_given_lt_false"] += (ng and not sl_lt)
        lt_true = cnt["song_loc_lt"]
        lt_false = 3600 - lt_true
        per_school[phai] = {
            "total_pairs": 3600,
            "counts": dict(sorted(cnt.items())),
            "rates_pct": {
                k: round(100.0 * cnt[k] / 3600, 4)
                for k in (
                    "song_loc_lt",
                    "song_loc_hoa",
                    "song_loc_any",
                    "song_ky",
                    "xuong_khuc_hoi",
                    "nien_giai_dong_chieu",
                    "any_hit",
                )
            },
            "ng_cond_lt_true_pct": round(100.0 * cnt["ng_given_lt_true"] / lt_true, 4),
            "ng_cond_lt_false_pct": round(100.0 * cnt["ng_given_lt_false"] / lt_false, 4),
        }

    # 4. Verify whether any tu_hoa target across 5 schools misses {**chinh_tinh, **phu_tinh}
    sample_ls = cast_la_so(
        lunar_month=5, lunar_day=15, hour_branch="Ngọ",
        year_stem="Canh", year_branch="Ngọ", gender="nam",
    )
    star_pos = {**sample_ls["chinh_tinh"], **sample_ls["phu_tinh"]}
    missing_targets = {}
    ky_collisions = {}
    for phai in tu_hoa_phai.PHAI:
        miss = []
        ky_map: dict[str, list[str]] = {}
        for st in STEMS:
            th = tu_hoa_assignments(st, phai)
            ky_map.setdefault(th["Kỵ"], []).append(st)
            for hoa, star in th.items():
                if star not in star_pos:
                    miss.append({"stem": st, "hoa": hoa, "star": star})
        if miss:
            missing_targets[phai] = miss
        dups = {k: v for k, v in ky_map.items() if len(v) > 1}
        if dups:
            ky_collisions[phai] = dups

    return {
        "stem_bijection": {
            "xuong_eq_loc_ton_plus_3": xuong_eq_loc_plus_3,
            "khuc_eq_2_minus_xuong": khuc_eq_2_minus_xuong,
            "equiv_pairs_lt_vx_out_of_100": equiv_lt_vx,
            "equiv_pairs_lt_vk_out_of_100": equiv_lt_vk,
            "table": stem_table,
        },
        "per_school_60x60": per_school,
        "ky_collision_stems": ky_collisions,
        "missing_tu_hoa_targets_in_luu_tru_star_pos": missing_targets,
    }


def audit_per_cung_reading() -> dict:
    sample = cast_la_so(
        lunar_month=5, lunar_day=15, hour_branch="Ngọ",
        year_stem="Canh", year_branch="Ngọ", gender="nam",
    )
    chinh_keys = sorted(sample["chinh_tinh"].keys())
    included_phu = {**sample["phu_tinh"], **sample["sat_tinh"]}
    omitted_groups = {
        g: len(sample.get(g) or {})
        for g in ("sao_q2", "sao_q3", "sao_le", "thai_tue_belt", "bac_si_belt", "tuong_tinh_belt")
    }
    def_lens = {}
    truncated_at_170 = []
    for s in chinh_keys:
        d = (concept_dict.lookup(s) or {}).get("definition") or ""
        def_lens[s] = len(d)
        if len(d) > 170:
            cut_char = d[170]
            prev_char = d[169]
            truncated_at_170.append({
                "sao": s,
                "len": len(d),
                "mid_word": (prev_char.isalnum() and cut_char.isalnum()),
                "tail_preview": d[155:178],
            })
    return {
        "chinh_tinh_count": len(chinh_keys),
        "concept_dict_hits": sum(1 for v in def_lens.values() if v > 0),
        "included_phu_groups": {"phu_tinh": len(sample["phu_tinh"]), "sat_tinh": len(sample["sat_tinh"]), "total": len(included_phu)},
        "omitted_groups": omitted_groups,
        "omitted_total": sum(omitted_groups.values()),
        "definition_lengths": def_lens,
        "truncated_gt_170_count": len(truncated_at_170),
        "truncated_mid_word_count": sum(1 for x in truncated_at_170 if x["mid_word"]),
        "truncated_gt_170": truncated_at_170,
    }


def audit_doc_tien_trinh() -> dict:
    db_env = os.environ.get("YI_WIKI_DB")
    db_path = Path(db_env) if db_env else (ROOT / "data/yi_wiki/wiki.sqlite3")
    if not db_path.exists():
        return {"db_available": False}

    uri = db_path.resolve().as_uri() + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    cur = conn.cursor()
    try:
        fv_rows = cur.execute(
            "SELECT lop, founder_verified, COUNT(*) FROM sao_noi_dung GROUP BY lop, founder_verified ORDER BY lop, founder_verified"
        ).fetchall()
        distinct_fv1 = cur.execute(
            "SELECT lop, COUNT(DISTINCT sao_vi) FROM sao_noi_dung "
            "WHERE founder_verified=1 AND dich_thuan_viet IS NOT NULL AND dich_thuan_viet!='' GROUP BY lop ORDER BY lop"
        ).fetchall()
        fv1_defs = {
            r[0] for r in cur.execute(
                "SELECT DISTINCT sao_vi FROM sao_noi_dung "
                "WHERE lop='def' AND founder_verified=1 AND dich_thuan_viet IS NOT NULL AND dich_thuan_viet!=''"
            ).fetchall()
        }
        excluded_sql = ma_dong()
        fv1_cung_pairs_raw = {
            (r[0], r[1]) for r in cur.execute(
                "SELECT DISTINCT sao_vi, cung FROM sao_noi_dung "
                "WHERE lop='cung' AND founder_verified=1 AND dich_thuan_viet IS NOT NULL AND dich_thuan_viet!=''"
            ).fetchall()
        }
        fv1_cung_pairs = {
            (r[0], r[1]) for r in cur.execute(
                "SELECT DISTINCT sao_vi, cung FROM sao_noi_dung "
                f"WHERE lop='cung' AND founder_verified=1 AND id NOT IN ({excluded_sql}) "
                "AND dich_thuan_viet IS NOT NULL AND dich_thuan_viet!=''"
            ).fetchall()
        }
        ma_dong_dropped_pairs = sorted(f"{s}@{p}" for s, p in (fv1_cung_pairs_raw - fv1_cung_pairs))
        # Exact coverage across 120 sample charts (10 stems x 12 months, fixed day=15, hour=Ngọ, gender=nam)
        total_stars_4 = 0
        def_hit_4 = 0
        cung_hit_4 = 0
        total_stars_12 = 0
        def_hit_12 = 0
        cung_hit_12 = 0
        total_charts = 0
        dup_star_names = 0
        cungs_4 = set(doc_tien_trinh.TIEN_TRINH)
        for st_idx, st in enumerate(STEMS):
            br = BRANCHES[st_idx % 12]
            for m in range(1, 13):
                ls = cast_la_so(
                    lunar_month=m, lunar_day=15, hour_branch="Ngọ",
                    year_stem=st, year_branch=br, gender="nam",
                )
                spc = doc_tien_trinh._stars_per_cung(ls)
                all_seen = [s for d in spc.values() for s in d["sao"]]
                if len(all_seen) != len(set(all_seen)):
                    dup_star_names += 1
                for cname, d in spc.items():
                    for s in d["sao"]:
                        has_d = s in fv1_defs
                        has_c = (s, cname) in fv1_cung_pairs
                        total_stars_12 += 1
                        def_hit_12 += has_d
                        cung_hit_12 += has_c
                        if cname in cungs_4:
                            total_stars_4 += 1
                            def_hit_4 += has_d
                            cung_hit_4 += has_c
                total_charts += 1
        # Check Quan Phủ vs Quan Phù in sample
        c0 = cast_la_so(
            lunar_month=5, lunar_day=15, hour_branch="Ngọ",
            year_stem="Canh", year_branch="Ngọ", gender="nam",
        )
        spc0 = doc_tien_trinh._stars_per_cung(c0)
        star_set_0 = {s for d in spc0.values() for s in d["sao"]}
        missing_def_stars = sorted(star_set_0 - fv1_defs)
        all_palaces = sorted(spc0.keys())
        missing_168 = [
            {"sao": s, "cung": p, "db_rows": len(cur.execute("SELECT 1 FROM sao_noi_dung WHERE lop='cung' AND sao_vi=? AND cung=?", (s, p)).fetchall())}
            for s in sorted(c0["chinh_tinh"])
            for p in all_palaces
            if (s, p) not in fv1_cung_pairs
        ]
        main_cung_cov = 168 - len(missing_168)
        return {
            "db_available": True,
            "sao_noi_dung_fv_counts": {f"{lop}:fv={fv}": n for lop, fv, n in fv_rows},
            "distinct_sao_vi_fv1": {lop: n for lop, n in distinct_fv1},
            "sample_charts_count": total_charts,
            "stars_per_chart_avg": round(total_stars_12 / total_charts, 2),
            "charts_with_duplicate_star_names": dup_star_names,
            "ma_dong_dropped_pairs": ma_dong_dropped_pairs,
            "coverage_4_tien_trinh_palaces": {
                "total_star_slots": total_stars_4,
                "def_hit": def_hit_4,
                "def_hit_pct": round(100.0 * def_hit_4 / total_stars_4, 2),
                "cung_hit": cung_hit_4,
                "cung_hit_pct": round(100.0 * cung_hit_4 / total_stars_4, 2),
                "avg_gaps_per_chart": round(((total_stars_4 - def_hit_4) + (total_stars_4 - cung_hit_4)) / total_charts, 2),
            },
            "coverage_12_palaces": {
                "total_star_slots": total_stars_12,
                "def_hit": def_hit_12,
                "def_hit_pct": round(100.0 * def_hit_12 / total_stars_12, 2),
                "cung_hit": cung_hit_12,
                "cung_hit_pct": round(100.0 * cung_hit_12 / total_stars_12, 2),
                "avg_gaps_per_chart": round(((total_stars_12 - def_hit_12) + (total_stars_12 - cung_hit_12)) / total_charts, 2),
            },
            "chinh_tinh_168_cung_coverage_fv1": main_cung_cov,
            "missing_168_cells": missing_168,
            "sample_missing_def_stars_count": len(missing_def_stars),
            "sample_missing_def_stars": missing_def_stars,
        }
    finally:
        conn.close()


def main() -> None:
    data = {
        "luu_tru": audit_luu_tru(),
        "per_cung_reading": audit_per_cung_reading(),
        "doc_tien_trinh": audit_doc_tien_trinh(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
