"""Bộ nạp Kho Hình Tượng Đời Sống Hiện Đại Phổ Quát (`decisions/0054`).

Ưu tiên `embedded_data/tu_vi/` trước `data/tu_vi/` (chạy đúng trong Docker prod).
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

TEN_TEP = "hinh_tuong_hien_dai.json"
TRUONG_BAT_BUOC = (
    "tuong_thien_nhien",
    "tuong_hien_dai_thuan",
    "tuong_hien_dai_qua_tai",
    "cach_cam_lai",
)


@lru_cache(maxsize=4)
def _doc_theo_duong_dan(tep: Path) -> dict:
    return json.loads(tep.read_text(encoding="utf-8"))


def _ban_sao_nhom(nhom: dict) -> dict[str, dict]:
    return {k: dict(v) for k, v in (nhom or {}).items()}


def doc_hinh_tuong_hien_dai() -> dict[str, dict[str, dict]]:
    raw = _doc_theo_duong_dan(resolve_tu_vi_data(TEN_TEP))
    return {
        "chinh_tinh": _ban_sao_nhom(raw.get("chinh_tinh") or {}),
        "phu_tinh_bien_so": _ban_sao_nhom(raw.get("phu_tinh_bien_so") or {}),
        "cap_truc": _ban_sao_nhom(raw.get("cap_truc") or {}),
    }


def lay_hinh_tuong_sao(ten_sao: str) -> dict | None:
    d = doc_hinh_tuong_hien_dai()
    if ten_sao in d["chinh_tinh"]:
        return dict(d["chinh_tinh"][ten_sao])
    for v in d["phu_tinh_bien_so"].values():
        if v.get("ten") == ten_sao:
            return dict(v)
    return None


def lay_hinh_tuong_cap_truc(truc_id: str) -> dict | None:
    d = doc_hinh_tuong_hien_dai()
    hit = d["cap_truc"].get(truc_id)
    return dict(hit) if hit else None
