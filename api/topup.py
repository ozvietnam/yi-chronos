"""API Nạp xu VietQR (Demo + đầu chờ SePay/payOS), gói mở nhanh Vận năm nay (19 xu) và tải PDF 99 xu."""
from __future__ import annotations

import logging
import os
from datetime import datetime
from typing import Optional
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import Response
from pydantic import BaseModel, Field

from engine import xu_wallet
from engine.payments import topup

_log = logging.getLogger(__name__)
router = APIRouter(tags=["topup-funnel"])
_PROD_ENVS = {"prod", "production"}


def _is_production_env() -> bool:
    for key in ("YI_ENV", "ENV", "ENVIRONMENT", "APP_ENV"):
        if (os.getenv(key) or "").strip().lower() in _PROD_ENVS:
            return True
    return False


def _is_demo_confirm_allowed() -> bool:
    """FAIL-CLOSED: khóa hẳn xác nhận nạp thử trên production và khi chưa bật rõ YI_TOPUP_MODE=demo."""
    if _is_production_env():
        return False
    return (os.getenv("YI_TOPUP_MODE") or "").strip().lower() == "demo"

_CUNG_VI_MAP = {
    "menh": "tính cách và lối sống",
    "phuc_duc": "tinh thần và sự an yên",
    "phu_mau": "cha mẹ, người nâng đỡ",
    "dien_trach": "nhà cửa và tài sản nền",
    "quan_loc": "công việc và định hướng nghề",
    "no_boc": "bạn bè, cộng sự",
    "thien_di": "đi lại, mở rộng bên ngoài",
    "tat_ach": "sức khỏe và nhịp sinh hoạt",
    "tai_bach": "tiền bạc và tích lũy",
    "tu_tuc": "con cái và kế hoạch dài hạn",
    "phu_the": "tình cảm, người đồng hành",
    "huynh_de": "anh chị em, người ngang vai",
}
_CUNG_TEN_TO_FN = {
    "Mệnh": "menh",
    "Phúc Đức": "phuc_duc",
    "Phụ Mẫu": "phu_mau",
    "Điền Trạch": "dien_trach",
    "Quan Lộc": "quan_loc",
    "Nô Bộc": "no_boc",
    "Thiên Di": "thien_di",
    "Tật Ách": "tat_ach",
    "Tài Bạch": "tai_bach",
    "Tử Tức": "tu_tuc",
    "Phu Thê": "phu_the",
    "Huynh Đệ": "huynh_de",
}
_GOI_Y_THANG = {
    "Mệnh": "Chậm lại, nhìn rõ ưu tiên cá nhân trước khi nhận thêm việc mới.",
    "Phúc Đức": "Ưu tiên nghỉ ngơi, gỡ bớt lo nghĩ không cần thiết.",
    "Phụ Mẫu": "Quan tâm người lớn trong nhà và kiểm tra kỹ giấy tờ.",
    "Điền Trạch": "Sắp xếp lại không gian sống, chi tiêu nền tảng chắc chắn.",
    "Quan Lộc": "Tập trung hoàn thiện việc đang dang dở thay vì dàn trải.",
    "Nô Bộc": "Rõ ràng thỏa thuận khi hợp tác với bạn bè hay đồng nghiệp.",
    "Thiên Di": "Cởi mở học hỏi khi ra ngoài, chuẩn bị kỹ trước chuyến đi.",
    "Tật Ách": "Lắng nghe dấu hiệu mệt mỏi của cơ thể, giữ giờ ngủ đều.",
    "Tài Bạch": "Cân đối thu chi và giữ một khoản dự phòng rõ ràng.",
    "Tử Tức": "Dành thời gian gần gũi con cái hoặc chăm chút việc mình gắn bó.",
    "Phu Thê": "Nói thẳng kỳ vọng với người thương bằng thái độ nhẹ nhàng.",
    "Huynh Đệ": "Phối hợp và minh bạch khi cùng làm việc với người ngang vai.",
}


class CreateTopupOrderRequest(BaseModel):
    xu_amount: int = Field(..., ge=10, le=5000)


class VanNamNhanhRequest(BaseModel):
    person_key: str = "self"
    target_year: Optional[int] = Field(None, ge=1900, le=2100)


@router.get("/api/topup/config")
def topup_config() -> dict:
    return topup.public_config()


def _dep_require_user(request: Request) -> dict:
    # Import cục bộ để monkeypatch api.auth.require_user vẫn ăn trước kiểm tra Pydantic 422.
    import api.auth
    return api.auth.require_user(request)


@router.post("/api/topup/orders", dependencies=[Depends(_dep_require_user)])
def topup_create_order(req: CreateTopupOrderRequest, http_request: Request) -> dict:
    from api.auth import require_user
    user = require_user(http_request)
    try:
        return topup.create_order(user["user_id"], req.xu_amount)
    except PermissionError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/api/topup/orders/{order_code}", dependencies=[Depends(_dep_require_user)])
def topup_get_order(order_code: str, http_request: Request) -> dict:
    from api.auth import require_user
    user = require_user(http_request)
    order = topup.get_order(order_code.upper().strip(), user["user_id"])
    if not order:
        raise HTTPException(status_code=404, detail="Không tìm thấy đơn nạp.")
    return order


@router.post("/api/topup/orders/{order_code}/demo-confirm", dependencies=[Depends(_dep_require_user)])
def topup_demo_confirm(order_code: str, http_request: Request) -> dict:
    from api.auth import require_user
    user = require_user(http_request)
    if not _is_demo_confirm_allowed():
        raise HTTPException(
            status_code=403,
            detail="Tính năng xác nhận nạp thử đã bị khóa trên môi trường này.",
        )
    try:
        return topup.confirm_demo_order(
            order_code.upper().strip(),
            user["user_id"],
            is_owner=(user.get("role") == "owner"),
        )
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc


@router.post("/api/webhooks/sepay")
async def webhook_sepay(http_request: Request) -> dict:
    # Xác thực API key TRƯỚC mọi thao tác cơ sở dữ liệu
    if not topup.verify_sepay_apikey(http_request.headers.get("authorization")):
        raise HTTPException(status_code=401, detail="Sai hoặc thiếu khóa xác thực SePay.")
    try:
        data = await http_request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Nội dung JSON không hợp lệ.") from exc
    if not isinstance(data, dict):
        raise HTTPException(status_code=400, detail="Dữ liệu webhook phải là đối tượng JSON.")
    if str(data.get("transferType") or "in").lower() != "in":
        return {"ok": True, "action": "ignored_outgoing"}
    content = str(data.get("content") or data.get("description") or "")
    try:
        amount_vnd = int(round(float(data.get("transferAmount") or 0)))
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail="Số tiền không hợp lệ.") from exc
    order_code = topup.extract_order_code(content)
    provider_ref = str(data.get("referenceCode") or data.get("id") or "")
    return topup.settle_provider_payment(
        provider="sepay",
        order_code=order_code,
        amount_vnd=amount_vnd,
        provider_ref=provider_ref,
        raw=data,
    )


@router.post("/api/webhooks/payos")
async def webhook_payos(http_request: Request) -> dict:
    try:
        body = await http_request.json()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Nội dung JSON không hợp lệ.") from exc
    data = body.get("data") if isinstance(body, dict) else None
    signature = body.get("signature") if isinstance(body, dict) else None
    # Xác thực chữ ký HMAC-SHA256 TRƯỚC mọi thao tác cơ sở dữ liệu
    if not isinstance(data, dict) or not topup.verify_payos_signature(data, signature):
        raise HTTPException(status_code=401, detail="Sai hoặc thiếu chữ ký payOS.")
    if body.get("success") is False or (body.get("code") is not None and str(body.get("code")) != "00"):
        return {"ok": True, "action": "ignored_unsuccessful"}
    try:
        amount_vnd = int(round(float(data.get("amount") or 0)))
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=400, detail="Số tiền không hợp lệ.") from exc
    desc = str(data.get("description") or "")
    order_code = topup.extract_order_code(desc) or (
        f"YI{data.get('orderCode')}" if data.get("orderCode") is not None else None
    )
    return topup.settle_provider_payment(
        provider="payos",
        order_code=order_code,
        amount_vnd=amount_vnd,
        provider_ref=str(data.get("reference") or data.get("orderCode") or ""),
        raw=data,
    )


def _dung_van_nam_12_thang(person: dict, target_year: int) -> dict:
    from engine.tu_vi import van_han as vh
    from engine.tu_vi.from_birth import cast_la_so_from_birth

    la_so = cast_la_so_from_birth(
        birth_datetime_local=person["birth_datetime_local"],
        timezone=person.get("timezone") or "Asia/Ho_Chi_Minh",
        gender=person.get("gender") or "nam",
    )
    nam_blk = vh.luu_nien_block(la_so, target_year)
    cung_nam_goc = str(nam_blk.get("cung_the") or (nam_blk.get("palace") or {}).get("name") or "Mệnh")
    cung_nam_fn = _CUNG_TEN_TO_FN.get(cung_nam_goc) or str((nam_blk.get("palace") or {}).get("fn") or "")
    cung_nam_ten = "Cộng sự" if cung_nam_goc == "Nô Bộc" else cung_nam_goc
    chu_de = _CUNG_VI_MAP.get(cung_nam_fn, cung_nam_ten.lower())
    sao_nam = [str(s) for s in (nam_blk.get("sao") or nam_blk.get("stars") or [])[:4]]
    tong_quan = (
        f"Năm {target_year} ({nam_blk.get('year_can_chi', '')}), trọng tâm đặt vào cung {cung_nam_ten} "
        f"({chu_de}). Các sao nổi bật: {', '.join(sao_nam) if sao_nam else 'đọc theo cung đối diện'}. "
        f"{_GOI_Y_THANG.get(cung_nam_goc, 'Hãy quan sát nhịp sống và điều chỉnh vừa sức từng quý.')}"
    )

    muoi_hai_thang: list[dict] = []
    for m in range(1, 13):
        mb = vh.luu_nguyet_block(la_so, target_year, m)
        p_goc = str(mb.get("cung_the") or (mb.get("palace") or {}).get("name") or "")
        p_name = "Cộng sự" if p_goc == "Nô Bộc" else p_goc
        am = mb.get("am_lich") or {}
        muoi_hai_thang.append({
            "thang_duong": m,
            "thang_am": am.get("thang") or m,
            "nhuan": bool(am.get("nhuan")),
            "cung_ten": p_name,
            "sao": [str(s) for s in (mb.get("sao") or mb.get("stars") or [])[:3]],
            "goi_y": _GOI_Y_THANG.get(p_goc, "Theo dõi nhịp làm việc và giữ cân bằng."),
        })

    return {
        "status": "ok",
        "target_year": target_year,
        "nam_can_chi": nam_blk.get("year_can_chi") or "",
        "cung_nam_ten": f"Cung {cung_nam_ten}",
        "tong_quan": tong_quan,
        "muoi_hai_thang": muoi_hai_thang,
        "loi_nhac": "Bản đồ 12 tháng dùng để chủ động sắp xếp nhịp sống và tự soi — không phải lời đoán chắc chuyện sẽ xảy ra.",
    }


@router.get("/api/hermes/van-nam-nhanh/latest", dependencies=[Depends(_dep_require_user)])
def van_nam_nhanh_latest(http_request: Request, person_key: str = "self", target_year: Optional[int] = None) -> dict:
    from api.auth import require_user
    user = require_user(http_request)
    year = target_year or datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).year
    saved = topup.get_van_nam_unlock(user["user_id"], person_key, year)
    return saved or {"status": "empty", "target_year": year}


@router.post("/api/hermes/van-nam-nhanh", dependencies=[Depends(_dep_require_user)])
def van_nam_nhanh_unlock(req: VanNamNhanhRequest, http_request: Request) -> dict:
    from api.auth import require_user
    from engine.deep_reading import _resolve

    user = require_user(http_request)
    uid = user["user_id"]
    year = req.target_year or datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).year

    saved = topup.get_van_nam_unlock(uid, req.person_key, year)
    if saved:
        return {**saved, "cached": True}

    _, person = _resolve(user_id=uid, person_key=req.person_key)
    if not person or not person.get("birth_datetime_local"):
        raise HTTPException(
            status_code=400,
            detail="Hồ sơ đang chọn chưa có ngày giờ sinh đã lưu. Xin bấm Lưu hồ sơ trước.",
        )

    price = 0 if user.get("role") == "owner" else xu_wallet.WEB_PACKAGE_XU["van_nam"]
    ref = f"vannam:{uid}:{req.person_key}:{year}"
    if price > 0:
        sp = xu_wallet.spend(uid, price, "van_nam_12_thang", ref=ref, idempotent=True)
        if not sp.get("ok"):
            have = int(sp.get("have") or 0)
            raise HTTPException(
                status_code=402,
                detail={
                    "message": f"Cần {price} xu để mở Vận năm {year}, ví của bạn đang có {have} xu.",
                    "need": price,
                    "have": have,
                    "missing": max(1, price - have),
                },
            )

    try:
        payload = _dung_van_nam_12_thang(person, year)
        topup.save_van_nam_unlock(uid, req.person_key, year, payload)
    except Exception as exc:
        _log.warning("lỗi dựng bài vận năm nhanh %s/%s: %s", uid, year, type(exc).__name__)
        if price > 0:
            xu_wallet.grant(uid, price, "refund_van_nam", ref=f"refund:{ref}")
        raise HTTPException(status_code=500, detail="Chưa dựng được bài Vận năm nay. Xu (nếu đã trừ) đã được hoàn lại.") from exc

    return {**payload, "cached": False, "xu_charged": price}


@router.get("/api/hermes/deep-reading/pdf")
def hermes_deep_reading_pdf(http_request: Request, person_key: str = "self") -> Response:
    from api.auth import require_user
    from engine.deep_reading import _resolve, get_latest
    from engine.tu_vi.deep_reading_pdf import render_deep_reading_pdf_bytes

    user = require_user(http_request)
    uid = user["user_id"]
    saved = get_latest(user_id=uid, person_key=person_key)
    if not saved or not saved.get("phe_menh"):
        raise HTTPException(status_code=404, detail="Bạn chưa có bài Sổ Tay 99 xu đã hoàn thành cho hồ sơ này.")

    _, person = _resolve(user_id=uid, person_key=person_key)
    name = (person or {}).get("name") or user.get("display_name") or "Bạn"
    birth_raw = (person or {}).get("birth_datetime_local") or ""
    birth_info = f"Sinh: {birth_raw.replace('T', ' ')[:16]}" if birth_raw else ""

    try:
        pdf_bytes = render_deep_reading_pdf_bytes(
            person_name=name,
            birth_info=birth_info,
            phe_menh=saved["phe_menh"],
        )
    except Exception as exc:
        _log.warning("lỗi xuất PDF bài đọc sâu user=%s: %s", uid, type(exc).__name__)
        raise HTTPException(status_code=500, detail="Chưa xuất được tệp PDF lúc này. Xin thử lại sau.") from exc

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="so-tay-luan-giai-la-so.pdf"',
            "X-Content-Type-Options": "nosniff",
        },
    )
