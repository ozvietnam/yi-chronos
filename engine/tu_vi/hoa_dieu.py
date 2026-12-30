"""Sao đổi tính (Tứ Hóa) theo «Trung Châu Tử Vi Đẩu Số» quyển 1, phụ lục "Ý nghĩa của bốn mươi Hóa diệu" (ADR-0030).

Bảng `data/tu_vi/trung_chau_hoa_dieu.json` đọc tay từ bản quét xấu: rút gọn sát ý sách, không phải nguyên văn, nên `la_loi_sach` = False và
nhãn trên màn hình nói rõ. Chỉ đọc sao nào THẬT đổi tính trên lá (theo bảng Tứ Hóa của phái đang chọn), ở đúng cung sao ấy đứng.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.khop_la import IDX_TO_CHI
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.toan_thu_q3 import TEN_HOA, _bang_rieng, _mo_dau
from engine.tu_vi.viet_names import vi_star

TEP = resolve_tu_vi_data("trung_chau_hoa_dieu.json")
CORPUS, PHAI = "tam-hop-phai-quyen-1", "trung_chau"


@lru_cache(maxsize=1)
def _bang() -> dict[tuple[str, str], list[dict]]:
    ra: dict[tuple[str, str], list[dict]] = {}
    for d in json.loads(TEP.read_text(encoding="utf-8"))["y"]:
        ra.setdefault((d["sao"], d["hoa"]), []).append({**d, "dk": doc_dieu_kien(d["khi"])})
    return ra


def cac_y(la_so: dict, la: La | None = None) -> dict[str, list[tuple[str, dict]]]:
    """{cung: [(sao, ý)]} cho bốn sao đổi tính của lá."""
    la = la or La(la_so)
    prev_sach_sang = la.sach_sang
    la.sach_sang = "trung_chau"      # xét "sáng", "tối" theo bảng của sách này; trả lại ở cuối hàm
    ra: dict[str, list[tuple[str, dict]]] = {}
    try:
        cung_o = {i: c for c, i in la.cung.items()}
        for h in la_so.get("tu_hoa") or []:
            if not isinstance(h, dict) or h.get("palace_chi") not in IDX_TO_CHI:
                continue
            i = IDX_TO_CHI.index(h["palace_chi"])
            cung, hoa = cung_o.get(i), str(h.get("hoa") or "").removeprefix("hoa_")
            dung = [d for d in _bang().get((h["star"], hoa), []) if d["cung"] in ("*", cung) and la.dung(d["dk"], i) is not None]
            if not cung or not dung:
                continue
            vung = set().union(*(la.cho[(i + k) % 12] for k in (0, 4, 8, 6)))
            loi = [(f"{m}: {d['loi'][:1].lower()}{d['loi'][1:]}" if (m := _mo_dau(d, la.cho[i], vung, _bang_rieng(d, la, i))) else d["loi"]) for d in dung]
            cau = f"{vi_star(h['star'])} hóa {TEN_HOA[hoa]}. " + " ".join(x[:1].upper() + x[1:] + "." for x in loi)
            ra.setdefault(cung, []).append((h["star"], {
                "atom_id": -dung[0]["ma"], "book_corpus_id": CORPUS, "page_start": dung[0]["trang"], "cho_trong": f"quyển 1, trang tệp {dung[0]['trang']}",
                "source_quote": cau, "nguyen_van": cau, "viet_thuan": "", "la_loi_sach": False, "ghim": "rut_gon", "vi_rieng": "", "khop_la": "rieng"}))
    finally:
        la.sach_sang = prev_sach_sang
    return ra
