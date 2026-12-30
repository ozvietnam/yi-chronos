"""Đợt 125 — Chuyên khảo 57: Đại số lưu nguyệt (Ngũ Hổ Độn) & định lý trùng điệp lưu trú (Đại Vận ↔ Lưu Niên).

Đo thực chứng 100% vét cạn (không lấy mẫu) trên:
1. `luu_nguyet.py`: chu kỳ 5 năm (60 tháng) của Ngũ Hổ Độn × TU_HOA_TABLE, điểm mù 4 phụ tinh
   (Văn Xương/Văn Khúc/Tả Phù/Hữu Bật) khiến bao nhiêu tháng/ô biến thành `(phụ tinh)`, và đối chiếu
   độ lệch giữa `year_stem(year)` (dương lịch) với `luu_tru.year_to_ganzhi(year)`.
2. `luu_tru.py`: chứng minh 3 đẳng thức nhóm Z₁₂ của bảng sao lưu (ADR-0046):
   - `luu_van_xuong(can) ≡ (loc_ton(can) + 3) mod 12` (10/10 can)
   - `luu_van_khuc(can) ≡ (11 - loc_ton(can)) mod 12` (10/10 can)
   - `song_loc` (bool), `xuong_khuc_hoi` (bool), và `loc_ton_tptc` trùng khớp tuyệt đối trên 100/100 cặp can
     (và trên toàn bộ 5 phái Tứ Hóa nếu `Lộc` đơn ánh).
   - `nien_giai(chi) = (10 - chi) mod 12` bảo toàn hoàn toàn quan hệ TPTC (144/144 cặp chi, đúng 48/144 = 1/3).
   - Tỉ lệ nền thật của `song_loc`, `song_ky`, `xuong_khuc_hoi`, `nien_giai_dong_chieu` trên ma trận 100 cặp can,
     144 cặp chi, và trên toàn bộ `60` năm giáp × `10` tuổi trong từng Đại Vận (cũng kiểm phân bố thực trên `cast_la_so`).
3. `dai_van_luu_nien_phu_the.py`: tỷ lệ kích hoạt `luu_nien_phu_the_markers` (Hồng Loan / Thiên Hỉ) và cảnh báo kép
   ở `cung_phu_the_dai_van` khi Hóa Kỵ rơi vào {Vũ Khúc, Thái Dương, Liêm Trinh}.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.tu_vi.an_sao import (
    BRANCHES_TVI,
    TU_HOA_TABLE,
    cast_la_so,
    hong_loan,
    loc_ton,
    thien_hi,
    tu_hoa_assignments,
)
from engine.tu_vi.dai_van_luu_nien_phu_the import (
    cung_phu_the_dai_van,
    luu_nien_phu_the_markers,
)
from engine.tu_vi.luu_nguyet import CAN, _PHU_TINH, month_can_chi, year_stem
from engine.tu_vi.luu_tru import (
    _BRANCHES,
    _LUU_VAN_KHUC,
    _LUU_VAN_XUONG,
    _STEMS,
    dai_van_can_chi,
    luu_van_khuc,
    luu_van_xuong,
    nien_giai,
    sao_luu_cho_can_chi,
    year_to_ganzhi,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-125.json"


def _chieu_idx(i: int, j: int) -> bool:
    return ((j - i) % 12) in (0, 4, 6, 8)


def _chieu_br(b1: str, b2: str) -> bool:
    return _chieu_idx(_BRANCHES.index(b1), _BRANCHES.index(b2))


def _rev_map(keys: tuple[str, ...], values: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for k, v in zip(keys, values, strict=True):
        out.setdefault(v, []).append(k)
    return out


def analyze_luu_nguyet() -> dict[str, Any]:
    period_5_ok = all(
        month_can_chi(year_stem(y), m) == month_can_chi(year_stem(y + 5), m)
        for y in range(1984, 2044)
        for m in range(1, 13)
    )
    year_stem_match_luu_tru = all(year_stem(y) == year_to_ganzhi(y)[0] for y in range(1900, 2101))

    seen_can_chi: set[tuple[str, str]] = set()
    stem_counter: Counter[str] = Counter()
    aux_by_hoa: Counter[str] = Counter()
    hoa_slot_total: Counter[str] = Counter()
    aux_months = 0
    aux_slots = 0
    total_months = 0
    aux_stems_detail: dict[str, dict[str, str]] = {}

    for c in CAN:
        aux = {h: s for h, s in TU_HOA_TABLE[c].items() if s in _PHU_TINH}
        if aux:
            aux_stems_detail[c] = aux

    for y in range(2024, 2029):
        ys = year_stem(y)
        for m in range(1, 13):
            mc, mchi = month_can_chi(ys, m)
            seen_can_chi.add((mc, mchi))
            stem_counter[mc] += 1
            total_months += 1
            month_has_aux = False
            for hoa_name, star in TU_HOA_TABLE[mc].items():
                hoa_slot_total[hoa_name] += 1
                if star in _PHU_TINH:
                    aux_by_hoa[hoa_name] += 1
                    aux_slots += 1
                    month_has_aux = True
            if month_has_aux:
                aux_months += 1

    # Kiểm tĩnh natal_universe.build_natal có trả phu_tinh trong dia_ban.cung hay không
    nu_src = (ROOT / "engine" / "natal_universe.py").read_text(encoding="utf-8")
    build_natal_has_phu_tinh_key = '"phu_tinh"' in nu_src

    return {
        "exact_period_5_years_1984_2043": period_5_ok,
        "year_stem_matches_luu_tru_1900_2100": year_stem_match_luu_tru,
        "cycle_total_months": total_months,
        "distinct_month_can_chi": len(seen_can_chi),
        "month_stem_counts": dict(stem_counter),
        "aux_stars_list": sorted(_PHU_TINH),
        "aux_stems_detail": aux_stems_detail,
        "aux_stems_count": len(aux_stems_detail),
        "aux_months_with_missing_palace": aux_months,
        "aux_months_pct": round(aux_months / total_months * 100, 4),
        "aux_slots_missing": aux_slots,
        "total_slots": total_months * 4,
        "aux_slots_pct": round(aux_slots / (total_months * 4) * 100, 4),
        "missing_by_hoa": {
            h: {
                "missing": aux_by_hoa[h],
                "total": hoa_slot_total[h],
                "pct": round(aux_by_hoa[h] / hoa_slot_total[h] * 100, 4),
            }
            for h in ("Lộc", "Quyền", "Khoa", "Kỵ")
        },
        "natal_universe_mentions_phu_tinh_key": build_natal_has_phu_tinh_key,
    }


def analyze_luu_tru_algebra() -> dict[str, Any]:
    tu_mo = {"Sửu", "Thìn", "Mùi", "Tuất"}

    xuong_eq_lt_plus_3 = all(
        luu_van_xuong(s) == (loc_ton(s) + 3) % 12 for s in _STEMS
    )
    khuc_eq_11_minus_lt = all(
        luu_van_khuc(s) == (11 - loc_ton(s)) % 12 for s in _STEMS
    )
    xuong_khuc_sum_2 = all(
        (luu_van_xuong(s) + luu_van_khuc(s)) % 12 == 2 for s in _STEMS
    )
    lt_avoids_tu_mo = not ({_BRANCHES[loc_ton(s)] for s in _STEMS} & tu_mo)
    xuong_avoids_tu_mo = not (set(_LUU_VAN_XUONG.values()) & tu_mo)
    khuc_avoids_tu_mo = not (set(_LUU_VAN_KHUC.values()) & tu_mo)

    # Phân rã lớp đồng dư mod 3 của Lộc Tồn (2 nhóm: {Dần, Tỵ, Thân, Hợi} và {Mão, Ngọ, Dậu, Tý})
    lt_class_counts: Counter[int] = Counter(loc_ton(s) % 3 for s in _STEMS)
    lt_branch_counts: Counter[str] = Counter(_BRANCHES[loc_ton(s)] for s in _STEMS)

    # Ma trận 100 cặp can (dv_stem, ln_stem)
    lt_tptc = 0
    xk_tptc = 0
    xk_or_diff = 0
    xk_vs_lt_diff = 0
    for s1 in _STEMS:
        for s2 in _STEMS:
            c_lt = _chieu_idx(loc_ton(s1), loc_ton(s2))
            c_x = _chieu_idx(luu_van_xuong(s1), luu_van_xuong(s2))
            c_k = _chieu_idx(luu_van_khuc(s1), luu_van_khuc(s2))
            if c_lt:
                lt_tptc += 1
            if c_x or c_k:
                xk_tptc += 1
            if c_x != c_k:
                xk_or_diff += 1
            if (c_x or c_k) != c_lt:
                xk_vs_lt_diff += 1

    # Ma trận 144 cặp chi cho Niên Giải
    ng_tptc = 0
    ng_diff_raw = 0
    for i, b1 in enumerate(_BRANCHES):
        for j, b2 in enumerate(_BRANCHES):
            c_ng = _chieu_idx(nien_giai(b1), nien_giai(b2))
            c_raw = _chieu_idx(i, j)
            if c_ng:
                ng_tptc += 1
            if c_ng != c_raw:
                ng_diff_raw += 1

    # Kiểm qua các phái Tứ Hóa đang khai trong engine/tu_vi/tu_hoa_phai.py (không lặp mac_dinh)
    from engine.tu_vi.tu_hoa_phai import PHAI

    phai_list = sorted(PHAI.keys())
    phai_stats: dict[str, Any] = {}
    for phai in phai_list:
        label = phai
        locs = [tu_hoa_assignments(s, phai)["Lộc"] for s in _STEMS]
        kys = [tu_hoa_assignments(s, phai)["Kỵ"] for s in _STEMS]
        hl_same = sum(1 for a in locs for b in locs if a == b)
        hk_same = sum(1 for a in kys for b in kys if a == b)
        sl_bool = sum(
            1
            for i, s1 in enumerate(_STEMS)
            for j, s2 in enumerate(_STEMS)
            if _chieu_idx(loc_ton(s1), loc_ton(s2)) or locs[i] == locs[j]
        )
        sl_extra_from_hoa_loc = sl_bool - lt_tptc
        aux_months_phai = sum(
            1
            for y in range(2024, 2029)
            for m in range(1, 13)
            if any(s in _PHU_TINH for s in tu_hoa_assignments(month_can_chi(year_stem(y), m)[0], phai).values())
        )
        aux_slots_phai = sum(
            1
            for y in range(2024, 2029)
            for m in range(1, 13)
            for s in tu_hoa_assignments(month_can_chi(year_stem(y), m)[0], phai).values()
            if s in _PHU_TINH
        )
        phai_stats[label] = {
            "hoa_loc_distinct_stars": len(set(locs)),
            "hoa_ky_distinct_stars": len(set(kys)),
            "hoa_ky_collisions": {k: v for k, v in _rev_map(_STEMS, kys).items() if len(v) > 1},
            "hoa_loc_same_pairs_100": hl_same,
            "hoa_ky_same_pairs_100": hk_same,
            "song_loc_bool_pairs_100": sl_bool,
            "song_loc_extra_from_hoa_loc_beyond_loc_ton": sl_extra_from_hoa_loc,
            "song_loc_equals_xuong_khuc_hoi_100": sl_bool == xk_tptc and sl_extra_from_hoa_loc == 0,
            "luu_nguyet_aux_months_60": aux_months_phai,
            "luu_nguyet_aux_slots_240": aux_slots_phai,
        }

    # Kiểm công thức đại số 38/100: với 10 can tách thành 2 chi (2,5,8,11) có đếm (1,2,1,1) và (0,3,6,9) có đếm (1,1,2,1):
    # - Hai chi bất kỳ trong cùng lớp mod 3 có |Δ| ∈ {0,3,6,9}, chỉ 0 và 6 thuộc TPTC → cùng chi hoặc đối cung.
    # - Hai chi khác lớp mod 3 có |Δ| ∈ {1,2,4,5,7,8,10,11}: thuộc TPTC khi |Δ| ∈ {4,8} (mỗi chi bên A nối đúng 1 chi bên B).
    #   Chi tiết: {Dần(2),Tỵ(5),Thân(8),Hợi(11)} ghép +4/-4 với {Ngọ(6),Dậu(9),Tý(0),Mão(3)}?
    #   Kiểm chứng trực tiếp số cặp cùng lớp mod 3 vs khác lớp mod 3.
    same_mod3_tptc = 0
    diff_mod3_tptc = 0
    for s1 in _STEMS:
        for s2 in _STEMS:
            i, j = loc_ton(s1), loc_ton(s2)
            if _chieu_idx(i, j):
                if (i % 3) == (j % 3):
                    same_mod3_tptc += 1
                else:
                    diff_mod3_tptc += 1

    # Kiểm đối chiếu phân bố thật theo cặp (year_stem, dv_branch, target_stem, target_branch):
    # 10 can năm × 12 chi Đại Vận (cung dv_branch) × 10 can Lưu Niên × 12 chi Lưu Niên?
    # Lưu ý dv_branch ≡ year_branch mod 2 (âm/dương) không ràng buộc; dv_stem theo Ngũ Hổ Độn cho phép đủ 10 can.
    # Quét đủ 10 year_stem × 12 dv_branch × 10 ln_stem = 1.200 bộ (dv, ln)
    # và kiểm độ lệch do ràng buộc (year_stem, dv_branch) -> Ngũ Hổ Độn.
    ngu_ho_stem_counts: Counter[str] = Counter()
    for ys in _STEMS:
        for br in _BRANCHES:
            ds, _ = dai_van_can_chi(ys, br)
            ngu_ho_stem_counts[ds] += 1

    # Tính trên 60 hoa giáp × 12 chi ĐV (xét tính đều đặn của song_loc / song_ky / xuong_khuc / nien_giai)
    # Với một lá số chuẩn ở mỗi can-chi năm (60 năm) × 12 chu kỳ ĐV × 10 năm/chu kỳ = 7.200 cặp (năm, tuổi)
    dv_pair_stats: Counter[str] = Counter()
    dv_total_years = 0
    for st_i, ys in enumerate(_STEMS):
        for br_i in range(st_i % 2, 12, 2):
            yb = _BRANCHES[br_i]
            # year_stem & year_branch tạo 1 năm sinh cụ thể (mốc 1984..2043)
            birth_year = 1984 + next(
                k for k in range(60) if year_to_ganzhi(1984 + k) == (ys, yb)
            )
            ls = cast_la_so(
                lunar_month=1,
                lunar_day=15,
                hour_branch="Tý",
                year_stem=ys,
                year_branch=yb,
                gender="nam",
            )
            for dv in ls["dai_van"]:
                dv_br = dv.get("branch") or dv.get("menh_branch")
                dv_st, _ = dai_van_can_chi(ys, dv_br)
                dv_luu = sao_luu_cho_can_chi(dv_st, dv_br)
                for offset in range(10):
                    ty = birth_year + dv["start_age"] + offset - 1
                    ts, tb = year_to_ganzhi(ty)
                    ln_luu = sao_luu_cho_can_chi(ts, tb)
                    dv_total_years += 1
                    if _chieu_br(dv_luu["loc_ton"], ln_luu["loc_ton"]) or (
                        dv_luu["tu_hoa"]["Lộc"] == ln_luu["tu_hoa"]["Lộc"]
                    ):
                        dv_pair_stats["song_loc"] += 1
                    if dv_luu["tu_hoa"]["Kỵ"] == ln_luu["tu_hoa"]["Kỵ"]:
                        dv_pair_stats["song_ky"] += 1
                    if _chieu_br(dv_luu["luu_van_xuong"], ln_luu["luu_van_xuong"]) or _chieu_br(
                        dv_luu["luu_van_khuc"], ln_luu["luu_van_khuc"]
                    ):
                        dv_pair_stats["xuong_khuc_hoi"] += 1
                    if _chieu_br(dv_luu["nien_giai"], ln_luu["nien_giai"]):
                        dv_pair_stats["nien_giai_dong_chieu"] += 1
                    if (
                        _chieu_br(dv_luu["loc_ton"], ln_luu["loc_ton"])
                        and _chieu_br(dv_luu["nien_giai"], ln_luu["nien_giai"])
                    ):
                        dv_pair_stats["loc_and_nien_giai"] += 1

    # Kiểm chứng khớp nối chẵn-lẻ giữa Lộc Tồn và Niên Giải trên toàn bộ 60×60 = 3.600 cặp hoa giáp
    same_p = {"total": 0, "lt": 0, "ng": 0, "both": 0}
    diff_p = {"total": 0, "lt": 0, "ng": 0, "both": 0}
    for s1_i, s1 in enumerate(_STEMS):
        for b1 in range(s1_i % 2, 12, 2):
            for s2_i, s2 in enumerate(_STEMS):
                for b2 in range(s2_i % 2, 12, 2):
                    c_lt = _chieu_idx(loc_ton(s1), loc_ton(s2))
                    c_ng = _chieu_idx(nien_giai(_BRANCHES[b1]), nien_giai(_BRANCHES[b2]))
                    bucket = same_p if (b1 - b2) % 2 == 0 else diff_p
                    bucket["total"] += 1
                    bucket["lt"] += int(c_lt)
                    bucket["ng"] += int(c_ng)
                    bucket["both"] += int(c_lt and c_ng)

    # Kiểm chứng bất biến chẵn-lẻ của Ngũ Hổ Độn: dv_stem_idx ≡ dv_branch_idx (mod 2)
    ngu_ho_parity_always_match = all(
        (_STEMS.index(dai_van_can_chi(ys, br)[0]) % 2) == (_BRANCHES.index(br) % 2)
        for ys in _STEMS
        for br in _BRANCHES
    )

    return {
        "xuong_eq_loc_ton_plus_3": xuong_eq_lt_plus_3,
        "khuc_eq_11_minus_loc_ton": khuc_eq_11_minus_lt,
        "xuong_khuc_sum_mod12_eq_2": xuong_khuc_sum_2,
        "loc_ton_avoids_tu_mo": lt_avoids_tu_mo,
        "xuong_avoids_tu_mo": xuong_avoids_tu_mo,
        "khuc_avoids_tu_mo": khuc_avoids_tu_mo,
        "ngu_ho_don_parity_always_matches_branch": ngu_ho_parity_always_match,
        "loc_ton_mod3_counts": dict(lt_class_counts),
        "loc_ton_branch_counts": dict(lt_branch_counts),
        "stem_pairs_100": {
            "loc_ton_tptc": lt_tptc,
            "xuong_khuc_hoi": xk_tptc,
            "xuong_vs_khuc_or_disagreement": xk_or_diff,
            "xuong_khuc_vs_loc_ton_disagreement": xk_vs_lt_diff,
            "same_mod3_tptc": same_mod3_tptc,
            "diff_mod3_tptc": diff_mod3_tptc,
        },
        "branch_pairs_144": {
            "nien_giai_tptc": ng_tptc,
            "nien_giai_vs_raw_branch_disagreement": ng_diff_raw,
        },
        "parity_coupling_3600": {
            "same_parity": same_p,
            "diff_parity": diff_p,
            "total_both": same_p["both"] + diff_p["both"],
            "total_both_pct": round((same_p["both"] + diff_p["both"]) / 3600 * 100, 4),
            "naive_independence_pct": round(38.0 * (48.0 / 144.0), 4),
            "excess_pct_points": round(((same_p["both"] + diff_p["both"]) / 3600 * 100) - (38.0 * 48.0 / 144.0), 4),
        },
        "tu_hoa_phai_comparison": phai_stats,
        "ngu_ho_don_dv_stem_counts_120": dict(ngu_ho_stem_counts),
        "real_7200_chart_years": {
            "total": dv_total_years,
            "counts": dict(dv_pair_stats),
            "rates_pct": {k: round(v / dv_total_years * 100, 4) for k, v in dv_pair_stats.items()},
        },
    }


def analyze_phu_the_dai_van_and_markers() -> dict[str, Any]:
    # 1. Định lý Hồng Loan / Thiên Hỉ chạm Mệnh hoặc Phu Thê trong 1 chu kỳ 12 năm
    marker_hits_per_12 = []
    hl_th_always_opposite = all(
        (hong_loan(b) - thien_hi(b)) % 12 == 6 for b in _BRANCHES
    )
    for m_i in range(12):
        pt_i = (m_i - 2) % 12
        hits = 0
        for yb in _BRANCHES:
            hl = hong_loan(yb)
            th = thien_hi(yb)
            if hl in (m_i, pt_i) or th in (m_i, pt_i):
                hits += 1
        marker_hits_per_12.append(hits)

    # Kiểm sống trên luu_nien_phu_the_markers (chu kỳ 12 năm 2024..2035)
    sample = cast_la_so(
        lunar_month=1,
        lunar_day=15,
        hour_branch="Tý",
        year_stem="Giáp",
        year_branch="Tý",
        gender="nam",
    )
    live_markers = luu_nien_phu_the_markers(sample, year_range=(2024, 2035), birth_year=1984)

    # 2. Cảnh báo kép trong cung_phu_the_dai_van (kiểm 60 năm × 12 giờ × 2 giới × tháng 1 ngày 15 = 1.440 lá × 12 ĐV = 17.280 ĐV)
    # Lưu ý chọn ngày 15 tháng 1 đủ đại diện 12 Mệnh & 12 Can-Chi năm (chính tinh theo cục).
    dv_checked = 0
    warn_natal_ky = 0
    warn_natal_ky_double = 0
    warn_dv_ky = 0
    dv_with_any_warn = 0
    double_stars = {"Vũ Khúc", "Thái Dương", "Liêm Trinh"}
    double_star_counts: Counter[str] = Counter()

    for st_i, ys in enumerate(_STEMS):
        for br_i in range(st_i % 2, 12, 2):
            yb = _BRANCHES[br_i]
            for h in BRANCHES_TVI:
                for g in ("nam", "nữ"):
                    ls = cast_la_so(
                        lunar_month=1,
                        lunar_day=15,
                        hour_branch=h,
                        year_stem=ys,
                        year_branch=yb,
                        gender=g,
                    )
                    natal_ky = ls["tu_hoa"]["Kỵ"]
                    rows = cung_phu_the_dai_van(ls)
                    for row in rows:
                        dv_checked += 1
                        cbs = row.get("canh_bao", [])
                        if cbs:
                            dv_with_any_warn += 1
                        has_nat = any("tại cung Phu Thê đại vận — cảnh báo" in c for c in cbs)
                        has_dbl = any("nhiều trở lực" in c for c in cbs)
                        has_dvk = any("Đại vận Hóa Kỵ" in c for c in cbs)
                        if has_nat:
                            warn_natal_ky += 1
                        if has_dbl:
                            warn_natal_ky_double += 1
                            if natal_ky in double_stars:
                                double_star_counts[natal_ky] += 1
                        if has_dvk:
                            warn_dv_ky += 1

    # 3. Lưới vét cạn THỰC SỰ không lặp: 10 can × 12 cung Mệnh (m=1..12, h=Tý) × 30 ngày = 3.600 lá số phân biệt = 43.200 ĐV.
    # (Kiểm bất biến: cung_phu_the_dai_van không đổi theo gender hay year_branch cùng tính chẵn–lẻ.)
    def _audit_full_3600(phai: str | None) -> dict[str, Any]:
        tot_dv = 0
        any_w = 0
        nat_w = 0
        dbl_w = 0
        dvk_w = 0
        both_nat_dv = 0
        by_star_tot: Counter[str] = Counter()
        by_star_hit: Counter[str] = Counter()
        by_menh: dict[str, list[int]] = {br: [0, 0] for br in _BRANCHES}
        for st_i, ys in enumerate(_STEMS):
            yb = _BRANCHES[st_i % 2]  # đại diện cùng chẵn–lẻ
            for m in range(1, 13):
                for d in range(1, 31):
                    ls = cast_la_so(
                        lunar_month=m,
                        lunar_day=d,
                        hour_branch="Tý",
                        year_stem=ys,
                        year_branch=yb,
                        gender="nam",
                        tu_hoa_phai=phai,
                    )
                    m_br = ls["menh_branch"]
                    for row in cung_phu_the_dai_van(ls):
                        tot_dv += 1
                        by_menh[m_br][1] += 1
                        k = row["dai_van_tu_hoa"]["Kỵ"]
                        by_star_tot[k] += 1
                        cbs = row.get("canh_bao", [])
                        if cbs:
                            any_w += 1
                        hn = any("tại cung Phu Thê đại vận — cảnh báo" in c for c in cbs)
                        hd = any("nhiều trở lực" in c for c in cbs)
                        hk = any("Đại vận Hóa Kỵ" in c for c in cbs)
                        if hn:
                            nat_w += 1
                        if hd:
                            dbl_w += 1
                        if hk:
                            dvk_w += 1
                            by_star_hit[k] += 1
                            by_menh[m_br][0] += 1
                        if hn and hk:
                            both_nat_dv += 1
        return {
            "total_dv_palaces": tot_dv,
            "dv_with_any_warning": any_w,
            "dv_with_any_warning_pct": round(any_w / tot_dv * 100, 4),
            "warn_natal_hoa_ky": nat_w,
            "warn_natal_hoa_ky_pct": round(nat_w / tot_dv * 100, 4),
            "warn_natal_hoa_ky_double_fired": dbl_w,
            "warn_natal_hoa_ky_double_pct_of_natal_ky": round(dbl_w / nat_w * 100, 4),
            "warn_dv_hoa_ky": dvk_w,
            "warn_dv_hoa_ky_pct": round(dvk_w / tot_dv * 100, 4),
            "warn_both_natal_and_dv_ky": both_nat_dv,
            "dv_hoa_ky_by_star": {
                k: {
                    "hits": by_star_hit[k],
                    "total": by_star_tot[k],
                    "pct": round(by_star_hit[k] / by_star_tot[k] * 100, 4),
                }
                for k in sorted(by_star_tot)
            },
            "dv_hoa_ky_by_menh_pct": {
                br: round(h / t * 100, 4) for br, (h, t) in by_menh.items()
            },
        }

    # Kiểm bất biến: đổi gender & đổi year_branch cùng chẵn–lẻ trả kết quả giống hệt nhau
    def _sig(yb: str, gender: str) -> tuple[int, int, int, int, int]:
        tot = any_w = nat_w = dbl_w = dvk_w = 0
        for d in (1, 10, 15, 25):
            ls = cast_la_so(lunar_month=1, lunar_day=d, hour_branch="Tý", year_stem="Giáp", year_branch=yb, gender=gender)
            for row in cung_phu_the_dai_van(ls):
                tot += 1
                cbs = row.get("canh_bao", [])
                any_w += int(bool(cbs))
                nat_w += int(any("tại cung Phu Thê đại vận — cảnh báo" in c for c in cbs))
                dbl_w += int(any("nhiều trở lực" in c for c in cbs))
                dvk_w += int(any("Đại vận Hóa Kỵ" in c for c in cbs))
        return (tot, any_w, nat_w, dbl_w, dvk_w)

    invariance_ok = (_sig("Tý", "nam") == _sig("Tý", "nữ") == _sig("Dần", "nam") == _sig("Ngọ", "nữ"))
    full_mac_dinh = _audit_full_3600("mac_dinh")
    full_thien_luong = _audit_full_3600("thien_luong")

    return {
        "hong_loan_thien_hi_always_opposite": hl_th_always_opposite,
        "marker_hits_per_12_years_all_menh": sorted(set(marker_hits_per_12)),
        "marker_rate_pct": round(marker_hits_per_12[0] / 12 * 100, 4),
        "live_markers_sample_2024_2035_count": len(live_markers),
        "dai_van_phu_the_invariance_checked": invariance_ok,
        "dai_van_phu_the_audit_full_3600_distinct_mac_dinh": full_mac_dinh,
        "dai_van_phu_the_audit_full_3600_distinct_thien_luong": {
            "total_dv_palaces": full_thien_luong["total_dv_palaces"],
            "dv_with_any_warning": full_thien_luong["dv_with_any_warning"],
            "dv_with_any_warning_pct": full_thien_luong["dv_with_any_warning_pct"],
            "warn_natal_hoa_ky": full_thien_luong["warn_natal_hoa_ky"],
            "warn_natal_hoa_ky_double_fired": full_thien_luong["warn_natal_hoa_ky_double_fired"],
            "warn_dv_hoa_ky": full_thien_luong["warn_dv_hoa_ky"],
            "warn_dv_hoa_ky_pct": full_thien_luong["warn_dv_hoa_ky_pct"],
            "warn_both_natal_and_dv_ky": full_thien_luong["warn_both_natal_and_dv_ky"],
        },
        "dai_van_phu_the_audit_d15_120_distinct": {
            "total_dv_palaces": dv_checked,
            "dv_with_any_warning": dv_with_any_warn,
            "dv_with_any_warning_pct": round(dv_with_any_warn / dv_checked * 100, 4),
            "warn_natal_hoa_ky": warn_natal_ky,
            "warn_natal_hoa_ky_pct": round(warn_natal_ky / dv_checked * 100, 4),
            "warn_natal_hoa_ky_double_fired": warn_natal_ky_double,
            "warn_natal_hoa_ky_double_pct_of_natal_ky": round(
                warn_natal_ky_double / warn_natal_ky * 100, 4
            ),
            "double_fired_by_star": dict(double_star_counts),
            "warn_dv_hoa_ky": warn_dv_ky,
            "warn_dv_hoa_ky_pct": round(warn_dv_ky / dv_checked * 100, 4),
        },
    }


def main() -> None:
    report = {
        "batch": "dot_125",
        "monograph": "57-DAI-SO-LUU-NGUYET-NGU-HO-DON-VA-TRUNG-DIEP-LUU-TRU.md",
        "luu_nguyet": analyze_luu_nguyet(),
        "luu_tru_algebra": analyze_luu_tru_algebra(),
        "phu_the_dai_van_and_markers": analyze_phu_the_dai_van_and_markers(),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
