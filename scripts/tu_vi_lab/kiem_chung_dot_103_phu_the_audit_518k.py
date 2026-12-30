"""Kiểm toán toàn bộ hệ Phu Thê (nen.py + trong_cung.py + lien_cung.py + toan_canh.py).

- Phần A (chứng minh tuyệt đối trên 518.400 lá số, sai số lấy mẫu = 0):
  1. Lỗi thiếu khóa "Kỵ" trong nen.py:182 (_detect_hoa_ki): trước vá = 0, sau vá = 35.424.
  2. 5 luật v4 (Q14, Q15, Q21, Q23, Q24) có tỷ lệ 0/518.400 do điều kiện bất khả toán học.
  3. Lệch kho sao ở Q26 ("Bạch Hổ" nằm trong thai_tue_belt, "Phi Xà" không tồn tại).
- Phần B (quét sống 17.280 lá phân tầng qua quy_luat_phu_the()):
  1. Phân bố panorama_hon_nhan.overall (đo độ lệch HUNG THẮNG / CÁT THẮNG).
  2. Tỷ lệ kích hoạt thực tế của toàn bộ luật v2 (boolean), v3 (34 luật), v4 (13 luật).
"""

from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path

from engine.tu_vi.an_sao import (
    cast_la_so,
    cuc_so,
    cung_menh_index,
    place_14_chinh_tinh,
    tu_hoa_assignments,
    tu_vi_position,
)
from engine.tu_vi.phu_the import chiem_phu_the, quy_luat_phu_the
from engine.tu_vi.sao_q3 import BRANCHES, STEMS

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-103-phu-the-audit-518k.json"
SEVERE_KY_STARS = {"Vũ Khúc", "Thái Dương", "Liêm Trinh"}


def _check_v4_impossibilities() -> dict:
    """Chứng minh đại số trên cả 12 vị trí Tử Vi và đối chiếu lệch cung."""
    lt_pq_offsets = sorted(
        {
            (place_14_chinh_tinh(tv)["Liêm Trinh"] - place_14_chinh_tinh(tv)["Phá Quân"]) % 12
            for tv in range(12)
        }
    )
    # Kiểm chứng chênh lệch địa chi cung cố định theo Mệnh:
    # Huynh Đệ = -1, Phu Thê = -2, Tử Tức = -3, Quan Lộc = +4, Phụ Mẫu = +1
    sample_ls = cast_la_so(
        lunar_month=4, lunar_day=15, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam"
    )
    mi = sample_ls["menh_index"]
    pal_delta = {
        p["name"]: (p["branch_index"] - mi) % 12
        for p in sample_ls["palaces"]
        if p["name"] in ("Mệnh", "Huynh Đệ", "Phu Thê", "Tử Tức", "Quan Lộc", "Phụ Mẫu")
    }
    hd_minus_pt = (pal_delta["Huynh Đệ"] - pal_delta["Phu Thê"]) % 12

    # Kiểm chứng vị trí sao Q26 & đào hoa trên lá mẫu
    belt_hits = {}
    for s in ("Bạch Hổ", "Phi Xà", "Hàm Trì", "Đại Hao", "Đại Hao đào hoa"):
        belt_hits[s] = [k for k, v in sample_ls.items() if isinstance(v, dict) and s in v]

    return {
        "palace_deltas_from_menh": pal_delta,
        "liem_trinh_minus_pha_quan_mod12": lt_pq_offsets,
        "huynh_de_minus_phu_the_mod12": hd_minus_pt,
        "q23_parity_impossible": hd_minus_pt not in lt_pq_offsets,
        "single_occupancy_impossible_rules": {
            "Q14_vu_khuc_ki_sn_phu": "Vũ Khúc đồng thời ở Quan Lộc (+4) và Phu Thê (-2)",
            "Q15_tham_lang_loc_cung_sang_lap": "Tham Lang đồng thời ở Quan Lộc (+4) và Phu Thê (-2)",
            "Q21_tham_lang_dao_hoa_tu_tuc": "Tham Lang đồng thời ở Tử Tức (-3) và Phu Thê (-2)",
            "Q24_cu_mon_phu_mau_phu_the": "Cự Môn đồng thời ở Phụ Mẫu (+1) và Phu Thê (-2) (docstring ghi HOẶC nhưng mã dùng and)",
        },
        "star_belt_locations": belt_hits,
    }


def _sweep_hoa_ki_518k() -> dict:
    """Quét trọn 518.400 lá để đo lỗi nen.py:182 (_detect_hoa_ki thiếu khóa 'Kỵ')."""
    chinh_by_tv = [place_14_chinh_tinh(tv) for tv in range(12)]
    hk_by_stem = {st: tu_hoa_assignments(st).get("Kỵ") for st in STEMS}

    # Đối chiếu chéo công thức với cast_la_so() + chiem_phu_the() trên 120 lá đa dạng
    cross_mismatches = 0
    for i in range(120):
        m = (i % 12) + 1
        d = (i % 30) + 1
        h1 = (i % 12) + 1
        st = STEMS[i % 10]
        br = BRANCHES[(i % 10) % 2 + 2 * ((i // 10) % 6)]
        g = "nam" if i % 2 == 0 else "nữ"
        ls = cast_la_so(
            lunar_month=m, lunar_day=d, hour_branch=BRANCHES[h1 - 1], year_stem=st, year_branch=br, gender=g
        )
        mi = cung_menh_index(m, h1)
        pt_idx = (mi - 2) % 12
        # Trước vá: luôn trả [] với đầu ra thật của cast_la_so()
        if chiem_phu_the(ls, gender=g)["hoa_ki_trong_cung"] != []:
            cross_mismatches += 1
        # Nếu bổ sung khóa "Hóa Kỵ" tương đương "Kỵ", phải khớp công thức nhanh
        hk_star = hk_by_stem[st]
        expected = [hk_star] if hk_star and chinh_by_tv[tu_vi_position(cuc_so(st, BRANCHES[mi]), d)].get(hk_star) == pt_idx else []
        ls_patched = {**ls, "tu_hoa": {**ls["tu_hoa"], "Hóa Kỵ": hk_star}}
        if chiem_phu_the(ls_patched, gender=g)["hoa_ki_trong_cung"] != expected:
            cross_mismatches += 1

    total = hits_after = hits_severe = hits_mild = 0
    by_star: Counter[str] = Counter()
    by_stem: Counter[str] = Counter()
    q14 = q15 = q21 = q23 = q24 = 0

    for m in range(1, 13):
        for h1 in range(1, 13):
            mi = cung_menh_index(m, h1)
            pt_idx = (mi - 2) % 12
            hd_idx = (mi - 1) % 12
            tt_idx = (mi - 3) % 12
            sn_idx = (mi + 4) % 12
            pm_idx = (mi + 1) % 12
            for st in STEMS:
                hk_star = hk_by_stem[st]
                cuc_val = cuc_so(st, BRANCHES[mi])
                for d in range(1, 31):
                    chinh = chinh_by_tv[tu_vi_position(cuc_val, d)]
                    n_charts = 12
                    total += n_charts
                    if hk_star and chinh.get(hk_star) == pt_idx:
                        hits_after += n_charts
                        by_star[hk_star] += n_charts
                        by_stem[st] += n_charts
                        if hk_star in SEVERE_KY_STARS:
                            hits_severe += n_charts
                        else:
                            hits_mild += n_charts
                    if chinh["Vũ Khúc"] == sn_idx and chinh["Vũ Khúc"] == pt_idx:
                        q14 += n_charts
                    if chinh["Tham Lang"] == sn_idx and chinh["Tham Lang"] == pt_idx:
                        q15 += n_charts
                    if chinh["Tham Lang"] == tt_idx and chinh["Tham Lang"] == pt_idx:
                        q21 += n_charts
                    if chinh["Liêm Trinh"] == hd_idx and chinh["Phá Quân"] == pt_idx:
                        q23 += n_charts
                    if chinh["Cự Môn"] == pm_idx and chinh["Cự Môn"] == pt_idx:
                        q24 += n_charts

    return {
        "total_charts": total,
        "cross_check_120_mismatches": cross_mismatches,
        "before_hits": 0,
        "before_pct": 0.0,
        "after_hits": hits_after,
        "after_pct": round(hits_after / total * 100, 4),
        "severe_hits": hits_severe,
        "severe_pct": round(hits_severe / total * 100, 4),
        "mild_hits": hits_mild,
        "mild_pct": round(hits_mild / total * 100, 4),
        "by_star": dict(sorted(by_star.items(), key=lambda x: (-x[1], x[0]))),
        "by_stem": dict(by_stem),
        "ky_tan_note": "Kỷ -> Văn Khúc, Tân -> Văn Xương là phụ tinh (không phải chính tinh), nên theo thiết kế _detect_hoa_ki() chỉ xét chính tinh.",
        "v4_zero_proof_518k": {"Q14": q14, "Q15": q15, "Q21": q21, "Q23": q23, "Q24": q24},
    }


def _sweep_live_17280() -> dict:
    """Quét sống 17.280 lá phân tầng (12 tháng × 12 giờ × 60 Hoa Giáp × 2 giới)."""
    overall_dist: Counter[str] = Counter()
    hits: Counter[str] = Counter()
    seen: Counter[str] = Counter()
    cat_sum = hung_sum = net_sum = 0
    n = 0

    for m in range(1, 13):
        for h_idx in range(12):
            h = BRANCHES[h_idx]
            for hg in range(60):
                d = ((m * 7 + h_idx * 11 + hg * 13) % 30) + 1
                st = STEMS[hg % 10]
                br = BRANCHES[hg % 12]
                for g in ("nam", "nữ"):
                    ls = cast_la_so(
                        lunar_month=m, lunar_day=d, hour_branch=h, year_stem=st, year_branch=br, gender=g
                    )
                    r = quy_luat_phu_the(ls)
                    n += 1
                    p = r["panorama_hon_nhan"]
                    overall_dist[p["overall"]] += 1
                    cat_sum += p["score_cat"]
                    hung_sum += p["score_hung"]
                    net_sum += p["net"]
                    for sec in ("quy_luat_v2", "quy_luat_v3", "quy_luat_v4"):
                        for k, v in r[sec].items():
                            if isinstance(v, dict) and "detected" in v:
                                key = f"{sec}.{k}"
                                seen[key] += 1
                                if v.get("detected"):
                                    hits[key] += 1

    rule_rates = {}
    for k in sorted(seen):
        rule_rates[k] = {
            "count": hits[k],
            "pct": round(hits[k] / n * 100, 4),
        }

    hung_cnt = overall_dist["HUNG THẮNG"]
    cat_cnt = overall_dist["CÁT THẮNG"]
    return {
        "sample_size": n,
        "sampling_design": "12 tháng × 12 giờ × 60 Hoa Giáp × 2 giới; ngày âm luân phiên ((m*7+h*11+hg*13)%30)+1 phủ đều 30 ngày",
        "panorama_overall": {
            k: {"count": overall_dist[k], "pct": round(overall_dist[k] / n * 100, 4)}
            for k in ("HUNG THẮNG", "TRUNG HÒA", "CÁT THẮNG")
        },
        "hung_to_cat_ratio": round(hung_cnt / cat_cnt, 2) if cat_cnt else None,
        "mean_score_cat": round(cat_sum / n, 4),
        "mean_score_hung": round(hung_sum / n, 4),
        "mean_net": round(net_sum / n, 4),
        "boolean_rule_count": len(rule_rates),
        "zero_hit_rules": [k for k, v in rule_rates.items() if v["count"] == 0],
        "high_hit_rules_ge_30pct": [k for k, v in rule_rates.items() if v["pct"] >= 30.0],
        "rule_rates": rule_rates,
    }


def run_sweep() -> dict:
    t0 = time.perf_counter()
    algebra = _check_v4_impossibilities()
    hoa_ki = _sweep_hoa_ki_518k()
    live = _sweep_live_17280()
    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "elapsed_sec": elapsed,
        "algebra_checks": algebra,
        "hoa_ki_nen_182_518k": hoa_ki,
        "live_quy_luat_17280": live,
    }


def main() -> None:
    res = run_sweep()
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    hk = res["hoa_ki_nen_182_518k"]
    lv = res["live_quy_luat_17280"]
    print(f"Saved {OUT_JSON} in {res['elapsed_sec']}s")
    print(f"nen.py:182: before={hk['before_hits']} -> after={hk['after_hits']} ({hk['after_pct']}%), mismatch={hk['cross_check_120_mismatches']}")
    print(f"v4 zeros (518.4k): {hk['v4_zero_proof_518k']}")
    print(f"panorama (17.280): {lv['panorama_overall']} ratio={lv['hung_to_cat_ratio']}x")
    print(f"high >=30%: {lv['high_hit_rules_ge_30pct']}")
    print(f"zero_hit: {lv['zero_hit_rules']}")


if __name__ == "__main__":
    main()
