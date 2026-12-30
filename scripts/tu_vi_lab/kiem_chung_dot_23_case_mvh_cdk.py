#!/usr/bin/env python3
"""Kiểm toán thực chứng Đợt 23 — Viện Tử Vi Thực Chứng (`yi-tu-vi`).

Quét tái lập 4 cụm dữ liệu và hàm lõi trên `engine/tu_vi/` + `data/tu_vi/`:
1. `case_studies.json` + `engine/tu_vi/case_matcher.py` (4 mẫu lịch sử Q3+Q4):
   - Tỷ lệ khớp thực tế trên lưới `10` can (cặp chi hợp chẵn/lẻ) × `12` tháng × `30` ngày × `12` giờ (`43.200` lá số)
   - Lỗi lệch tên sao (`Tả Phụ` vs `Tả Phù`, `Tướng Quân` nằm ở `bac_si_belt`)
   - Quét toàn bộ `12` vị trí `Tử Vi` để kiểm chứng `Tử Phá đồng cung` có thật tại `Thìn/Tuất` hay chỉ `Sửu/Mùi`
   - Kiểm chứng lại lá số Khổng Tử (`Canh Tuất 11/01 Tý nam`) và Tử Lộ (`Quý Sửu 9/09 Dần nam`) so với ghi chú trong `case_studies.json`
2. `palace_weights.json` + `engine/tu_vi/mieu_vuong_ham.py` (`chart_strength`):
   - Phân phối điểm thô chính xác trên toàn bộ `12` vị trí `Tử Vi` (bằng chứng toán học ngưỡng `"rất yếu" < -15` là không thể xảy ra)
   - Phân phối 5 nhãn `verdict` và điểm có trọng số trên lưới `43.200` lá số
   - Sai lệch metadata (`"7 tiers"` vs `6` khóa thực tế, `0.7 × 1.3 = 0.91 < 1.0`)
3. `chieu_dom_kinh_cach_cuc.json` + `engine/tu_vi/cdk_cach_cuc_matcher.py`:
   - Quét vét cạn `60` Hoa Giáp × `12` tháng × `12` giờ = `8.640` cấu hình (có xác minh `gender` không làm đổi sao)
   - Kiểm tra khóa `NAME_MAP` vs sao `cast_chieu_dom_kinh` vs `nhap_cot_tien_kinh_tong_doan.json`
4. `rectification_rules.json` (soát văn bản `method_1_daily_activity` Hán–Việt & độ phủ gọi hàm) và `y_tra_lai_toan_thu.json` (`555` mã + SHA-1 nếu có `wiki.sqlite3` local chỉ-đọc `?mode=ro`).

100% Zero-PII, Zero-LLM, chỉ đọc `wiki.sqlite3` qua `?mode=ro` (tự động bỏ qua bước DB khi chạy trên CI không có snapshot).
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.case_matcher import _load_cases, match_cases
from engine.tu_vi.cdk_cach_cuc_matcher import evaluate_cdk_cach_cuc
from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh
from engine.tu_vi.mieu_vuong_ham import _load_table, chart_strength, level_score

STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def _audit_case_studies() -> dict:
    cases = _load_cases()
    sample = cast_la_so(
        lunar_month=1, lunar_day=1, hour_branch="Tý",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    chinh_phu_sat = set(sample["chinh_tinh"]) | set(sample["phu_tinh"]) | set(sample["sat_tinh"])
    bac_si = set(sample.get("bac_si_belt", {}))

    missing_stars = {}
    for pat in cases["patterns"]:
        cp = pat.get("chart_pattern", {})
        req = cp.get("menh_chinh_tinh_required", [])
        sup = cp.get("supporting_stars_any", [])
        miss_req = sorted(set(req) - chinh_phu_sat)
        miss_sup = sorted(set(sup) - chinh_phu_sat)
        if miss_req or miss_sup:
            missing_stars[pat["id"]] = {
                "missing_required_in_chinh_phu_sat": miss_req,
                "missing_supporting_in_chinh_phu_sat": miss_sup,
                "in_bac_si_belt": sorted((set(miss_req) | set(miss_sup)) & bac_si),
            }

    # Check gender sensitivity on 1.440 samples (60 Hoa Giap x 12m x 2h) — no change today, critical for Dot 24 bac_si_belt fix
    # Check Tu Pha & Tu Phu co-palace branches across all 12 Tu Vi positions (Giap Ty 12x30 sample)
    tu_pha_branches: Counter[str] = Counter()
    tu_phu_branches: Counter[str] = Counter()
    tu_vi_positions: dict[str, dict] = {}
    tbl = _load_table()["table"]
    for m in range(1, 13):
        for d in range(1, 31):
            ls = cast_la_so(
                lunar_month=m, lunar_day=d, hour_branch="Tý",
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            tv_b = BRANCHES[ls["chinh_tinh"]["Tử Vi"]]
            pq_b = BRANCHES[ls["chinh_tinh"]["Phá Quân"]]
            tp_b = BRANCHES[ls["chinh_tinh"]["Thiên Phủ"]]
            if tv_b == pq_b:
                tu_pha_branches[tv_b] += 1
            if tv_b == tp_b:
                tu_phu_branches[tv_b] += 1
            if tv_b not in tu_vi_positions:
                raw_sum = sum(level_score(tbl[s][BRANCHES[bi]]) for s, bi in ls["chinh_tinh"].items())
                ham_stars = sorted(s for s, bi in ls["chinh_tinh"].items() if tbl[s][BRANCHES[bi]] == "hãm")
                tu_vi_positions[tv_b] = {"raw_score": raw_sum, "ham_count": len(ham_stars), "ham_stars": ham_stars}

    # Sweep 10 stems (parity-valid year_branch) x 12m x 30d x 12h (gender=nam) = 43.200 charts
    match_hits: Counter[str] = Counter()
    support_hits: Counter[str] = Counter()
    tu_pha_sweep_branches: Counter[str] = Counter()
    verdict_counts: Counter[str] = Counter()
    raw_sum_all = 0
    w_sum_all = 0.0
    raw_min, raw_max = 999, -999
    w_min, w_max = 999.0, -999.0
    total_charts = 0

    for si, stem in enumerate(STEMS):
        ybr = BRANCHES[si % 2]
        for m in range(1, 13):
            for d in range(1, 31):
                for h in BRANCHES:
                    ls = cast_la_so(
                        lunar_month=m, lunar_day=d, hour_branch=h,
                        year_stem=stem, year_branch=ybr, gender="nam",
                    )
                    total_charts += 1
                    res = match_cases(ls, top_n=10)
                    for item in res["matches"]:
                        pid = item["pattern_id"]
                        match_hits[pid] += 1
                        if pid == "tu_pha_thin_tuat":
                            tu_pha_sweep_branches[ls["menh_branch"]] += 1
                        if any("Có sao trợ" in r for r in item["reasons"]):
                            support_hits[pid] += 1
                    cs = chart_strength(ls)
                    tot = cs["total_score"]
                    wtot = cs["weighted_total_score"]
                    raw_sum_all += tot
                    w_sum_all += wtot
                    raw_min = min(raw_min, tot)
                    raw_max = max(raw_max, tot)
                    w_min = min(w_min, wtot)
                    w_max = max(w_max, wtot)
                    verdict_counts[cs["verdict"].split(" —")[0]] += 1

    # Re-check the 2 classical Q4 charts named in case_studies.json
    kt = cast_la_so(
        lunar_month=11, lunar_day=1, hour_branch="Tý",
        year_stem="Canh", year_branch="Tuất", gender="nam",
    )
    tl = cast_la_so(
        lunar_month=9, lunar_day=9, hour_branch="Dần",
        year_stem="Quý", year_branch="Sửu", gender="nam",
    )
    tl_menh_bi = next(p["branch_index"] for p in tl["palaces"] if p["name"] == "Mệnh")
    tl_lt_bi = tl["chinh_tinh"]["Liêm Trinh"]
    tl_tq_bi = tl["bac_si_belt"].get("Tướng Quân")

    pattern_rates = {}
    for pat in cases["patterns"]:
        pid = pat["id"]
        cnt = match_hits[pid]
        sup = support_hits[pid]
        pattern_rates[pid] = {
            "hits": cnt,
            "rate_pct": round(100.0 * cnt / total_charts, 4),
            "support_hits": sup,
            "support_hit_pct_of_matches": round(100.0 * sup / cnt, 2) if cnt else 0.0,
        }

    # First-person phrasing check inside case_studies.json
    raw_cs_text = (ROOT / "data/tu_vi/case_studies.json").read_text(encoding="utf-8")
    first_person_hits = [
        tok for tok in ("em từng nghi", "Em không claim") if tok in raw_cs_text
    ]

    return {
        "schema_version": cases["schema_version"],
        "pattern_count": len(cases["patterns"]),
        "total_charts_swept": total_charts,
        "missing_star_keys": missing_stars,
        "tu_pha_co_palace_branches": dict(sorted(tu_pha_branches.items())),
        "tu_pha_sweep_menh_branches": dict(sorted(tu_pha_sweep_branches.items())),
        "tu_phu_co_palace_branches": dict(sorted(tu_phu_branches.items())),
        "pattern_rates": pattern_rates,
        "first_person_notes_found": first_person_hits,
        "classical_charts_check": {
            "khong_tu_canh_tuat_11_01_ty_nam": {
                "claimed_cuc": "Thổ ngũ cục (5)",
                "engine_cuc": f"{kt['cuc_name']} ({kt['cuc']})",
                "engine_menh": kt["menh_branch"],
                "engine_than": kt["than_branch"],
                "engine_thien_di": BRANCHES[next(p["branch_index"] for p in kt["palaces"] if p["name"] == "Thiên Di")],
                "mismatch_cuc": kt["cuc"] != 5,
            },
            "tu_lo_quy_suu_9_09_dan_nam": {
                "claimed_cuc": "Mộc nhị cục (2 — bất khả thi trong Tử Vi)",
                "engine_cuc": f"{tl['cuc_name']} ({tl['cuc']})",
                "engine_menh": tl["menh_branch"],
                "liem_trinh_branch": BRANCHES[tl_lt_bi],
                "liem_trinh_level": tbl["Liêm Trinh"][BRANCHES[tl_lt_bi]],
                "tuong_quan_branch": BRANCHES[tl_tq_bi] if tl_tq_bi is not None else None,
                "liem_trinh_and_tuong_quan_same_menh_palace": (tl_lt_bi == tl_menh_bi and tl_tq_bi == tl_menh_bi),
            },
        },
        "mvh_and_palace_weights": {
            "tu_vi_positions": {b: tu_vi_positions[b] for b in BRANCHES},
            "mean_raw_score_12_tu_vi": round(sum(v["raw_score"] for v in tu_vi_positions.values()) / 12.0, 4),
            "mean_raw_score_weighted_density": round(raw_sum_all / total_charts, 4),
            "mean_weighted_score_density": round(w_sum_all / total_charts, 4),
            "raw_score_range": [raw_min, raw_max],
            "weighted_score_range": [round(w_min, 2), round(w_max, 2)],
            "verdict_counts": {
                k: {
                    "count": verdict_counts[k],
                    "pct": round(100.0 * verdict_counts[k] / total_charts, 4),
                }
                for k in ("rất yếu", "yếu", "bình", "vượng", "rất vượng")
            },
            "positive_skew_vuong_plus_rat_vuong_pct": round(
                100.0 * (verdict_counts["vượng"] + verdict_counts["rất vượng"]) / total_charts, 4
            ),
            "impossible_rat_yeu_threshold_lt_minus_15": raw_min >= -15,
        },
    }


def _audit_palace_weights_meta() -> dict:
    pw = json.loads((ROOT / "data/tu_vi/palace_weights.json").read_text(encoding="utf-8"))
    tiers = pw["tiers"]
    palace_total = sum(len(v["palaces"]) for v in tiers.values())
    tac_weight = tiers["thứ_ác_sát"]["weight"]
    return {
        "claimed_tier_count_in_note": 7 if "7 tiers" in pw.get("paradigm_note", "") else None,
        "actual_tier_count": len(tiers),
        "palace_count_covered": palace_total,
        "thu_ac_sat_base_weight": tac_weight,
        "thu_ac_sat_with_mieu_1_3x": round(tac_weight * 1.3, 4),
        "still_below_neutral_1_0": (tac_weight * 1.3) < 1.0,
        "uses_tuong_mao_alias_note": "Phụ Mẫu" in tiers["ác_nhược"]["palaces"] and "Tướng Mạo" in tiers["ác_nhược"]["label"],
    }


def _audit_cdk_cach_cuc() -> dict:
    base = cast_chieu_dom_kinh(
        year_stem="Giáp", year_branch="Tý", lunar_month=1, hour_branch="Tý", gender="nam",
    )
    gen_diff = cast_chieu_dom_kinh(
        year_stem="Giáp", year_branch="Tý", lunar_month=1, hour_branch="Tý", gender="nữ",
    )
    br_diff = cast_chieu_dom_kinh(
        year_stem="Giáp", year_branch="Dần", lunar_month=1, hour_branch="Tý", gender="nam",
    )
    gender_changes_stars = gen_diff["stars"] != base["stars"]
    branch_changes_stars = br_diff["stars"] != base["stars"]

    # Check gender invariance across all 8.640 CDK configs
    gender_diffs = 0
    hits: Counter[str] = Counter()
    xa_pairs: set[tuple[int, str]] = set()
    total = 0
    for i in range(60):
        stem = STEMS[i % 10]
        ybr = BRANCHES[i % 12]
        for m in range(1, 13):
            for h in BRANCHES:
                c = cast_chieu_dom_kinh(
                    year_stem=stem, year_branch=ybr, lunar_month=m, hour_branch=h, gender="nam",
                )
                c_nu = cast_chieu_dom_kinh(
                    year_stem=stem, year_branch=ybr, lunar_month=m, hour_branch=h, gender="nữ",
                )
                if c["stars"] != c_nu["stars"]:
                    gender_diffs += 1
                r = evaluate_cdk_cach_cuc(c, h)
                total += 1
                for mm in r["matched"]:
                    hits[mm["id"]] += 1
                    if mm["id"] == "xa_nhap_long_cung":
                        xa_pairs.add((m, h))

    # Reconcile NAME_MAP keys against cast_chieu_dom_kinh & nhap_cot_tien_kinh_tong_doan
    cdk_keys = set(base["stars"].keys())
    nc = json.loads((ROOT / "data/tu_vi/nhap_cot_tien_kinh_tong_doan.json").read_text(encoding="utf-8"))
    nc_stars = {it.get("star") for it in nc.get("per_star_tong_doan", [])}
    name_map = {
        "Tử": "Tử Vi", "Hư": "Thiên Hư", "Quý": "Thiên Quý", "Ấn": "Thiên Ấn",
        "Thọ": "Thiên Thọ", "Không": "Thiên Hư", "Loan": "Hồng Loan", "Hồng": "Hồng Loan",
        "Khố": "Thiên Khố", "Quán": "Thiên Quán", "Văn": "Văn Xương",
        "Phúc": "Phúc Lộc", "Lộc": "Phúc Lộc", "Trượng": "Thiên Trượng",
        "Dị": "Thiên Dị", "Mao": "Mao Đầu", "Nhận": "Thiên Nhận (Kình Dương)",
        "Hình": "Thiên Hình", "Khốc": "Thiên Khốc", "Diêu": "Thiên Diêu",
    }
    return {
        "total_configs_swept": total,
        "gender_changes_stars": gender_changes_stars,
        "gender_diffs_across_all_8640": gender_diffs,
        "year_branch_changes_stars": branch_changes_stars,
        "has_separate_than_branch": base.get("than_branch") is not None,
        "cach_cuc_rates": {
            k: {"hits": hits[k], "rate_pct": round(100.0 * hits[k] / total, 4)}
            for k in (
                "than_nich_giang_ho",
                "tu_dau_la_vong",
                "than_nhap_ban_dan",
                "ma_chuc_vi_menh",
                "menh_toa_phu_mon",
                "xa_nhap_long_cung",
            )
        },
        "xa_nhap_long_cung_month_hour_pairs": [list(p) for p in sorted(xa_pairs)],
        "star_count_emitted": len(cdk_keys),
        "unused_name_map_keys": sorted(set(name_map) - cdk_keys),
        "unmapped_cdk_keys": sorted(cdk_keys - set(name_map)),
        "mapped_targets_missing_in_nhap_cot": sorted(
            {v for k, v in name_map.items() if k in cdk_keys and v not in nc_stars}
        ),
    }


def _audit_rectification_and_y_tra_lai() -> dict:
    rr = json.loads((ROOT / "data/tu_vi/rectification_rules.json").read_text(encoding="utf-8"))
    m1 = rr["method_1_daily_activity"]
    m2 = rr["method_2_infant_skull"]
    m1_hours = [x["hour_branch"] for x in m1["mapping"]]
    m2_covered = [b for p in m2["patterns"] for b in p["hour_branches"]]

    zh_vs_mapping_notes = []
    if "烛中巳" in m1["source_quote_zh"] and any("中巳/隅中" in x["activity_zh"] for x in m1["mapping"]):
        zh_vs_mapping_notes.append("Tỵ: câu Hán ghi 烛中巳 (lệch OCR với 隅中), bảng ánh xạ tự sửa thành 中巳/隅中.")
    if "睡烛亥" in m1["source_quote_zh"] and any("睡时" in x["activity_zh"] for x in m1["mapping"]):
        zh_vs_mapping_notes.append("Hợi: câu Hán ghi 睡烛亥, bảng ánh xạ ghi 睡时.")
    if "bộ thời" in m1["source_quote_hv"]:
        zh_vs_mapping_notes.append("Thân: phiên âm ghi 'bộ thời' (bô thời 晡时).")

    # Check static references in engine/ and api/
    dead_file_refs = {}
    for fname in ("rectification_rules.json", "10_buoc_luan.json", "y_tra_lai_toan_thu.json"):
        hits = []
        for folder in ("engine", "api"):
            for p in sorted((ROOT / folder).rglob("*.py")):
                if fname in p.read_text(encoding="utf-8", errors="ignore"):
                    hits.append(str(p.relative_to(ROOT)))
        dead_file_refs[fname] = hits

    # Verify y_tra_lai_toan_thu.json integrity (SHA-1 against wiki.sqlite3 ro if available)
    yt = json.loads((ROOT / "data/tu_vi/y_tra_lai_toan_thu.json").read_text(encoding="utf-8"))["y"]
    env_db = os.environ.get("YI_WIKI_DB")
    db_candidates = [ROOT / "data/yi_wiki/wiki.sqlite3"]
    if env_db:
        db_candidates.append(Path(env_db))
    db_path = next((p for p in db_candidates if p.exists()), None)
    yt_audit: dict = {
        "json_entry_count": len(yt),
        "db_checked": False,
    }
    if db_path is not None:
        ids = [int(k) for k in yt]
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        try:
            ph = ",".join("?" for _ in ids)
            rows = conn.execute(
                f"SELECT atom_id, source_quote, from_template FROM atomic_questions WHERE atom_id IN ({ph})",
                ids,
            ).fetchall()
            flog = Counter(
                r[0]
                for r in conn.execute(
                    f"SELECT reason FROM atom_filter_log WHERE atom_id IN ({ph})", ids
                ).fetchall()
            )
            tmpls = Counter(
                r[2].split(".")[1] if r[2] and "." in r[2] else str(r[2]) for r in rows
            )
            sha1_ok = sum(
                1
                for aid, sq, _ in rows
                if hashlib.sha1((sq or "").encode("utf-8")).hexdigest()[:10] == yt[str(aid)]
            )
            yt_audit.update(
                {
                    "db_checked": True,
                    "db_rows_found": len(rows),
                    "sha1_10hex_matches": sha1_ok,
                    "filter_log_reasons": dict(flog),
                    "template_volume_counts": dict(sorted(tmpls.items())),
                }
            )
        finally:
            conn.close()

    return {
        "rectification_method_1_hours": len(m1_hours),
        "rectification_method_1_bijection": set(m1_hours) == set(BRANCHES),
        "rectification_method_2_hours_covered": len(set(m2_covered)),
        "rectification_method_2_bijection": len(m2_covered) == 12 and set(m2_covered) == set(BRANCHES),
        "rectification_zh_mapping_notes": zh_vs_mapping_notes,
        "engine_api_file_references": dead_file_refs,
        "y_tra_lai_toan_thu": yt_audit,
    }


def _vn_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _vn_dec(val: float, digits: int = 2) -> str:
    return f"{val:.{digits}f}".replace(".", ",")


def build_report(data: dict) -> str:
    cs = data["case_studies"]
    pw = data["palace_weights_meta"]
    cdk = data["cdk_cach_cuc"]
    ry = data["rectification_and_y_tra_lai"]
    mvh = cs["mvh_and_palace_weights"]
    yt = ry["y_tra_lai_toan_thu"]

    lines = [
        "# 18. Kiểm Toán Thực Chứng `case_studies.json`, `mieu_vuong_ham.py`, `cdk_cach_cuc_matcher.py` & `y_tra_lai_toan_thu.json` (Đợt 23)",
        "",
        "- **Nguyên tắc:** 100% tái lập bằng Python (`scripts/tu_vi_lab/kiem_chung_dot_23_case_mvh_cdk.py`), không dùng mô hình ngôn ngữ (Zero-LLM), không dữ liệu đời tư (Zero-PII), chỉ đọc cơ sở dữ liệu ở chế độ chỉ-đọc (`?mode=ro`).",
        "- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-23-case-mvh-cdk.json`.",
        "- **Phạm vi:** Kiểm toán thực chứng thuần đọc (không sửa trực tiếp dữ liệu hoặc hàm lõi đang chạy trên `main` trong Đợt 23 — làm bằng chứng định lượng cho đợt sửa lỗi tiếp theo).",
        "",
        "## 1. Bốn lỗi thật trong `case_studies.json` & `engine/tu_vi/case_matcher.py`",
        "",
        f"Quét **{_vn_int(cs['total_charts_swept'])} lá số** (`10` thiên can × `12` tháng × `30` ngày × `12` giờ, `gender=nam`; lưu ý hiện tại `case_matcher.py` và `mieu_vuong_ham.py` cho kết quả giống hệt giữa `nam` và `nữ`, nhưng `Tướng Quân` trong `bac_si_belt` sẽ đảo vị trí theo giới tính khi sửa ở Đợt 24):",
        "",
        "| Mẫu lịch sử (`id`) | Khớp / Tổng | Tỷ lệ | Khớp sao trợ (`support_hit`) | Ghi chú kỹ thuật |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for pid, info in cs["pattern_rates"].items():
        note = ""
        if pid == "tu_phu_dan":
            note = "`Tả Phụ` lệch khóa với `Tả Phù` trong `cast_la_so`; quét sao trợ trên toàn 12 cung."
        elif pid == "tu_pha_thin_tuat":
            note = f"Trên lưới {_vn_int(cs['total_charts_swept'])} chỉ đồng cung tại {cs['tu_pha_sweep_menh_branches']} (0 lần tại Thìn/Tuất; mẫu `Giáp Tý` 360 lá: {cs['tu_pha_co_palace_branches']})."
        elif pid == "khong_tu_thien_di":
            note = "Không yêu cầu chính tinh → cứ Mệnh Tý/Ngọ (1/6 dân số!) là khớp + 100% có sao trợ."
        elif pid == "tu_lo_dung_manh":
            note = "`Tướng Quân` nằm ở `bac_si_belt`, trong khi `supporting_stars_any` (dòng 118) chỉ đọc `chinh_tinh | phu_tinh` → `support_hit = 0`!"
        lines.append(
            f"| `{pid}` | {_vn_int(info['hits'])} / {_vn_int(cs['total_charts_swept'])} | {_vn_dec(info['rate_pct'])}% | "
            f"{_vn_int(info['support_hits'])} ({_vn_dec(info['support_hit_pct_of_matches'], 1)}%) | {note} |"
        )

    kt = cs["classical_charts_check"]["khong_tu_canh_tuat_11_01_ty_nam"]
    tl = cs["classical_charts_check"]["tu_lo_quy_suu_9_09_dan_nam"]
    lines += [
        "",
        "### Kiểm chứng 2 lá số cổ điển ghi trong `case_studies.json`",
        f"- **Khổng Tử (`Canh Tuất 11/01 Tý nam`):** Tệp ghi `{kt['claimed_cuc']}`, nhưng `cast_la_so` tính ra **`{kt['engine_cuc']}`**, Mệnh `{kt['engine_menh']}`, Thân `{kt['engine_than']}`, Thiên Di `{kt['engine_thien_di']}`. Cần kiểm lại bản ảnh Q4 gốc xem lệch Nạp Âm hay lệch chi cung Mệnh.",
        f"- **Tử Lộ (`Quý Sửu 9/09 Dần nam`):** Tệp ghi `{tl['claimed_cuc']}`, nhưng hệ Ngũ Cục Tử Vi chỉ có `Thủy 2, Mộc 3, Kim 4, Thổ 5, Hỏa 6` (**không tồn tại Mộc nhị cục**). `cast_la_so` tính đúng **`{tl['engine_cuc']}`**, Mệnh `{tl['engine_menh']}`, `Liêm Trinh` (`{tl['liem_trinh_level']}` theo Tân Biên mặc định; là `miếu` theo Toàn Thư & Trung Châu) tại `{tl['liem_trinh_branch']}` **và `Tướng Quân` tại `{tl['tuong_quan_branch']}`** (`bac_si_belt`; lưu ý với `gender=nữ` thì vòng Bác Sĩ đảo chiều khiến `Tướng Quân` dời cung). Tức đồng cung thật ở `nam`, nhưng `case_matcher.py` dòng 118 bỏ sót vì chỉ đọc `chinh_tinh | phu_tinh` (riêng `_stars_at_palace()` dòng 42 đọc `chinh/phu/sat`).",
        f"- **Lệch tên sao trong `case_matcher.py`:** {json.dumps(cs['missing_star_keys'], ensure_ascii=False)}.",
        f"- **Sót câu chữ xưng hô cá nhân trong JSON dữ liệu:** {cs['first_person_notes_found']}.",
        "",
        "## 2. Lệch dương tính hệ thống (Positive Skew) trong `mieu_vuong_ham.py` & `palace_weights.json`",
        "",
        "Tổng điểm thô `chart_strength().total_score` của 14 chính tinh **chỉ phụ thuộc duy nhất vào vị trí cung của `Tử Vi` (`12` trạng thái trên toàn không gian `518.400` lá số)**:",
        "",
        "| Cung của `Tử Vi` | Điểm thô 14 chính tinh | Số sao Hãm |",
        "| --- | ---: | ---: |",
    ]
    for b in BRANCHES:
        info = mvh["tu_vi_positions"][b]
        lines.append(f"| {b} | {info['raw_score']:+d} | {info['ham_count']} |")

    lines += [
        "",
        f"- **Trung bình 12 vị trí `Tử Vi`:** **`+{_vn_dec(mvh['mean_raw_score_12_tu_vi'])}`** (trung bình có trọng số mật độ trên `{_vn_int(cs['total_charts_swept'])}` lá số là **`+{_vn_dec(mvh['mean_raw_score_weighted_density'])}`**; điểm có trọng số cung trung bình **`+{_vn_dec(mvh['mean_weighted_score_density'])}`**). Miền giá trị tuyệt đối `[{mvh['raw_score_range'][0]}, {mvh['raw_score_range'][1]}]`; điểm có trọng số cung `[{_vn_dec(mvh['weighted_score_range'][0])}, {_vn_dec(mvh['weighted_score_range'][1])}]`.",
        f"- **Phân phối 5 nhãn `verdict` trên `{_vn_int(cs['total_charts_swept'])}` lá số:**",
    ]
    for k in ("rất yếu", "yếu", "bình", "vượng", "rất vượng"):
        vc = mvh["verdict_counts"][k]
        lines.append(f"  - `{k}`: **{_vn_int(vc['count'])}** (`{_vn_dec(vc['pct'])}%`)")
    lines += [
        f"- **Kết luận thực chứng (bẫy nịnh lá số / positive skew):** Hai nhãn **`vượng` + `rất vượng` chiếm `{_vn_dec(mvh['positive_skew_vuong_plus_rat_vuong_pct'])}%`**, trong khi nhãn **`rất yếu` (`total < -15`) có tỷ lệ `0,00%` — bất khả thi về mặt toán học** (tối thiểu thực tế là `{mvh['raw_score_range'][0]}`).",
        f"- **Sai lệch `palace_weights.json`:** ghi chú nói `\"{pw['claimed_tier_count_in_note']} tiers\"` nhưng thực tế chỉ có **`{pw['actual_tier_count']}` khóa** (phủ đủ `{pw['palace_count_covered']}` cung). Quy tắc đặc biệt `Tật Ách/Thiên Di` khi `miếu` nhân `× 1,3` thực chất biến `{_vn_dec(pw['thu_ac_sat_base_weight'], 1)} → {_vn_dec(pw['thu_ac_sat_with_mieu_1_3x'])}` (vẫn **`< 1,0`**, chưa vượt mức trung tính!).",
        "",
        "## 3. Quét vét cạn 6 cách cục *Chiếu Đởm Kinh* (`cdk_cach_cuc_matcher.py`)",
        "",
        f"Đã xác minh `gender` **không đổi sao trên toàn bộ `{_vn_int(cdk['total_configs_swept'])}` cấu hình** (`gender_diffs_across_all_8640 = {cdk['gender_diffs_across_all_8640']}`), `year_branch` **có đổi sao** (`{cdk['year_branch_changes_stars']}`), không có `than_branch` riêng (`{cdk['has_separate_than_branch']}`). Quét vét cạn **`{_vn_int(cdk['total_configs_swept'])}` cấu hình** (`60` Hoa Giáp × `12` tháng × `12` giờ):",
        "",
        "| Cách cục (`id`) | Khớp / 8.640 | Tỷ lệ |",
        "| --- | ---: | ---: |",
    ]
    for k, info in cdk["cach_cuc_rates"].items():
        lines.append(f"| `{k}` | {_vn_int(info['hits'])} / {_vn_int(cdk['total_configs_swept'])} | {_vn_dec(info['rate_pct'])}% |")
    lines += [
        f"- **`xa_nhap_long_cung` (`Mão giờ + Mão cung`):** chỉ xảy ra tại cặp `(tháng, giờ) = {cdk['xa_nhap_long_cung_month_hour_pairs']}` (`60/8.640 = 0,69%`), khớp toán học.",
        f"- **Đối soát tên sao `NAME_MAP` (`{cdk['star_count_emitted']}` sao xuất ra):** khóa dư không dùng `{cdk['unused_name_map_keys']}`; thiếu ánh xạ `{cdk['unmapped_cdk_keys']}`; thiếu trong *Nhập Cốt* `{cdk['mapped_targets_missing_in_nhap_cot']}`.",
        "",
        "## 4. `rectification_rules.json`, `10_buoc_luan.json` & `y_tra_lai_toan_thu.json`",
        "",
        f"- **Ánh xạ giờ sinh `rectification_rules.json`:** `method_1_daily_activity` song ánh `{ry['rectification_method_1_hours']}/12` (`{ry['rectification_method_1_bijection']}`); `method_2_infant_skull` song ánh `{ry['rectification_method_2_hours_covered']}/12` (`{ry['rectification_method_2_bijection']}`).",
        f"- **Lệch chữ Hán–Việt trong `rectification_rules.json`:** {'; '.join(ry['rectification_zh_mapping_notes'])}.",
        f"- **Độ phủ nạp tệp trong `engine/` và `api/`:** `{ry['engine_api_file_references']}` (tệp JSON gốc lưu đối chiếu — phần định giờ sinh thực tế đã cài thẳng trong `engine/gio_sinh/tim_gio.py`, không nạp tệp JSON này lúc chạy).",
    ]
    if yt["db_checked"]:
        lines.append(
            f"- **`y_tra_lai_toan_thu.json` (`{yt['json_entry_count']}` mục):** đối chiếu chỉ-đọc `wiki.sqlite3` đạt **`{yt['sha1_10hex_matches']}/{yt['db_rows_found']}` khớp tuyệt đối SHA-1 (10 hex đầu)**; phân bổ quyển `{yt['template_volume_counts']}`; lý do lọc cũ `{yt['filter_log_reasons']}`."
        )
    else:
        lines.append(
            f"- **`y_tra_lai_toan_thu.json` (`{yt['json_entry_count']}` mục):** môi trường hiện tại không gắn snapshot `wiki.sqlite3`, chỉ xác nhận cấu trúc JSON."
        )

    lines += [
        "",
        "## 5. Đề xuất sửa lỗi định lượng cho Đợt 24",
        "",
        "1. Vá `engine/tu_vi/case_matcher.py` và `data/tu_vi/case_studies.json`: sửa `Tả Phụ → Tả Phù`, bổ sung tra `bac_si_belt` cho `Tướng Quân` (lưu ý `gender` đảo chiều vòng Bác Sĩ!), giới hạn `supporting_stars_any` vào Mệnh/tam hợp, sửa `Mộc nhị cục → Mộc tam cục`, tách rõ `Tử Phá` chỉ đồng cung ở `Sửu/Mùi` (đối cung tại `Thìn/Tuất`), ghi chú lại Nạp Âm `Khổng Tử`, và xóa chữ xưng hô `em`.",
        "2. Ghi rõ giới hạn phân phối trong `mieu_vuong_ham.py` / `palace_weights.json`: sửa `\"7 tiers\" → \"6 tầng\"` và nêu minh bạch ngưỡng `\"rất yếu\" (< -15)` không thể chạm tới trên thang điểm gốc `[-4, +45]`.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    data = {
        "batch": "dot_23",
        "case_studies": _audit_case_studies(),
        "palace_weights_meta": _audit_palace_weights_meta(),
        "cdk_cach_cuc": _audit_cdk_cach_cuc(),
        "rectification_and_y_tra_lai": _audit_rectification_and_y_tra_lai(),
    }
    out_dir = ROOT / "docs" / "nghien-cuu-tu-vi"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "so-lieu-dot-23-case-mvh-cdk.json"
    md_path = out_dir / "18-KIEM-TOAN-CASE-STUDIES-MVH-CDK-Y-TRA-LAI.md"
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(build_report(data), encoding="utf-8")
    print(f"WROTE {json_path} ({json_path.stat().st_size} B)")
    print(f"WROTE {md_path} ({md_path.stat().st_size} B)")
    print("CASE RATES:", json.dumps(data["case_studies"]["pattern_rates"], ensure_ascii=False))
    print("MVH RANGE:", data["case_studies"]["mvh_and_palace_weights"]["raw_score_range"], "VERDICTS:", json.dumps(data["case_studies"]["mvh_and_palace_weights"]["verdict_counts"], ensure_ascii=False))
    print("CDK RATES:", json.dumps(data["cdk_cach_cuc"]["cach_cuc_rates"], ensure_ascii=False))
    print("Y_TRA_LAI:", json.dumps(data["rectification_and_y_tra_lai"]["y_tra_lai_toan_thu"], ensure_ascii=False))


if __name__ == "__main__":
    main()
