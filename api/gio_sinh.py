"""Cổng "Tìm lại giờ sinh" (ADR-0033). Mở cho khách chưa đăng nhập: không gọi máy viết, không giữ trạng thái,
không lưu gì; chỉ giới hạn lượt để khỏi bị bắt tính liên tục."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, field_validator

from api.schemas import normalize_gender_nfc

from api.service_auth import optional_caller, rate_limit_caller

router = APIRouter(tags=["gio-sinh"])


class BietGi(BaseModel):
    kieu: Literal["gan", "khoang", "luc", "khong"] = "khong"
    gio: str | None = Field(None, max_length=5)    # "HH:MM" theo đồng hồ (kiểu "gan")
    tu: str | None = Field(None, max_length=5)     # "HH:MM" theo đồng hồ (kiểu "khoang")
    den: str | None = Field(None, max_length=5)
    luc: str | None = Field(None, max_length=20)   # mã trong LUC_TRONG_NGAY


class TimGioIn(BaseModel):
    ngay: str = Field(max_length=10)               # YYYY-MM-DD
    gioi: Literal["nam", "nữ"]
    mien: Literal["bac", "nam"] | None = None
    biet: BietGi = BietGi()
    tra_loi: dict[str, str] | None = None          # None: mới hỏi; {}: chấm với những câu đã trả lời

    _norm_gioi = field_validator("gioi", mode="before")(normalize_gender_nfc)


def _han_muc(caller: dict = Depends(optional_caller)) -> None:
    rate_limit_caller(caller, bucket="gio_sinh", limit=120, window_sec=3600)


def _han_muc_doi_gio(caller: dict = Depends(optional_caller)) -> None:
    rate_limit_caller(caller, bucket="doi_gio", limit=600, window_sec=3600)


@router.get("/api/gio-sinh/doi-gio", dependencies=[Depends(_han_muc_doi_gio)])
def gio_sinh_doi_gio(luc: str = Query(max_length=25), timezone: str = Query("Asia/Ho_Chi_Minh", max_length=40)) -> dict:
    """Giờ trên giấy của người sinh 1943–1975 lùi mấy tiếng thì ra giờ lập lá, và có phải hỏi nơi sinh không."""
    from core import doi_gio
    try:
        dong_ho = datetime.fromisoformat(luc).replace(tzinfo=None)
    except ValueError:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh chưa đúng dạng.") from None
    x = doi_gio.xet(dong_ho, timezone)
    lap = doi_gio.gio_lap_la(dong_ho, x["tru"])
    return {**x, "lua_chon": [{"nhan": nhan, "timezone": mui} for nhan, mui in x["lua_chon"]],
            "timezone": doi_gio.mui_dung(dong_ho, timezone), "lap_la": lap.isoformat(timespec="minutes"),
            "nguon": [n["hien"] for n in doi_gio.NGUON]}


@router.get("/api/gio-sinh/luc")
def gio_sinh_luc() -> dict:
    """Danh sách "lúc trong ngày" cho người chỉ nghe kể (gà gáy, mặt trời mọc…)."""
    from engine.gio_sinh.tim_gio import LUC_TRONG_NGAY
    return {"luc": [{"ma": ma, "nhan": nhan, "gio": chi} for ma, nhan, chi in LUC_TRONG_NGAY]}


@router.post("/api/gio-sinh/tim", dependencies=[Depends(_han_muc)])
def gio_sinh_tim(req: TimGioIn) -> dict:
    """Trả các giờ còn ngờ, câu hỏi phối kiểm có nguồn sách, và kết quả nếu gửi kèm `tra_loi`."""
    from engine.gio_sinh.tim_gio import tim
    try:
        return tim(ngay=req.ngay, gioi=req.gioi, mien=req.mien,
                   biet=req.biet.model_dump(exclude_none=True), tra_loi=req.tra_loi)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from None
