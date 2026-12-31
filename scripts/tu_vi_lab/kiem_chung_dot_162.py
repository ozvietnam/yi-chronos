"""Đợt 162 — Chuyên khảo 69: Kiểm toán hợp đồng & đại số `soat_bai.py` (`vi_tri` vs `_TEN_SAO`,
va chạm bỏ dấu `_SAO_KHONG_DAU`, `90+132` cặp có thứ tự `_quan_he`, `tieng_viet.txt`), `ngu_hanh_nen.py`
(`quan_he`, `che_hoa`, `sao_tai_cung` 168 ô), và `bien_tap.py` (`NANG_LOI` vs `cross_school._BENH_NANG_RE`).

Thuần toán học / tất định, không dùng dữ liệu đời tư hay đường dẫn cục bộ.
"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from engine.tu_vi import bien_tap, cross_school, ngu_hanh_nen, soat_bai
from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so
from engine.tu_vi.mieu_vuong_ham import level_at

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-162-soat-bai-ngu-hanh-bien-tap.json"
STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
HANH_5 = ("mộc", "hỏa", "thổ", "kim", "thủy")


def audit_soat_bai() -> dict:
    sample = cast_la_so(
        lunar_month=5, lunar_day=15, hour_branch="Ngọ",
        year_stem="Canh", year_branch="Ngọ", gender="nam",
    )
    vt = soat_bai.vi_tri(sample)
    all_groups: dict[str, list[str]] = {}
    for g in ("chinh_tinh", "phu_tinh", "sat_tinh", "sao_q2", "sao_le", "thai_tue_belt", "bac_si_belt", "tuong_tinh_belt"):
        for k in (sample.get(g) or {}):
            ck = soat_bai._chuan(k)
            all_groups.setdefault(ck, [])
            if g not in all_groups[ck]:
                all_groups[ck].append(g)

    ten_sao_unique = sorted({soat_bai._chuan(s) for s in soat_bai._TEN_SAO})
    in_vi_tri = [s for s in ten_sao_unique if s in vt]
    missing_from_vi_tri = [
        {"sao": s, "group": "+".join(all_groups[s]) if s in all_groups else "khong_co_trong_cast"}
        for s in ten_sao_unique if s not in vt
    ]
    missing_by_group = dict(sorted(Counter(x["group"] for x in missing_from_vi_tri).items()))

    # Accent-strip collision check on _TEN_SAO (excluding _TEN_KHAC aliases)
    buckets: dict[str, list[str]] = {}
    for s in soat_bai._TEN_SAO:
        if s in soat_bai._TEN_KHAC:
            continue
        buckets.setdefault(soat_bai._khong_dau(s), []).append(s)
    collisions = {k: sorted(v) for k, v in sorted(buckets.items()) if len(v) > 1}

    # Check exact _quan_he counts on 10x10 stems and 12x12 branches (ordered off-diagonal pairs)
    stem_rel = Counter()
    for a in STEMS:
        for b in STEMS:
            if a == b:
                continue
            for k in soat_bai._quan_he(a, b):
                stem_rel[k] += 1
    branch_rel = Counter()
    for a in BRANCHES_TVI:
        for b in BRANCHES_TVI:
            if a == b:
                continue
            for k in soat_bai._quan_he(a, b):
                branch_rel[k] += 1

    # Check case sensitivity of "tam hợp thổ"
    lower_caught = any("tam hợp thổ" in e for e in soat_bai.loi_can_chi("Có tam hợp thổ."))
    title_caught = any("tam hợp thổ" in e for e in soat_bai.loi_can_chi("Có Tam hợp Thổ."))

    # tieng_viet.txt stats & benign sanity probe
    tv_set = soat_bai._tieng_viet()
    benign_words = ["cung", "sao", "mệnh", "phúc", "tiền", "tình", "công", "việc", "sức", "khỏe", "người", "năm"]
    benign_flagged = [w for w in benign_words if soat_bai.chu_vo(w)]

    return {
        "ten_sao_canonical_count": len(ten_sao_unique),
        "in_vi_tri_count": len(in_vi_tri),
        "missing_from_vi_tri_count": len(missing_from_vi_tri),
        "missing_by_group": missing_by_group,
        "missing_stars": missing_from_vi_tri,
        "accent_strip_collisions": collisions,
        "sao_khong_dau_len": len(soat_bai._SAO_KHONG_DAU),
        "stem_ordered_pairs_90": dict(sorted(stem_rel.items())),
        "branch_ordered_pairs_132": dict(sorted(branch_rel.items())),
        "tam_hop_tho_lowercase_caught": lower_caught,
        "tam_hop_tho_titlecase_caught": title_caught,
        "tieng_viet_vocab_size": len(tv_set),
        "benign_words_flagged": benign_flagged,
        "go_hong_table_size": len(soat_bai._GO_HONG),
    }


def audit_ngu_hanh_nen() -> dict:
    # 1. quan_he 5x5 antisymmetry
    antisym_ok = 0
    qh_counts = Counter()
    inv = {"a_sinh_b": "b_sinh_a", "b_sinh_a": "a_sinh_b", "a_khac_b": "b_khac_a", "b_khac_a": "a_khac_b", "dong_hanh": "dong_hanh"}
    for a in HANH_5:
        for b in HANH_5:
            c1 = ngu_hanh_nen.quan_he(a, b)["code"]
            c2 = ngu_hanh_nen.quan_he(b, a)["code"]
            qh_counts[c1] += 1
            if inv.get(c1) == c2:
                antisym_ok += 1

    # 2. che_hoa 5x5
    che_hoa_valid = 0
    che_hoa_invariant_ok = 0
    for a in HANH_5:
        for b in HANH_5:
            res = ngu_hanh_nen.che_hoa(a, b)
            if res is not None:
                che_hoa_valid += 1
                che = res["che"]["hanh"]
                hoa = res["hoa"]["hanh"]
                if (
                    ngu_hanh_nen.SINH[b] == che
                    and ngu_hanh_nen.KHAC[che] == a
                    and ngu_hanh_nen.SINH[a] == hoa
                    and ngu_hanh_nen.SINH[hoa] == b
                ):
                    che_hoa_invariant_ok += 1

    # 3. 14x12 = 168 sao_tai_cung vs mieu_vuong_ham.level_at
    star_names = sorted(ngu_hanh_nen._STAR_BY_NAME.keys())
    rel_by_brightness: dict[str, Counter] = {}
    ghi_chu_lech_count = 0
    total_cells = 0
    for st in star_names:
        for br in BRANCHES_TVI:
            stc = ngu_hanh_nen.sao_tai_cung(st, br)
            lv = level_at(st, br) or "khong_ro"
            code = (stc.get("quan_he") or {}).get("code", "unknown")
            if stc.get("ghi_chu_lech"):
                ghi_chu_lech_count += 1
            rel_by_brightness.setdefault(lv, Counter())[code] += 1
            total_cells += 1

    return {
        "quan_he_25_antisym_ok": antisym_ok,
        "quan_he_counts": dict(sorted(qh_counts.items())),
        "che_hoa_valid_pairs": che_hoa_valid,
        "che_hoa_invariant_ok": che_hoa_invariant_ok,
        "sao_tai_cung_168_cells": total_cells,
        "ghi_chu_lech_count": ghi_chu_lech_count,
        "rel_by_brightness": {lv: dict(sorted(cnt.items())) for lv, cnt in sorted(rel_by_brightness.items())},
    }


def audit_bien_tap() -> dict:
    probes = [
        ("bại liệt nửa người", "severe"),
        ("tê liệt chân tay", "severe"),
        ("mù lòa cả hai mắt", "severe"),
        ("quyết liệt trong công việc", "benign"),
        ("cảm xúc mãnh liệt", "benign"),
        ("không hề mù quáng", "benign"),
        ("điểm mù nhận thức", "benign"),
        ("điếc không sợ súng", "benign_idiom"),
        ("câm lặng trước khó khăn", "benign_idiom"),
    ]
    rows = []
    for txt, kind in probes:
        rows.append({
            "text": txt,
            "kind": kind,
            "bien_tap_nang_loi": bool(bien_tap.NANG_LOI.search(txt)),
            "cross_school_benh_nang": cross_school.co_benh_nang(txt),
        })
    return {
        "nang_loi_vs_cross_school_probes": rows,
        "bien_tap_benign_fp": sum(1 for r in rows if r["kind"] != "severe" and r["bien_tap_nang_loi"]),
        "cross_school_benign_fp": sum(1 for r in rows if r["kind"] != "severe" and r["cross_school_benh_nang"]),
        "han_tat_don_count": len(bien_tap._HAN_TAT_DON),
        "han_tat_doi_count": len(bien_tap._HAN_TAT_DOI),
    }


def main() -> None:
    data = {
        "soat_bai": audit_soat_bai(),
        "ngu_hanh_nen": audit_ngu_hanh_nen(),
        "bien_tap": audit_bien_tap(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
