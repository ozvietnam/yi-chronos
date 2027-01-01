"""Bộ nạp Lô 6 Định Lý Gốc Trung Đạo theo Khuôn 5 Tầng (`decisions/0052`).

Không gọi AI, chỉ đọc dữ liệu cấu trúc tĩnh tại `data/tu_vi/dinh_ly_goc_trung_dao.json`.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

TEP = Path(__file__).resolve().parents[2] / "data" / "tu_vi" / "dinh_ly_goc_trung_dao.json"
KHUON_5_TANG = (
    "bao_toan",
    "pho_thanh_troc",
    "tien_trinh_ngu_uan",
    "dong_khi_chieu_duyen",
    "khe_tinh_thuc",
)


@lru_cache(maxsize=1)
def doc_dinh_ly_goc() -> list[dict]:
    """Trả danh sách 6 định lý gốc chuẩn Khuôn 5 Tầng."""
    raw = json.loads(TEP.read_text(encoding="utf-8"))
    return list(raw.get("dinh_ly") or [])


def lay_theo_id(ma: str) -> dict | None:
    return next((d for d in doc_dinh_ly_goc() if d.get("id") == ma), None)
