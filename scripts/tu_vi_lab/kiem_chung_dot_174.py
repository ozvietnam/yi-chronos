"""Kiểm chứng Đợt 174 (Chuyên khảo 75):
1. `hoa_ky.py` ↔ `mieu_vuong_ham.py`: chứng minh lệch nguồn trích dẫn trên `44/168 (26,19%)` ô
   của `o_van_han()` (dẫn `«Toàn Thư» quyển 2, tr. 124` nhưng tra `level_at()` theo `Tân Biên`:
   `18` ô chỉ `Tân Biên` miếu, `26` ô chỉ `Toàn Thư` miếu, `22` ô cả hai cùng miếu) và `4` ô
   lệch nhãn `hãm` của `o_la_goc()` (`Thái Dương@Thân/Dậu/Tuất`, `Thái Âm@Ngọ`).
2. `mieu_vuong_ham.py`: ma trận đối sánh bảng mặc định (`Tân Biên`) với `Toàn Thư` & `Trung Châu`,
   độ phủ `12/12` cung của `palace_weights.json`, và dòng chữ CLI cũ (`Founder`).
3. `deep_reading_pdf.py`: kiểm `24` nhãn `_LABELS`, hàm `_esc` (`html.escape(..., quote=True)`),
   chặn XSS trên `_bold_safe` / `render_deep_reading_html`, và chữ nội bộ ở `docstring`.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import deep_reading_pdf as pdf, hoa_ky, mieu_vuong_ham as mvh
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-174-hoa-ky-mieu-vuong-ham-deep-pdf.json"


def audit_hoa_ky_vs_books() -> dict:
    stars = sorted(mvh._load_table()["table"])
    both_mieu = []
    tb_only = []
    tt_only = []
    for s in stars:
        for c in CHI:
            tb_v = mvh.level_at(s, c)
            tt_v = mvh.muc_theo_sach(s, c, "toan_thu")
            tb_m = tb_v == "miếu"
            tt_m = tt_v == "miếu"
            if tb_m and tt_m:
                both_mieu.append(f"{s}@{c}")
            elif tb_m:
                tb_only.append({"sao": s, "chi": c, "toan_thu": tt_v})
            elif tt_m:
                tt_only.append({"sao": s, "chi": c, "tan_bien": tb_v})

    ham_diffs = []
    for s in ("Thái Dương", "Thái Âm"):
        for c in CHI:
            if c in hoa_ky.CHO_SANG[s]:
                continue
            tb_v = mvh.level_at(s, c)
            tt_v = mvh.muc_theo_sach(s, c, "toan_thu")
            if (tb_v == "hãm") != (tt_v == "hãm"):
                ham_diffs.append({"sao": s, "chi": c, "tan_bien": tb_v, "toan_thu": tt_v})

    ty_duong_ty = {sach: mvh.muc_theo_sach("Thái Dương", "Tỵ", sach) for sach in mvh.SACH_CO_BANG}
    liem_hoi = {sach: mvh.muc_theo_sach("Liêm Trinh", "Hợi", sach) for sach in mvh.SACH_CO_BANG}
    return {
        "total_cells": len(stars) * len(CHI),
        "o_van_han_both_mieu_count": len(both_mieu),
        "o_van_han_tan_bien_only_mieu_count": len(tb_only),
        "o_van_han_toan_thu_only_mieu_count": len(tt_only),
        "o_van_han_mismatch_total": len(tb_only) + len(tt_only),
        "o_van_han_mismatch_pct": round(100.0 * (len(tb_only) + len(tt_only)) / (len(stars) * len(CHI)), 4),
        "o_van_han_tan_bien_only_mieu": tb_only,
        "o_van_han_toan_thu_only_mieu": tt_only,
        "o_la_goc_ham_diffs": ham_diffs,
        "thai_duong_ty_by_book": ty_duong_ty,
        "liem_trinh_hoi_by_book": liem_hoi,
    }


def audit_mieu_vuong_ham() -> dict:
    vs_books = {}
    for sach in mvh.SACH_CO_BANG:
        r = mvh.so_voi_bang_dang_dung(sach)
        vs_books[sach] = {
            "giong": r["giong"],
            "khac": r["khac"],
            "khong_ghi": r["hinh_khong_ghi"],
            "dao_sang_toi_count": len(r["dao_sang_toi"]),
        }
    pw = json.loads((mvh.ROOT / "data/tu_vi/palace_weights.json").read_text(encoding="utf-8"))
    palaces = [p for t in pw.get("tiers", {}).values() for p in t.get("palaces", [])]
    src = Path(mvh.__file__).read_text(encoding="utf-8")
    return {
        "hai_sach_giong_nhau": list(mvh.hai_sach_giong_nhau()),
        "vs_default_table": vs_books,
        "palace_weight_tiers_count": len(pw.get("tiers", {})),
        "palace_weight_unique_palaces": len(set(palaces)),
        "cli_mentions_founder": "Founder chart strength" in src,
    }


def audit_deep_reading_pdf() -> dict:
    probe_html = pdf.render_deep_reading_html(
        person_name='<script>alert(1)</script>',
        birth_info='<b>"x"</b>',
        phe_menh={"khai_de": "Đậm **<img src=x onerror=alert(1)>** thường"},
    )
    return {
        "labels_count": len(pdf._LABELS),
        "escapes_script_tag": "<script>" not in probe_html and "&lt;script&gt;" in probe_html,
        "escapes_img_tag": "<img " not in probe_html and "&lt;img " in probe_html,
        "renders_safe_strong": "<strong>&lt;img src=x onerror=alert(1)&gt;</strong>" in probe_html,
        "docstring_mentions_iron_rules": "Iron Rules" in (pdf.__doc__ or ""),
    }


def main() -> None:
    result = {
        "dot": 174,
        "chuyen_khao": 75,
        "hoa_ky_vs_books": audit_hoa_ky_vs_books(),
        "mieu_vuong_ham": audit_mieu_vuong_ham(),
        "deep_reading_pdf": audit_deep_reading_pdf(),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Đã ghi {OUT_JSON.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
