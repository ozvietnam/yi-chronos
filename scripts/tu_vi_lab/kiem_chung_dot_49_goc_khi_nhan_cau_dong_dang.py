#!/usr/bin/env python3
"""Đợt 49 — Kiểm toán cấu trúc 3 tầng luận giải (`goc_khi`, `nhan_cau_sach`, `dong_dang`).

Chỉ đọc dữ liệu có sẵn trong kho, tái lập 100%:
1. `data/tu_vi/goc_khi.json`: `32` sao (`14` chính + `18` phụ), `sach_goi_la_hoa_khi`,
   tổng số liên kết `dan` (`cung`, `y`), phân tích `97` mục `khong_dan` theo `vi` và
   `3` mục `y_it_sach`, cùng kiểm tra khóa `cung` hợp lệ.
2. `data/tu_vi/nhan_cau_sach.json`: `3.047` nhãn câu sách, phân bố `ve` (`nguoi/nghe/phu`),
   kiểm tra trùng chữ ký `van` (phát hiện câu lặp/trùng mã băm).
3. `data/tu_vi/dong_dang.json`: `1.008` mệnh đề đọc tay, phân bố `12` cung (tỷ lệ chênh
   lệch `phu_the` vs `huynh_de`), `97` chủ đề `(cung, y)`, `109` câu trùng nguyên văn
   gắn đa chủ đề, và kiểm tra đối chiếu tập `(cung, y)` giữa `dong_dang` và `goc_khi`.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
VALID_CUNG = {
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
}


def build_report() -> dict:
    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    ncs = json.loads((ROOT / "data/tu_vi/nhan_cau_sach.json").read_text(encoding="utf-8"))
    dd = json.loads((ROOT / "data/tu_vi/dong_dang.json").read_text(encoding="utf-8"))

    # 1. goc_khi.json
    sao = gk["sao"]
    dan_total = sum(len(v.get("dan") or []) for v in sao.values())
    dan_zero_stars = sorted(k for k, v in sao.items() if not (v.get("dan") or []))
    dan_bad_cung = sorted({
        d.get("cung")
        for v in sao.values()
        for d in (v.get("dan") or [])
        if d.get("cung") not in VALID_CUNG
    })
    dan_pairs = {(d["cung"], d["y"]) for v in sao.values() for d in (v.get("dan") or [])}
    khong_dan_items = gk["khong_dan"]["so"]
    khong_dan_reasons = Counter(x.get("vi") for x in khong_dan_items)
    khong_dan_top_stars = Counter(x.get("sao") for x in khong_dan_items).most_common(8)
    khong_dan_pairs = {(x["cung"], x["y"]) for x in khong_dan_items}
    y_it_sach_pairs = {(x[0], x[1]) for x in gk["khong_dan"]["y_it_sach"]["y"]}

    # 2. nhan_cau_sach.json
    ncs_y = ncs["y"]
    ve_counts = Counter(v.get("ve") for v in ncs_y.values())
    van_counts = Counter(v.get("van") for v in ncs_y.values())
    dup_van_keys = sum(1 for _, n in van_counts.items() if n > 1)
    dup_van_extra_rows = sum(n - 1 for n in van_counts.values() if n > 1)

    # 3. dong_dang.json
    dd_cau = dd["cau"]
    dd_bad_cung = sorted({x.get("cung") for x in dd_cau if x.get("cung") not in VALID_CUNG})
    dd_cung_counts = Counter(x["cung"] for x in dd_cau)
    dd_pairs = {(x["cung"], x["y"]) for x in dd_cau}
    cau_counts = Counter(x["cau"] for x in dd_cau)
    dup_cau_texts = sum(1 for _, n in cau_counts.items() if n > 1)
    dup_cau_extra_rows = sum(n - 1 for n in cau_counts.values() if n > 1)
    dup_cau_top5 = [
        {"count": n, "preview": text[:110]}
        for text, n in sorted(cau_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
        if n > 1
    ]
    exact_pair_dups = sum(n - 1 for n in Counter((x["cung"], x["y"], x["cau"]) for x in dd_cau).values() if n > 1)

    # Đối chiếu chéo tập (cung, y) giữa dong_dang và goc_khi
    dd_only_pairs = sorted(dd_pairs - dan_pairs - khong_dan_pairs - y_it_sach_pairs)
    gk_only_pairs = sorted((dan_pairs | khong_dan_pairs | y_it_sach_pairs) - dd_pairs)

    return {
        "batch": "dot_49_goc_khi_nhan_cau_dong_dang",
        "goc_khi": {
            "total_stars": len(sao),
            "hoa_khi_true": sum(1 for v in sao.values() if v.get("sach_goi_la_hoa_khi") is True),
            "hoa_khi_false": sum(1 for v in sao.values() if v.get("sach_goi_la_hoa_khi") is False),
            "dan_total_links": dan_total,
            "dan_unique_pairs": len(dan_pairs),
            "dan_zero_stars": dan_zero_stars,
            "dan_bad_cung": dan_bad_cung,
            "khong_dan_actual_len": len(khong_dan_items),
            "khong_dan_reasons": dict(sorted(khong_dan_reasons.items())),
            "khong_dan_top_stars": [{"sao": s, "count": n} for s, n in khong_dan_top_stars],
            "y_it_sach_count": len(y_it_sach_pairs),
        },
        "nhan_cau_sach": {
            "total_rows": len(ncs_y),
            "ve_counts": dict(sorted(ve_counts.items())),
            "unique_van_hashes": len(van_counts),
            "dup_van_hash_groups": dup_van_keys,
            "dup_van_extra_rows": dup_van_extra_rows,
        },
        "dong_dang": {
            "total_clauses": len(dd_cau),
            "unique_clauses": len(cau_counts),
            "dup_clause_texts": dup_cau_texts,
            "dup_clause_extra_rows": dup_cau_extra_rows,
            "exact_triple_dups": exact_pair_dups,
            "unique_cung_y_pairs": len(dd_pairs),
            "bad_cung": dd_bad_cung,
            "by_cung": dict(sorted(dd_cung_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
            "max_min_palace_ratio": round(max(dd_cung_counts.values()) / min(dd_cung_counts.values()), 2),
            "dup_clause_top5": dup_cau_top5,
        },
        "cross_check": {
            "dong_dang_only_pairs": [list(p) for p in dd_only_pairs],
            "goc_khi_only_pairs": [list(p) for p in gk_only_pairs],
        },
    }


def main() -> None:
    out = build_report()
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-49-goc-khi-nhan-cau-dong-dang.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    g, n, d, c = out["goc_khi"], out["nhan_cau_sach"], out["dong_dang"], out["cross_check"]
    print(f"goc_khi: {g['total_stars']} sao (hoa_khi={g['hoa_khi_true']}/{g['hoa_khi_false']}), dan={g['dan_total_links']} ({g['dan_unique_pairs']} pairs), zero_stars={g['dan_zero_stars']}, khong_dan={g['khong_dan_actual_len']} ({g['khong_dan_reasons']}), y_it_sach={g['y_it_sach_count']}")
    print(f"nhan_cau_sach: {n['total_rows']} rows, ve={n['ve_counts']}, uniq_van={n['unique_van_hashes']}, dup_groups={n['dup_van_hash_groups']} (+{n['dup_van_extra_rows']})")
    print(f"dong_dang: {d['total_clauses']} clauses ({d['unique_clauses']} uniq, +{d['dup_clause_extra_rows']} multi-topic, triple_dups={d['exact_triple_dups']}), pairs={d['unique_cung_y_pairs']}, ratio={d['max_min_palace_ratio']}x")
    print(f"cross: dd_only={len(c['dong_dang_only_pairs'])} gk_only={len(c['goc_khi_only_pairs'])}")


if __name__ == "__main__":
    main()
