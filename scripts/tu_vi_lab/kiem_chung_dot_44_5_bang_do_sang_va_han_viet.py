#!/usr/bin/env python3
"""Đợt 44 — Cây phả hệ 5 bảng Độ Sáng & đối chiếu `han_viet.json` ↔ Lục Thư.

1. Ma trận `5` bảng độ sáng (`TT_Q2`, `TT_Q3`, `TB`, `TC`, `LGCT` — `10` cặp đối chiếu)
   cả mức chi tiết lẫn cực tính (`sáng` / `bình` / `tối`), loại bỏ ô `ghi_hai_lan` của Q2
   (`Phá Quân@Mùi`) nhất quán với Đợt 29 và Đợt 36.
2. Phân tích ô lệch duy nhất giữa `TB` và `LGCT` (`Thái Âm@Dần`: `hãm` vs `miếu`,
   đối chiếu 5 bảng tại cả `Dần` lẫn `Dậu`).
3. Đối chiếu `109` chữ trong `data/tu_dien_co_nguon/han_viet.json` (`am_tung_chu`)
   với `engine/yi_wiki/packs/pack_tu_dien_luc_thu_hu_tu.json` (`101/109 = 92,66%`,
   bóc rõ `3` lỗi gióng dịch nghĩa/lệch từ vs `5` dị âm/chính tả).

Chỉ đọc dữ liệu có sẵn trong kho, tái lập 100%.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHI_ASC = {
    "ty": "Tý", "suu": "Sửu", "dan": "Dần", "mao": "Mão",
    "thin": "Thìn", "ti": "Tỵ", "ngo": "Ngọ", "mui": "Mùi",
    "than": "Thân", "dau": "Dậu", "tuat": "Tuất", "hoi": "Hợi",
}
POLARITY = {
    "mieu": "sang", "vuong": "sang", "dac": "sang", "loi": "sang",
    "binh": "binh", "nhàn": "binh",
    "ham": "toi", "bat_dac": "toi",
}
# Quy ước phụ để đo độ nhạy so với `engine/tu_vi/mieu_vuong_ham.py` (`_nhom()` xếp `lợi` vào `giua`/`binh`).
POLARITY_LOI_BINH = {**POLARITY, "loi": "binh"}


def _flat_hinh(tbl: dict) -> dict[tuple[str, str], str]:
    abbr = tbl["chu_viet_tat"]
    amb = {
        (g["sao"], CHI_ASC[g["chi"]])
        for g in (tbl.get("ghi_chu_ban_in") or [])
        if g.get("loai") == "ghi_hai_lan"
    }
    out: dict[tuple[str, str], str] = {}
    for lv, bm in tbl["hinh"].items():
        for br_a, cs in bm.items():
            for ch in cs:
                if ch in abbr:
                    k = (abbr[ch], CHI_ASC[br_a])
                    if k not in amb:
                        out[k] = lv
    return out


def _flat_ts(tbl: dict) -> dict[tuple[str, str], str]:
    nm = {"miếu": "mieu", "vượng": "vuong", "đắc": "dac", "lợi": "loi", "bình": "binh", "hãm": "ham"}
    out: dict[tuple[str, str], str] = {}
    for st, lvm in tbl["theo_sao"].items():
        for lv, brs in lvm.items():
            norm = "bat_dac" if "bất" in lv else nm.get(lv, lv)
            for br in brs:
                out[(st, br)] = norm
    return out


def build_report() -> dict:
    q2 = json.loads((ROOT / "data/tu_vi/do_sang_toan_thu_zh.json").read_text(encoding="utf-8"))
    q3 = json.loads((ROOT / "data/tu_dien_co_nguon/do_sang_toan_thu_zh_quyen3.json").read_text(encoding="utf-8"))
    tb = json.loads((ROOT / "data/tu_vi/do_sang_tan_bien.json").read_text(encoding="utf-8"))
    tc = json.loads((ROOT / "data/tu_vi/do_sang_trung_chau.json").read_text(encoding="utf-8"))
    lg = json.loads((ROOT / "data/tu_dien_co_nguon/do_sang_luan_giai_chinh_tinh.json").read_text(encoding="utf-8"))

    chinh = set(q2["chinh_tinh"])
    tables = {
        "TT_Q2": {k: v for k, v in _flat_hinh(q2).items() if k[0] in chinh},
        "TT_Q3": {(r["sao"], CHI_ASC[r["chi"]]): r["muc"] for r in q3["o"] if r["sao"] in chinh},
        "TB": {k: v for k, v in _flat_ts(tb).items() if k[0] in chinh},
        "TC": {k: v for k, v in _flat_ts(tc).items() if k[0] in chinh},
        "LGCT": {k: v for k, v in _flat_hinh(lg).items() if k[0] in chinh},
    }
    names = list(tables.keys())
    pairwise = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            ov = [k for k in tables[a] if k in tables[b]]
            eq = sum(1 for k in ov if tables[a][k] == tables[b][k])
            eq_pol = sum(1 for k in ov if POLARITY.get(tables[a][k]) == POLARITY.get(tables[b][k]))
            pairwise.append({
                "a": a, "b": b, "overlap": len(ov),
                "exact_same": eq, "exact_pct": round(100.0 * eq / len(ov), 2),
                "polarity_same": eq_pol, "polarity_pct": round(100.0 * eq_pol / len(ov), 2),
            })

    all_5_present = 0
    unanimous_exact = 0
    unanimous_pol = 0
    unanimous_pol_loi_binh = 0
    for k in sorted(tables["TB"]):
        vals = [tables[n][k] for n in names if k in tables[n]]
        if len(vals) == 5:
            all_5_present += 1
            if len(set(vals)) == 1:
                unanimous_exact += 1
            if len({POLARITY.get(v) for v in vals}) == 1:
                unanimous_pol += 1
            if len({POLARITY_LOI_BINH.get(v) for v in vals}) == 1:
                unanimous_pol_loi_binh += 1

    # Đo độ nhạy cực tính nếu xếp `lợi` -> `binh` (như `_nhom()` của `mieu_vuong_ham.py`)
    pairwise_loi_binh = {}
    for row in pairwise:
        a, b = row["a"], row["b"]
        ov = [k for k in tables[a] if k in tables[b]]
        eq_lb = sum(1 for k in ov if POLARITY_LOI_BINH.get(tables[a][k]) == POLARITY_LOI_BINH.get(tables[b][k]))
        if eq_lb != row["polarity_same"]:
            pairwise_loi_binh[f"{a}__{b}"] = {
                "polarity_same": eq_lb,
                "overlap": len(ov),
                "polarity_pct": round(100.0 * eq_lb / len(ov), 2),
            }

    thai_am_check = {
        br: {n: tables[n].get(("Thái Âm", br)) for n in names}
        for br in ("Dần", "Dậu", "Tuất", "Hợi")
    }
    thai_am_lg_quote = lg["o"]["Thái Âm"]["dan"]
    q2_lech_hinh_thai_am_dan = [
        x for x in (q2.get("loi_quyen_2", {}).get("lech_hinh") or [])
        if x.get("sao") == "Thái Âm" and x.get("chi") == "dan"
    ]
    lgct_missing_by_star = {}
    for star in sorted(chinh):
        present = sum(1 for br in CHI_ASC.values() if (star, br) in tables["LGCT"])
        if present < 12:
            lgct_missing_by_star[star] = 12 - present

    # Đối chiếu han_viet.json với từ điển Lục Thư
    # Lưu ý: giản thể `阁` có 2 chữ phồn thể (`閣->các`, `閤->cáp`); `setdefault` chọn mục xuất hiện trước (`các`).
    hv = json.loads((ROOT / "data/tu_dien_co_nguon/han_viet.json").read_text(encoding="utf-8"))
    pack = json.loads((ROOT / "engine/yi_wiki/packs/pack_tu_dien_luc_thu_hu_tu.json").read_text(encoding="utf-8"))
    by_ch: dict[str, str] = {}
    for e in pack["characters"]:
        by_ch[e["char"]] = e["hanViet"]
        by_ch.setdefault(e["simplifiedChar"], e["hanViet"])

    hv_eq = 0
    hv_diffs = []
    hv_missing = []
    for ch, info in sorted(hv["am_tung_chu"].items()):
        am_hv = info["am"]
        am_lt = by_ch.get(ch)
        if am_lt is None:
            hv_missing.append(ch)
            continue
        if am_hv.lower().strip() == am_lt.lower().strip():
            hv_eq += 1
        else:
            hv_diffs.append({
                "char": ch,
                "han_viet_stat": am_hv,
                "luc_thu": am_lt,
                "so_cap": info.get("so_cap"),
                "phieu": info.get("phieu"),
            })

    return {
        "batch": "dot_44_5_bang_do_sang_va_han_viet",
        "table_sizes": {n: len(tables[n]) for n in names},
        "pairwise_10": pairwise,
        "all_5_present_cells": all_5_present,
        "unanimous_exact_cells": unanimous_exact,
        "unanimous_polarity_cells": unanimous_pol,
        "polarity_loi_binh_sensitivity": {
            "unanimous_polarity_cells": unanimous_pol_loi_binh,
            "changed_pairs": pairwise_loi_binh,
        },
        "lgct_missing_by_star": lgct_missing_by_star,
        "thai_am_dan_dau_tuat_hoi": thai_am_check,
        "thai_am_lgct_quote_dan": thai_am_lg_quote,
        "tt_q2_lech_hinh_thai_am_dan": q2_lech_hinh_thai_am_dan,
        "han_viet_vs_luc_thu": {
            "total_chars_in_han_viet": len(hv["am_tung_chu"]),
            "matched_in_luc_thu": hv_eq,
            "overlap": hv_eq + len(hv_diffs),
            "agreement_pct": round(100.0 * hv_eq / (hv_eq + len(hv_diffs)), 2),
            "missing_in_luc_thu": hv_missing,
            "han_viet_cap_summary": {
                "total_cap": len(hv["cap"]),
                "tu_kiem": hv["tu_kiem"],
                "so_tu_chac": hv["so_tu_chac"],
            },
            "diffs": hv_diffs,
        },
    }


def main() -> None:
    out = build_report()
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-44-5-bang-do-sang-va-han-viet.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("sizes:", out["table_sizes"])
    print(f"all5={out['all_5_present_cells']} exact={out['unanimous_exact_cells']} pol={out['unanimous_polarity_cells']}")
    for r in out["pairwise_10"]:
        print(f"  {r['a']:5s} vs {r['b']:5s}: {r['exact_same']:3d}/{r['overlap']:3d} ({r['exact_pct']:6.2f}%) | pol {r['polarity_same']:3d}/{r['overlap']:3d} ({r['polarity_pct']:6.2f}%)")
    print("thai_am:", out["thai_am_dan_dau_tuat_hoi"])
    h = out["han_viet_vs_luc_thu"]
    print(f"han_viet vs luc_thu: {h['matched_in_luc_thu']}/{h['overlap']} ({h['agreement_pct']}%) diffs={h['diffs']}")


if __name__ == "__main__":
    main()
