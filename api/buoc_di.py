"""Đường ghi bước đi + góp ý của khách, và bảng xem cho chủ trang (ADR-0031)."""
from __future__ import annotations

import logging
import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field

from api.auth import rate_limit_ip, require_owner
from engine import buoc_di, ratelimit
from engine.yi_wiki.funnel_report import get_funnel_report

logger = logging.getLogger(__name__)
router = APIRouter(tags=["buoc-di"])


class BuocIn(BaseModel):
    phien: str = Field(max_length=32)
    buoc: str = Field(max_length=20)
    may: str = Field("", max_length=2)
    nguon: str = Field("", max_length=20)


class GopYIn(BaseModel):
    danh_gia: str = Field(max_length=10)
    loi: str = Field("", max_length=1000)
    o_dau: str = Field("", max_length=40)


def _con_luot(request: Request, ten: str, moi_khach: int, ca_trang: int) -> bool:
    """Đường ghi mở cho mọi người nên có trần theo khách (mỗi giờ) và trần cả trang (mỗi ngày).
    Địa chỉ mạng chỉ làm khoá đếm tạm của bộ giới hạn, không ghi vào sổ."""
    ip = rate_limit_ip(request)
    if ip and not ratelimit.allow(f"{ten}_ip:{ip}", limit=moi_khach, window_sec=3600):
        return False
    return ratelimit.allow(f"{ten}_tong", limit=ca_trang, window_sec=86400)


@router.post("/api/buoc", status_code=204)
def ghi_buoc(b: BuocIn, request: Request) -> Response:
    # Đếm hỏng thì thôi: khách không bao giờ thấy lỗi vì chuyện đếm của mình.
    if not _con_luot(request, "buoc", 120, 20000):
        return Response(status_code=204)
    try:
        buoc_di.ghi(b.phien, b.buoc, b.may, b.nguon)
    except sqlite3.Error as exc:
        logger.warning("không ghi được bước đi: %s", type(exc).__name__)
    return Response(status_code=204)


@router.post("/api/gop-y")
def gop_y(g: GopYIn, request: Request) -> dict:
    if not _con_luot(request, "gop_y", 10, 500):
        raise HTTPException(429, "Bạn vừa gửi khá nhiều góp ý. Xin thử lại sau một giờ.")
    if not buoc_di.ghi_gop_y(g.danh_gia, g.loi, g.o_dau):
        raise HTTPException(400, "Xin chọn một trong ba mức trước khi gửi.")
    return {"status": "ok"}


def _dep_require_owner(request: Request) -> dict:
    # Gọi qua biến module để monkeypatch api.buoc_di.require_owner vẫn có hiệu lực.
    return require_owner(request)


@router.get("/api/admin/buoc", dependencies=[Depends(_dep_require_owner)])
def xem_buoc(request: Request, so_ngay: int = 30) -> dict:
    require_owner(request)
    return buoc_di.tong_ket(so_ngay)


@router.get("/api/admin/buoc/report", dependencies=[Depends(_dep_require_owner)])
def bao_cao_pheu_khach(request: Request, so_ngay: int = 30) -> dict:
    """Báo cáo phễu 0-PII 'Khách dừng ở đâu' (`Free -> 19 xu -> 99 xu + PDF`, chỉ Chủ trang)."""
    require_owner(request)
    return get_funnel_report(so_ngay)
