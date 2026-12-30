#!/usr/bin/env python3
"""Đợt 45 — Kiểm toán `data/tu_dien_co_nguon/thuat_ngu_chi_muc.json` (670 thuật ngữ, 106 sách).

Đo lường tái lập 100%:
1. Tính toàn vẹn tham chiếu (số sách khai báo, sách trong `sach_dung_nhieu` & `cho_co_dinh_nghia`,
   tỷ lệ mục rỗng định nghĩa, phân bố kiểu trích `muc_tu` vs `cau_la`).
2. Quét nhiễu đồng âm từ đơn (`Không`, `Thân`, `Hình`, `Sinh`, ...) — tách tỷ trọng
   lượt xuất hiện giữa thuật ngữ `1` tiếng so với `>= 2` tiếng.
3. Quét độ phủ miền sách Tử Vi so với sách ngoài Tử Vi (Kinh Dịch, Bát Tự, Phong Thủy, khác).
4. Quét sạch rò rỉ dữ liệu nội bộ, đường dẫn cá nhân và lỗi đảo chữ `孔尼仲`.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHI_MUC_PATH = ROOT / "data/tu_dien_co_nguon/thuat_ngu_chi_muc.json"
LEAK_RE = re.compile(r"/Users/|/home/|192\.168\.|\bt_0\b|\bt_now\b|\bt_query\b|ADR-|XNK|claude|worktree|self-flatter", re.I)


def build_report() -> dict:
    d = json.loads(CHI_MUC_PATH.read_text(encoding="utf-8"))
    sach: dict[str, str] = d["sach"]
    tn: dict[str, dict] = d["thuat_ngu"]

    total_hits = sum(v["so_lan"] for v in tn.values())
    one_w = {k: v for k, v in tn.items() if len(k.strip().split()) == 1}
    multi_w = {k: v for k, v in tn.items() if len(k.strip().split()) >= 2}
    one_w_hits = sum(v["so_lan"] for v in one_w.values())
    multi_w_hits = sum(v["so_lan"] for v in multi_w.values())

    bad_top_books = sorted({s for v in tn.values() for s in v["sach_dung_nhieu"] if s not in sach})
    bad_def_books = sorted({c["sach"] for v in tn.values() for c in v["cho_co_dinh_nghia"] if c["sach"] not in sach})
    zero_hit = sorted(k for k, v in tn.items() if v["so_lan"] == 0)
    zero_def = sorted(k for k, v in tn.items() if not v["cho_co_dinh_nghia"])
    def_types = Counter(c["kieu"] for v in tn.values() for c in v["cho_co_dinh_nghia"])

    leaks = []
    for k, v in tn.items():
        blob = k + " " + json.dumps(v, ensure_ascii=False)
        hits = LEAK_RE.findall(blob)
        if hits:
            leaks.append({"term": k, "hits": hits})

    bad_khong_tu = sorted(k for k, v in tn.items() if "孔尼仲" in k or "孔尼仲" in json.dumps(v, ensure_ascii=False))

    tu_vi_slugs = sorted(
        s for s in sach
        if any(tok in s for tok in ("tu-vi", "tuvi", "dau-so", "dauso", "thai-vi", "tam-minh"))
    )
    top_20_overall = [
        {
            "term": k,
            "words": len(k.strip().split()),
            "so_lan": v["so_lan"],
            "so_sach": v["so_sach"],
            "so_dinh_nghia": len(v["cho_co_dinh_nghia"]),
        }
        for k, v in sorted(tn.items(), key=lambda kv: (-kv[1]["so_lan"], kv[0]))[:20]
    ]
    top_15_multi = [
        {
            "term": k,
            "so_lan": v["so_lan"],
            "so_sach": v["so_sach"],
            "so_dinh_nghia": len(v["cho_co_dinh_nghia"]),
        }
        for k, v in sorted(multi_w.items(), key=lambda kv: (-kv[1]["so_lan"], kv[0]))[:15]
    ]
    single_ge_10k = [
        {"term": k, "so_lan": v["so_lan"], "so_sach": v["so_sach"]}
        for k, v in sorted(one_w.items(), key=lambda kv: (-kv[1]["so_lan"], kv[0]))
        if v["so_lan"] >= 10000
    ]

    # Sách chiếm lượt nhiều nhất trong top-6 `sach_dung_nhieu` của các thuật ngữ
    book_top_hits: Counter[str] = Counter()
    for v in tn.values():
        for s, n in v["sach_dung_nhieu"].items():
            book_top_hits[s] += n
    top_10_books = [
        {
            "slug": s,
            "ten": sach.get(s, ""),
            "tong_luot_top": n,
            "nhom_tu_vi": s in tu_vi_slugs,
        }
        for s, n in book_top_hits.most_common(10)
    ]

    return {
        "batch": "dot_45_thuat_ngu_chi_muc",
        "total_books": len(sach),
        "tu_vi_named_books": len(tu_vi_slugs),
        "non_tu_vi_named_books": len(sach) - len(tu_vi_slugs),
        "total_terms": len(tn),
        "total_hits": total_hits,
        "one_word_terms": len(one_w),
        "one_word_hits": one_w_hits,
        "one_word_hit_pct": round(100.0 * one_w_hits / total_hits, 2),
        "multi_word_terms": len(multi_w),
        "multi_word_hits": multi_w_hits,
        "multi_word_hit_pct": round(100.0 * multi_w_hits / total_hits, 2),
        "zero_hit_terms": len(zero_hit),
        "zero_def_terms": len(zero_def),
        "zero_def_pct": round(100.0 * len(zero_def) / len(tn), 2),
        "with_def_terms": len(tn) - len(zero_def),
        "total_def_refs": sum(def_types.values()),
        "def_types": dict(sorted(def_types.items())),
        "bad_top_books": bad_top_books,
        "bad_def_books": bad_def_books,
        "leaks": leaks,
        "bad_khong_tu": bad_khong_tu,
        "single_word_ge_10k_count": len(single_ge_10k),
        "single_word_ge_10k": single_ge_10k,
        "top_20_overall": top_20_overall,
        "top_15_multi_word": top_15_multi,
        "top_10_books_by_top6_hits": top_10_books,
        "sample_zero_def": zero_def[:15],
    }


def main() -> None:
    out = build_report()
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-45-thuat-ngu-chi-muc.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"books={out['total_books']} (tu_vi_named={out['tu_vi_named_books']}) terms={out['total_terms']} hits={out['total_hits']:,}")
    print(f"1-word: {out['one_word_terms']} terms, {out['one_word_hits']:,} hits ({out['one_word_hit_pct']}%)")
    print(f"multi-word: {out['multi_word_terms']} terms, {out['multi_word_hits']:,} hits ({out['multi_word_hit_pct']}%)")
    print(f"zero_hit={out['zero_hit_terms']} zero_def={out['zero_def_terms']} ({out['zero_def_pct']}%) def_types={out['def_types']} bad_refs={len(out['bad_top_books'])}+{len(out['bad_def_books'])} leaks={len(out['leaks'])} khong_tu={len(out['bad_khong_tu'])}")
    print("single>=10k:", len(out["single_word_ge_10k"]), [(x["term"], x["so_lan"]) for x in out["single_word_ge_10k"]])
    print("top10 books:", [(x["slug"], x["tong_luot_top"], x["nhom_tu_vi"]) for x in out["top_10_books_by_top6_hits"]])


if __name__ == "__main__":
    main()
