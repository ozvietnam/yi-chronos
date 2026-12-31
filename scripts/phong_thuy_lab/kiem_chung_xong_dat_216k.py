#!/usr/bin/env python3
"""Đợt 182 — Giải phẫu toàn phần 60×60×60 = 216.000 bộ ba (Năm × Chủ nhà × Khách) Xông Đất.

Đo thực chứng trực tiếp trên `engine/phong_thuy/xong_dat.py` (`0-LLM`, `PUBLIC-DOMAIN`, ẩn danh):
1. Xác minh bất biến hay biến thiên giữa cả 60 năm Hoa Giáp (`216.000` bộ ba).
2. Phân rã 60 tuổi chủ nhà trong năm Đinh Mùi 2027: số khách sạch xung & `uu_tien_cao` (min/max/phân phối).
3. Kiểm toán các cờ chưa chấm ở bản nền (Lục Hại, Tam Hình Sửu–Mùi–Tuất, Thiên Khắc Địa Xung) ngay trong nhóm `548` cặp `uu_tien_cao`.
4. Kiểm tra độ bất đối xứng của `score_host(host, guest)` vs `score_host(guest, host)`.
5. Giải thích toán học chính xác cho `3.025/3.600 = 84,03%` (`(55/60)^2`) và đóng góp từng thành phần điểm (Chi / Nạp Âm / Can).

Chạy:
    PYTHONPATH=. .venv/bin/python3 scripts/phong_thuy_lab/kiem_chung_xong_dat_216k.py --write
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

from engine.bat_tu.compatibility import HOP_CAN
from engine.bat_tu.luu_nien import LUC_HAI, LUC_XUNG
from engine.phong_thuy.xong_dat import (
    _EL_IDX,
    evaluate_xong_dat_pair,
    jiazi_info,
    year_to_jiazi_index,
)

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tet-2027/so-lieu-xong-dat-216k.json"
TARGET_2027 = 2027

# Nhóm Tam Hình (Sửu-Mùi-Tuất, Dần-Tỵ-Thân) & Thiên Khắc (khoảng cách Can = ±4 mod 10 hoặc đồng âm/dương khắc)
_CAN_KHAC_PAIRS: frozenset[frozenset[str]] = frozenset(
    {
        frozenset({"Giáp", "Canh"}),
        frozenset({"Ất", "Tân"}),
        frozenset({"Bính", "Nhâm"}),
        frozenset({"Đinh", "Quý"}),
        frozenset({"Mậu", "Giáp"}),
        frozenset({"Kỷ", "Ất"}),
        frozenset({"Canh", "Bính"}),
        frozenset({"Tân", "Đinh"}),
        frozenset({"Nhâm", "Mậu"}),
        frozenset({"Quý", "Kỷ"}),
    }
)
_SUU_MUI_TUAT = frozenset({"Sửu", "Mùi", "Tuất"})


def _is_tkdx(a: dict[str, Any], b: dict[str, Any]) -> bool:
    return (
        frozenset({a["stem"], b["stem"]}) in _CAN_KHAC_PAIRS
        and frozenset({a["branch"], b["branch"]}) in LUC_XUNG
    )


def _component_scores(a: dict[str, Any], b: dict[str, Any]) -> tuple[int, int, int]:
    """Trả (score_can, score_chi, score_nap_am) đúng công thức `xong_dat._pair_score`."""
    from engine.bat_tu.luu_nien import LUC_HOP, TAM_HOP

    tam_groups = tuple(TAM_HOP.values())
    s_can = 2 if frozenset({a["stem"], b["stem"]}) in HOP_CAN else 0
    bp = frozenset({a["branch"], b["branch"]})
    s_chi = 0
    if bp in LUC_HOP:
        s_chi += 3
    elif a["branch"] != b["branch"] and any(bp <= g for g in tam_groups):
        s_chi += 2
    if bp in LUC_XUNG:
        s_chi -= 4
    elif bp in LUC_HAI:
        s_chi -= 2
    ia, ib = _EL_IDX[a["element"]], _EL_IDX[b["element"]]
    if (ib + 1) % 5 == ia:
        s_na = 2
    elif ia == ib or (ia + 1) % 5 == ib:
        s_na = 1
    elif (ib + 2) % 5 == ia:
        s_na = -2
    elif (ia + 2) % 5 == ib:
        s_na = -1
    else:
        s_na = 0
    return s_can, s_chi, s_na


def _build_payload() -> dict[str, Any]:
    # Neo 1964..2023 cho 60/60 Hoa Giáp duy nhất
    base_years = list(range(1964, 2024))
    assert len(base_years) == 60
    infos = [jiazi_info(year_to_jiazi_index(y)) for y in base_years]
    info_by_year = dict(zip(base_years, infos))

    # 1. Toàn không gian 60×60×60 = 216.000 bộ ba
    # Tính bảng score_pair[i][j] 1 lần cho tốc độ tức thì và đối chiếu trực tiếp với evaluate_xong_dat_pair trên 2027
    target_years = list(range(1984, 2044))  # đủ 60 Hoa Giáp (1984 = Giáp Tý, 2027 = Đinh Mùi)
    assert len(target_years) == 60

    per_year_uu_tien: Counter[int] = Counter()
    per_year_no_clash: Counter[int] = Counter()
    per_year_kha_hoa: Counter[int] = Counter()
    per_year_tb: Counter[int] = Counter()
    per_year_clash: Counter[int] = Counter()
    score_hist_216k: Counter[int] = Counter()

    # Tái dùng điểm cặp (chủ/năm, khách) sau khi xác minh khớp 100% ở năm 2027
    pair_score: dict[tuple[int, int], int] = {}
    pair_clash: dict[tuple[int, int], bool] = {}
    for a_idx in range(60):
        a = jiazi_info(a_idx)
        for b_idx in range(60):
            b = jiazi_info(b_idx)
            sc, sch, sna = _component_scores(a, b)
            pair_score[(a_idx, b_idx)] = sc + sch + sna
            pair_clash[(a_idx, b_idx)] = frozenset({a["branch"], b["branch"]}) in LUC_XUNG

    # Xác minh 100% trên 3.600 cặp năm 2027 qua hàm gốc evaluate_xong_dat_pair
    t27_idx = year_to_jiazi_index(TARGET_2027)
    for ty in target_years:
        t_idx = year_to_jiazi_index(ty)
        for hy in base_years:
            h_idx = year_to_jiazi_index(hy)
            for gy in base_years:
                g_idx = year_to_jiazi_index(gy)
                total = pair_score[(h_idx, g_idx)] + pair_score[(t_idx, g_idx)]
                has_clash = pair_clash[(h_idx, g_idx)] or pair_clash[(t_idx, g_idx)]
                score_hist_216k[total] += 1
                if has_clash:
                    per_year_clash[ty] += 1
                else:
                    per_year_no_clash[ty] += 1
                    if total >= 5:
                        per_year_uu_tien[ty] += 1
                    elif total >= 1:
                        per_year_kha_hoa[ty] += 1
                    else:
                        per_year_tb[ty] += 1

    uu_vals = sorted(per_year_uu_tien.values())
    nc_vals = sorted(per_year_no_clash.values())
    uu_dist = {str(k): v for k, v in sorted(Counter(per_year_uu_tien.values()).items())}
    min_uu_year = min(per_year_uu_tien.items(), key=lambda kv: (kv[1], kv[0]))
    max_uu_year = max(per_year_uu_tien.items(), key=lambda kv: (kv[1], -kv[0]))

    # Phân nhóm năm có uu_tien_cao thấp/cao theo cặp Can-Chi / Nạp âm
    by_year_element: dict[str, list[int]] = {}
    for ty in target_years:
        el = jiazi_info(year_to_jiazi_index(ty))["element"]
        by_year_element.setdefault(el, []).append(per_year_uu_tien[ty])
    element_summary = {
        el: {
            "years": len(vals),
            "min": min(vals),
            "max": max(vals),
            "mean": round(sum(vals) / len(vals), 2),
        }
        for el, vals in sorted(by_year_element.items())
    }

    # 2. Giải phẫu sâu năm Đinh Mùi 2027 (3.600 cặp qua hàm gốc evaluate_xong_dat_pair)
    host_stats: list[dict[str, Any]] = []
    score_hist_2027: Counter[int] = Counter()
    band_2027: Counter[str] = Counter()
    uu_flags: Counter[str] = Counter()
    clash_flags: Counter[str] = Counter()
    comp_sums = {"can": 0, "chi": 0, "nap_am": 0}
    comp_abs_sums = {"can": 0, "chi": 0, "nap_am": 0}
    comp_nonzero = {"can": 0, "chi": 0, "nap_am": 0}
    y27 = jiazi_info(t27_idx)

    # Đếm bất đối xứng score_host(h, g) vs score_host(g, h) trên 1.770 cặp h < g
    asym_pairs = 0
    asym_diff_1 = 0
    asym_diff_other = 0
    asym_nap_am_only = 0

    for i, hy in enumerate(base_years):
        h = info_by_year[hy]
        h_uu = 0
        h_nc = 0
        h_kh = 0
        h_tb = 0
        h_cl = 0
        h_scores: list[int] = []
        top_guest: tuple[int, str] | None = None
        for j, gy in enumerate(base_years):
            g = info_by_year[gy]
            res = evaluate_xong_dat_pair(hy, gy, target_year=TARGET_2027)
            assert res["total_score"] == pair_score[(h["index"], g["index"])] + pair_score[(t27_idx, g["index"])]
            assert res["has_clash"] == (pair_clash[(h["index"], g["index"])] or pair_clash[(t27_idx, g["index"])])
            tot = res["total_score"]
            score_hist_2027[tot] += 1
            band_2027[res["band"]] += 1
            h_scores.append(tot)
            if not res["has_clash"]:
                h_nc += 1
                if top_guest is None or tot > top_guest[0]:
                    top_guest = (tot, g["can_chi"])
                if res["band"] == "uu_tien_cao":
                    h_uu += 1
                    # Kiểm toán các cờ chưa chấm ở bản đầu ngay trong nhóm 548 cặp ưu tiên cao
                    if frozenset({h["branch"], g["branch"]}) in LUC_HAI:
                        uu_flags["luc_hai_chu"] += 1
                    if frozenset({y27["branch"], g["branch"]}) in LUC_HAI:
                        uu_flags["luc_hai_nam"] += 1
                    if g["branch"] in _SUU_MUI_TUAT and g["branch"] != "Mùi":
                        uu_flags["khach_suu_hoac_tuat"] += 1
                    if g["branch"] == "Tuất":
                        uu_flags["khach_tuat_hinh_mui"] += 1
                    if h["branch"] == "Sửu" and g["branch"] == "Tuất":
                        uu_flags["tam_hinh_du_3_suu_mui_tuat"] += 1
                    if h["branch"] == "Tuất" and g["branch"] == "Sửu":
                        uu_flags["tam_hinh_du_3_suu_mui_tuat"] += 1
                    if g["branch"] == "Mùi":
                        uu_flags["khach_pham_truc_thai_tue_mui"] += 1
                    if h["stem"] == g["stem"] and h["branch"] == g["branch"]:
                        uu_flags["trung_can_chi_chu"] += 1
                    if y27["stem"] == g["stem"] and y27["branch"] == g["branch"]:
                        uu_flags["trung_can_chi_nam"] += 1
                    if g["stem"] in ("Đinh", "Quý") and _is_tkdx(h, g):
                        uu_flags["tkdx_chu_khi_can_dinh_quy"] += 1
                    if _is_tkdx(h, g):
                        uu_flags["tkdx_chu_bat_ky"] += 1
                    if _is_tkdx(y27, g):
                        uu_flags["tkdx_nam_bat_ky"] += 1
                    if res["score_host"] <= 0:
                        uu_flags["chu_khong_duong_nhung_nam_keo_len"] += 1
                    if res["score_year"] <= 0:
                        uu_flags["nam_khong_duong_nhung_chu_keo_len"] += 1
                elif res["band"] == "kha_hoa":
                    h_kh += 1
                else:
                    h_tb += 1
            else:
                h_cl += 1
                if frozenset({h["branch"], g["branch"]}) in LUC_XUNG and frozenset({y27["branch"], g["branch"]}) in LUC_XUNG:
                    clash_flags["xung_kep_ca_chu_va_nam"] += 1
                elif frozenset({h["branch"], g["branch"]}) in LUC_XUNG:
                    clash_flags["chi_xung_chu"] += 1
                else:
                    clash_flags["chi_xung_nam_suu"] += 1
                if _is_tkdx(h, g) or _is_tkdx(y27, g):
                    clash_flags["tkdx_chu_hoac_nam"] += 1

            sc_h, sch_h, sna_h = _component_scores(h, g)
            sc_y, sch_y, sna_y = _component_scores(y27, g)
            for k, v in (("can", sc_h + sc_y), ("chi", sch_h + sch_y), ("nap_am", sna_h + sna_y)):
                comp_sums[k] += v
                comp_abs_sums[k] += abs(v)
                if v != 0:
                    comp_nonzero[k] += 1

            if i < j:
                shg = pair_score[(h["index"], g["index"])]
                sgh = pair_score[(g["index"], h["index"])]
                if shg != sgh:
                    asym_pairs += 1
                    diff = abs(shg - sgh)
                    if diff == 1:
                        asym_diff_1 += 1
                    else:
                        asym_diff_other += 1
                    if sc_h == _component_scores(g, h)[0] and sch_h == _component_scores(g, h)[1]:
                        asym_nap_am_only += 1

        host_stats.append(
            {
                "host_year_ref": hy,
                "can_chi": h["can_chi"],
                "branch": h["branch"],
                "element": h["element"],
                "no_clash": h_nc,
                "uu_tien_cao": h_uu,
                "kha_hoa": h_kh,
                "trung_binh": h_tb,
                "nen_tranh_xung": h_cl,
                "max_score_no_clash": top_guest[0] if top_guest else None,
                "sample_top_guest": top_guest[1] if top_guest else None,
                "mean_score_all_60": round(sum(h_scores) / 60.0, 3),
            }
        )

    # Xếp hạng chủ nhà theo số khách uu_tien_cao
    by_uu_asc = sorted(host_stats, key=lambda x: (x["uu_tien_cao"], x["no_clash"], x["can_chi"]))
    by_uu_desc = sorted(host_stats, key=lambda x: (-x["uu_tien_cao"], -x["no_clash"], x["can_chi"]))
    host_by_branch: dict[str, dict[str, Any]] = {}
    for br in ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"):
        rows = [r for r in host_stats if r["branch"] == br]
        host_by_branch[br] = {
            "hosts": len(rows),
            "no_clash_per_host": sorted(set(r["no_clash"] for r in rows)),
            "uu_tien_min": min(r["uu_tien_cao"] for r in rows),
            "uu_tien_max": max(r["uu_tien_cao"] for r in rows),
            "uu_tien_mean": round(sum(r["uu_tien_cao"] for r in rows) / len(rows), 2),
        }

    # Tổng hợp đóng góp 3 thành phần trên 3.600 cặp năm 2027
    abs_total = sum(comp_abs_sums.values())
    component_breakdown = {
        k: {
            "sum": comp_sums[k],
            "mean": round(comp_sums[k] / 3600.0, 4),
            "abs_sum": comp_abs_sums[k],
            "abs_share_pct": round(100.0 * comp_abs_sums[k] / abs_total, 2),
            "nonzero_pairs": comp_nonzero[k],
            "nonzero_pct": round(100.0 * comp_nonzero[k] / 3600.0, 2),
        }
        for k in ("chi", "nap_am", "can")
    }

    # Phân phối khách năm 2027: đếm theo 60 tuổi khách có bao nhiêu chủ nhà đạt uu_tien_cao
    guest_counts: Counter[str] = Counter()
    for gy in base_years:
        g = info_by_year[gy]
        cnt = sum(
            1
            for hy in base_years
            if evaluate_xong_dat_pair(hy, gy, target_year=TARGET_2027)["band"] == "uu_tien_cao"
        )
        guest_counts[g["can_chi"]] = cnt
    top_guests_2027 = guest_counts.most_common(10)
    zero_uu_guests_2027 = sorted(k for k, v in guest_counts.items() if v == 0)

    return {
        "campaign": "dot182_xong_dat_216k",
        "license_scope": "PUBLIC-DOMAIN",
        "target_year": TARGET_2027,
        "target_can_chi": y27["can_chi"],
        "universe_60x60x60": {
            "total_triples": 216000,
            "unique_no_clash_per_year": sorted(set(nc_vals)),
            "total_no_clash": sum(per_year_no_clash.values()),
            "total_no_clash_pct": round(100.0 * sum(per_year_no_clash.values()) / 216000.0, 2),
            "total_uu_tien_cao": sum(per_year_uu_tien.values()),
            "total_uu_tien_cao_pct": round(100.0 * sum(per_year_uu_tien.values()) / 216000.0, 2),
            "total_kha_hoa": sum(per_year_kha_hoa.values()),
            "total_kha_hoa_pct": round(100.0 * sum(per_year_kha_hoa.values()) / 216000.0, 2),
            "total_trung_binh": sum(per_year_tb.values()),
            "total_trung_binh_pct": round(100.0 * sum(per_year_tb.values()) / 216000.0, 2),
            "total_clash": sum(per_year_clash.values()),
            "total_clash_pct": round(100.0 * sum(per_year_clash.values()) / 216000.0, 2),
            "uu_tien_per_year_min": uu_vals[0],
            "uu_tien_per_year_max": uu_vals[-1],
            "uu_tien_per_year_dist": uu_dist,
            "min_uu_tien_year_example": {
                "year": min_uu_year[0],
                "can_chi": jiazi_info(year_to_jiazi_index(min_uu_year[0]))["can_chi"],
                "element": jiazi_info(year_to_jiazi_index(min_uu_year[0]))["element"],
                "count": min_uu_year[1],
            },
            "max_uu_tien_year_example": {
                "year": max_uu_year[0],
                "can_chi": jiazi_info(year_to_jiazi_index(max_uu_year[0]))["can_chi"],
                "element": jiazi_info(year_to_jiazi_index(max_uu_year[0]))["element"],
                "count": max_uu_year[1],
            },
            "score_min": min(score_hist_216k),
            "score_max": max(score_hist_216k),
            "by_year_element": element_summary,
        },
        "year_2027_dinh_mui": {
            "total_pairs": 3600,
            "band_counts": dict(sorted(band_2027.items())),
            "score_min": min(score_hist_2027),
            "score_max": max(score_hist_2027),
            "score_histogram": {str(k): v for k, v in sorted(score_hist_2027.items())},
            "component_breakdown": component_breakdown,
            "clash_decomposition": dict(sorted(clash_flags.items())),
            "uu_tien_cao_hidden_flags": dict(sorted(uu_flags.items())),
            "symmetry_host_guest_1770_unordered_pairs": {
                "unordered_pairs": 1770,
                "asymmetric_pairs": asym_pairs,
                "asymmetric_pct": round(100.0 * asym_pairs / 1770.0, 2),
                "diff_eq_1": asym_diff_1,
                "diff_gt_1": asym_diff_other,
                "pure_nap_am_direction_reason": asym_nap_am_only,
            },
            "host_by_branch": host_by_branch,
            "hardest_5_hosts": by_uu_asc[:5],
            "easiest_5_hosts": by_uu_desc[:5],
            "top_10_guests_by_host_coverage": [
                {"can_chi": k, "hosts_uu_tien_cao": v, "pct_of_60": round(100.0 * v / 60.0, 2)}
                for k, v in top_guests_2027
            ],
            "zero_uu_tien_guests_count": len(zero_uu_guests_2027),
            "zero_uu_tien_guests_sample": zero_uu_guests_2027,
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
    data = run_all(write=args.write)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
