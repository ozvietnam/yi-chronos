"""Đặt lại đúng cung cho câu của «Tử Vi Hàm Số» mà bước dọn chữ nối sai tên cung (ADR-0046). Kho giữ nguyên, chỉ sửa lúc đọc ra."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

TEP = resolve_tu_vi_data("sua_cung_ham_so.json")
NGUON = "tu-vi-ham-so"


@lru_cache(maxsize=1)
def _bang() -> dict:
    d = json.loads(TEP.read_text(encoding="utf-8"))
    return {"dong": {int(k): v for k, v in d["dong"].items()}, "y": {int(k): v for k, v in d["y"].items()}}


def ma_dong() -> str:
    """Mã các dòng `sao_noi_dung` phải bỏ khỏi câu lệnh đọc kho, dạng "1,2,3"."""
    return ",".join(str(i) for i in sorted(_bang()["dong"]))


def dong_dung_cung(sao: str, cung: str) -> list[dict]:
    """Các dòng đã đặt lại, thuộc đúng sao và cung đang đọc."""
    return [{"ma": i, "dich": v["dich"], "nguon": NGUON} for i, v in _bang()["dong"].items() if v["cung"] and (v["sao"], v["cung"]) == (sao, cung)]


def cung_cua_y(ma: int, cung: list[str]) -> list[str]:
    return _bang()["y"][ma]["cung"] if ma in _bang()["y"] else cung


def sua_chu_y(ma: int, chu: str) -> str:
    for cu, moi in _bang()["y"].get(ma, {}).get("doi", []):
        chu = chu.replace(cu, moi)
    return chu
