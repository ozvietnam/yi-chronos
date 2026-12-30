#!/usr/bin/env python3
"""Đợt 75 — Kiểm chứng vét cạn `518.400` lá *Chiếu Đởm Kinh* (`18` Phi Tinh / `19` sao an), bảng `10` cung (`203` câu) & `36` hình mẫu *Thiên Quan*.

Đo chính xác (không LLM, không dữ liệu đời tư, không đường dẫn cá nhân):
1. Đối chiếu danh sách `19` sao trong `cast_chieu_dom_kinh()` với `18` Phi Tinh trong `chieu_dom_kinh_18_phi_tinh.json` (`Loan == Hồng`, `Không` là sao thứ 19 ngoài luật khớp cực).
2. Vét cạn `17.280` bộ `(can chi × tháng × giờ × giới)` × `30` ngày = `518.400` lá qua `cast_chieu_dom_kinh()`:
   - Phân bố đều của `19` sao + `Mệnh` qua `12` cung.
   - Các bất biến khóa cứng theo `mod 12` (cặp sao nhóm A, nhóm B, `Hình–Diêu`, `Hình–Trượng`, và đếm số lá va chạm `Khốc`).
   - Tỉ lệ khớp cực (`Dương/Dương` hoặc `Âm/Âm`), tỉ lệ rơi vào `an_position_mieu`, và phân bố số sao khớp cực (`0..18`) trên mỗi lá.
   - Tỉ lệ đảo chiều Đại Hạn (`STEM_POLARITY_CDK` so với chuẩn chính thống) = `100%`.
3. Kiểm toán vệ sinh cấu trúc `chieu_dom_kinh_12cung_x_18sao.json` (`10` cung / `203` câu: thiếu `Mệnh`, `Tài Bạch`, `Phụ Mẫu`, `line_id` lặp tiền tố `rNNN-rNNN-`, trùng `line_id`, trùng `hv`, khoảng trang) và `thien_quan_36_archetypes.json` (`36 = 12 × 3`).
4. Đối chứng chéo `300` lá ngẫu nhiên hạt giống `20261231` với bất biến `mod 12`.
"""
from __future__ import annotations

import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.chieu_dom_kinh_an_sao import (
    BRANCHES,
    GROUP_A_STARS,
    GROUP_B_STARS,
    LUC_HOP,
    STEM_POLARITY_CDK,
    cast_chieu_dom_kinh,
)

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-75-cdk-18sao-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
MAINSTREAM_STEM_POLARITY = {st: ("dương" if i % 2 == 0 else "âm") for i, st in enumerate(STEMS)}
BR_IDX = {b: i for i, b in enumerate(BRANCHES)}
DUP_PREFIX_RE = re.compile(r"^(r\d+)-\1-")
PAGE_REF_RE = re.compile(r"p(\d+)")


def main() -> int:
    t0 = time.time()
    phi_data = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_18_phi_tinh.json").read_text(encoding="utf-8"))
    c12_data = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json").read_text(encoding="utf-8"))
    tq_data = json.loads((ROOT / "data/tu_vi/thien_quan_36_archetypes.json").read_text(encoding="utf-8"))

    duong_palaces = set(phi_data["duong_palaces"])
    am_palaces = set(phi_data["am_palaces"])
    assert len(duong_palaces) == 6 and len(am_palaces) == 6 and not (duong_palaces & am_palaces)

    # Canonical 18 Phi Tinh mapping (engine short name -> JSON metadata)
    phi_meta: dict[str, dict] = {}
    for item in phi_data["phi_tinh_9_duong"] + phi_data["phi_tinh_9_am"]:
        name_vi = item["name_vi"]
        engine_key = "Loan" if name_vi == "Hồng" else name_vi
        phi_meta[engine_key] = {
            "id": item["id"],
            "name_vi": name_vi,
            "engine_key": engine_key,
            "polarity": item["polarity"],
            "ngu_hanh": item["ngu_hanh"],
            "mieu_palaces": set(item.get("an_position_mieu") or []),
            "has_mieu_list": "an_position_mieu" in item,
        }
    assert len(phi_meta) == 18

    sample_chart = cast_chieu_dom_kinh("Giáp", "Tý", 1, "Tý", "nam")
    engine_stars = list(sample_chart["stars"].keys())
    extra_in_engine = sorted(set(engine_stars) - set(phi_meta.keys()))
    missing_in_engine = sorted(set(phi_meta.keys()) - set(engine_stars))

    # Exhaustive sweep: 17,280 unique CDK combinations x 30 lunar days = 518,400 charts
    star_branch_cnt = {s: Counter() for s in engine_stars}
    menh_branch_cnt = Counter()
    polarity_match_cnt = Counter()
    mieu_cnt = Counter()
    match_or_mieu_cnt = Counter()
    per_chart_pol_hist = Counter()
    per_chart_group_a_hist = Counter()
    per_chart_group_b_hist = Counter()
    per_chart_duong_pol_hist = Counter()
    per_chart_am_pol_hist = Counter()
    pair_locked_diffs: dict[str, set[int]] = {}
    sum_hinh_truong: set[int] = set()
    khoc_hits_tu = 0
    khoc_hits_menh = 0
    dai_han_flips = 0
    unique_charts = 0

    group_a_no_khong = [s for s in GROUP_A_STARS if s != "Không"]
    duong_keys = [k for k, m in phi_meta.items() if m["polarity"] == "dương"]
    am_keys = [k for k, m in phi_meta.items() if m["polarity"] == "âm"]

    # Track consecutive algebraic locks
    tracked_pairs = (
        [(GROUP_A_STARS[i], GROUP_A_STARS[i + 1]) for i in range(len(GROUP_A_STARS) - 1)]
        + [(GROUP_B_STARS[i], GROUP_B_STARS[i + 1]) for i in range(len(GROUP_B_STARS) - 1)]
        + [("Hình", "Diêu")]
    )
    for a, b in tracked_pairs:
        pair_locked_diffs[f"{b}-{a}"] = set()

    # Exact cross-check: test algebraic mod-12 formulas on 300 random charts
    rng = random.Random(20261231)
    xcheck_mismatches = 0
    for _ in range(300):
        cc = rng.randrange(60)
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        m_num = rng.randint(1, 12)
        hb = BRANCHES[rng.randrange(12)]
        g_vi = rng.choice(["nam", "nữ"])
        ch = cast_chieu_dom_kinh(st, yb, m_num, hb, g_vi)
        y_i = BR_IDX[yb]
        h_i = BR_IDX[hb]
        tu_exp = (BR_IDX["Mùi"] + y_i) % 12
        tr_exp = (BR_IDX["Tý"] - (m_num - 1)) % 12
        hinh_exp = (BR_IDX["Dậu"] + (m_num - 1)) % 12
        dieu_exp = (BR_IDX["Sửu"] + (m_num - 1)) % 12
        menh_exp = (tr_exp + h_i) % 12
        if (
            BR_IDX[ch["stars"]["Tử"]] != tu_exp
            or BR_IDX[ch["stars"]["Trượng"]] != tr_exp
            or BR_IDX[ch["stars"]["Hình"]] != hinh_exp
            or BR_IDX[ch["stars"]["Diêu"]] != dieu_exp
            or ch["stars"]["Khốc"] != LUC_HOP[yb]
            or BR_IDX[ch["menh_branch"]] != menh_exp
        ):
            xcheck_mismatches += 1
    assert xcheck_mismatches == 0, f"Formula cross-check failed: {xcheck_mismatches}/300"

    # Full sweep over 17,280 combinations
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        cdk_pol = STEM_POLARITY_CDK[st]
        ms_pol = MAINSTREAM_STEM_POLARITY[st]
        for m_num in range(1, 13):
            for hb in BRANCHES:
                for g_vi in ("nam", "nữ"):
                    unique_charts += 1
                    ch = cast_chieu_dom_kinh(st, yb, m_num, hb, g_vi)
                    stars = ch["stars"]
                    menh_b = ch["menh_branch"]
                    menh_branch_cnt[menh_b] += 30

                    cdk_thuan = (cdk_pol == "dương" and g_vi == "nam") or (cdk_pol == "âm" and g_vi == "nữ")
                    ms_thuan = (ms_pol == "dương" and g_vi == "nam") or (ms_pol == "âm" and g_vi == "nữ")
                    if cdk_thuan != ms_thuan:
                        dai_han_flips += 30

                    # Verify actual cycle direction matches cdk_thuan
                    c0_i = BR_IDX[ch["dai_han_cycles"][0]["branch"]]
                    c1_i = BR_IDX[ch["dai_han_cycles"][1]["branch"]]
                    assert (c1_i - c0_i) % 12 == (1 if cdk_thuan else 11)

                    for s, br in stars.items():
                        star_branch_cnt[s][br] += 30

                    for a, b in tracked_pairs:
                        pair_locked_diffs[f"{b}-{a}"].add((BR_IDX[stars[b]] - BR_IDX[stars[a]]) % 12)
                    sum_hinh_truong.add((BR_IDX[stars["Hình"]] + BR_IDX[stars["Trượng"]]) % 12)
                    if stars["Khốc"] == stars["Tử"]:
                        khoc_hits_tu += 30
                    if stars["Khốc"] == menh_b:
                        khoc_hits_menh += 30

                    matched_all = 0
                    matched_d = 0
                    matched_a = 0
                    matched_ga = 0
                    matched_gb = 0
                    for s, meta in phi_meta.items():
                        br = stars[s]
                        same_pol = (br in duong_palaces) if meta["polarity"] == "dương" else (br in am_palaces)
                        in_mieu = br in meta["mieu_palaces"]
                        if same_pol:
                            polarity_match_cnt[s] += 30
                            matched_all += 1
                            if meta["polarity"] == "dương":
                                matched_d += 1
                            else:
                                matched_a += 1
                            if s in group_a_no_khong:
                                matched_ga += 1
                            elif s in GROUP_B_STARS:
                                matched_gb += 1
                        if in_mieu:
                            mieu_cnt[s] += 30
                        if same_pol or in_mieu:
                            match_or_mieu_cnt[s] += 30
                    per_chart_pol_hist[matched_all] += 30
                    per_chart_duong_pol_hist[matched_d] += 30
                    per_chart_am_pol_hist[matched_a] += 30
                    per_chart_group_a_hist[matched_ga] += 30
                    per_chart_group_b_hist[matched_gb] += 30

    total_charts = unique_charts * 30
    assert total_charts == 518400

    # Check uniformity of all 19 stars + menh
    non_uniform_stars = [
        s for s in engine_stars
        if len(star_branch_cnt[s]) != 12 or set(star_branch_cnt[s].values()) != {43200}
    ]
    menh_uniform = (len(menh_branch_cnt) == 12 and set(menh_branch_cnt.values()) == {43200})

    # Polarity & an_position_mieu summary
    phi_summary = []
    for s in sorted(phi_meta.keys()):
        meta = phi_meta[s]
        pol_n = polarity_match_cnt[s]
        mieu_n = mieu_cnt[s]
        union_n = match_or_mieu_cnt[s]
        phi_summary.append({
            "engine_key": s,
            "id": meta["id"],
            "name_vi": meta["name_vi"],
            "polarity": meta["polarity"],
            "ngu_hanh": meta["ngu_hanh"],
            "has_mieu_list": meta["has_mieu_list"],
            "mieu_palace_count": len(meta["mieu_palaces"]),
            "polarity_match_count": pol_n,
            "polarity_match_pct": round(pol_n * 100.0 / total_charts, 4),
            "mieu_hit_count": mieu_n,
            "mieu_hit_pct": round(mieu_n * 100.0 / total_charts, 4),
            "match_or_mieu_count": union_n,
            "match_or_mieu_pct": round(union_n * 100.0 / total_charts, 4),
        })

    # Audit chieu_dom_kinh_12cung_x_18sao.json
    cung_rules = c12_data["cung_rules"]
    cung_counts = {}
    all_pages = []
    dup_prefix_count = 0
    dup_prefix_examples = []
    global_line_ids = Counter()
    per_palace_dup_line_ids = {}
    global_hv = Counter()
    empty_hv = 0
    empty_lg = 0
    total_rules = 0
    for palace, obj in cung_rules.items():
        rules = obj["rules"]
        cung_counts[palace] = len(rules)
        total_rules += len(rules)
        local_lids = Counter()
        for r in rules:
            p = r.get("page")
            if isinstance(p, int):
                all_pages.append(p)
            lid = str(r.get("line_id") or "")
            local_lids[lid] += 1
            global_line_ids[f"{palace}:p{p}:{lid}"] += 1
            if DUP_PREFIX_RE.match(lid):
                dup_prefix_count += 1
                if len(dup_prefix_examples) < 5:
                    dup_prefix_examples.append({"palace": palace, "page": p, "line_id": lid})
            hv = str(r.get("hv") or "").strip()
            lg = str(r.get("lg") or "").strip()
            if not hv:
                empty_hv += 1
            else:
                global_hv[hv] += 1
            if not lg:
                empty_lg += 1
        dups_here = sum(v - 1 for v in local_lids.values() if v > 1)
        if dups_here:
            per_palace_dup_line_ids[palace] = dups_here

    std_12_palaces = [
        "Mệnh", "Huynh Đệ", "Phu Thê", "Tử Tức", "Tài Bạch", "Tật Ách",
        "Thiên Di", "Nô Bộc", "Quan Lộc", "Điền Trạch", "Phúc Đức", "Phụ Mẫu",
    ]
    missing_std = [p for p in std_12_palaces if p not in cung_rules]
    extra_palaces = [p for p in cung_rules if p not in std_12_palaces]
    dup_hv_total = sum(v - 1 for v in global_hv.values() if v > 1)
    dup_full_key_total = sum(v - 1 for v in global_line_ids.values() if v > 1)

    # Audit thien_quan_36_archetypes.json
    archs = tq_data["archetypes"]
    pair_keys = [(a["hour"], a["khac"]) for a in archs]
    tq_pages = []
    for a in archs:
        m = PAGE_REF_RE.search(str(a.get("source_ref") or ""))
        if m:
            tq_pages.append(int(m.group(1)))
    khac_pm_cnt = Counter(a.get("khac_phu_mau") or "" for a in archs)
    empty_summary = sum(1 for a in archs if not str(a.get("summary_vi") or "").strip())

    # Polarity distribution stats
    mean_pol = sum(k * v for k, v in per_chart_pol_hist.items()) / total_charts
    report = {
        "dot": 75,
        "total_charts": total_charts,
        "unique_cdk_charts": unique_charts,
        "cross_check": {"random_charts": 300, "mismatches": xcheck_mismatches},
        "star_inventory": {
            "engine_star_count": len(engine_stars),
            "canonical_phi_tinh_count": len(phi_meta),
            "extra_in_engine": extra_in_engine,
            "missing_in_engine": missing_in_engine,
            "loan_equals_hong_reconciled": True,
            "duong_count": len(duong_keys),
            "am_count": len(am_keys),
            "stars_missing_mieu_list": [x["id"] for x in phi_summary if not x["has_mieu_list"]],
        },
        "uniformity": {
            "non_uniform_stars": non_uniform_stars,
            "menh_uniform_43200_each": menh_uniform,
        },
        "algebraic_locks_mod12": {
            "pair_diffs": {k: sorted(v) for k, v in pair_locked_diffs.items()},
            "sum_hinh_plus_truong_mod12": sorted(sum_hinh_truong),
            "khoc_equals_tu_count": khoc_hits_tu,
            "khoc_equals_tu_pct": round(khoc_hits_tu * 100.0 / total_charts, 4),
            "khoc_equals_menh_count": khoc_hits_menh,
            "khoc_equals_menh_pct": round(khoc_hits_menh * 100.0 / total_charts, 4),
            "dai_han_direction_flipped_vs_mainstream_count": dai_han_flips,
            "dai_han_direction_flipped_vs_mainstream_pct": round(dai_han_flips * 100.0 / total_charts, 4),
            "dai_han_start_palace_note": "an_dai_han_cdk luôn khởi từ menh_branch; bản gốc r010 ghi âm nam/dương nữ khởi từ cung Thân (chưa an Thân riêng).",
        },
        "polarity_analysis": {
            "mean_matched_out_of_18": round(mean_pol, 4),
            "hist_total_out_of_18": {str(k): per_chart_pol_hist[k] for k in sorted(per_chart_pol_hist)},
            "hist_group_a_no_khong_out_of_11": {str(k): per_chart_group_a_hist[k] for k in sorted(per_chart_group_a_hist)},
            "hist_group_b_out_of_4": {str(k): per_chart_group_b_hist[k] for k in sorted(per_chart_group_b_hist)},
            "hist_duong_9": {str(k): per_chart_duong_pol_hist[k] for k in sorted(per_chart_duong_pol_hist)},
            "hist_am_9": {str(k): per_chart_am_pol_hist[k] for k in sorted(per_chart_am_pol_hist)},
            "per_star": phi_summary,
        },
        "cung_rules_audit": {
            "palace_count": len(cung_rules),
            "total_rules": total_rules,
            "per_palace_counts": cung_counts,
            "missing_standard_palaces": missing_std,
            "extra_non_standard_palaces": extra_palaces,
            "page_min": min(all_pages),
            "page_max": max(all_pages),
            "dup_prefix_line_id_count": dup_prefix_count,
            "dup_prefix_examples": dup_prefix_examples,
            "dup_full_key_count": dup_full_key_total,
            "per_palace_dup_line_ids": per_palace_dup_line_ids,
            "dup_hv_count": dup_hv_total,
            "empty_hv": empty_hv,
            "empty_lg": empty_lg,
        },
        "thien_quan_36_audit": {
            "total_archetypes": len(archs),
            "unique_hour_khac_pairs": len(set(pair_keys)),
            "page_min": min(tq_pages),
            "page_max": max(tq_pages),
            "khac_phu_mau_dist": dict(sorted(khac_pm_cnt.items())),
            "empty_summary_vi": empty_summary,
        },
        "elapsed_sec": round(time.time() - t0, 2),
    }

    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s | charts={total_charts} | xcheck={xcheck_mismatches}/300")
    print("  inventory:", report["star_inventory"])
    print("  uniformity:", report["uniformity"])
    print("  sum(Hinh+Truong) mod12:", report["algebraic_locks_mod12"]["sum_hinh_plus_truong_mod12"])
    print("  khoc==tu:", khoc_hits_tu, f"({report['algebraic_locks_mod12']['khoc_equals_tu_pct']}%) | khoc==menh:", khoc_hits_menh)
    print("  dai_han_flips:", dai_han_flips, f"({report['algebraic_locks_mod12']['dai_han_direction_flipped_vs_mainstream_pct']}%)")
    print("  hist_total_18:", report["polarity_analysis"]["hist_total_out_of_18"])
    print("  hist_group_a_11:", report["polarity_analysis"]["hist_group_a_no_khong_out_of_11"])
    print("  hist_group_b_4:", report["polarity_analysis"]["hist_group_b_out_of_4"])
    print("  cung_rules:", {k: v for k, v in report["cung_rules_audit"].items() if k != "per_palace_counts"})
    print("  thien_quan_36:", report["thien_quan_36_audit"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
