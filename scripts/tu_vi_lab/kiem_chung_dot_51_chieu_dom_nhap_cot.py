#!/usr/bin/env python3
"""Đợt 51 — Kiểm toán liên tệp `Chiếu Đởm Kinh` & `Nhập Cốt Tiên Kinh` (Q4 `18` Phi Tinh).

Chỉ đọc 4 tệp JSON trong `data/tu_vi/`, tái lập 100%:
1. `chieu_dom_kinh_18_phi_tinh.json`: `9` Dương + `9` Âm = `18` Phi Tinh (`6` Dương + `6` Âm cung).
2. `chieu_dom_kinh_12cung_x_18sao.json`: `10` cung (`9` tên chuẩn + `Tướng Mạo` = cổ danh
   cung `Phụ Mẫu`, đối chiếu động thiếu `Mệnh` và `Tài Bạch`), `203` dòng thô (`p279–p286`)
   tách bạch **`18` dòng nhãn/tiêu đề/số trang** (`2` dòng nằm trong đoạn tràn `Tử Vi`),
   **`20` dòng luận riêng sao `Tử Vi`** ở cuối `Tướng Mạo` (`p286 r007–r024`), và
   **`167` dòng nội dung cung thuần** (`20 + 16 + 167 = 203`).
3. `chieu_dom_kinh_cach_cuc.json`: `6` cách cục riêng, kiểm tra phân cực `polarity` và trường rỗng.
4. `nhap_cot_tien_kinh_tong_doan.json`: `18` tổng đoán tứ ngôn + `4` luật phối hợp,
   phân bố `category`, `cat_tinh_classification` (`Nhật (Thái Dương)`), và kiểm khớp chuỗi con
   với `18` tên ngắn *Chiếu Đởm Kinh* (`Khố` chứa trong `Thiên Khốc` do trùng chuỗi ký tự).
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STD_12_PALACES = [
    "Mệnh", "Huynh Đệ", "Phu Thê", "Tử Tức", "Tài Bạch", "Tật Ách",
    "Thiên Di", "Nô Bộc", "Quan Lộc", "Điền Trạch", "Phúc Đức", "Phụ Mẫu",
]
NOISE_RE = re.compile(
    r"^(?:Tử Vi [Đđ]ẩu [Ss]ố\.?|Ca viết:|Thi viết:|Lục viết:|Lục nhật:|"
    r"Tương tiết thuyết Dịch kim thư.*|Khang thị thuyết mạn kim thư\.?|\d+)$"
)


def build_report() -> dict:
    p18 = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_18_phi_tinh.json").read_text("utf-8"))
    p12 = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json").read_text("utf-8"))
    pcc = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_cach_cuc.json").read_text("utf-8"))
    pnc = json.loads((ROOT / "data/tu_vi/nhap_cot_tien_kinh_tong_doan.json").read_text("utf-8"))

    duong_18 = [(x["id"], x["name_vi"], x["name_zh"]) for x in p18["phi_tinh_9_duong"]]
    am_18 = [(x["id"], x["name_vi"], x["name_zh"]) for x in p18["phi_tinh_9_am"]]
    all_18_tokens = [x[1] for x in duong_18 + am_18]

    # 12 cung x 18 sao (203 dòng thô, tách tạp âm tiêu đề/nhãn/số trang & đoạn sao Tử Vi cuối Tướng Mạo)
    cung_rules = p12["cung_rules"]
    present_mapped = set(cung_rules.keys())
    if "Tướng Mạo" in present_mapped:
        present_mapped.discard("Tướng Mạo")
        present_mapped.add("Phụ Mẫu")
    missing_std = [p for p in STD_12_PALACES if p not in present_mapped]

    by_palace = {}
    pages = []
    seen_page_line = Counter()
    empty_hv = 0
    empty_lg = 0
    total_rules = 0
    noise_rows = []
    tu_vi_spillover_count = 0
    for cname, obj in cung_rules.items():
        rules = obj["rules"]
        total_rules += len(rules)
        pal_pages = [r["page"] for r in rules if isinstance(r.get("page"), int)]
        pages.extend(pal_pages)
        pal_noise = 0
        pal_spill = 0
        for idx, r in enumerate(rules):
            hv = (r.get("hv") or "").strip()
            lg = (r.get("lg") or "").strip()
            seen_page_line[(r.get("page"), r.get("line_id"))] += 1
            if not hv:
                empty_hv += 1
            if not lg:
                empty_lg += 1
            is_spill = (cname == "Tướng Mạo" and r.get("page") == 286 and 17 <= idx <= 36)
            if is_spill:
                pal_spill += 1
                tu_vi_spillover_count += 1
            if NOISE_RE.match(hv):
                pal_noise += 1
                noise_rows.append({"palace": cname, "page": r.get("page"), "line_id": r.get("line_id"), "hv": hv, "in_tu_vi_spillover": is_spill})
        by_palace[cname] = {
            "raw_count": len(rules),
            "noise_count": pal_noise,
            "tu_vi_spillover_count": pal_spill,
            "content_non_spill_non_noise": sum(
                1 for idx, r in enumerate(rules)
                if not (cname == "Tướng Mạo" and r.get("page") == 286 and 17 <= idx <= 36)
                and not NOISE_RE.match((r.get("hv") or "").strip())
            ),
            "page_min": min(pal_pages) if pal_pages else None,
            "page_max": max(pal_pages) if pal_pages else None,
        }
    dup_page_lines = [
        {"page": pg, "line_id": lid, "count": n}
        for (pg, lid), n in sorted(seen_page_line.items())
        if n > 1
    ]
    total_pure_content = sum(v["content_non_spill_non_noise"] for v in by_palace.values())

    # 6 cách cục riêng
    cc_list = pcc["cach_cuc"]
    cc_pol = Counter(x.get("polarity") for x in cc_list)
    cc_empty_fields = sum(1 for x in cc_list if not (x.get("name_vi") and x.get("source_quote_hv")))

    # 18 tổng đoán Nhập Cốt Tiên Kinh
    nc_list = pnc["per_star_tong_doan"]
    nc_names = [x["star"] for x in nc_list]
    nc_cats = Counter(x.get("category") for x in nc_list)
    nc_empty_quote = sum(1 for x in nc_list if not (x.get("verdict_quote_hv") or "").strip())
    cat_stars = pnc["phi_tinh_summary"]["cat_tinh_classification"]["stars"]
    comb_stars = sorted({s for r in pnc["combination_rules"] for s in r.get("stars", [])})

    # Kiểm từng sao rút gọn của Chiếu Đởm xuất hiện dưới dạng chuỗi con trong tên sao nào của Nhập Cốt
    cd_to_nc_hits = {tok: [nm for nm in nc_names if tok in nm] for tok in all_18_tokens}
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
            "missing_standard_palaces": missing_std,
            "renamed_palace_note": "Tướng Mạo = cổ danh cung Phụ Mẫu",
            "total_raw_rows": total_rules,
            "noise_rows_total": len(noise_rows),
            "tu_vi_spillover_rows": tu_vi_spillover_count,
            "noise_rows_inside_spillover": sum(1 for x in noise_rows if x["in_tu_vi_spillover"]),
            "pure_palace_content_rows": total_pure_content,
            "page_min": min(pages),
            "page_max": max(pages),
            "empty_hv": empty_hv,
            "empty_lg": empty_lg,
            "dup_page_line_count": len(dup_page_lines),
            "noise_rows": noise_rows,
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
            "cat_tinh_classification_count": len(cat_stars),
            "cat_tinh_classification_extra_star": "Nhật (Thái Dương)" if "Nhật (Thái Dương)" in cat_stars else None,
            "combination_rule_stars": comb_stars,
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
    print(f"cung_10: {c['palace_count']} palaces (missing={c['missing_standard_palaces']}), raw={c['total_raw_rows']}, noise={c['noise_rows_total']} (in_spill={c['noise_rows_inside_spillover']}), tu_vi_spill={c['tu_vi_spillover_rows']}, pure={c['pure_palace_content_rows']}")
    print(f"  Tuong Mao: {c['by_palace']['Tướng Mạo']}")
    print(f"cach_cuc_6: {cc['count']} pol={cc['polarity_counts']} empty={cc['empty_fields']}")
    print(f"nhap_cot_18: {nc['per_star_count']} stars, comb={nc['combination_rules_count']}, cats={nc['category_counts']}, cat_extra={nc['cat_tinh_classification_extra_star']}")
    print(f"  comb_stars: {nc['combination_rule_stars']}")


if __name__ == "__main__":
    main()
