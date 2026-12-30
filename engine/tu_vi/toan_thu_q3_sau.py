"""«Toàn Thư» quyển 3, phần sau (ADR-0030): những thế sao bảng cách cục chưa có, và bảng "năm nào đi tới cung ấy gặp sao gì".

Bảng `data/tu_vi/toan_thu_q3_sau.json`: `the` đọc như các bảng cung khác; `nam` chỉ dùng cho lưu niên, vì sách tính theo cung mang chi của năm.
Quyển 4 là mẫu thơ "năm mỗ, sao mỗ" để thầy điền chỗ trống, và lá số minh hoạ: không có lời nào đọc được cho một lá riêng.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi.khop_la import IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import CAN_VI_TO_CANON
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.toan_thu_q3 import CORPUS, _ke, doc_bang
from engine.tu_vi.viet_names import vi_chi

_ROOT = Path(__file__).resolve().parents[2]
_TEP_CANDIDATES = (
    _ROOT / "embedded_data" / "tu_vi" / "toan_thu_q3_sau.json",
    _ROOT / "data" / "tu_vi" / "toan_thu_q3_sau.json",
)
TEP = next((p for p in _TEP_CANDIDATES if p.exists()), _TEP_CANDIDATES[-1])
_TEN_CAN = {v: k for k, v in CAN_VI_TO_CANON.items()}


@lru_cache(maxsize=1)
def _tai() -> dict:
    return json.loads(TEP.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _the() -> dict[tuple[str, str], list[dict]]:
    ra: dict[tuple[str, str], list[dict]] = {}
    for d in _tai()["the"]:
        ra.setdefault((d["cung"], d["sao"]), []).append({**d, "dk": doc_dieu_kien(d["khi"]), "dong": ()})
    return ra


def y_the(la: La, cung: str) -> list[tuple[str, dict]]:
    """[(sao, ý)] các thế sao sách nêu mà bảng cách cục chưa có."""
    return doc_bang(la, cung, False, _the(), CORPUS, "quyển 3, trang in {}")


def y_nam(la: La, i: int) -> list[tuple[str, dict]]:
    """[(sao, ý)] năm mang chi của cung thứ i đi tới, sách nói gặp những sao ấy thì sao. Lời theo năm sinh đứng trước."""
    i %= 12
    chi, ra = IDX_TO_CHI[i], []
    for d in sorted((d for d in _tai()["nam"] if d["chi"] == chi), key=lambda d: not d.get("can")):
        co = [s for s in d["sao"] if s in la.cho[i]]
        if not co or (d.get("can") and la.can not in d["can"]):
            continue
        nguoi = f"người sinh năm {_TEN_CAN[la.can]} " if d.get("can") else ""
        cau = f"Năm {vi_chi(chi)}, {nguoi}gặp {_ke(co)}: {d['loi']}."
        ra.append((co[0], {"atom_id": -d["ma"], "book_corpus_id": CORPUS, "page_start": d["trang"], "cho_trong": f"quyển 3, trang in {d['trang']}",
                           "source_quote": cau, "nguyen_van": cau, "viet_thuan": "", "la_loi_sach": True, "vi_rieng": d.get("nang", "")}))
    return ra
