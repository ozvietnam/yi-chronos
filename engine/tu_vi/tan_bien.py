"""«Tử Vi Đẩu Số Tân Biên» phần II: mười một cung ngoài Mệnh (ADR-0030).

Vân Đằng Thái Thứ Lang chia sẵn từng cung: sao này đứng một mình ở cung nào, đi cùng sao nào, thì ra sao. Bảng `data/tu_vi/tan_bien_cung.json`
bóc thẳng theo cách chia ấy; không dùng AI. Sách dặn cung không có sao chính thì đọc sao chính xung chiếu như đang đứng đó (trang 113, 126, 156).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.toan_thu_q3 import doc_bang

TEP = resolve_tu_vi_data("tan_bien_cung.json")
CORPUS = "tu-vi-dau-so-tan-bien"
PHAI = "tan_bien"


@lru_cache(maxsize=1)
def _bang() -> dict[tuple[str, str], list[dict]]:
    ra: dict[tuple[str, str], list[dict]] = {}
    for d in json.loads(TEP.read_text(encoding="utf-8"))["y"]:
        ra.setdefault((d["cung"], d["sao"]), []).append({**d, "viet": d["loi"][:1].lower() + d["loi"][1:] if d["khi"] else d["loi"], "dk": doc_dieu_kien(d["khi"]), "dong": d.get("dong", [])})
    return ra


def y_cung(la: La, cung: str, muon: bool = False) -> list[tuple[str, dict]]:
    return doc_bang(la, cung, muon, _bang(), CORPUS, "phần II, trang {}", sang="tan_bien")
