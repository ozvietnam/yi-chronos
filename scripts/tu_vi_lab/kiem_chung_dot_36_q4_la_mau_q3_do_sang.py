#!/usr/bin/env python3
"""Đợt 36 — Kiểm định tam giác nguồn gốc *Toàn Thư*:
1. Bảng 150 ô `Tử Vi(cục, ngày)` (Q2 tr.95–99) đối chiếu `engine/tu_vi/an_sao.tu_vi_position`.
2. Đối chiếu bảng độ sáng *Toàn Thư* Quyển 3 (`卷之三`, 130 ô / 14 chính tinh + 44 ô phụ tinh)
   với *Toàn Thư* Quyển 2 (`162` ô), *Tân Biên*, *Trung Châu* — kèm kiểm tra 10 cặp luật Đợt 29.
3. Đối chiếu toàn bộ 114 lá mẫu *Toàn Thư* Quyển 4 (`cuc_in`, `menh`, `tu_vi` và `12` ô `la_so_mau_12_o`)
   với `engine/tu_vi/an_sao.cast_la_so`.

Chỉ đọc dữ liệu có sẵn trong kho, tái lập 100%, xuất JSON sang
`docs/nghien-cuu-tu-vi/so-lieu-dot-36-q4-la-mau-q3-do-sang.json`.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so, tu_vi_position  # noqa: E402

CHI_HAN_TO_VI = {
    "子": "Tý", "丑": "Sửu", "寅": "Dần", "卯": "Mão",
    "辰": "Thìn", "巳": "Tỵ", "午": "Ngọ", "未": "Mùi",
    "申": "Thân", "酉": "Dậu", "戌": "Tuất", "亥": "Hợi",
}
CAN_HAN_TO_VI = {
    "甲": "Giáp", "乙": "Ất", "丙": "Bính", "丁": "Đinh", "戊": "Mậu",
    "己": "Kỷ", "庚": "Canh", "辛": "Tân", "壬": "Nhâm", "癸": "Quý",
}
CHI_ASC_TO_VI = {
    "ty": "Tý", "suu": "Sửu", "dan": "Dần", "mao": "Mão",
    "thin": "Thìn", "ti": "Tỵ", "ngo": "Ngọ", "mui": "Mùi",
    "than": "Thân", "dau": "Dậu", "tuat": "Tuất", "hoi": "Hợi",
}
CUC_HAN_TO_NUM = {"水二局": 2, "木三局": 3, "金四局": 4, "土五局": 5, "火六局": 6}
STAR_HAN_TO_VI = {
    "紫微": "Tử Vi", "紫": "Tử Vi",
    "天機": "Thiên Cơ", "天机": "Thiên Cơ", "機": "Thiên Cơ", "机": "Thiên Cơ",
    "太陽": "Thái Dương", "太阳": "Thái Dương", "日": "Thái Dương",
    "武曲": "Vũ Khúc", "武": "Vũ Khúc",
    "天同": "Thiên Đồng", "同": "Thiên Đồng",
    "廉貞": "Liêm Trinh", "廉贞": "Liêm Trinh", "廉": "Liêm Trinh", "貞": "Liêm Trinh", "贞": "Liêm Trinh",
    "天府": "Thiên Phủ", "府": "Thiên Phủ",
    "太陰": "Thái Âm", "太阴": "Thái Âm", "月": "Thái Âm",
    "貪狼": "Tham Lang", "贪狼": "Tham Lang", "貪": "Tham Lang", "贪": "Tham Lang",
    "巨門": "Cự Môn", "巨门": "Cự Môn", "巨": "Cự Môn",
    "天相": "Thiên Tướng", "相": "Thiên Tướng",
    "天梁": "Thiên Lương", "梁": "Thiên Lương",
    "七殺": "Thất Sát", "七杀": "Thất Sát", "殺": "Thất Sát", "杀": "Thất Sát",
    "破軍": "Phá Quân", "破军": "Phá Quân", "破": "Phá Quân",
}
TOI_LEVELS = {"ham", "bat_dac"}


def _flatten_q2(tbl: dict) -> dict[tuple[str, str], str]:
    abbr = tbl["chu_viet_tat"]
    out: dict[tuple[str, str], str] = {}
    for lv, br_map in tbl["hinh"].items():
        for br_a, chars in br_map.items():
            for ch in chars:
                if ch in abbr:
                    out[(abbr[ch], CHI_ASC_TO_VI[br_a])] = lv
    return out


def _flatten_theo_sao(tbl: dict) -> dict[tuple[str, str], str]:
    norm_map = {
        "miếu": "mieu", "vượng": "vuong", "đắc": "dac",
        "lợi": "loi", "bình": "binh", "hãm": "ham",
    }
    out: dict[tuple[str, str], str] = {}
    for st, lvm in tbl["theo_sao"].items():
        for lv, brs in lvm.items():
            norm = "bat_dac" if "bất" in lv else norm_map.get(lv, lv)
            for br in brs:
                out[(st, br)] = norm
    return out


def audit_150_cells() -> dict:
    tv = json.loads((ROOT / "data/tu_dien_co_nguon/tu_vi_theo_cuc_va_ngay_toan_thu.json").read_text(encoding="utf-8"))
    matched = 0
    mismatches = []
    for cuc_han, obj in tv["cuc"].items():
        cuc_num = CUC_HAN_TO_NUM[cuc_han]
        seen_days: set[int] = set()
        for br_han, days in obj["cung"].items():
            expected_vi = CHI_HAN_TO_VI[br_han]
            for day in days:
                seen_days.add(day)
                actual_vi = BRANCHES_TVI[tu_vi_position(cuc_num, day)]
                if actual_vi == expected_vi:
                    matched += 1
                else:
                    mismatches.append({"cuc": cuc_han, "day": day, "book": expected_vi, "engine": actual_vi})
        if seen_days != set(range(1, 31)):
            raise ValueError(f"{cuc_han} missing days: {sorted(set(range(1, 31)) - seen_days)}")
    return {"total_cells": 150, "matched": matched, "mismatches": mismatches}


def audit_q3_brightness() -> dict:
    q3_raw = json.loads((ROOT / "data/tu_dien_co_nguon/do_sang_toan_thu_zh_quyen3.json").read_text(encoding="utf-8"))
    q2_raw = json.loads((ROOT / "data/tu_vi/do_sang_toan_thu_zh.json").read_text(encoding="utf-8"))
    tb_raw = json.loads((ROOT / "data/tu_vi/do_sang_tan_bien.json").read_text(encoding="utf-8"))
    tc_raw = json.loads((ROOT / "data/tu_vi/do_sang_trung_chau.json").read_text(encoding="utf-8"))

    chinh = sorted(q2_raw["chinh_tinh"])
    chinh_set = set(chinh)
    m_q3 = {(r["sao"], CHI_ASC_TO_VI[r["chi"]]): r["muc"] for r in q3_raw["o"] if r["sao"] in chinh_set}
    aux_counts = dict(sorted(Counter(r["sao"] for r in q3_raw["o"] if r["sao"] not in chinh_set).items()))
    m_q2 = {k: v for k, v in _flatten_q2(q2_raw).items() if k[0] in chinh_set}
    m_tb = {k: v for k, v in _flatten_theo_sao(tb_raw).items() if k[0] in chinh_set}
    m_tc = {k: v for k, v in _flatten_theo_sao(tc_raw).items() if k[0] in chinh_set}

    all_168 = [(s, b) for s in chinh for b in BRANCHES_TVI]
    # Đợt 29 ghi nhận 7 ô không phân xử được ở Q2: 6 ô khong_ghi + 1 ô ghi_hai_lan (Phá Quân@Mùi)
    ghi_chu_ban_in = q2_raw.get("ghi_chu_ban_in") or []
    ambiguous_q2 = [
        f"{g['sao']}@{CHI_ASC_TO_VI[g['chi']]}"
        for g in ghi_chu_ban_in if g.get("loai") == "ghi_hai_lan"
    ]
    missing_q2 = [f"{s}@{b}" for (s, b) in all_168 if (s, b) not in m_q2]
    filled_by_q3 = [
        {"star": s, "branch": b, "q3": m_q3[(s, b)], "tan_bien": m_tb.get((s, b)), "trung_chau": m_tc.get((s, b))}
        for (s, b) in all_168 if (s, b) not in m_q2 and (s, b) in m_q3
    ]
    still_missing_both = [f"{s}@{b}" for (s, b) in all_168 if (s, b) not in m_q2 and (s, b) not in m_q3]

    q2_vs_q3_diffs = []
    q2_q3_same = 0
    for (s, b), v3 in sorted(m_q3.items()):
        v2 = m_q2.get((s, b))
        if v2 is None:
            continue
        if v2 == v3:
            q2_q3_same += 1
        else:
            q2_vs_q3_diffs.append({
                "star": s, "branch": b, "q2": v2, "q3": v3,
                "tan_bien": m_tb.get((s, b)), "trung_chau": m_tc.get((s, b)),
                "q3_agrees_tc": m_tc.get((s, b)) == v3,
                "q2_agrees_tc": m_tc.get((s, b)) == v2,
                "q3_agrees_tb": m_tb.get((s, b)) == v3,
                "q2_agrees_tb": m_tb.get((s, b)) == v2,
            })

    diff_tally = {
        "q3_eq_tc": sum(1 for r in q2_vs_q3_diffs if r["q3_agrees_tc"]),
        "q2_eq_tc": sum(1 for r in q2_vs_q3_diffs if r["q2_agrees_tc"]),
        "neither_tc": sum(1 for r in q2_vs_q3_diffs if not r["q3_agrees_tc"] and not r["q2_agrees_tc"]),
        "q3_eq_tb": sum(1 for r in q2_vs_q3_diffs if r["q3_agrees_tb"]),
        "q2_eq_tb": sum(1 for r in q2_vs_q3_diffs if r["q2_agrees_tb"]),
        "neither_tb": sum(1 for r in q2_vs_q3_diffs if not r["q3_agrees_tb"] and not r["q2_agrees_tb"]),
    }

    agreement = {}
    for label, other in (("toan_thu_q2", m_q2), ("tan_bien", m_tb), ("trung_chau", m_tc)):
        overlap = sum(1 for k in m_q3 if k in other)
        same = sum(1 for k in m_q3 if k in other and other[k] == m_q3[k])
        agreement[label] = {"same": same, "overlap": overlap, "pct": round(100.0 * same / overlap, 2)}

    # Đối chiếu các sao bị báo '0/12 tối' ở Q2 (Đợt 29: Vũ Khúc & Thất Sát)
    q3_toi_counts = {
        s: sorted(b for (st, b), lv in m_q3.items() if st == s and lv in TOI_LEVELS)
        for s in ("Vũ Khúc", "Thất Sát", "Phá Quân", "Thiên Cơ", "Thiên Lương", "Thiên Đồng", "Thái Dương", "Thái Âm")
    }
    q2_toi_counts = {
        s: sorted(b for (st, b), lv in m_q2.items() if st == s and lv in TOI_LEVELS)
        for s in q3_toi_counts
    }

    return {
        "q3_chinh_tinh_cells": len(m_q3),
        "q3_aux_star_cells": aux_counts,
        "q2_chinh_tinh_cells": len(m_q2),
        "q2_missing_cells": missing_q2,
        "q2_ambiguous_double_print": ambiguous_q2,
        "q2_missing_filled_by_q3": filled_by_q3,
        "missing_in_both_q2_q3": still_missing_both,
        "q2_vs_q3_overlap": q2_q3_same + len(q2_vs_q3_diffs),
        "q2_vs_q3_same": q2_q3_same,
        "q2_vs_q3_diffs": q2_vs_q3_diffs,
        "q2_vs_q3_diff_tally": diff_tally,
        "q3_pairwise_agreement": agreement,
        "toi_cells_q3": q3_toi_counts,
        "toi_cells_q2": q2_toi_counts,
    }


def audit_114_q4_charts() -> dict:
    lm = json.loads((ROOT / "data/tu_dien_co_nguon/la_so_mau_toan_thu_quyen4.json").read_text(encoding="utf-8"))
    lm12 = json.loads((ROOT / "data/tu_dien_co_nguon/la_so_mau_12_o_toan_thu_quyen4.json").read_text(encoding="utf-8"))
    by_key_12 = {(r["trang_tep"], r["ben"], r["ten"]): r["sao"] for r in lm12["la"]}

    phan_xu_counts = Counter()
    cuc_ok = cuc_diff = menh_ok = menh_diff = tv_ok = tv_diff = skipped = 0
    box_total_checked = box_exact_14 = 0
    box_star_matches = box_star_total = 0
    cuc_discrepancies = []
    menh_discrepancies = []
    tv_discrepancies = []
    box_discrepancies = []

    # So đối chiếu 14 chính tinh trong 12 ô `la_so_mau_12_o`
    # Dạng dữ liệu thật: {tên_sao_Hán: chuỗi_chi}; chỉ chấm các ô đơn trị len(chi_str) == 1,
    # ghi nhận rõ số mục đa trị (nhiễu OCR hoặc chữ trùng) để không làm bẩn mẫu số.
    chinh_names = {
        "紫微": "Tử Vi", "天機": "Thiên Cơ", "天机": "Thiên Cơ",
        "太陽": "Thái Dương", "太阳": "Thái Dương", "武曲": "Vũ Khúc",
        "天同": "Thiên Đồng", "廉貞": "Liêm Trinh", "廉贞": "Liêm Trinh",
        "天府": "Thiên Phủ", "太陰": "Thái Âm", "太阴": "Thái Âm",
        "貪狼": "Tham Lang", "贪狼": "Tham Lang", "巨門": "Cự Môn", "巨门": "Cự Môn",
        "天相": "Thiên Tướng", "天梁": "Thiên Lương",
        "七殺": "Thất Sát", "七杀": "Thất Sát", "破軍": "Phá Quân", "破军": "Phá Quân",
    }
    box_multi_ocr = 0
    box_total_checked = box_exact_14 = 0
    box_star_matches = box_star_total = 0
    for x in lm["la"]:
        loai = (x.get("phan_xu") or {}).get("loai", "khong_ghi_loi")
        phan_xu_counts[loai] += 1
        if not all(x.get(k) for k in ("nam_can", "nam_chi", "thang", "ngay", "gio")):
            skipped += 1
            continue
        gender = "nam" if "男" in (x.get("am_duong_gioi") or "") else "nữ"
        ls = cast_la_so(
            lunar_month=int(x["thang"]), lunar_day=int(x["ngay"]),
            hour_branch=CHI_HAN_TO_VI[x["gio"]],
            year_stem=CAN_HAN_TO_VI[x["nam_can"]],
            year_branch=CHI_HAN_TO_VI[x["nam_chi"]],
            gender=gender,
        )
        if CUC_HAN_TO_NUM.get(x.get("cuc_in")) == ls["cuc"]:
            cuc_ok += 1
        else:
            cuc_diff += 1
            cuc_discrepancies.append({
                "trang_in": x["trang_in"], "ten": x["ten"],
                "cuc_in": x.get("cuc_in"), "cuc_may": ls["cuc"],
                "thang_nhuan": bool(x.get("thang_nhuan")), "phan_xu": loai,
            })
        lv = x.get("la_ve") or {}
        if lv.get("menh") in CHI_HAN_TO_VI:
            if CHI_HAN_TO_VI[lv["menh"]] == ls["menh_branch"]:
                menh_ok += 1
            else:
                menh_diff += 1
                menh_discrepancies.append({
                    "trang_in": x["trang_in"], "ten": x["ten"],
                    "menh_ve": CHI_HAN_TO_VI[lv["menh"]], "menh_may": ls["menh_branch"],
                    "thang_nhuan": bool(x.get("thang_nhuan")), "phan_xu": loai,
                })
        if lv.get("tu_vi") in CHI_HAN_TO_VI:
            tv_may = BRANCHES_TVI[ls["chinh_tinh"]["Tử Vi"]]
            if CHI_HAN_TO_VI[lv["tu_vi"]] == tv_may:
                tv_ok += 1
            else:
                tv_diff += 1
                tv_discrepancies.append({
                    "trang_in": x["trang_in"], "ten": x["ten"],
                    "tu_vi_ve": CHI_HAN_TO_VI[lv["tu_vi"]], "tu_vi_may": tv_may,
                    "phan_xu": loai,
                    "lech_ngay": lv.get("lech_ngay"),
                })
        sao_12 = by_key_12.get((x["trang_tep"], x["ben"], x["ten"]))
        if isinstance(sao_12, dict):
            drawn_chinh: dict[str, str] = {}
            for st_raw, chi_str in sao_12.items():
                st_vi = chinh_names.get(st_raw)
                if not st_vi or not isinstance(chi_str, str):
                    continue
                if len(chi_str) != 1 or chi_str not in CHI_HAN_TO_VI:
                    box_multi_ocr += 1
                    continue
                drawn_chinh[st_vi] = CHI_HAN_TO_VI[chi_str]
            if drawn_chinh:
                box_total_checked += 1
                chart_mismatch = []
                for st_vi, br_drawn in sorted(drawn_chinh.items()):
                    box_star_total += 1
                    br_may = BRANCHES_TVI[ls["chinh_tinh"][st_vi]]
                    if br_drawn == br_may:
                        box_star_matches += 1
                    else:
                        chart_mismatch.append(f"{st_vi}:{br_drawn}->{br_may}")
                if not chart_mismatch:
                    box_exact_14 += 1
                else:
                    box_discrepancies.append({
                        "trang_in": x["trang_in"], "ten": x["ten"],
                        "phan_xu": loai, "n_stars_drawn": len(drawn_chinh),
                        "diffs": chart_mismatch,
                    })

    return {
        "total_charts": len(lm["la"]),
        "evaluated": len(lm["la"]) - skipped,
        "skipped": skipped,
        "phan_xu_counts": dict(sorted(phan_xu_counts.items())),
        "cuc_match": cuc_ok,
        "cuc_diff": cuc_diff,
        "menh_match": menh_ok,
        "menh_diff": menh_diff,
        "tu_vi_match": tv_ok,
        "tu_vi_diff": tv_diff,
        "cuc_discrepancies": cuc_discrepancies,
        "menh_discrepancies": menh_discrepancies,
        "tv_discrepancies": tv_discrepancies,
        "box12_charts_checked": box_total_checked,
        "box12_charts_exact": box_exact_14,
        "box12_star_matches": box_star_matches,
        "box12_star_total": box_star_total,
        "box12_multi_ocr_skipped": box_multi_ocr,
        "box12_discrepancies": box_discrepancies,
    }


def main() -> None:
    out = {
        "batch": "dot_36_q4_la_mau_va_q3_do_sang",
        "table_150_tu_vi": audit_150_cells(),
        "brightness_q2_vs_q3": audit_q3_brightness(),
        "sample_charts_114_q4": audit_114_q4_charts(),
    }
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-36-q4-la-mau-q3-do-sang.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"150-cell table: {out['table_150_tu_vi']['matched']}/150")
    b = out["brightness_q2_vs_q3"]
    print(f"Q3 vs Q2: {b['q2_vs_q3_same']}/{b['q2_vs_q3_overlap']} same, {len(b['q2_vs_q3_diffs'])} diffs, filled {len(b['q2_missing_filled_by_q3'])}/{len(b['q2_missing_cells'])}, both_missing={b['missing_in_both_q2_q3']}")
    print("Q3 pairwise:", b["q3_pairwise_agreement"])
    print("toi Vũ Khúc Q2/Q3:", b["toi_cells_q2"]["Vũ Khúc"], b["toi_cells_q3"]["Vũ Khúc"])
    print("toi Thất Sát Q2/Q3:", b["toi_cells_q2"]["Thất Sát"], b["toi_cells_q3"]["Thất Sát"])
    c = out["sample_charts_114_q4"]
    print(f"114 charts: eval={c['evaluated']} skip={c['skipped']} cuc={c['cuc_match']}/{c['evaluated']} menh={c['menh_match']}/{c['menh_match']+c['menh_diff']} tv={c['tu_vi_match']}/{c['tu_vi_match']+c['tu_vi_diff']}")
    print(f"box12: charts_exact={c['box12_charts_exact']}/{c['box12_charts_checked']} stars={c['box12_star_matches']}/{c['box12_star_total']}")


if __name__ == "__main__":
    main()
