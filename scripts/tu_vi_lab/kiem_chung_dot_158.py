"""Đợt 158 — Chuyên khảo 68: Kiểm toán vét cạn `dai_van_luu_nien_phu_the.py` (518.400 lá × 12 ĐV),
`thien_quan_typology.py` (36 hình mẫu giờ–khắc), `cdk_noi_tam.py` (`CHAT` vs `_cuc()` vs `cast_chieu_dom_kinh`)
và đối chiếu 6 phái (`so_sanh_6_phai_hop_tuoi.py`).

Không ghi dữ liệu riêng tư hay đường dẫn cục bộ.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from engine.tu_vi import (
    cdk_noi_tam,
    chieu_dom_kinh_an_sao,
    dai_van_luu_nien_phu_the as dvpt,
    so_sanh_6_phai_hop_tuoi as s6,
    thien_quan_typology,
)
from engine.tu_vi.an_sao import BRANCHES_TVI, STEMS_TVI, cast_la_so, cung_menh_index
from engine.tu_vi.tu_hoa_phai import THU_TU_HOA, bang_tu_hoa

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-158-dv-phu-the-thien-quan-cdk.json"


def audit_dai_van_phu_the() -> dict:
    # Verify exact invariance: for fixed (lunar_month, hour_branch, year_stem, lunar_day, gender),
    # cung_phu_the_dai_van(c) is independent of year_branch (6 same-parity branches) and (m, h) collapses by menh_index (12).
    # First pick one (m, h) per menh_index 0..11:
    mh_for_menh: dict[int, tuple[int, str]] = {}
    menh_counts = Counter()
    for m in range(1, 13):
        for h_i, h_br in enumerate(BRANCHES_TVI):
            mi = cung_menh_index(m, h_i + 1)
            menh_counts[mi] += 1
            mh_for_menh.setdefault(mi, (m, h_br))

    # Assert invariance across 6 same-parity branches on 1 sample
    inv_ok = True
    ref = None
    for yb_i in range(0, 12, 2):
        c = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch=BRANCHES_TVI[yb_i], gender="nam")
        r = [(x["menh_branch"], x["phu_the_branch"], tuple(x["canh_bao"])) for x in dvpt.cung_phu_the_dai_van(c)]
        if ref is None:
            ref = r
        elif r != ref:
            inv_ok = False

    total_charts = 0
    total_dv_slots = 0
    dv_warn_slots = 0
    dv_special_3star_slots = 0
    dv_self_ky_slots = 0
    charts_with_any_warn = 0
    charts_with_dv_self_ky = 0
    warn_per_chart = Counter()
    # Notice: each menh_index occurs 12 times among (m, h); each stem has 6 valid branches => weight = 12 * 6 = 72
    for mi in range(12):
        m, h_br = mh_for_menh[mi]
        w = menh_counts[mi] * 6
        for st_i, st in enumerate(STEMS_TVI):
            yb = BRANCHES_TVI[st_i % 12]
            for d in range(1, 31):
                for g in ("nam", "nữ"):
                    c = cast_la_so(lunar_month=m, lunar_day=d, hour_branch=h_br, year_stem=st, year_branch=yb, gender=g)
                    rows = dvpt.cung_phu_the_dai_van(c)
                    n_warn = 0
                    n_self = 0
                    for x in rows:
                        cb = x["canh_bao"]
                        if cb:
                            n_warn += 1
                            dv_warn_slots += w
                        if any("nhiều trở lực" in s for s in cb):
                            dv_special_3star_slots += w
                        if any("Đại vận Hóa Kỵ" in s for s in cb):
                            n_self += 1
                            dv_self_ky_slots += w
                        total_dv_slots += w
                    warn_per_chart[n_warn] += w
                    if n_warn > 0:
                        charts_with_any_warn += w
                    if n_self > 0:
                        charts_with_dv_self_ky += w
                    total_charts += w

    # Exact luu_nien_phu_the_markers rates across 12 menh x 60 Hoa Giap years (2024..2083)
    ln_total = 0
    ln_hit = 0
    ln_sub = Counter()
    for mi in range(12):
        fake = {"menh_index": mi}
        markers = dvpt.luu_nien_phu_the_markers(fake, year_range=(2024, 2083))
        ln_total += 60
        ln_hit += len(markers)
        for mk in markers:
            for t in mk["triggers"]:
                if "Lưu Văn Xương" in t:
                    ln_sub["luu_van_xuong"] += 1
                elif "Lưu Văn Khúc" in t:
                    ln_sub["luu_van_khuc"] += 1
                elif "Niên Giải" in t:
                    ln_sub["nien_giai"] += 1

    return {
        "branch_parity_invariance_ok": inv_ok,
        "total_charts": total_charts,
        "total_dv_slots": total_dv_slots,
        "dv_warn_slots": dv_warn_slots,
        "dv_warn_slots_pct": round(100.0 * dv_warn_slots / total_dv_slots, 4),
        "dv_special_3star_slots": dv_special_3star_slots,
        "dv_special_3star_slots_pct": round(100.0 * dv_special_3star_slots / total_dv_slots, 4),
        "dv_self_ky_slots": dv_self_ky_slots,
        "dv_self_ky_slots_pct": round(100.0 * dv_self_ky_slots / total_dv_slots, 4),
        "charts_with_any_warn": charts_with_any_warn,
        "charts_with_any_warn_pct": round(100.0 * charts_with_any_warn / total_charts, 4),
        "charts_with_dv_self_ky": charts_with_dv_self_ky,
        "charts_with_dv_self_ky_pct": round(100.0 * charts_with_dv_self_ky / total_charts, 4),
        "warn_dv_count_per_chart": {str(k): v for k, v in sorted(warn_per_chart.items())},
        "luu_nien_markers_720_states": {
            "total_states": ln_total,
            "hl_th_hit_states": ln_hit,
            "hl_th_hit_pct": round(100.0 * ln_hit / ln_total, 4),
            "sub_triggers_within_hits": dict(sorted(ln_sub.items())),
            "sub_triggers_pct_of_hits": {k: round(100.0 * v / ln_hit, 4) for k, v in sorted(ln_sub.items())},
        },
    }


def audit_thien_quan() -> dict:
    archs = thien_quan_typology.list_all_archetypes()
    unnamed_cung = [a for a in archs if "chưa định danh" in str(a.get("cung_name", "")).lower() or "unnamed" in str(a.get("cung_name", "")).lower()]
    raw_kpm = [a for a in archs if a.get("khac_phu_mau") is None or "_" in str(a.get("khac_phu_mau")) or "?" in str(a.get("khac_phu_mau")) or "không rõ" in str(a.get("khac_phu_mau"))]
    page_ref_in_cung = [a for a in archs if "p0" in str(a.get("cung_name", "")) or "r0" in str(a.get("cung_name", ""))]
    sample_ret = thien_quan_typology.get_archetype("Tý", "trung") or {}
    return {
        "total_archetypes": len(archs),
        "distinct_cung_names": len({a.get("cung_name") for a in archs}),
        "unnamed_cung_count": len(unnamed_cung),
        "page_ref_leak_in_cung_name_count": len(page_ref_in_cung),
        "raw_khac_phu_mau_count": len(raw_kpm),
        "khac_phu_mau_values": sorted({str(a.get("khac_phu_mau")) for a in archs}),
        "returned_keys": sorted(sample_ret.keys()),
        "has_iron_rule_note_key": "iron_rule_note" in sample_ret,
        "has_paradigm_note_key": "paradigm_note" in sample_ret,
    }


def audit_cdk_noi_tam() -> dict:
    cuc_map = cdk_noi_tam._cuc()
    chat_keys = set(cdk_noi_tam.CHAT.keys())
    cuc_keys = set(cuc_map.keys())
    sample_chart = chieu_dom_kinh_an_sao.cast_chieu_dom_kinh(
        year_stem="Canh", year_branch="Ngọ", lunar_month=5, hour_branch="Ngọ", gender="nam",
    )
    chart_stars = set((sample_chart.get("stars") or {}).keys())
    return {
        "chat_count": len(chat_keys),
        "cuc_count": len(cuc_keys),
        "chat_minus_cuc": sorted(chat_keys - cuc_keys),
        "cuc_minus_chat": sorted(cuc_keys - chat_keys),
        "chart_stars_count": len(chart_stars),
        "chart_stars_minus_chat": sorted(chart_stars - chat_keys),
        "chat_minus_chart_stars": sorted(chat_keys - chart_stars),
        "chart_stars_minus_cuc": sorted(chart_stars - cuc_keys),
    }


def audit_six_schools() -> dict:
    sample = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Canh", year_branch="Ngọ", gender="nam")
    star_set = set(sample["chinh_tinh"]) | set(sample["phu_tinh"]) | set(sample["sat_tinh"])
    missing = {}
    for sch in s6.SIX_SCHOOLS:
        tbl = bang_tu_hoa(sch["tu_hoa_key"])
        miss = []
        for st in STEMS_TVI:
            for h in THU_TU_HOA:
                if tbl[st][h] not in star_set:
                    miss.append({"stem": st, "hoa": h, "star": tbl[st][h]})
        if miss:
            missing[sch["id"]] = miss
    return {
        "school_count": len(s6.SIX_SCHOOLS),
        "brightness_agreement": s6._load_brightness_agreement(),
        "missing_tu_hoa_targets_in_3_groups": missing,
    }


def main() -> None:
    data = {
        "dai_van_phu_the": audit_dai_van_phu_the(),
        "thien_quan_typology": audit_thien_quan(),
        "cdk_noi_tam": audit_cdk_noi_tam(),
        "six_schools": audit_six_schools(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
