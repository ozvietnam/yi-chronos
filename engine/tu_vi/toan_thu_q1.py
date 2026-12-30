"""«Tử Vi Đẩu Số Toàn Thư» quyển 1, phần hỏi đáp "sao này chủ về điều gì" (ADR-0038).

Tác giả đem từng sao đi qua các cung, các sao đi cùng, chỗ sáng chỗ tối. Bảng `data/tu_vi/toan_thu_q1.json` chép tay từng câu kèm điều kiện;
`trich` là đoạn đúng chữ trong bản dịch từ chữ Hán, `viet` là lời thường. Lá có đúng thế ấy thì câu mới hiện; không dùng AI.
Các bài phú của quyển 1 đã thành cách cục (`cach_cuc_sach.py`), không lặp lại ở đây.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.toan_thu_q3 import CORPUS, doc_bang

TEP = resolve_tu_vi_data("toan_thu_q1.json")


@lru_cache(maxsize=1)
def _bang() -> dict[tuple[str, str], list[dict]]:
    ra: dict[tuple[str, str], list[dict]] = {}
    for d in json.loads(TEP.read_text(encoding="utf-8"))["y"]:
        ra.setdefault((d["cung"], d["sao"]), []).append({**d, "dk": doc_dieu_kien(d["khi"]), "dong": d.get("dong", []), "han": d["trich"]})
    return ra


def y_cung(la: La, cung: str) -> list[tuple[str, dict]]:
    """[(sao, ý)] lời quyển 1 cho các sao đứng ở `cung`."""
    return doc_bang(la, cung, False, _bang(), CORPUS, "quyển 1, trang in {}", chu_goc="Câu trong sách")
