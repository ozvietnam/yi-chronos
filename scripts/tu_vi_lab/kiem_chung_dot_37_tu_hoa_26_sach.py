#!/usr/bin/env python3
"""Đợt 37 — Kiểm toán đối chiếu Tứ Hóa trên 26 sách trong kho (`tu_hoa_theo_sach.json`).

Đo chính xác:
- Số sách chép đủ bảng (`22`) vs chỉ nhắc lẻ (`4`).
- 6/10 can đồng thuận tuyệt đối (`Giáp, Ất, Bính, Đinh, Kỷ, Quý`).
- 4/10 can phân hóa (`Mậu: 2`, `Canh: 3`, `Tân: 4`, `Nhâm: 2`), phân định rõ vị trí *Toàn Thư*,
  *Tân Biên* và mặc định của `engine/tu_vi/an_sao.tu_hoa_assignments`.
- Liệt kê cụ thể các mã tệp sách ở từng nhánh biến thể kèm cờ nguồn (`tuvidauso-zh`,
  `tuvidausotoanthu-ban-full-dich`, `tu-vi-dau-so-tan-bien-phan-1`) để người đọc tự đối chiếu;
  không tự suy diễn phân loại lỗi in hay trường phái.

Chỉ đọc dữ liệu có sẵn trong kho, tái lập 100%, xuất JSON sang
`docs/nghien-cuu-tu-vi/so-lieu-dot-37-tu-hoa-26-sach.json`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import tu_hoa_assignments  # noqa: E402

STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
TU_HOA_ORDER = ("Lộc", "Quyền", "Khoa", "Kỵ")


def build_report() -> dict:
    src = json.loads((ROOT / "data/tu_dien_co_nguon/tu_hoa_theo_sach.json").read_text(encoding="utf-8"))
    sach_meta = src["sach"]
    n_books_total = len(sach_meta)
    n_full_table = sum(1 for v in sach_meta.values() if v.get("bang"))
    n_partial_only = n_books_total - n_full_table

    stems_out: dict[str, dict] = {}
    unanimous: list[str] = []
    split_stems: list[str] = []

    for can in STEMS:
        eng_map = tu_hoa_assignments(can)
        eng_list = [eng_map[k] for k in TU_HOA_ORDER]
        variants = []
        total_mentions = 0
        for row in src["theo_can"][can]:
            sao = list(row["sao"])
            books = [b["sach"] for b in row["sach"]]
            total_mentions += len(books)
            diffs = [
                f"{TU_HOA_ORDER[i]}:{eng_list[i]}->{sao[i]}"
                for i in range(4) if sao[i] != eng_list[i]
            ]
            variants.append({
                "sao": sao,
                "matches_engine": sao == eng_list,
                "diff_vs_engine": diffs,
                "book_count": len(books),
                "includes_toan_thu_zh": "tuvidauso-zh" in books,
                "includes_toan_thu_dich": "tuvidausotoanthu-ban-full-dich" in books,
                "includes_tan_bien": "tu-vi-dau-so-tan-bien-phan-1" in books,
                "books": books,
            })
        if len(variants) == 1:
            unanimous.append(can)
        else:
            split_stems.append(can)
        stems_out[can] = {
            "engine_default": eng_list,
            "variant_count": len(variants),
            "total_book_entries": total_mentions,
            "variants": variants,
        }

    return {
        "batch": "dot_37_tu_hoa_26_sach",
        "total_books": n_books_total,
        "full_table_books": n_full_table,
        "partial_only_books": n_partial_only,
        "nhac_le_dropped": src["tong"].get("nhac_le_bo_vi_khong_trung_cach_nao", 0),
        "unanimous_stems": unanimous,
        "split_stems": split_stems,
        "by_stem": stems_out,
        "anh_verified_entries": len(src.get("da_xem_anh", [])),
    }


def main() -> None:
    out = build_report()
    out_path = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-37-tu-hoa-26-sach.json"
    out_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"books={out['total_books']} (full={out['full_table_books']}, partial={out['partial_only_books']})")
    print(f"unanimous={out['unanimous_stems']} split={out['split_stems']}")
    for can in out["split_stems"]:
        info = out["by_stem"][can]
        counts = [f"{v['book_count']}(zh={v['includes_toan_thu_zh']},tb={v['includes_tan_bien']},eng={v['matches_engine']})" for v in info["variants"]]
        print(f"  {can}: {counts}")


if __name__ == "__main__":
    main()
