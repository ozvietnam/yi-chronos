"""Cổng "Tìm lại giờ sinh" (ADR-0033). Mở cho khách chưa đăng nhập: không gọi máy viết, không giữ trạng thái,
không lưu gì; chỉ giới hạn lượt để khỏi bị bắt tính liên tục."""
from __future__ import annotations

from datetime import datetime
import re
from typing import Any, Literal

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


_MODERN_BOOK_RE = re.compile(
    r"(?:«[^«»]*(?:Tử Vi Hàm Số|Tử Vi Nghiệm Lý|Tử Vi Giảng Minh|Tử Vi Chỉ Nam|Tử Vi \(Vô Long\)|"
    r"Lịch Việt Nam thế kỷ XX–XXI|Tinh Thành)[^«»]*»"
    r"|Nguyễn Phát Lộc|Trần Tiến Bình|Thiên Phúc Vũ Tiến Phúc|Vũ Tiến Phúc|"
    r"Song An Đỗ Văn Lưu|Đỗ Văn Lưu|Vô Long|"
    r"cụ Thiên Lương|bản của Thiên Lương|,\s*Thiên Lương)",
    re.IGNORECASE,
)
_TRANG_TEP_RE = re.compile(r"(?:phần[ \t]+[IVX]+,[ \t]*)?trang[ \t]+tệp[ \t]+\d+(?:[ \t]*[–-][ \t]*\d+)?", re.IGNORECASE)
_TR_PAGE_RE = re.compile(r"tr\.[ \t]*\d+(?:[ \t]*[–-][ \t]*\d+)?", re.IGNORECASE)
_EMPTY_PAREN_RE = re.compile(r"\([,; \t]*\)")
_SPACE_BEFORE_PUNCT_RE = re.compile(r"(?<=\S)[ \t]+([.,;:])")
_MULTI_SPACE_RE = re.compile(r"[ \t]{2,}")
_SENTENCE_LOWER_RE = re.compile(r"([.!?][ \t]+)tư liệu Tử Vi cổ truyền")
_PUBLIC_DOI_GIO_NGUON = ["Sổ múi giờ quốc tế (IANA TZDB — phần Việt Nam)"]
_PUBLIC_DOI_GIO_NGUON_OBJ = {
    "sach": "Sổ múi giờ quốc tế (IANA TZDB)",
    "tac_gia": "Cơ sở dữ liệu múi giờ quốc tế",
    "trang": "Asia/Ho_Chi_Minh, Asia/Hanoi",
    "cau": "Đối chiếu theo mốc đổi giờ chính thức lịch sử Việt Nam.",
    "hien": "Sổ múi giờ quốc tế (IANA TZDB — phần Việt Nam)",
}


def _sanitize_gio_sinh_text(text: str) -> str:
    """Ẩn tên sách/tác giả hiện đại Việt Nam & nhãn `trang tệp XX` khỏi phản hồi công khai (tuyến tính O(n))."""
    s = _MODERN_BOOK_RE.sub("tư liệu Tử Vi cổ truyền", text)
    s_low = s.lower()
    if "trang" in s_low:
        s = _TRANG_TEP_RE.sub("", s)
    if "tr." in s_low:
        s = _TR_PAGE_RE.sub("", s)
    s = s.replace("tư liệu Tử Vi cổ truyền (tư liệu Tử Vi cổ truyền)", "tư liệu Tử Vi cổ truyền")
    s = s.replace("tư liệu Tử Vi cổ truyền của tư liệu Tử Vi cổ truyền", "tư liệu Tử Vi cổ truyền")
    s = s.replace("tư liệu Tử Vi cổ truyền và tư liệu Tử Vi cổ truyền", "hai tài liệu đối chiếu")
    s = s.replace("Sách tư liệu Tử Vi cổ truyền", "Một tài liệu khảo cứu khác")
    s = s.replace("sách tư liệu Tử Vi cổ truyền", "một tài liệu khảo cứu khác")
    s = _EMPTY_PAREN_RE.sub("", s)
    s = _SPACE_BEFORE_PUNCT_RE.sub(r"\1", s)
    s = re.sub(r",[ \t]*([.,;:]|$)", r"\1", s)
    s = _MULTI_SPACE_RE.sub(" ", s)
    s = _SENTENCE_LOWER_RE.sub(r"\1Tư liệu Tử Vi cổ truyền", s)
    if "Nô Bộc" in s:
        s = s.replace("Nô Bộc", "Cộng sự")
    return s.strip()


def _sanitize_nguon_item(item: dict[str, Any]) -> dict[str, Any]:
    if "iana" in str(item.get("sach") or "").lower() or "tz database" in str(item.get("sach") or "").lower():
        return dict(_PUBLIC_DOI_GIO_NGUON_OBJ)
    out = dict(item)
    if "sach" in out:
        out["sach"] = "Tư liệu Tử Vi cổ truyền"
    if "tac_gia" in out:
        out["tac_gia"] = "Tổng hợp cổ truyền"
    if "trang" in out:
        out["trang"] = "Tổng hợp"
    if "cau" in out and isinstance(out["cau"], str):
        out["cau"] = "Tóm lược quy tắc đối chiếu theo tư liệu cổ truyền."
    if "hien" in out and isinstance(out["hien"], str):
        out["hien"] = "Sổ múi giờ quốc tế (IANA TZDB — phần Việt Nam)"
    return out


def _sanitize_gio_sinh_public(obj: Any, *, in_doi_gio: bool = False) -> Any:
    if isinstance(obj, str):
        return _sanitize_gio_sinh_text(obj)
    if isinstance(obj, list):
        return [_sanitize_gio_sinh_public(x, in_doi_gio=in_doi_gio) for x in obj]
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k == "nguon" and isinstance(v, list):
                if in_doi_gio:
                    out[k] = [dict(_PUBLIC_DOI_GIO_NGUON_OBJ) if (v and isinstance(v[0], dict)) else _PUBLIC_DOI_GIO_NGUON[0]]
                else:
                    out[k] = [
                        _sanitize_nguon_item(x) if isinstance(x, dict) else _sanitize_gio_sinh_public(x)
                        for x in v
                    ]
            elif k == "nguon" and isinstance(v, dict):
                out[k] = _sanitize_nguon_item(v)
            else:
                out[k] = _sanitize_gio_sinh_public(v, in_doi_gio=(k == "doi_gio"))
        return out
    return obj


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
    return _sanitize_gio_sinh_public({
        **x,
        "lua_chon": [{"nhan": nhan, "timezone": mui} for nhan, mui in x["lua_chon"]],
        "timezone": doi_gio.mui_dung(dong_ho, timezone),
        "lap_la": lap.isoformat(timespec="minutes"),
        "nguon": list(_PUBLIC_DOI_GIO_NGUON),
    })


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
        return _sanitize_gio_sinh_public(
            tim(ngay=req.ngay, gioi=req.gioi, mien=req.mien,
                biet=req.biet.model_dump(exclude_none=True), tra_loi=req.tra_loi)
        )
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from None
