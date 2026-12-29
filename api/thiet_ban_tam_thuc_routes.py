# -*- coding: utf-8 -*-
"""APIRouter độc lập — Thiết Bản Thần Số & Tam Thức (Đại Lục Nhâm · Thái Ất).

Thiết kế tách biệt (KHÔNG sửa `api/main.py` — bàn giao cho đội `yi-chronos` gắn
`app.include_router(router)` khi hợp nhất). Tất cả endpoint thuần tất định,
chỉ đọc cổ thư / toán học chu kỳ PUBLIC-DOMAIN, không ghi DB, không gọi LLM trả phí.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from engine.tam_thuc import (
    DAI_LUC_NHAM_SOURCE,
    THAI_AT_SOURCE,
    audit_720_khoa,
    cast_dai_luc_nham,
    cast_dai_luc_nham_from_datetime,
    tinh_thai_at_nien_gia,
)
from engine.tam_thuc.thai_at import audit_thai_at_360_cycle
from engine.thiet_ban import METHOD_ID, SOURCE_REF

router = APIRouter(prefix="/api/tam-thuc-thiet-ban", tags=["thiet-ban", "tam-thuc"])

_WIKI_DB = Path(__file__).resolve().parents[1] / "data" / "yi_wiki" / "wiki.sqlite3"


class ThietBanBirthReq(BaseModel):
    birth_datetime_local: str = Field(..., description="ISO giờ sinh địa phương, vd 1990-05-12T08:30")
    gender: str = Field("nam", description="nam | nữ")
    timezone: str = "Asia/Ho_Chi_Minh"
    max_age: int = Field(80, ge=1, le=108)


class ThietBanKaoKhacReq(BaseModel):
    birth_datetime_local: str = Field(..., description="ISO giờ sinh địa phương")
    cha_chi: Optional[str] = Field(None, description="Địa chi năm sinh cha")
    me_chi: Optional[str] = Field(None, description="Địa chi năm sinh mẹ")
    timezone: str = "Asia/Ho_Chi_Minh"


class DaiLucNhamReq(BaseModel):
    datetime_local: Optional[str] = Field(None, description="ISO dương lịch; nếu để trống phải truyền đủ 4 trường Can/Chi/Giờ/Nguyệt Tướng")
    timezone: str = "Asia/Ho_Chi_Minh"
    day_stem: Optional[str] = None
    day_branch: Optional[str] = None
    hour_branch: Optional[str] = None
    nguyet_tuong: Optional[str] = None


class ThaiAtReq(BaseModel):
    year_ce: int = Field(..., ge=-5000, le=5000, description="Năm Công lịch")


def _safe_thiet_ban_counts() -> dict:
    """Đọc số lượng thật từ bảng `tabular_verses` (chế độ chỉ-đọc `?mode=ro`)."""
    if not _WIKI_DB.exists():
        return {"db_present": False, "tong_dieu_van": 0, "chi_tiet_corpus": {}}
    con = None
    try:
        con = sqlite3.connect(f"file:{_WIKI_DB}?mode=ro", uri=True)
        rows = con.execute(
            "SELECT book_corpus_id, COUNT(*) FROM tabular_verses "
            "WHERE book_corpus_id IN ('thiet-ban-than-so', 'thiet-ban-than-so-tujie') "
            "GROUP BY book_corpus_id"
        ).fetchall()
        detail = {k: int(v) for k, v in rows}
        return {"db_present": True, "tong_dieu_van": sum(detail.values()), "chi_tiet_corpus": detail}
    except Exception:
        return {"db_present": False, "tong_dieu_van": 0, "chi_tiet_corpus": {}}
    finally:
        if con is not None:
            con.close()


@router.get("/thiet-ban/overview")
def thiet_ban_overview() -> dict:
    """Tổng quan Thiết Bản Thần Số độc lập: thống kê kho điều văn + cấu trúc 120 khắc (12 giờ × 10 phân khắc / 96 sơ khắc 8×12)."""
    counts = _safe_thiet_ban_counts()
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
        "corpus": counts,
        "epistemic_note": "Trình bày cấu trúc số lý và đối chiếu bản in gốc Thiết Bản; không phán định số phận.",
    }


@router.post("/thiet-ban/lap-so")
def thiet_ban_lap_so_api(req: ThietBanBirthReq) -> dict:
    from engine.thiet_ban.lap_so import lap_thiet_ban_so, luu_nien_chain
    try:
        bm = lap_thiet_ban_so(req.birth_datetime_local, req.gender, req.timezone)
        ln = luu_nien_chain(req.birth_datetime_local, req.gender, req.max_age, req.timezone)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi lập số Thiết Bản: {exc}")
    return {"status": "ok", "method": METHOD_ID, "source": SOURCE_REF, "ban_menh": bm, "luu_nien": ln}


@router.post("/thiet-ban/kao-khac")
def thiet_ban_kao_khac_api(req: ThietBanKaoKhacReq) -> dict:
    from engine.thiet_ban.kao_khac import kao_khac_from_birth
    try:
        res = kao_khac_from_birth(req.birth_datetime_local, req.cha_chi, req.me_chi, req.timezone)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi Khảo Khắc: {exc}")
    return {"status": "ok", "method": "考时定刻·乾坤流度数法", "source": SOURCE_REF, **res}


@router.post("/thiet-ban/bat-quai-gia-tac")
def thiet_ban_bat_quai_gia_tac_api(req: ThietBanBirthReq) -> dict:
    from engine.thiet_ban.bat_quai_gia_tac import bat_quai_gia_tac
    try:
        res = bat_quai_gia_tac(req.birth_datetime_local, req.timezone)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi Bát Quái Gia Tắc: {exc}")
    return {"status": "ok", "method": "八卦加则法", "source": SOURCE_REF, **res}


@router.post("/dai-luc-nham/lap")
def dai_luc_nham_lap(req: DaiLucNhamReq) -> dict:
    try:
        if req.datetime_local:
            res = cast_dai_luc_nham_from_datetime(req.datetime_local, req.timezone)
        elif req.day_stem and req.day_branch and req.hour_branch and req.nguyet_tuong:
            res = cast_dai_luc_nham(req.day_stem, req.day_branch, req.hour_branch, req.nguyet_tuong)
        else:
            raise ValueError("Cần cung cấp `datetime_local` hoặc đủ bộ 4 `(day_stem, day_branch, hour_branch, nguyet_tuong)`.")
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi lập bàn Đại Lục Nhâm: {exc}")
    return {"status": "ok", "source": DAI_LUC_NHAM_SOURCE, **res}


@router.get("/dai-luc-nham/720-summary")
def dai_luc_nham_720(nguyet_tuong: str = Query("Hợi")) -> dict:
    try:
        return {"status": "ok", "source": DAI_LUC_NHAM_SOURCE, **audit_720_khoa(nguyet_tuong)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi quét 720 khóa: {exc}")


@router.post("/thai-at/tinh")
def thai_at_tinh(req: ThaiAtReq) -> dict:
    try:
        return {"status": "ok", **tinh_thai_at_nien_gia(req.year_ce)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi tính Thái Ất: {exc}")


@router.get("/thai-at/chu-ky")
def thai_at_chu_ky(start_year: int = Query(1864, ge=-4000, le=4000)) -> dict:
    try:
        return {"status": "ok", "source": THAI_AT_SOURCE, **audit_thai_at_360_cycle(start_year)}
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Lỗi kiểm chứng chu kỳ 360 năm: {exc}")
