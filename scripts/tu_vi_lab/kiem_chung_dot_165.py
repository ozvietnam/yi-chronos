"""Kiểm chứng Đợt 165 (Chuyên khảo 70):
1. `do_nam_svg.py`: đối chiếu bảng `TU_HOA` ghi cứng với `cast_la_so()` + 5 phái trong `tu_hoa_phai.py`,
   và chứng minh lỗi rơi `Khoa Tả Phụ → ?` trên mọi năm Can Nhâm (`1/10` năm).
2. `provenance.py`: đối chiếu `CORPUS_PROVENANCE` (`10` mục), `TRU_CHINH`/`GIA_VI`, và ranh giới
   `cho_trong('tu-vi-toan-thu-han')` với kho `wiki.sqlite3` chỉ-đọc (`?mode=ro`) và `thu_vien.json`.
3. `danh_muc.py`: đo sống `59` bộ sách / `15` `bo_y` trên `wiki.sqlite3` (`?mode=ro`) và kiểm tra
   cách nối URI chỉ-đọc (`file:{DB_PATH}?mode=ro`).
4. `cdk_cach_cuc_matcher.py`: quét toàn bộ `12×12×12 = 1.728` tổ hợp `(chi năm, tháng âm, chi giờ)`,
   đo tỷ lệ trúng 6 cách cục Chiếu Đởm Kinh, độ phủ `NAME_MAP`/`nhap_cot_tien_kinh_tong_doan.json`
   và kiểm chứng `Hư ↔ Không` (`0/1.728` đồng cung), `Phúc ↔ Lộc` (`0/1.728` đồng cung).
"""
from __future__ import annotations

import json
import os
import sqlite3
from collections import Counter
from pathlib import Path

from engine.tu_vi import (
    an_sao,
    cdk_cach_cuc_matcher,
    chieu_dom_kinh_an_sao,
    cross_school,
    danh_muc,
    do_nam_svg,
    provenance,
    tu_hoa_phai,
)
from engine.tu_vi._data_path import resolve_tu_vi_data

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-165-do-nam-xuat-xu-danh-muc-cdk.json"


def _db_path() -> Path:
    env = os.environ.get("YI_WIKI_DB")
    return Path(env) if env else Path(cross_school.DB_PATH)


def audit_do_nam_svg() -> dict:
    sample_chart = an_sao.cast_la_so(
        year_stem="Giáp",
        year_branch="Tý",
        lunar_month=4,
        lunar_day=21,
        hour_branch="Thìn",
        gender="nam",
    )
    chart_stars = set(sample_chart["chinh_tinh"]) | set(sample_chart["phu_tinh"])
    svg_stars = sorted({st for tup in do_nam_svg.TU_HOA.values() for st in tup})
    missing_from_chart = sorted(set(svg_stars) - chart_stars)

    years_2020_2029 = {}
    for year in range(2020, 2030):
        stem = do_nam_svg.CAN[(year - 4) % 10]
        svg = do_nam_svg.do_nam_svg("1990-05-15 08:30", "nam", year)
        missing_badges = [lab for lab in do_nam_svg.HOA_LABEL if f"▸ {lab} " not in svg]
        years_2020_2029[str(year)] = {
            "can": stem,
            "missing_grid_badges": missing_badges,
            "has_center_question_mark": "→ ?" in svg,
        }

    school_diffs: dict[str, dict] = {}
    for phai in tu_hoa_phai.PHAI:
        bang = tu_hoa_phai.bang_tu_hoa(phai)
        diffs = []
        for stem in do_nam_svg.CAN:
            hard = do_nam_svg.TU_HOA[stem]
            cur = tuple(bang[stem][lab] for lab in do_nam_svg.HOA_LABEL)
            if cur != hard:
                slots = [
                    {"hoa": lab, "do_nam_svg": a, "phai": b}
                    for lab, a, b in zip(do_nam_svg.HOA_LABEL, hard, cur)
                    if a != b
                ]
                diffs.append({"can": stem, "slots": slots})
        school_diffs[phai] = {"diff_stem_count": len(diffs), "diffs": diffs}

    return {
        "svg_unique_stars": len(svg_stars),
        "missing_from_cast_la_so": missing_from_chart,
        "has_ta_phu_sac_in_chart": "Tả Phù" in sample_chart["phu_tinh"],
        "has_ta_phu_nang_in_chart": "Tả Phụ" in sample_chart["phu_tinh"],
        "ten_year_scan_2020_2029": years_2020_2029,
        "affected_years_2020_2029": [
            int(y)
            for y, d in years_2020_2029.items()
            if d["missing_grid_badges"] or d["has_center_question_mark"]
        ],
        "vs_tu_hoa_phai": school_diffs,
        "docstring_mentions_iron_rule": "Iron Rule" in (do_nam_svg.__doc__ or ""),
    }


def audit_provenance(db_path: Path) -> dict:
    con = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro", uri=True)
    try:
        rows = con.execute(
            """
            SELECT c.book_corpus_id, COUNT(a.atom_id), MIN(c.page_start), MAX(c.page_start),
                   COUNT(DISTINCT c.chunk_id)
              FROM chunks_v2 c
              LEFT JOIN atomic_questions a ON a.chunk_id = c.chunk_id
             GROUP BY 1
             ORDER BY 2 DESC, 1 ASC
            """
        ).fetchall()
        q_ranges = {}
        for label, lo, hi in (("quyen_1", 0, 64), ("quyen_2", 65, 126), ("quyen_3", 127, 9999)):
            chunks, pmin, pmax, atoms = con.execute(
                """
                SELECT COUNT(DISTINCT c.chunk_id), MIN(c.page_start), MAX(c.page_start), COUNT(a.atom_id)
                  FROM chunks_v2 c
                  LEFT JOIN atomic_questions a ON a.chunk_id = c.chunk_id
                 WHERE c.book_corpus_id = 'tu-vi-toan-thu-han'
                   AND c.page_start BETWEEN ? AND ?
                """,
                (lo, hi),
            ).fetchone()
            q_ranges[label] = {
                "rule_bounds": [lo, hi],
                "chunks": chunks,
                "page_min": pmin,
                "page_max": pmax,
                "atoms": atoms,
            }
    finally:
        con.close()

    db_map = {
        cid: {"atoms": atoms, "chunks": chunks, "page_min": pmin, "page_max": pmax}
        for cid, atoms, pmin, pmax, chunks in rows
    }
    prov_keys = set(provenance.CORPUS_PROVENANCE)
    tv = json.loads(resolve_tu_vi_data("thu_vien.json").read_text(encoding="utf-8"))
    bo_y_all = sorted({b for s in tv["sach"] for b in s["bo_y"]})
    bo_y_missing_prov = {
        b: db_map.get(b) for b in bo_y_all if b not in prov_keys
    }
    neither_tru_nor_gia_vi = [
        {"corpus_id": k, "phai_code": v["phai_code"]}
        for k, v in provenance.CORPUS_PROVENANCE.items()
        if v["phai_code"] not in provenance.TRU_CHINH and v["phai_code"] not in provenance.GIA_VI
    ]
    tru_flag_mismatches = [
        k
        for k, v in provenance.CORPUS_PROVENANCE.items()
        if v["tru"] != (v["phai_code"] in provenance.TRU_CHINH)
    ]

    return {
        "corpus_provenance_count": len(prov_keys),
        "db_total_corpora": len(db_map),
        "in_provenance_missing_from_db": sorted(prov_keys - set(db_map)),
        "thu_vien_books_count": len(tv["sach"]),
        "thu_vien_unique_bo_y_count": len(bo_y_all),
        "thu_vien_bo_y_in_db": sum(1 for b in bo_y_all if b in db_map),
        "thu_vien_bo_y_in_provenance": sum(1 for b in bo_y_all if b in prov_keys),
        "thu_vien_bo_y_missing_from_provenance": bo_y_missing_prov,
        "thu_vien_bo_y_missing_atoms_total": sum(
            (v or {}).get("atoms", 0) for v in bo_y_missing_prov.values()
        ),
        "neither_tru_chinh_nor_gia_vi": neither_tru_nor_gia_vi,
        "tru_flag_mismatches": tru_flag_mismatches,
        "toan_thu_han_quyen_split": q_ranges,
    }


def audit_danh_muc(db_path: Path) -> dict:
    orig_db = cross_school.DB_PATH
    cross_school.DB_PATH = db_path
    try:
        # danh_muc() gọi cung_sao_mapping.build_mapping() theo biến DB_PATH riêng
        import engine.tu_vi.cung_sao_mapping as csm

        orig_csm = csm.DB_PATH
        csm.DB_PATH = db_path
        try:
            dm = danh_muc.danh_muc()
        finally:
            csm.DB_PATH = orig_csm
    finally:
        cross_school.DB_PATH = orig_db

    step2 = [
        {"ma": s["ma"], "vao_bai": s["vao_bai"], "kho": s["kho"]}
        for s in dm["sach"]
        if s["buoc"] == 2
    ]
    step3_no_sqlite = [
        {"ma": s["ma"], "vao_bai": s["vao_bai"], "bo_y": s["bo_y"]}
        for s in dm["sach"]
        if s["buoc"] == 3 and s["kho"] is None
    ]
    tuvidauso_zh = next(
        (
            {"ma": s["ma"], "vao_bai": s["vao_bai"], "kho": s["kho"]}
            for s in dm["sach"]
            if s["ma"] == "tuvidauso-zh"
        ),
        None,
    )
    src = Path(danh_muc.__file__).read_text(encoding="utf-8")
    return {
        "tong": dm["tong"],
        "step2_books": step2,
        "step3_without_sqlite_rows": step3_no_sqlite,
        "tuvidauso_zh_summary": tuvidauso_zh,
        "uses_raw_file_uri": 'f"file:{cross_school.DB_PATH}?mode=ro"' in src,
        "uses_as_uri": ".as_uri()" in src,
    }


def audit_cdk_cach_cuc() -> dict:
    chi12 = do_nam_svg.CHI
    nc = json.loads(resolve_tu_vi_data("nhap_cot_tien_kinh_tong_doan.json").read_text(encoding="utf-8"))
    nc_stars = [x.get("star") for x in nc.get("per_star_tong_doan", [])]

    sample = chieu_dom_kinh_an_sao.cast_chieu_dom_kinh("Giáp", "Tý", 1, "Tý", "nam")
    cdk_stars = sorted(sample["stars"])
    hy_counts = {
        s: sum(1 for b in chi12 if cdk_cach_cuc_matcher._is_star_in_mieu(s, b))
        for s in cdk_stars
    }

    counts: Counter[str] = Counter()
    menh_dist: Counter[str] = Counter()
    hu_eq_khong = 0
    phuc_eq_loc = 0
    hoi_ty_total = 0
    hoi_ty_empty = 0
    hoi_ty_all_mieu_nonempty = 0
    phu_mon_cases = []
    phu_mon_strict_hu_only = 0

    for yb in chi12:
        for month in range(1, 13):
            for hb in chi12:
                chart = chieu_dom_kinh_an_sao.cast_chieu_dom_kinh("Giáp", yb, month, hb, "nam")
                stars = chart["stars"]
                menh = chart["menh_branch"]
                menh_dist[menh] += 1
                if stars["Hư"] == stars["Không"]:
                    hu_eq_khong += 1
                if stars["Phúc"] == stars["Lộc"]:
                    phuc_eq_loc += 1
                if menh == "Mão" and stars["Nhận"] == "Mão" and stars["Hư"] == "Mão":
                    phu_mon_strict_hu_only += 1
                if menh in ("Hợi", "Tý"):
                    hoi_ty_total += 1
                    stars_at = [s for s, b in stars.items() if b == menh]
                    if not stars_at:
                        hoi_ty_empty += 1
                    else:
                        not_mieu = [s for s in stars_at if not cdk_cach_cuc_matcher._is_star_in_mieu(s, menh)]
                        if not not_mieu:
                            hoi_ty_all_mieu_nonempty += 1

                res = cdk_cach_cuc_matcher.evaluate_cdk_cach_cuc(chart, hb)
                for item in res["matched"]:
                    counts[item["id"]] += 1
                    if item["id"] == "menh_toa_phu_mon":
                        phu_mon_cases.append(
                            {
                                "year_branch": yb,
                                "lunar_month": month,
                                "hour_branch": hb,
                                "nhan": stars["Nhận"],
                                "hu": stars["Hư"],
                                "khong": stars["Không"],
                                "via": "Hư" if stars["Hư"] == "Mão" else "Không",
                            }
                        )
                counts[f"hit_{res['matched_count']}"] += 1

    base = cdk_cach_cuc_matcher.evaluate_cdk_cach_cuc(
        chieu_dom_kinh_an_sao.cast_chieu_dom_kinh("Giáp", "Tý", 4, "Mão", "nam"), "Mão"
    )
    stem_or_gender_affects = any(
        [x["id"] for x in cdk_cach_cuc_matcher.evaluate_cdk_cach_cuc(
            chieu_dom_kinh_an_sao.cast_chieu_dom_kinh(st, "Tý", 4, "Mão", g), "Mão"
        )["matched"]] != [x["id"] for x in base["matched"]]
        for st in do_nam_svg.CAN
        for g in ("nam", "nu")
    )

    total = 12 * 12 * 12
    rule_ids = [
        "than_nich_giang_ho",
        "tu_dau_la_vong",
        "than_nhap_ban_dan",
        "ma_chuc_vi_menh",
        "menh_toa_phu_mon",
        "xa_nhap_long_cung",
    ]
    return {
        "total_combinations": total,
        "cdk_star_keys_count": len(cdk_stars),
        "nhap_cot_entries_count": len(nc_stars),
        "nhap_cot_has_kho_quan_combined": "Khố Quán" in nc_stars,
        "has_than_branch_in_chart": "than_branch" in sample,
        "stem_or_gender_affects_match": stem_or_gender_affects,
        "hu_eq_khong_count": hu_eq_khong,
        "phuc_eq_loc_count": phuc_eq_loc,
        "zero_hy_cung_stars": [s for s, c in hy_counts.items() if c == 0],
        "hy_cung_counts_per_star": hy_counts,
        "menh_branch_uniform_144": all(menh_dist[b] == 144 for b in chi12),
        "hoi_ty_breakdown": {
            "total": hoi_ty_total,
            "empty": hoi_ty_empty,
            "all_mieu_nonempty": hoi_ty_all_mieu_nonempty,
            "matched": counts["than_nich_giang_ho"],
        },
        "rule_rates": {
            rid: {"count": counts[rid], "pct": round(100.0 * counts[rid] / total, 4)}
            for rid in rule_ids
        },
        "hit_count_distribution": {
            str(k): {"count": counts[f"hit_{k}"], "pct": round(100.0 * counts[f"hit_{k}"] / total, 4)}
            for k in range(4)
        },
        "any_hit_count": total - counts["hit_0"],
        "any_hit_pct": round(100.0 * (total - counts["hit_0"]) / total, 4),
        "menh_toa_phu_mon_cases": phu_mon_cases,
        "menh_toa_phu_mon_strict_hu_only": phu_mon_strict_hu_only,
    }


def main() -> None:
    db_path = _db_path()
    if not db_path.exists():
        raise FileNotFoundError(f"Không tìm thấy wiki.sqlite3 tại {db_path.name}; đặt YI_WIKI_DB để chạy chỉ-đọc.")
    result = {
        "dot": 165,
        "chuyen_khao": 70,
        "do_nam_svg": audit_do_nam_svg(),
        "provenance": audit_provenance(db_path),
        "danh_muc": audit_danh_muc(db_path),
        "cdk_cach_cuc_matcher": audit_cdk_cach_cuc(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
