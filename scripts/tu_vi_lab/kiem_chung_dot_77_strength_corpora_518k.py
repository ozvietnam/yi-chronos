#!/usr/bin/env python3
"""Đợt 77 — Kiểm chứng vét cạn `518.400` lá cho `chart_strength()` & `palace_weights.json` (đối sánh `3` bảng độ sáng `Tân Biên` / `Toàn Thư` / `Trung Châu`), `sua_cung_ham_so.json` bằng `loi_de.van_tay()` thật & vệ sinh `q4_phu_thi_corpus.json`.

Không dùng mô hình ngôn ngữ, không đường dẫn cá nhân, không dữ liệu đời tư.
`wiki.sqlite3` mở strictly chỉ-đọc (`?mode=ro`).
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tinh_hoa.loi_de import van_tay
from engine.tu_vi import an_sao as an
from engine.tu_vi.cross_school import sua_chu_in_sai
from engine.tu_vi.mieu_vuong_ham import _load_table, chart_strength, level_score, muc_theo_sach

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-77-strength-corpora-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
PALACE_ORDER_FROM_MENH = [
    "Mệnh", "Huynh Đệ", "Phu Thê", "Tử Tức", "Tài Bạch", "Tật Ách",
    "Thiên Di", "Nô Bộc", "Quan Lộc", "Điền Trạch", "Phúc Đức", "Phụ Mẫu",
]
DUP_PREFIX_RE = re.compile(r"^(r\d+)-\1-")


def _verdict_bucket(total: int) -> str:
    if total >= 30:
        return "rất_vượng"
    if total >= 15:
        return "vượng"
    if total >= 0:
        return "bình"
    if total >= -15:
        return "yếu"
    return "rất_yếu"


def _school_raw_score(chinh: dict[str, int], sach: str) -> tuple[int, int]:
    """Trả (điểm tổng theo thang mặc định `level_score`, số sao có mức ghi trong sách)."""
    total = 0
    scored = 0
    for star, bi in chinh.items():
        lv = muc_theo_sach(star, BRANCHES[bi], sach)
        if lv is not None:
            total += level_score(lv)
            scored += 1
    return total, scored


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--wiki-db", type=Path, default=ROOT / "data" / "yi_wiki" / "wiki.sqlite3")
    args = parser.parse_args()
    t0 = time.time()
    data_dir = ROOT / "data" / "tu_vi"

    # 1. Precompute exact chart_strength across all 12 (tv_i) x 12 (menh_i) = 144 geometries
    geo_res: dict[tuple[int, int], tuple[int, float, str, int]] = {}
    school_geo: dict[str, dict[int, tuple[int, int]]] = {"toan_thu": {}, "trung_chau": {}}
    pw = json.loads((data_dir / "palace_weights.json").read_text(encoding="utf-8"))
    pw_map = {pal: t["weight"] for t in pw["tiers"].values() for pal in t["palaces"]}

    for tv_i in range(12):
        chinh = an.place_14_chinh_tinh(tv_i)
        for s_name in school_geo:
            school_geo[s_name][tv_i] = _school_raw_score(chinh, s_name)
        for menh_i in range(12):
            palaces = [
                {"name": PALACE_ORDER_FROM_MENH[k], "branch_index": (menh_i - k) % 12}
                for k in range(12)
            ]
            r = chart_strength({"chinh_tinh": chinh, "palaces": palaces})
            rev_hits = sum(
                1 for s in r["stars"]
                if s["palace"] in ("Tật Ách", "Thiên Di") and s["level"] == "miếu"
            )
            geo_res[(tv_i, menh_i)] = (
                r["total_score"],
                r["weighted_total_score"],
                _verdict_bucket(r["total_score"]),
                rev_hits,
            )

    # Verify palace direction and score against live an.cast_la_so
    sample_ls = an.cast_la_so(lunar_month=4, lunar_day=12, hour_branch="Mão", year_stem="Bính", year_branch="Dần", gender="nam")
    sample_menh = next(p["branch_index"] for p in sample_ls["palaces"] if p["name"] == "Mệnh")
    sample_expected = {p["branch_index"]: p["name"] for p in sample_ls["palaces"]}
    assert all(sample_expected[(sample_menh - k) % 12] == PALACE_ORDER_FROM_MENH[k] for k in range(12))
    live_r = chart_strength(sample_ls)
    tv_sample = sample_ls["chinh_tinh"]["Tử Vi"]
    assert geo_res[(tv_sample, sample_menh)][:3] == (
        live_r["total_score"], live_r["weighted_total_score"], _verdict_bucket(live_r["total_score"])
    )

    # Sweep exact 518,400 chart distribution
    raw_hist = Counter()
    weighted_counter = Counter()
    verdict_hist = Counter()
    rev_charts = 0
    rev_stars_total = 0
    tt_hist = Counter()
    tt_verdict = Counter()
    tc_hist = Counter()
    tc_verdict = Counter()
    tv_freq = Counter()
    total_charts = 0
    for si in range(10):
        st = STEMS[si]
        for m_num in range(1, 13):
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    w = 12  # 6 year branches per stem × 2 genders
                    total_charts += w
                    tv_freq[tv_i] += w
                    tot, wtot, verd, rh = geo_res[(tv_i, menh_i)]
                    raw_hist[tot] += w
                    weighted_counter[wtot] += w
                    verdict_hist[verd] += w
                    if rh > 0:
                        rev_charts += w
                        rev_stars_total += rh * w
                    tt_s, _ = school_geo["toan_thu"][tv_i]
                    tc_s, _ = school_geo["trung_chau"][tv_i]
                    tt_hist[tt_s] += w
                    tt_verdict[_verdict_bucket(tt_s)] += w
                    tc_hist[tc_s] += w
                    tc_verdict[_verdict_bucket(tc_s)] += w
    assert total_charts == 518400

    # Verify reversal weight note (0.7 * 1.3 = 0.91 < 1.0)
    assert round(pw_map["Tật Ách"] * 1.3, 4) == 0.91
    assert round(pw_map["Thiên Di"] * 1.3, 4) == 0.91

    mvh_tbl = _load_table()["table"]
    mvh_level_cnt = Counter(lv for row in mvh_tbl.values() for lv in row.values())
    tv_totals = {str(tv_i): geo_res[(tv_i, 0)][0] for tv_i in range(12)}
    tv_school_info = {
        str(tv_i): {
            "tan_bien": geo_res[(tv_i, 0)][0],
            "toan_thu": school_geo["toan_thu"][tv_i][0],
            "toan_thu_scored": school_geo["toan_thu"][tv_i][1],
            "trung_chau": school_geo["trung_chau"][tv_i][0],
            "trung_chau_scored": school_geo["trung_chau"][tv_i][1],
            "charts": tv_freq[tv_i],
        }
        for tv_i in range(12)
    }

    def _stats(hist: Counter, verd: Counter) -> dict:
        return {
            "min": min(hist.keys()),
            "max": max(hist.keys()),
            "mean": round(sum(k * v for k, v in hist.items()) / total_charts, 4),
            "verdict_counts": {k: verd[k] for k in ("rất_vượng", "vượng", "bình", "yếu", "rất_yếu")},
            "verdict_pcts": {k: round(verd[k] * 100.0 / total_charts, 4) for k in ("rất_vượng", "vượng", "bình", "yếu", "rất_yếu")},
        }

    # 2. q4_phu_thi_corpus.json hygiene (check schema & doubled line_id prefix)
    q4p = json.loads((data_dir / "q4_phu_thi_corpus.json").read_text(encoding="utf-8"))
    q4_lines = q4p["lines"]
    q4_pages = [x["page"] for x in q4_lines if isinstance(x.get("page"), int)]
    q4_hv_cnt = Counter(str(x.get("hv") or "").strip() for x in q4_lines if str(x.get("hv") or "").strip())
    q4_stars = Counter(x.get("star") for x in q4_lines)

    # 3. sua_cung_ham_so.json vs nhan_cau_sach.json using true loi_de.van_tay()
    sc = json.loads((data_dir / "sua_cung_ham_so.json").read_text(encoding="utf-8"))
    nc = json.loads((data_dir / "nhan_cau_sach.json").read_text(encoding="utf-8"))["y"]
    db_path = args.wiki_db
    if not db_path.exists():
        raise FileNotFoundError("Missing read-only wiki DB; pass --wiki-db <path>")
    sua_check = []
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        for aid_s, info in sorted(sc["y"].items(), key=lambda kv: int(kv[0])):
            aid = int(aid_s)
            row = conn.execute(
                "SELECT a.atom_id, c.book_corpus_id, a.source_quote FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id WHERE a.atom_id = ?",
                (aid,),
            ).fetchone()
            nc_entry = nc.get(aid_s)
            if not row:
                sua_check.append({"atom_id": aid, "in_wiki": False, "in_nhan_cau": nc_entry is not None, "status": "missing_wiki"})
                continue
            d = dict(row)
            raw_q = d["source_quote"] or ""
            post_q = sua_chu_in_sai(d)["source_quote"] or ""
            h_raw = van_tay(raw_q)
            h_post = van_tay(post_q)
            h_nc = nc_entry.get("van") if isinstance(nc_entry, dict) else None
            status = (
                "missing_nhan" if h_nc is None
                else "match_post" if h_nc == h_post and h_raw != h_post
                else "match_both" if h_nc == h_post == h_raw
                else "match_raw_only_drift" if h_nc == h_raw and h_raw != h_post
                else "mismatch_other"
            )
            sua_check.append({
                "atom_id": aid,
                "de": info.get("de"),
                "cung_fix": info.get("cung"),
                "text_changed_by_sua": h_raw != h_post,
                "status": status,
                "ve": nc_entry.get("ve") if isinstance(nc_entry, dict) else None,
            })
    finally:
        conn.close()
    sua_status_dist = dict(sorted(Counter(x["status"] for x in sua_check).items()))

    report = {
        "dot": 77,
        "total_charts": total_charts,
        "chart_strength_518k": {
            "tan_bien_default": _stats(raw_hist, verdict_hist),
            "raw_score_mean_12_tv_uniform": round(sum(tv_totals.values()) / 12.0, 4),
            "raw_level_counts_168": dict(sorted(mvh_level_cnt.items())),
            "toan_thu_same_rubric_unweighted": _stats(tt_hist, tt_verdict),
            "trung_chau_same_rubric_unweighted": _stats(tc_hist, tc_verdict),
            "by_tv_index": tv_school_info,
            "weighted_tan_bien": {
                "min": min(weighted_counter.keys()),
                "max": max(weighted_counter.keys()),
                "mean": round(sum(k * v for k, v in weighted_counter.items()) / total_charts, 4),
                "negative_count": sum(v for k, v in weighted_counter.items() if k < 0),
                "negative_pct": round(sum(v for k, v in weighted_counter.items() if k < 0) * 100.0 / total_charts, 4),
                "tat_ach_thien_di_mieu_charts": rev_charts,
                "tat_ach_thien_di_mieu_pct": round(rev_charts * 100.0 / total_charts, 4),
                "tat_ach_thien_di_mieu_star_hits": rev_stars_total,
            },
        },
        "q4_phu_thi_audit": {
            "total_lines": len(q4_lines),
            "page_min": min(q4_pages),
            "page_max": max(q4_pages),
            "dup_prefix_line_id_count": sum(1 for x in q4_lines if DUP_PREFIX_RE.match(str(x.get("line_id") or ""))),
            "dup_hv_count": sum(v - 1 for v in q4_hv_cnt.values() if v > 1),
            "empty_hv": sum(1 for x in q4_lines if not str(x.get("hv") or "").strip()),
            "empty_lg": sum(1 for x in q4_lines if not str(x.get("lg") or "").strip()),
            "null_star_count": q4_stars[None],
            "null_star_pct": round(q4_stars[None] * 100.0 / len(q4_lines), 2),
            "distinct_non_null_stars": len([k for k in q4_stars if k]),
        },
        "sua_cung_ham_so_audit": {
            "hash_fn": "engine.tinh_hoa.loi_de.van_tay",
            "dong_count": len(sc["dong"]),
            "y_count": len(sc["y"]),
            "status_dist": sua_status_dist,
            "entries": sua_check,
        },
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s")
    cs = report["chart_strength_518k"]
    print("  tan_bien:", cs["tan_bien_default"])
    print("  toan_thu:", cs["toan_thu_same_rubric_unweighted"])
    print("  trung_chau:", cs["trung_chau_same_rubric_unweighted"])
    print("  weighted:", cs["weighted_tan_bien"])
    print("  q4_phu_thi:", report["q4_phu_thi_audit"])
    print("  sua_cung_status:", sua_status_dist)
    for x in sua_check:
        if x["status"] != "missing_nhan":
            print("   ", x)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
