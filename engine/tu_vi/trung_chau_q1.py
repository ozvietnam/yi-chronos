"""«Trung Châu Tử Vi Đẩu Số» quyển 1, mục 3.3 "Tính chất các sao ở 12 cung" (ADR-0038).

Tác giả soạn sẵn theo cung, sao, thế đứng, nên chép thành bảng `data/tu_vi/trung_chau_q1.json`. Sách còn bản quyền: bảng chỉ giữ ý rút gọn
và số trang, không có nguyên văn, vì thế `la_loi_sach` = False và nhãn trên màn hình nói rõ là lời rút gọn. Không dùng AI.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.hoa_dieu import CORPUS, PHAI  # noqa: F401  (cùng một cuốn, cùng một phái)
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.toan_thu_q3 import doc_bang

TEP = resolve_tu_vi_data("trung_chau_q1.json")


@lru_cache(maxsize=1)
def _bang() -> dict[tuple[str, str], list[dict]]:
    ra: dict[tuple[str, str], list[dict]] = {}
    for d in json.loads(TEP.read_text(encoding="utf-8"))["y"]:
        ra.setdefault((d["cung"], d["sao"]), []).append({**d, "dk": doc_dieu_kien(d["khi"]), "dong": d.get("dong", [])})
    return ra


def y_cung(la: La, cung: str) -> list[tuple[str, dict]]:
    """[(sao, ý)] lời Trung Châu cho các sao đứng ở `cung`."""
    return doc_bang(la, cung, False, _bang(), CORPUS, "quyển 1, trang tệp {}", rut_gon=True, sang="trung_chau")
