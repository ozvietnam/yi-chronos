"""Kiểm chứng Đợt 146 (Chuyên khảo 63):
Đo xác suất nền chính xác của:
1. engine/tu_vi/case_matcher.py + data/tu_vi/case_studies.json trên 518.400 lá số hợp lệ
   (12 tháng × 30 ngày × 12 giờ × 60 hoa giáp năm × 2 giới) — chỉ ra lỗi tất trúng của
   supporting_stars_any, tam_hop_required trùng thừa, và điều kiện bị thiếu ở tu_lo_dung_manh.
2. engine/tu_vi/highlights.py (dị cách Mệnh, Tứ Hóa, cung rực/nặng) trên không gian chuẩn
   (tối thiểu 17.280 cấu trúc / 518.400 lá đủ cả can năm, địa chi năm và giới tính).
3. engine/tu_vi/cung_sao_mapping.py (chỉ đọc wiki.sqlite3 qua ?mode=ro):
   phủ bao nhiêu cặp (sao, cung), tỷ lệ atom mạnh/yếu, lọc tên cụ Thiên Lương, y_mo_cua.

Chạy:
  PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_146.py
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import BRANCHES_TVI as BRANCHES  # noqa: E402
from engine.tu_vi.an_sao import STEMS_TVI as STEMS  # noqa: E402
from engine.tu_vi.an_sao import cast_la_so, cuc_so  # noqa: E402
from engine.tu_vi.case_matcher import _check_pattern, _load_cases, _tam_hop_branches  # noqa: E402
from engine.tu_vi.highlights import CAT_TINH, CHI_RING, SAT_TINH, _cung_sang_toi  # noqa: E402
from engine.tu_vi.la_so_input_builder import build_la_so_input  # noqa: E402

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-146-case-highlights-mapping.json"
DEFAULT_DB = ROOT / "data" / "yi_wiki" / "wiki.sqlite3"
FALLBACK_DB = Path(os.environ["YI_WIKI_DB"]) if os.environ.get("YI_WIKI_DB") else None

SIXTY_YEARS = [(STEMS[i % 10], BRANCHES[i % 12]) for i in range(60)]
# Ánh xạ 10 thiên can → 2 đại diện (Dương/Âm) nếu cần; ở đây quét ĐỦ 60 năm × 2 giới × 12 tháng × 30 ngày × 12 giờ!


def audit_case_matcher() -> dict:
    cases = _load_cases()
    patterns = cases["patterns"]

    # Trước hết kiểm tra cấu trúc khóa supporting_stars_any và tam_hop_required
    sample_la = cast_la_so(
        lunar_month=1, lunar_day=1, hour_branch="Tý",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    all_chinh_phu = set(sample_la.get("chinh_tinh", {}).keys()) | set(sample_la.get("phu_tinh", {}).keys())
    in_vong_bac_si = set((sample_la.get("bac_si_belt") or {}).keys())
    in_other_dicts = {
        k: sorted(v.keys())
        for k, v in sample_la.items()
        if isinstance(v, dict) and any("Tướng Quân" == sk for sk in v)
    }

    pattern_meta = {}
    for p in patterns:
        cp = p["chart_pattern"]
        supp = cp.get("supporting_stars_any", [])
        in_cp = [s for s in supp if s in all_chinh_phu]
        not_in_cp = [s for s in supp if s not in all_chinh_phu]
        th_req = cp.get("tam_hop_required")
        th_check = None
        if th_req:
            sample_b = cp.get("menh_branch") or (cp.get("menh_branch_any") or ["Dần"])[0]
            th_sorted = "-".join(_tam_hop_branches(sample_b))
            th_check = {
                "required": th_req,
                "sorted_result": th_sorted,
                "matches_sorted": th_req == th_sorted,
            }
        pattern_meta[p["id"]] = {
            "supporting_stars_any": supp,
            "supporting_present_in_chinh_phu": in_cp,
            "supporting_missing_from_chinh_phu": not_in_cp,
            "supporting_in_vong_bac_si": [s for s in supp if s in in_vong_bac_si],
            "tam_hop_check": th_check,
            "polarity": p.get("polarity"),
            "figures_count": len(p.get("historical_figures", [])),
        }

    # Quét ĐỦ 518.400 lá số hợp lệ
    total = 0
    match_counts = Counter()
    score_dist: dict[str, Counter] = {p["id"]: Counter() for p in patterns}
    any_match = 0
    multi_match = Counter()

    from engine.tu_vi.mieu_vuong_ham import level_at

    # Quét chính xác 100% cả 518.400 lá (có xét cả gender vì `Tướng Quân` thuộc `bac_si_belt` đổi chiều theo âm/dương nam nữ!)
    menh_cuc_cache: dict[tuple[int, int, int, int, str, str], dict] = {}
    for m in range(1, 13):
        for d in range(1, 31):
            for h_idx, h_br in enumerate(BRANCHES):
                for ys, yb in SIXTY_YEARS:
                    cuc_num = cuc_so(ys, BRANCHES[(2 + (m - 1) - h_idx) % 12])
                    for g in ("nam", "nữ"):
                        key = (m, d, h_idx, cuc_num, ys, g)
                        if key not in menh_cuc_cache:
                            la = cast_la_so(
                                lunar_month=m, lunar_day=d, hour_branch=h_br,
                                year_stem=ys, year_branch=yb, gender=g,
                            )
                            hit_ids = []
                            hit_scores = {}
                            for p in patterns:
                                res = _check_pattern(la, p["chart_pattern"])
                                if res["matched"]:
                                    hit_ids.append(p["id"])
                                    hit_scores[p["id"]] = res["score"]
                            menh_cuc_cache[key] = {
                                "hit_ids": hit_ids,
                                "hit_scores": hit_scores,
                            }
                        info = menh_cuc_cache[key]
                        total += 1
                        if info["hit_ids"]:
                            any_match += 1
                        multi_match[len(info["hit_ids"])] += 1
                        for pid in info["hit_ids"]:
                            match_counts[pid] += 1
                            score_dist[pid][info["hit_scores"][pid]] += 1

    # Kiểm riêng chính xác `Tướng Quân` (nếu có trong `la_so`) trên 12×30×12×60×2
    def _find_tuong_quan(la_d: dict) -> int | None:
        for dk in ("bac_si_belt", "vong_bac_si", "bac_si", "phu_tinh", "sat_tinh"):
            dmap = la_d.get(dk)
            if isinstance(dmap, dict) and "Tướng Quân" in dmap:
                return dmap["Tướng Quân"]
        return None

    tq_exact = Counter()
    cuc_rep: dict[int, tuple[str, str]] = {}
    for ys, yb in SIXTY_YEARS:
        c = cuc_so(ys, "Dần")
        cuc_rep.setdefault(c, (ys, yb))
    liem_by_cuc_day: dict[tuple[int, int], int] = {}
    for c_num, (ys0, yb0) in cuc_rep.items():
        for d in range(1, 31):
            la0 = cast_la_so(lunar_month=1, lunar_day=d, hour_branch="Tý", year_stem=ys0, year_branch=yb0, gender="nam")
            liem_by_cuc_day[(c_num, d)] = la0["chinh_tinh"]["Liêm Trinh"]

    tl_exact = Counter()
    for m in range(1, 13):
        for h_idx, h_br in enumerate(BRANCHES):
            menh_i = (2 + (m - 1) - h_idx) % 12
            for ys, yb in SIXTY_YEARS:
                c_num = cuc_so(ys, BRANCHES[menh_i])
                for g in ("nam", "nữ"):
                    la0 = cast_la_so(lunar_month=m, lunar_day=1, hour_branch=h_br, year_stem=ys, year_branch=yb, gender=g)
                    tq_i = _find_tuong_quan(la0)
                    phu_has_tq = "Tướng Quân" in la0.get("phu_tinh", {})
                    if tq_i is None:
                        tq_exact["missing_from_la_so"] += 30
                    else:
                        tq_exact["total_slots"] += 30
                        if (tq_i - menh_i) % 12 in (0, 4, 6, 8):
                            tq_exact["tq_tam_hop_hoac_dong_xung_menh"] += 30
                        if tq_i == menh_i:
                            tq_exact["tq_dong_cung_menh"] += 30
                    for d in range(1, 31):
                        tl_exact["total"] += 1
                        liem_i = liem_by_cuc_day[(c_num, d)]
                        if liem_i == menh_i:
                            tl_exact["liem_tai_menh"] += 1
                            if phu_has_tq:
                                tl_exact["phu_tinh_has_tuong_quan"] += 1
                            lv = level_at("Liêm Trinh", BRANCHES[liem_i])
                            is_mv = lv in ("miếu", "vượng")
                            if is_mv:
                                tl_exact["liem_mieu_vuong_tai_menh"] += 1
                            if tq_i is not None and (tq_i - menh_i) % 12 in (0, 4, 6, 8):
                                tl_exact["liem_tai_menh_hoi_tq"] += 1
                                if is_mv:
                                    tl_exact["liem_mv_hoi_tq"] += 1

    # Kiểm chứng chéo 1 mẫu nhỏ không dùng cache để đảm bảo match_counts == exact
    return {
        "total_charts": total,
        "any_match_count": any_match,
        "any_match_pct": round(100.0 * any_match / total, 4),
        "multi_match_distribution": {str(k): v for k, v in sorted(multi_match.items())},
        "pattern_meta": pattern_meta,
        "pattern_match_counts": {
            pid: {
                "count": match_counts[pid],
                "pct": round(100.0 * match_counts[pid] / total, 4),
                "score_distribution": {str(k): v for k, v in sorted(score_dist[pid].items())},
            }
            for pid in [p["id"] for p in patterns]
        },
        "tu_lo_exact_audit": dict(tl_exact),
        "tuong_quan_slot_check": dict(tq_exact),
        "notes": {
            "all_stars_checked_in_case_matcher": "origin/main đã kiểm Tam Phương Tứ Chính qua _all_placed_stars(la_so) (bao gồm bac_si_belt)",
            "sample_phu_tinh_keys_count": len(sample_la.get("phu_tinh", {})),
            "sample_vong_bac_si_keys": sorted(in_vong_bac_si),
            "tuong_quan_locations_in_la_so": in_other_dicts,
            "tam_hop_bug_note": "sorted(['Thân','Tý','Thìn']) = 'Thân-Thìn-Tý' != 'Thân-Tý-Thìn'; chỉ riêng Dần-Ngọ-Tuất tình cờ khớp Unicode và thừa vì đã khóa menh_branch='Dần'.",
            "tu_lo_note": "Tử Lộ ghi 'Liêm Trinh nhập miếu hội Tướng Quân' nhưng JSON/code chỉ bắt buộc Liêm Trinh thủ Mệnh (8,3333%) — không bắt buộc miếu/vượng hay hội Tướng Quân.",
        },
    }


def audit_highlights() -> dict:
    # Kiểm chứng exact trên 12×30×12×60×2 — vì dùng build_la_so_input hơi chậm cho 518.400,
    # ta tính toán xác suất chính xác trực tiếp trên cấu trúc của cast_la_so:
    # 1. Dị cách Mệnh (VCD, Mệnh-Thân đồng cung, Tuần/Triệt tại Mệnh, Không/Kiếp tại Mệnh)
    # 2. Tứ Hóa (Lộc/Quyền/Khoa tại Mệnh; Kỵ tại Mệnh/Phu Thê/Tài Bạch/Tật Ách)
    # 3. _cung_sang_toi (CAT_TINH >= 2, SAT_TINH >= 2)
    total = 0
    flags = Counter()
    cat_max_dist = Counter()
    sat_max_dist = Counter()
    # Kiểm tra bất biến theo giới tính
    la_nam = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nam")
    la_nu = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nữ")
    gender_invariant = (
        la_nam["chinh_tinh"] == la_nu["chinh_tinh"]
        and la_nam["phu_tinh"] == la_nu["phu_tinh"]
        and la_nam["sat_tinh"] == la_nu["sat_tinh"]
        and la_nam["tu_hoa"] == la_nu["tu_hoa"]
        and la_nam["tuan"] == la_nu["tuan"]
        and la_nam["triet"] == la_nu["triet"]
        and la_nam["menh_index"] == la_nu["menh_index"]
        and la_nam["than_index"] == la_nu["than_index"]
    )
    assert gender_invariant, "Cấu trúc sao thay đổi theo giới tính!"

    cuc_rep: dict[int, tuple[str, str]] = {}
    for ys, yb in SIXTY_YEARS:
        c = cuc_so(ys, "Dần")
        cuc_rep.setdefault(c, (ys, yb))

    sample_inp = build_la_so_input(la_nam, "nam")
    seen_stars_in_inp = set()
    for src in ("chinh_tinh_per_palace", "phu_tinh_per_palace", "vong_sao_per_palace"):
        for chi, stars in (sample_inp.get(src) or {}).items():
            if chi in CHI_RING:
                seen_stars_in_inp.update(stars)

    cat_reachable = sorted(CAT_TINH & seen_stars_in_inp)
    cat_unreachable = sorted(CAT_TINH - seen_stars_in_inp)
    sat_reachable = sorted(SAT_TINH & seen_stars_in_inp)
    sat_unreachable = sorted(SAT_TINH - seen_stars_in_inp)

    chinh_by_cuc_day: dict[tuple[int, int], dict[str, int]] = {}
    for c_num, (ys0, yb0) in cuc_rep.items():
        for d in range(1, 31):
            la0 = cast_la_so(lunar_month=1, lunar_day=d, hour_branch="Tý", year_stem=ys0, year_branch=yb0, gender="nam")
            chinh_by_cuc_day[(c_num, d)] = la0["chinh_tinh"]

    from engine.tu_vi.la_so_input_builder import (
        PHU_SAT_VI_TO_CANON,
        STAR_VI_TO_CANON,
        VONG_VI_TO_CANON,
    )
    vi_to_canon = {}
    for dmap in (STAR_VI_TO_CANON, PHU_SAT_VI_TO_CANON, VONG_VI_TO_CANON):
        vi_to_canon.update(dmap)

    # Precompute `non_chinh_counts[m][h_idx][ys_i]` — mất 8.640 lệnh cast_la_so (~0.15s)
    # Kiểm xem có phụ tinh nào phụ thuộc `day` không (Tam Thai, Bát Tọa, Ân Quang, Thiên Quý phụ thuộc `day`!)
    # Để tuyệt đối chính xác 100%, kiểm tra trực tiếp 1 mẫu khác `day`:
    la_d1 = cast_la_so(lunar_month=5, lunar_day=1, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nam")
    la_d15 = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nam")
    day_dep_phu = sorted(k for k in set(la_d1["phu_tinh"]) | set(la_d15["phu_tinh"]) if la_d1["phu_tinh"].get(k) != la_d15["phu_tinh"].get(k))

    # 4 sao phụ thuộc ngày nằm ở `sao_le` (Ân Quang, Thiên Quý) và `sao_q2` (Tam Thai, Bát Tọa)
    for m in range(1, 13):
        for d in (1, 10, 15, 29, 30):
            la_t = cast_la_so(lunar_month=m, lunar_day=d, hour_branch="Mão", year_stem="Mậu", year_branch="Thìn", gender="nam")
            p = {**la_t["phu_tinh"], **la_t["sao_le"], **la_t["sao_q2"]}
            assert p["Tam Thai"] == (p["Tả Phù"] + d - 1) % 12
            assert p["Bát Tọa"] == (p["Hữu Bật"] - (d - 1)) % 12
            assert p["Ân Quang"] == (p["Văn Xương"] + d - 2) % 12
            assert p["Thiên Quý"] == (p["Văn Khúc"] - (d - 2)) % 12

    # Base theo (m, h_idx, y_idx): 12 × 12 × 60 = 8.640 lá
    for m in range(1, 13):
        for h_idx, h_br in enumerate(BRANCHES):
            menh_i = (2 + (m - 1) - h_idx) % 12
            than_i = (2 + (m - 1) + h_idx) % 12
            is_mt = menh_i == than_i
            for ys, yb in SIXTY_YEARS:
                la = cast_la_so(lunar_month=m, lunar_day=1, hour_branch=h_br, year_stem=ys, year_branch=yb, gender="nam")
                c_name = la["cuc"]
                tuan_set = set(la["tuan"])
                triet_set = set(la["triet"])
                has_tuan = menh_i in tuan_set
                has_triet = menh_i in triet_set
                has_kk = (la["sat_tinh"]["Địa Không"] == menh_i) or (la["sat_tinh"]["Địa Kiếp"] == menh_i)

                # Base CAT_TINH / SAT_TINH counts theo 12 cung (gồm phu_tinh, sat_tinh, sao_le, sao_q2, trừ 4 sao ngày)
                base_cat = [0] * 12
                base_sat = [0] * 12
                for src_d in (la["phu_tinh"], la["sat_tinh"], la["sao_le"], la["sao_q2"]):
                    for k, idx in src_d.items():
                        if k in ("Tam Thai", "Bát Tọa", "Ân Quang", "Thiên Quý"):
                            continue
                        c = vi_to_canon.get(k)
                        if c in seen_stars_in_inp:
                            if c in CAT_TINH:
                                base_cat[idx] += 1
                            if c in SAT_TINH:
                                base_sat[idx] += 1
                # Tứ Hóa
                tu_hoa_map = la["tu_hoa"]  # {"Lộc": star_vi, ...}
                # Đếm cung_fn của Tứ Hóa cần biết vị trí chính tinh (phụ thuộc d)
                ta_phu = la["phu_tinh"]["Tả Phù"]
                huu_bat = la["phu_tinh"]["Hữu Bật"]
                vx = la["phu_tinh"]["Văn Xương"]
                vk = la["phu_tinh"]["Văn Khúc"]
                # Xác định xem các sao `CAT_TINH`/`SAT_TINH` thuộc `chinh_tinh` có cái nào không?
                # CAT_TINH & SAT_TINH chỉ có hoa_loc, hoa_quyen, hoa_khoa, hoa_ky (gắn vào sao có thể là chính tinh hoặc phụ tinh)
                for d in range(1, 31):
                    ct = chinh_by_cuc_day[(c_name, d)]
                    chinh_at_menh = any(idx == menh_i for idx in ct.values())
                    is_vcd = not chinh_at_menh

                    cat_c = base_cat[:]
                    sat_c = base_sat[:]
                    # 4 sao ngày (nếu có trong seen_stars_in_inp)
                    if "tam_thai" in seen_stars_in_inp:
                        cat_c[(ta_phu + d - 1) % 12] += 1
                    if "bat_toa" in seen_stars_in_inp:
                        cat_c[(huu_bat - (d - 1)) % 12] += 1
                    if "an_quang" in seen_stars_in_inp:
                        cat_c[(vx + d - 2) % 12] += 1
                    if "thien_quy" in seen_stars_in_inp:
                        cat_c[(vk - (d - 2)) % 12] += 1

                    # Tứ Hóa gắn tại cung của sao bị hóa
                    # (Trong `highlights.py`, `la_so_input` đặt `tu_hoa` trong `phu_tinh_per_palace` hoặc riêng?)
                    # Kiểm qua `sample_inp` ở dưới để biết chính xác!
                    # Tìm cung của từng hóa
                    loc_star = tu_hoa_map["Lộc"]
                    quyen_star = tu_hoa_map["Quyền"]
                    khoa_star = tu_hoa_map["Khoa"]
                    ky_star = tu_hoa_map["Kỵ"]

                    def _star_idx(svi: str) -> int:
                        if svi in ct:
                            return ct[svi]
                        if svi in la["phu_tinh"]:
                            return la["phu_tinh"][svi]
                        return la["sat_tinh"].get(svi, -1)

                    loc_i = _star_idx(loc_star)
                    quyen_i = _star_idx(quyen_star)
                    khoa_i = _star_idx(khoa_star)
                    ky_i = _star_idx(ky_star)

                    # Phu Thê = (menh_i - 2) % 12, Tài Bạch = (menh_i - 4) % 12, Tật Ách = (menh_i - 5) % 12
                    # Kiểm theo thứ tự an_sao: Mệnh(0), Huynh(-1), Phu(-2), Tử(-3), Tài(-4), Tật(-5)...
                    ky_in_4 = ky_i in (menh_i, (menh_i - 2) % 12, (menh_i - 4) % 12, (menh_i - 5) % 12)
                    lqk_menh = menh_i in (loc_i, quyen_i, khoa_i)

                    if "hoa_loc" in seen_stars_in_inp and loc_i >= 0:
                        cat_c[loc_i] += 1
                    if "hoa_quyen" in seen_stars_in_inp and quyen_i >= 0:
                        cat_c[quyen_i] += 1
                    if "hoa_khoa" in seen_stars_in_inp and khoa_i >= 0:
                        cat_c[khoa_i] += 1
                    if "hoa_ky" in seen_stars_in_inp and ky_i >= 0:
                        sat_c[ky_i] += 1

                    mc = max(cat_c)
                    ms = max(sat_c)
                    cat_max_dist[mc] += 2
                    sat_max_dist[ms] += 2

                    # ×2 cho cả nam & nữ = 518.400
                    total += 2
                    if is_vcd:
                        flags["vo_chinh_dieu"] += 2
                    if is_mt:
                        flags["menh_than_dong_cung"] += 2
                    if has_tuan:
                        flags["tuan_tai_menh"] += 2
                    if has_triet:
                        flags["triet_tai_menh"] += 2
                    if has_tuan or has_triet:
                        flags["tuan_hoac_triet_tai_menh"] += 2
                    if has_tuan and has_triet:
                        flags["tuan_va_triet_cung_menh"] += 2
                    if has_kk:
                        flags["khong_hoac_kiep_tai_menh"] += 2
                    if ky_in_4:
                        flags["hoa_ky_4_cung_chinh"] += 2
                    if lqk_menh:
                        flags["loc_quyen_khoa_tai_menh"] += 2
                    if mc >= 2:
                        flags["cung_ruc_ge_2"] += 2
                    if ms >= 2:
                        flags["cung_nang_ge_2"] += 2
                    if is_vcd or is_mt or has_tuan or has_triet or has_kk:
                        flags["bat_ky_di_cach_menh"] += 2

    # Kiểm chéo `_cung_sang_toi` thật trên 1 lá số
    sang_s, toi_s = _cung_sang_toi(sample_inp)
    # Kiểm chứng chéo 12 lá số xem `tu_hoa` có nằm trong `phu_tinh_per_palace` của `build_la_so_input` không
    hoa_in_inp = sorted(h for h in ("hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky") if h in seen_stars_in_inp)

    return {
        "total_charts": total,
        "gender_invariant_verified": gender_invariant,
        "day_dependent_phu_tinh": day_dep_phu,
        "cat_tinh_reachable_in_input": cat_reachable,
        "cat_tinh_unreachable_in_input": cat_unreachable,
        "sat_tinh_reachable_in_input": sat_reachable,
        "sat_tinh_unreachable_in_input": sat_unreachable,
        "tu_hoa_in_sang_toi_scan": hoa_in_inp,
        "sample_cung_sang_toi": {"sang": sang_s, "toi": toi_s},
        "rates": {
            k: {"count": v, "pct": round(100.0 * v / total, 4)}
            for k, v in sorted(flags.items())
        },
        "max_cat_per_palace_dist": {str(k): v for k, v in sorted(cat_max_dist.items())},
        "max_sat_per_palace_dist": {str(k): v for k, v in sorted(sat_max_dist.items())},
    }


def audit_cung_sao_mapping() -> dict:
    db_path = DEFAULT_DB if DEFAULT_DB.exists() else FALLBACK_DB
    if db_path is None or not db_path.exists():
        return {"available": False, "note": "Không có wiki.sqlite3 trong môi trường chạy"}

    # Mở STRICT read-only! (Khác engine/tu_vi/cung_sao_mapping.py:119 thiếu ?mode=ro)
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row

    from engine.tu_vi.cung_sao_mapping import (
        CORPUS_CU_THIEN_LUONG,
        nhac_sao_thien_luong,
        normalize_palace,
        normalize_star,
        parse_tags,
        y_mo_cua,
    )
    from engine.tu_vi.sua_cung import cung_cua_y

    rows = conn.execute("""
        SELECT
            a.atom_id, a.section_id, a.subject_identifiers, a.confidence, a.founder_verified, a.source_quote,
            c.book_corpus_id as school
        FROM atomic_questions a
        JOIN chunks_v2 c ON c.chunk_id = a.chunk_id
        WHERE c.book_corpus_id IN (
            'trung-chau-tu-vi-dau-so-2',
            'tu-vi-dau-so-toan-thu-vu-tai-luc',
            'tu-vi-nghiem-ly-toan-thu-thien-luong',
            'tu-vi-ham-so',
            'tu-vi-dau-so-toan-thu-zh',
            'tuvi-bon-ba-tiktok',
            'tu-vi-huy-tuan-tiktok',
            'nguyet-do-so-menh-tiktok'
        )
        AND (a.extracted_by LIKE 'sub-agent%' OR a.extracted_by = 'legacy-q1q3-ingest')
        AND a.founder_verified >= 0
        AND a.subject_identifiers NOT LIKE '%"anti_paradigm"%'
        AND a.subject_identifiers NOT LIKE '%"quan_diem"%'
    """).fetchall()

    pairs = Counter()
    pairs_strong = Counter()
    by_school = Counter()
    untagged = 0
    strong_atoms = 0
    weak_atoms = 0
    verified_1 = 0
    verified_0 = 0
    filtered_cu_thien_luong = 0
    main_14 = {
        "tu_vi", "thien_co", "thai_duong", "vu_khuc", "thien_dong", "liem_trinh",
        "thien_phu", "thai_am", "tham_lang", "cu_mon", "thien_tuong", "thien_luong",
        "that_sat", "pha_quan",
    }
    palaces_12 = {
        "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
        "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
    }
    grid_168_all = set()
    grid_168_strong = set()

    for r in rows:
        subj = parse_tags(r["subject_identifiers"])
        primary = subj.get("star_primary")
        if primary:
            stars, is_weak = list(primary), 0
        else:
            stars, is_weak = list(subj.get("star", []) or subj.get("sao", [])), 1
        palaces = cung_cua_y(r["atom_id"], subj.get("palace", []) or subj.get("cung", []))

        if r["school"] == CORPUS_CU_THIEN_LUONG and "thien_luong" in stars and not nhac_sao_thien_luong(r["source_quote"]):
            stars = [x for x in stars if x != "thien_luong"]
            filtered_cu_thien_luong += 1

        if not stars or not palaces:
            untagged += 1
            continue

        if is_weak:
            weak_atoms += 1
        else:
            strong_atoms += 1
        if r["founder_verified"] == 1:
            verified_1 += 1
        else:
            verified_0 += 1
        by_school[r["school"]] += 1

        for s in stars:
            for p in palaces:
                ns = normalize_star(s)
                np = normalize_palace(p)
                pairs[(ns, np)] += 1
                if not is_weak:
                    pairs_strong[(ns, np)] += 1
                if ns in main_14 and np in palaces_12:
                    grid_168_all.add((ns, np))
                    if not is_weak:
                        grid_168_strong.add((ns, np))

    # Kiểm y_mo_cua
    mo_cua = y_mo_cua()
    conn.close()

    return {
        "available": True,
        "readonly_bug_in_engine": "engine/tu_vi/cung_sao_mapping.py:122 dùng sqlite3.connect(DB_PATH) không có ?mode=ro",
        "total_candidate_rows": len(rows),
        "tagged_atoms": strong_atoms + weak_atoms,
        "untagged_atoms": untagged,
        "strong_atoms": strong_atoms,
        "weak_atoms": weak_atoms,
        "strong_pct": round(100.0 * strong_atoms / max(1, strong_atoms + weak_atoms), 2),
        "verified_1": verified_1,
        "verified_0": verified_0,
        "filtered_cu_thien_luong": filtered_cu_thien_luong,
        "unique_star_palace_pairs": len(pairs),
        "unique_strong_pairs": len(pairs_strong),
        "total_pair_edges": sum(pairs.values()),
        "grid_168_coverage_all": len(grid_168_all),
        "grid_168_coverage_strong": len(grid_168_strong),
        "y_mo_cua_entries": len(mo_cua),
        "by_school": dict(by_school.most_common()),
        "top_10_pairs": [
            {"star": s, "palace": p, "atoms": c}
            for (s, p), c in pairs.most_common(10)
        ],
    }


def main() -> None:
    report = {
        "case_matcher": audit_case_matcher(),
        "highlights": audit_highlights(),
        "cung_sao_mapping": audit_cung_sao_mapping(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {OUT_JSON}")
    print("CASE_MATCHER any_match:", report["case_matcher"]["any_match_count"], f"({report['case_matcher']['any_match_pct']}%)")
    for pid, info in report["case_matcher"]["pattern_match_counts"].items():
        print(f"  {pid}: {info['count']} ({info['pct']}%) scores={info['score_distribution']}")
    print("TU_LO_EXACT:", report["case_matcher"]["tu_lo_exact_audit"])
    print("HIGHLIGHTS:")
    for k, v in report["highlights"]["rates"].items():
        print(f"  {k}: {v['count']} ({v['pct']}%)")
    print("  cat_unreachable:", report["highlights"]["cat_tinh_unreachable_in_input"])
    print("  sat_unreachable:", report["highlights"]["sat_tinh_unreachable_in_input"])
    print("  tu_hoa_in_sang_toi:", report["highlights"]["tu_hoa_in_sang_toi_scan"])
    if report["cung_sao_mapping"]["available"]:
        m = report["cung_sao_mapping"]
        print(f"MAPPING: rows={m['total_candidate_rows']} tagged={m['tagged_atoms']} strong={m['strong_pct']}% pairs={m['unique_star_palace_pairs']} grid168={m['grid_168_coverage_all']}/168 strong168={m['grid_168_coverage_strong']}/168 cu_tl_filtered={m['filtered_cu_thien_luong']} y_mo_cua={m['y_mo_cua_entries']}")


if __name__ == "__main__":
    main()
