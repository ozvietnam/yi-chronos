# -*- coding: utf-8 -*-
"""APIRouter độc lập — Tổng quan Thiết Bản Thần Số & Tam Thức (Đại Lục Nhâm · Thái Ất).

Thiết kế tách biệt (KHÔNG sửa `api/main.py` — bàn giao cho đội `yi-chronos` gắn
`app.include_router(router)` khi hợp nhất). Không lặp lại 3 route Thiết Bản
`/lap-so`, `/kao-khac`, `/bat-quai-gia-tac` vốn đã có sẵn trong `api/thiet_ban.py`.
Mọi endpoint công khai đều gắn `optional_caller` + `rate_limit_caller`, chỉ đọc
dữ liệu / toán học chu kỳ PUBLIC-DOMAIN, không ghi DB, không gọi LLM trả phí.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from api.service_auth import optional_caller, rate_limit_caller
from engine.tam_thuc import (
    DAI_LUC_NHAM_SOURCE,
    THAI_AT_SOURCE,
    audit_720_khoa,
    cast_dai_luc_nham,
    cast_dai_luc_nham_from_datetime,
    tinh_thai_at_nien_gia,
)
from engine.tam_thuc.dai_luc_nham import BRANCHES, STEMS
from engine.tam_thuc.thai_at import (
    audit_thai_at_360_cycle,
    tinh_thai_at_thoi_gia_from_datetime,
)
from engine.thiet_ban import METHOD_ID, SOURCE_REF

router = APIRouter(prefix="/api/tam-thuc-thiet-ban", tags=["thiet-ban", "tam-thuc"])

_WIKI_DB = Path(__file__).resolve().parents[1] / "data" / "yi_wiki" / "wiki.sqlite3"


class DaiLucNhamReq(BaseModel):
    datetime_local: Optional[str] = Field(None, description="ISO dương lịch; nếu bỏ trống phải truyền đủ 4 trường Can/Chi/Giờ/Nguyệt Tướng")
    timezone: str = "Asia/Ho_Chi_Minh"
    day_stem: Optional[str] = None
    day_branch: Optional[str] = None
    hour_branch: Optional[str] = None
    nguyet_tuong: Optional[str] = None


class ThaiAtReq(BaseModel):
    year_ce: int = Field(..., ge=-5000, le=5000, description="Năm Công lịch")


class ThaiAtThoiGiaReq(BaseModel):
    datetime_local: str = Field(..., max_length=40, description="Thời điểm ISO dương lịch (không rỗng)")
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64, description="Múi giờ IANA")


def _safe_thiet_ban_counts() -> dict:
    """Đọc tổng số điều văn công khai (chỉ-đọc `?mode=ro`), không lộ trạng thái tệp hay tên bảng nội bộ."""
    if not _WIKI_DB.exists():
        return {"ready": False, "tong_dieu_van": 0}
    con = None
    try:
        con = sqlite3.connect(f"file:{_WIKI_DB}?mode=ro", uri=True)
        has_tbl = con.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='tabular_verses' LIMIT 1"
        ).fetchone() is not None
        if not has_tbl:
            return {"ready": False, "tong_dieu_van": 0}
        row = con.execute(
            "SELECT COUNT(*) FROM tabular_verses "
            "WHERE book_corpus_id IN ('thiet-ban-than-so', 'thiet-ban-than-so-tujie')"
        ).fetchone()
        total = int(row[0]) if row and row[0] is not None else 0
        return {"ready": True, "tong_dieu_van": total}
    except sqlite3.Error:
        return {"ready": False, "tong_dieu_van": 0}
    finally:
        if con is not None:
            con.close()


@router.get("/thiet-ban/overview")
def thiet_ban_overview(caller: dict = Depends(optional_caller)) -> dict:
    """Tổng quan Thiết Bản Thần Số độc lập (các endpoint tính toán dùng chung ở `/api/thiet-ban/*`)."""
    rate_limit_caller(caller, bucket="tb_overview", limit=60, window_sec=60)
    return {
        "status": "ok",
        "method": METHOD_ID,
        "source": SOURCE_REF,
        "license_spdx": "PUBLIC-DOMAIN",
        "khao_khac_frames": {
            "so_khac_8x12": 96,
            "tieu_khac_10x12": 120,
            "note_vi": "Khung cổ thư chia 12 canh giờ × 8 khắc = 96 khắc (15 phút/khắc); hệ mở rộng 12 × 10 = 120 tiểu khắc (12 phút/khắc).",
        },
        "corpus": _safe_thiet_ban_counts(),
        "epistemic_note": "Trình bày cấu trúc số lý và đối chiếu bản in gốc Thiết Bản; không phán định số phận.",
    }


def _format_dln_error_vi(exc: Exception) -> str:
    if isinstance(exc, ZoneInfoNotFoundError):
        return "Múi giờ không hợp lệ."
    msg = str(exc)
    low = msg.lower()
    if "no time zone found" in low:
        return "Múi giờ không hợp lệ."
    if (
        isinstance(exc, OverflowError)
        or "must be in range" in low
        or "invalid isoformat" in low
        or "day is out of range" in low
        or "month must be in" in low
        or "year must be in" in low
        or "hour must be in" in low
        or "minute must be in" in low
        or "second must be in" in low
        or "date value out of range" in low
    ):
        return "Ngày giờ không hợp lệ (ví dụ ngày 29/02 chỉ có ở năm nhuận; dùng định dạng YYYY-MM-DDTHH:MM)."
    return msg


@router.post("/dai-luc-nham/lap")
def dai_luc_nham_lap(req: DaiLucNhamReq, caller: dict = Depends(optional_caller)) -> dict:
    rate_limit_caller(caller, bucket="dln_lap", limit=60, window_sec=60)
    if req.datetime_local:
        try:
            res = cast_dai_luc_nham_from_datetime(req.datetime_local, req.timezone)
        except (ValueError, ZoneInfoNotFoundError, OverflowError) as exc:
            raise HTTPException(status_code=400, detail=_format_dln_error_vi(exc)) from exc
        return {"status": "ok", "source": DAI_LUC_NHAM_SOURCE, **res}

    if not (req.day_stem and req.day_branch and req.hour_branch and req.nguyet_tuong):
        raise HTTPException(
            status_code=400,
            detail="Cần cung cấp `datetime_local` hoặc đủ bộ 4 `(day_stem, day_branch, hour_branch, nguyet_tuong)`.",
        )
    if req.day_stem not in STEMS or req.day_branch not in BRANCHES or req.hour_branch not in BRANCHES or req.nguyet_tuong not in BRANCHES:
        raise HTTPException(status_code=400, detail="Can / Chi / Nguyệt Tướng không hợp lệ.")
    try:
        res = cast_dai_luc_nham(req.day_stem, req.day_branch, req.hour_branch, req.nguyet_tuong)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"status": "ok", "source": DAI_LUC_NHAM_SOURCE, **res}


@router.get("/dai-luc-nham/720-summary")
def dai_luc_nham_720(nguyet_tuong: str = Query("Hợi"), caller: dict = Depends(optional_caller)) -> dict:
    rate_limit_caller(caller, bucket="dln_720", limit=12, window_sec=60)
    if nguyet_tuong not in BRANCHES:
        raise HTTPException(status_code=400, detail="Nguyệt Tướng phải thuộc 12 Địa Chi.")
    return {"status": "ok", "source": DAI_LUC_NHAM_SOURCE, **audit_720_khoa(nguyet_tuong)}


@router.post("/thai-at/tinh")
def thai_at_tinh(req: ThaiAtReq, caller: dict = Depends(optional_caller)) -> dict:
    rate_limit_caller(caller, bucket="thai_at_tinh", limit=60, window_sec=60)
    try:
        return {"status": "ok", **tinh_thai_at_nien_gia(req.year_ce)}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/thai-at/thoi-gia")
def thai_at_thoi_gia(req: ThaiAtThoiGiaReq, caller: dict = Depends(optional_caller)) -> dict:
    rate_limit_caller(caller, bucket="thai_at_thoi_gia", limit=60, window_sec=60)
    if not req.datetime_local.strip():
        raise HTTPException(
            status_code=400,
            detail="Ngày giờ không được để trống (dùng định dạng YYYY-MM-DDTHH:MM).",
        )
    try:
        res = tinh_thai_at_thoi_gia_from_datetime(req.datetime_local, req.timezone)
    except (ValueError, ZoneInfoNotFoundError, OverflowError) as exc:
        raise HTTPException(status_code=400, detail=_format_dln_error_vi(exc)) from exc
    return {"status": "ok", **res}


@router.get("/thai-at/chu-ky")
def thai_at_chu_ky(start_year: int = Query(1864, ge=-4000, le=4000), caller: dict = Depends(optional_caller)) -> dict:
    rate_limit_caller(caller, bucket="thai_at_360", limit=12, window_sec=60)
    return {"status": "ok", "source": THAI_AT_SOURCE, **audit_thai_at_360_cycle(start_year)}
