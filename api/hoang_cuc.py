"""API router — Hoàng Cực Kinh Thế tầng thời cuộc (Nguyên-Hội-Vận-Thế).

Public read-only. Lối đọc đồng dạng, không tiên đoán định mệnh.
"""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Query, Response

from engine.hoang_cuc import METHOD_ID, SOURCE_REF
from engine.hoang_cuc.cast import cast_hoang_cuc
from engine.hoang_cuc.khoi_so import XIANTIAN, bits_of, viet_of, year_que_method
from engine.hoang_cuc.nam_que_svg import nam_que_strip_svg
from engine.hoang_cuc.nguyen_hoi_van_the import timeline
from engine.luc_hao.jingfang import _split_trigrams

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/hoang-cuc", tags=["hoang-cuc"])


def _current_year_vn() -> int:
    return max(2027, datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).year)

_SVG_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'",
}


def _localize_nam_que(nam_que: dict) -> dict:
    """Việt hóa value_que/van_que/the_que và tách quẻ thượng/hạ ở biên HTTP, giữ bản Hán tại *_han."""
    nq = dict(nam_que)
    for key in ("value_que", "van_que", "the_que"):
        raw = nq.get(key)
        if isinstance(raw, str) and raw:
            nq[f"{key}_han"] = raw
            vi = viet_of(raw)
            if vi:
                nq[key] = vi
    han = nq.get("han")
    if isinstance(han, str) and han in XIANTIAN:
        td_bits = "".join(str(b) for b in reversed(bits_of(han)))
        upper, lower = _split_trigrams(td_bits)
        nq["upper_trigram"] = upper
        nq["lower_trigram"] = lower
    return nq


@router.get("/the-cuc")
def hoang_cuc_the_cuc(year: int = Query(..., ge=-64815, le=64784),
                      atoms: bool = Query(True)) -> dict:
    """Định vị 1 năm trong chu kỳ Nguyên-Hội-Vận-Thế + atoms trích từ sách."""
    try:
        res = dict(cast_hoang_cuc(year, with_atoms=atoms))
        if isinstance(res.get("nam_que"), dict):
            res["nam_que"] = _localize_nam_que(res["nam_que"])
        return {"status": "ok", **res}
    except ValueError:
        logger.warning("hoang_cuc_the_cuc invalid year=%s", year)
        raise HTTPException(status_code=400, detail="Năm không hợp lệ cho chu kỳ Hoàng Cực.")


@router.get("/timeline")
def hoang_cuc_timeline(start: int = Query(...), end: int = Query(...)) -> dict:
    """Dải mốc THẾ trong [start..end] cho UI trục thời gian (tối đa 3000 năm/lần)."""
    if end < start:
        raise HTTPException(status_code=400, detail="end < start")
    if end - start > 3000:
        raise HTTPException(status_code=400, detail="Tối đa 3000 năm mỗi lần")
    try:
        return {"status": "ok", "method": METHOD_ID, "source": SOURCE_REF,
                "marks": timeline(start, end)}
    except ValueError:
        logger.warning("hoang_cuc_timeline invalid range=%s..%s", start, end)
        raise HTTPException(status_code=400, detail="Khoảng năm không hợp lệ cho trục thời gian.")


@router.get("/nam-que")
def hoang_cuc_nam_que(year: int = Query(..., ge=1, le=9999)) -> dict:
    """Quẻ năm theo phép Hoàng Cực Kinh Thế cổ truyền (mọi năm 1..9999)."""
    try:
        return {"status": "ok", "year": year, "nam_que": _localize_nam_que(year_que_method(year))}
    except ValueError:
        logger.warning("hoang_cuc_nam_que invalid year=%s", year)
        raise HTTPException(status_code=400, detail="Năm không hợp lệ để lập quẻ năm.")


@router.get("/nam-que-strip.svg")
def hoang_cuc_nam_que_strip(birth: int = Query(..., ge=1900, le=2103),
                            now: Optional[int] = Query(None, ge=1900, le=2200)) -> Response:
    """SVG dải năm-quẻ cá nhân hoá theo năm sinh (đánh dấu năm `now`, mặc định năm hiện hành VN)."""
    target_now = _current_year_vn() if now is None else now
    svg = nam_que_strip_svg(birth, target_now)
    return Response(
        content=svg,
        media_type="image/svg+xml",
        headers={"Cache-Control": "public, max-age=86400", **_SVG_HEADERS},
    )


@router.get("/do-nam.svg")
def hoang_cuc_do_nam(birth: str = Query(..., description="YYYY-MM-DD HH:MM"),
                     gender: str = Query("nam"), year: Optional[int] = Query(None, ge=1864, le=2100),
                     timezone: str = Query("Asia/Ho_Chi_Minh")) -> Response:
    """ĐỒ NĂM — lá số lưu niên (3 lớp: năm-quẻ + Đại Vận + tứ hóa năm). SVG."""
    from engine.tu_vi.do_nam_svg import do_nam_svg
    target_year = _current_year_vn() if year is None else year
    try:
        svg = do_nam_svg(str(birth).replace("T", " "), gender or "nam", target_year, timezone)
    except Exception as exc:
        logger.warning("hoang_cuc_do_nam failed (%s)", type(exc).__name__)
        raise HTTPException(status_code=400, detail="Không thể vẽ Đồ Năm, vui lòng kiểm tra ngày giờ sinh và múi giờ.")
    return Response(
        content=svg,
        media_type="image/svg+xml",
        headers={"Cache-Control": "public, max-age=3600", **_SVG_HEADERS},
    )
