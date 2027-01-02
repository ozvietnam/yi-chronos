"""Bộ nạp Định Lý Gốc Trung Đạo theo Khuôn 5 Tầng (tải động từ dinh_ly_goc_trung_dao.json, `decisions/0052`, `0054`, `0058`).

Không gọi AI, ưu tiên `embedded_data/tu_vi/` trước `data/tu_vi/` để chạy đúng trong Docker prod.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

TEN_TEP = "dinh_ly_goc_trung_dao.json"
KHUON_5_TANG = (
    "bao_toan",
    "pho_thanh_troc",
    "tien_trinh_ngu_uan",
    "dong_khi_chieu_duyen",
    "khe_tinh_thuc",
)


@lru_cache(maxsize=4)
def _doc_theo_duong_dan(tep: Path) -> tuple[dict, ...]:
    raw = json.loads(tep.read_text(encoding="utf-8"))
    return tuple(raw.get("dinh_ly") or [])


def doc_dinh_ly_goc() -> list[dict]:
    """Trả bản sao danh sách các định lý gốc chuẩn Khuôn 5 Tầng (chống sửa cache)."""
    tep = resolve_tu_vi_data(TEN_TEP)
    return [dict(d) for d in _doc_theo_duong_dan(tep)]


def lay_theo_id(ma: str) -> dict | None:
    return next((d for d in doc_dinh_ly_goc() if d.get("id") == ma), None)
