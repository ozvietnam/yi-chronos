#!/usr/bin/env python3
"""Đợt 51 — Kiểm toán liên tệp `Chiếu Đởm Kinh` & `Nhập Cốt Tiên Kinh` (Q4 `18` Phi Tinh).

Chỉ đọc 4 tệp JSON trong `data/tu_vi/`, tái lập 100%:
1. `chieu_dom_kinh_18_phi_tinh.json`: `9` Dương + `9` Âm = `18` Phi Tinh (`6` Dương + `6` Âm cung).
2. `chieu_dom_kinh_12cung_x_18sao.json`: `10` cung (`203` câu phú `hv` + `lg`), dải trang PDF,
   kiểm tra câu trống, trùng `(page, line_id)`, độ phủ theo cung (`Tướng Mạo` = `38` vs `Điền Trạch` = `6`).
3. `chieu_dom_kinh_cach_cuc.json`: `6` cách cục riêng, kiểm tra phân cực `polarity` và trường rỗng.
4. `nhap_cot_tien_kinh_tong_doan.json`: `18` tổng đoán tứ ngôn + `4` luật phối hợp,
   phân bố `category`, đối chiếu trực tiếp tên sao với `18` tên rút gọn của `Chiếu Đởm Kinh`
   (kiểm rõ các ca gộp/chồng tên như `Phúc Lộc` vs `Phúc` + `Lộc`, `Khố Quán` vs `Khố` + `Quán`).
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LEAK_CHECK_RE = re.compile(r"/home/|192\.168\.")


def build_report() -> dict:
    p18 = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_18_phi_tinh.json").read_text("utf-8"))
    p12 = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json").read_text("utf-8"))
    pcc = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_cach_cuc.json").read_text("utf-8"))
    pnc = json.loads((ROOT / "data/tu_vi/nhap_cot_tien_kinh_tong_doan.json").read_text("utf-8"))

    duong_18 = [(x["id"], x["name_vi"], x["name_zh"]) for x in p18["phi_tinh_9_duong"]]
    am_18 = [(x["id"], x["name_vi"], x["name_zh"]) for x in p18["phi_tinh_9_am"]]
    all_18_tokens = [x[1] for x in duong_18 + am_18]

    # 12 cung x 18 sao (203 câu phú theo cung)
    cung_rules = p12["cung_rules"]
    by_palace = {}
    pages = []
    seen_page_line = Counter()
    empty_hv = 0
    empty_lg = 0
    total_rules = 0
    for cname, obj in cung_rules.items():
        rules = obj["rules"]
        total_rules += len(rules)
        pal_pages = [r["page"] for r in rules if isinstance(r.get("page"), int)]
        pages.extend(pal_pages)
        for r in rules:
            seen_page_line[(r.get("page"), r.get("line_id"))] += 1
            if not (r.get("hv") or "").strip():
                empty_hv += 1
            if not (r.get("lg") or "").strip():
                empty_lg += 1
        by_palace[cname] = {
            "count": len(rules),
            "page_min": min(pal_pages) if pal_pages else None,
            "page_max": max(pal_pages) if pal_pages else None,
        }
    dup_page_lines = [
        {"page": pg, "line_id": lid, "count": n}
        for (pg, lid), n in sorted(seen_page_line.items())
        if n > 1
    ]

    # 6 cách cục riêng
    cc_list = pcc["cach_cuc"]
    cc_pol = Counter(x.get("polarity") for x in cc_list)
    cc_empty_fields = sum(1 for x in cc_list if not (x.get("name_vi") and x.get("source_quote_hv")))

    # 18 tổng đoán Nhập Cốt Tiên Kinh
    nc_list = pnc["per_star_tong_doan"]
    nc_names = [x["star"] for x in nc_list]
    nc_cats = Counter(x.get("category") for x in nc_list)
    nc_empty_quote = sum(1 for x in nc_list if not (x.get("verdict_quote_hv") or "").strip())

    # Kiểm từng sao rút gọn của Chiếu Đởm xuất hiện trong tên sao nào của Nhập Cốt
    cd_to_nc_hits = {}
    for tok in all_18_tokens:
        hits = [nm for nm in nc_names if tok in nm]
        cd_to_nc_hits[tok] = hits
    unmatched_cd = sorted(k for k, v in cd_to_nc_hits.items() if not v)
    ambiguous_cd = {k: v for k, v in sorted(cd_to_nc_hits.items()) if len(v) > 1}

    return {
        "batch": "dot_51_chieu_dom_nhap_cot_audit",
        "phi_tinh_18": {
            "duong_count": len(duong_18),
            "am_count": len(am_18),
            "duong_palaces": p18["duong_palaces"],
            "am_palaces": p18["am_palaces"],
            "duong_stars": [x[1] for x in duong_18],
            "am_stars": [x[1] for x in am_18],
            "reconciliation_keys": sorted((p18.get("star_name_reconciliation_2026_06_23") or {}).keys()),
        },
        "cung_10_rules": {
            "palace_count": len(cung_rules),
            "missing_standard_palaces": ["Mệnh", "Tài Bạch"],
            "renamed_palace_note": "Tướng Mạo",
            "total_rules": total_rules,
            "page_min": min(pages),
            "page_max": max(pages),
            "empty_hv": empty_hv,
            "empty_lg": empty_lg,
            "dup_page_line_count": len(dup_page_lines),
            "dup_page_lines": dup_page_lines[:10],
            "by_palace": by_palace,
        },
        "cach_cuc_6": {
            "count": len(cc_list),
            "polarity_counts": dict(sorted(cc_pol.items())),
            "empty_fields": cc_empty_fields,
        },
        "nhap_cot_18": {
            "per_star_count": len(nc_list),
            "combination_rules_count": len(pnc["combination_rules"]),
            "category_counts": dict(sorted(nc_cats.items())),
            "empty_quote_count": nc_empty_quote,
            "star_names": nc_names,
            "unmatched_cd18_tokens": unmatched_cd,
            "ambiguous_cd18_tokens": ambiguous_cd,
        },
    }


def main() -> None:
    out = build_report()
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-51-chieu-dom-nhap-cot.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    c, cc, nc = out["cung_10_rules"], out["cach_cuc_6"], out["nhap_cot_18"]
    print(f"cung_10: {c['palace_count']} palaces, {c['total_rules']} rules, p{c['page_min']}-p{c['page_max']}, empty={c['empty_hv']}/{c['empty_lg']}, dup_pl={c['dup_page_line_count']}")
    print(f"cach_cuc_6: {cc['count']} pol={cc['polarity_counts']} empty={cc['empty_fields']}")
    print(f"nhap_cot_18: {nc['per_star_count']} stars, comb={nc['combination_rules_count']}, cats={nc['category_counts']}, empty_q={nc['empty_quote_count']}")
    print("  unmatched_cd18:", nc["unmatched_cd18_tokens"])
    print("  ambiguous_cd18:", nc["ambiguous_cd18_tokens"])


if __name__ == "__main__":
    main()
