#!/usr/bin/env python3
"""Đợt 46 — Đối chiếu 3 bản *Toàn Thư*, bảng Tứ Hóa của máy & 8 ca tự mâu thuẫn nội bộ.

1. Đọc động bảng Tứ Hóa hiện hành trong `engine/tu_vi/an_sao.py` (qua `ast`, không
   thực thi hay trích bình luận riêng tư) và so khớp từng can với:
   - `tuvidauso-zh` (chữ Hán giản thể, đã xem ảnh 300 dpi tr. 85)
   - `tu-vi-dau-so-toan-thu-2-1` (lớp chữ Hán + Việt)
   - `tuvidausotoanthu-ban-full-dich` (bản dịch đầy đủ tr. 143 & 356)
   - `tu-vi-dau-so-tan-bien-phan-1` (chép tay từ ảnh tr. 16–17)
2. Quét toàn bộ `26` mã tệp sách trong `data/tu_dien_co_nguon/tu_hoa_theo_sach.json`
   để lập danh sách đầy đủ mọi cặp `(sách, can)` tự mâu thuẫn giữa `doc` và `nhac_le`
   hoặc ngay trong cùng một sách, kèm số trang PDF và nguyên văn trích lục.

Chỉ đọc dữ liệu có sẵn trong kho, tái lập 100%.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TH_PATH = ROOT / "data/tu_dien_co_nguon/tu_hoa_theo_sach.json"
AN_SAO_PATH = ROOT / "engine/tu_vi/an_sao.py"
CANS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
HOA_ORDER = ["Lộc", "Quyền", "Khoa", "Kỵ"]
FOCUS_SLUGS = [
    "tuvidauso-zh",
    "tu-vi-dau-so-toan-thu-2-1",
    "tuvidausotoanthu-ban-full-dich",
    "tu-vi-dau-so-tan-bien-phan-1",
]


def _load_engine_tu_hoa() -> dict[str, list[str]]:
    tree = ast.parse(AN_SAO_PATH.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "TU_HOA_TABLE":
                    raw = ast.literal_eval(node.value)
                    return {c: [raw[c][h] for h in HOA_ORDER] for c in CANS}
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "TU_HOA_TABLE":
            raw = ast.literal_eval(node.value)
            return {c: [raw[c][h] for h in HOA_ORDER] for c in CANS}
    raise RuntimeError("Không tìm thấy TU_HOA_TABLE trong engine/tu_vi/an_sao.py")


def build_report() -> dict:
    th = json.loads(TH_PATH.read_text(encoding="utf-8"))
    sach = th["sach"]
    eng = _load_engine_tu_hoa()

    # So sánh máy vs 4 ấn phẩm trọng yếu
    focus_matrix = {}
    match_counts = {slug: {"compared": 0, "exact": 0, "diffs": []} for slug in FOCUS_SLUGS}
    for c in CANS:
        row = {"engine": eng[c]}
        for slug in FOCUS_SLUGS:
            entries = (sach[slug].get("doc") or {}).get(c) or []
            vals = [e["sao"] for e in entries]
            row[slug] = vals[0] if len(vals) == 1 else vals
            if vals:
                match_counts[slug]["compared"] += 1
                if vals[0] == eng[c]:
                    match_counts[slug]["exact"] += 1
                else:
                    match_counts[slug]["diffs"].append({
                        "can": c,
                        "engine": eng[c],
                        "book": vals[0],
                    })
        focus_matrix[c] = row

    # So sánh riêng 3 bản Toàn Thư trên 4 can có phân hóa
    three_tt_diffs = []
    tt_slugs = ["tuvidauso-zh", "tu-vi-dau-so-toan-thu-2-1", "tuvidausotoanthu-ban-full-dich"]
    for c in CANS:
        tuples = {s: tuple(sach[s]["doc"][c][0]["sao"]) for s in tt_slugs}
        if len(set(tuples.values())) > 1:
            three_tt_diffs.append({
                "can": c,
                "variants": {s: list(v) for s, v in tuples.items()},
                "engine": eng[c],
            })

    # Quét toàn bộ 26 sách tìm cặp (sách, can) tự mâu thuẫn
    self_contradictions = []
    for slug in sorted(sach):
        info = sach[slug]
        by_can: dict[str, dict[tuple[str, ...], list[dict]]] = {}
        for c, lst in (info.get("doc") or {}).items():
            for e in lst:
                key = tuple(e["sao"])
                by_can.setdefault(c, {}).setdefault(key, []).append({
                    "nguon": "doc",
                    "trang_pdf": e.get("trang_pdf"),
                    "chu": e.get("chu"),
                })
        for e in (info.get("nhac_le") or []):
            key = tuple(e["sao"])
            by_can.setdefault(e["can"], {}).setdefault(key, []).append({
                "nguon": "nhac_le",
                "trang_pdf": [e.get("trang_pdf")],
                "chu": e.get("chu"),
            })
        for c in CANS:
            variants = by_can.get(c) or {}
            if len(variants) > 1:
                self_contradictions.append({
                    "slug": slug,
                    "nguon_chu": info.get("nguon_chu"),
                    "can": c,
                    "num_variants": len(variants),
                    "variants": [
                        {"sao": list(k), "xuat_hien": v}
                        for k, v in sorted(variants.items())
                    ],
                })

    return {
        "batch": "dot_46_tu_hoa_3_ban_toan_thu_va_tu_mau_thuan",
        "total_book_slugs": len(sach),
        "engine_tu_hoa": eng,
        "engine_vs_4_editions": match_counts,
        "three_toan_thu_diffs": three_tt_diffs,
        "self_contradiction_count": len(self_contradictions),
        "self_contradiction_book_count": len({x["slug"] for x in self_contradictions}),
        "self_contradictions": self_contradictions,
        "focus_matrix": focus_matrix,
    }


def main() -> None:
    out = build_report()
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-46-tu-hoa-tu-mau-thuan.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("engine vs 4 editions:")
    for slug, info in out["engine_vs_4_editions"].items():
        print(f"  {slug:34s}: {info['exact']}/{info['compared']} diffs={[d['can'] for d in info['diffs']]}")
    print("3 Toan Thu diffs:", [d["can"] for d in out["three_toan_thu_diffs"]])
    print(f"self-contradictions: {out['self_contradiction_count']} pairs across {out['self_contradiction_book_count']} books")
    for x in out["self_contradictions"]:
        print(f"  {x['slug']:34s} | {x['can']:4s} | {x['num_variants']} variants")


if __name__ == "__main__":
    main()
