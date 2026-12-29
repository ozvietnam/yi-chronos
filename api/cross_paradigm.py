"""API authed-self cho orchestrator liên-phái (web YI-Chronos).

#55 hôn nhân song phái (1 lá, 12 khía cạnh) + #56 so đôi đích danh (2 lá). Đối ứng
kênh service-keyed AppChat ở `api/sync.py`. CÙNG lõi (`engine.cross_paradigm.service`)
→ cùng ví xu TRUNG TÂM, cùng cache "một việc một lần" (Iron #4), không double-charge.

Privacy: `require_caller` (session cookie / X-API-Key) — KHÁCH ẩn danh → 401. User chỉ
luận trên person CỦA CHÍNH MÌNH (resolve theo user_id của caller) → không IDOR.
"""
from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import text

from api.service_auth import require_caller
from engine.db import session_scope

router = APIRouter(tags=["cross-paradigm"])


def _person(user_id: int, person_key: str) -> Optional[dict]:
    with session_scope(service=True) as conn:
        p = conn.execute(
            text("""SELECT gender, birth_datetime_local, timezone
                    FROM user_persons WHERE user_id=:u AND person_key=:pk"""),
            {"u": user_id, "pk": person_key},
        ).fetchone()
    if not p:
        return None
    return {"gender": p[0], "birth_datetime_local": p[1],
            "timezone": p[2] or "Asia/Ho_Chi_Minh"}


class BirthInput(BaseModel):
    datetime_local: Optional[str] = None
    gender: Optional[str] = None
    timezone: str = "Asia/Ho_Chi_Minh"


class HonNhanRequest(BaseModel):
    person_key: str = "self"


@router.post("/api/cross-paradigm/hon-nhan")
def hon_nhan_self(req: HonNhanRequest,
                  caller: dict = Depends(require_caller)) -> dict:
    """#55 — hợp nhất song phái (12 khía cạnh) cho lá của chính user. Trừ 30 xu."""
    from engine.cross_paradigm import service as cps
    uid = int(caller["user_id"])
    person = _person(uid, req.person_key)
    if not person or not person.get("birth_datetime_local"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            "thiếu giờ sinh — cập nhật person trước khi luận")
    out = cps.run_hon_nhan_song_phai(uid, person)
    if out.get("status") == "insufficient_xu":
        raise HTTPException(status.HTTP_402_PAYMENT_REQUIRED, out)
    return out


class TinhDuyenRequest(BaseModel):
    person_key: str = "self"


@router.post("/api/cross-paradigm/tinh-duyen")
def tinh_duyen_self(req: TinhDuyenRequest,
                    caller: dict = Depends(require_caller)) -> dict:
    """Tình duyên nữ mệnh (engine làm giàu) cho lá của chính user. Trừ 30 xu (cache Iron #4)."""
    from engine.cross_paradigm import service as cps
    uid = int(caller["user_id"])
    person = _person(uid, req.person_key)
    if not person or not person.get("birth_datetime_local"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            "thiếu giờ sinh — cập nhật person trước khi luận")
    out = cps.run_tinh_duyen(uid, person)
    if out.get("status") == "insufficient_xu":
        raise HTTPException(status.HTTP_402_PAYMENT_REQUIRED, out)
    # ADDITIVE: thêm lớp trình bày dùng chung (web + AppChat) — GIỮ mọi key cũ.
    from engine.tinh_duyen.display import build_display
    out["display"] = build_display(out, person.get("gender") or "nữ")
    return out


class PhacHoaRequest(BaseModel):
    person_key: str = "self"
    vung_mien: Optional[str] = None
    dan_toc: Optional[str] = None
    do_tuoi: Optional[str] = None
    gen_anh: bool = True


@router.post("/api/cross-paradigm/tinh-duyen/phac-hoa")
def tinh_duyen_phac_hoa(req: PhacHoaRequest,
                        caller: dict = Depends(require_caller)) -> dict:
    """Phác hoạ CHÂN DUNG BIỂU TƯỢNG người phối ngẫu (đọc đồng dạng — Iron #4/#6/#8).

    KHÔNG phải tiên đoán gương mặt người thật sẽ cưới — là hình tượng hoá KHÍ CHẤT
    cung Phu Thê (KIỂU người cấu trúc của user vận hành hợp). Trừ 50 xu (gen ảnh tốn
    tiền THẬT). Ảnh graceful: thiếu key → image_b64=null + note, KHÔNG sập. Cache Iron #4.
    """
    from engine.cross_paradigm import service as cps
    uid = int(caller["user_id"])
    person = _person(uid, req.person_key)
    if not person or not person.get("birth_datetime_local"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            "thiếu giờ sinh — cập nhật person trước khi phác hoạ")
    out = cps.run_phac_hoa_phoi_ngau(
        uid, person, vung_mien=req.vung_mien, dan_toc=req.dan_toc,
        do_tuoi=req.do_tuoi, gen_anh=req.gen_anh)
    if out.get("status") == "insufficient_xu":
        raise HTTPException(status.HTTP_402_PAYMENT_REQUIRED, out)
    return out


class GieoQueRequest(BaseModel):
    cau_hoi: str
    seed_numbers: Optional[list[int]] = None


@router.post("/api/cross-paradigm/tinh-duyen/gieo-que")
def tinh_duyen_gieo_que(req: GieoQueRequest,
                        caller: dict = Depends(require_caller)) -> dict:
    """Gieo 1 quẻ Mai Hoa cho câu hỏi QUYẾT ĐỊNH tình duyên (đọc đồng dạng, Iron #4).

    KHÔNG charge thêm xu — đã trả phí ở /tinh-duyen; gieo quẻ chỉ soi tâm cho câu
    quyết-định, KHÔNG cát/hung, KHÔNG chốt nên/không cưới-chia. Engine deterministic.
    """
    from engine.tinh_duyen.gieo_que_quyet_dinh import gieo_que_tinh_duyen
    cau_hoi = (req.cau_hoi or "").strip()
    if not cau_hoi:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            "thiếu câu hỏi quyết định — không nghi không bói (Iron #4)")
    return gieo_que_tinh_duyen(cau_hoi, req.seed_numbers)


@router.post("/api/cross-paradigm/tinh-duyen/narrate")
def tinh_duyen_narrate(req: TinhDuyenRequest,
                       caller: dict = Depends(require_caller)) -> dict:
    """Diễn đạt (sage narrate) output tình duyên đã cached — KHÔNG charge thêm.

    Đọc lại engine output qua run_tinh_duyen: nếu đã cached trong TTL (Iron #4) → trả
    bản cũ với charged_xu=0; chỉ trừ xu nếu user CHƯA từng luận (miss cache)."""
    from engine.cross_paradigm import service as cps
    from engine.cross_paradigm.narrate import narrate_tinh_duyen
    uid = int(caller["user_id"])
    person = _person(uid, req.person_key)
    if not person or not person.get("birth_datetime_local"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            "thiếu giờ sinh — cập nhật person trước khi luận")
    out = cps.run_tinh_duyen(uid, person)
    if out.get("status") == "insufficient_xu":
        raise HTTPException(status.HTTP_402_PAYMENT_REQUIRED, out)
    narration = narrate_tinh_duyen(person, out)
    return {"narration": narration}


class CoupleSyncRequest(BaseModel):
    person_key: str = "self"
    partner_person_key: Optional[str] = None
    partner_birth: Optional[BirthInput] = None


@router.post("/api/couple-sync")
def couple_sync_self(req: CoupleSyncRequest,
                     caller: dict = Depends(require_caller)) -> dict:
    """#56 — so đôi đích danh 2 lá. Người thứ 2: partner_person_key (đã lưu) hoặc
    partner_birth (nhập trực tiếp, KHÔNG lưu — PDPL). Trừ 30 xu (cache Iron #4)."""
    from engine.cross_paradigm import service as cps
    uid = int(caller["user_id"])
    person_a = _person(uid, req.person_key)
    person_b = None
    if req.partner_person_key:
        person_b = _person(uid, req.partner_person_key)
    if req.partner_birth and req.partner_birth.datetime_local:
        person_b = {"gender": req.partner_birth.gender,
                    "birth_datetime_local": req.partner_birth.datetime_local,
                    "timezone": req.partner_birth.timezone}
    if not person_a or not person_a.get("birth_datetime_local"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            "thiếu giờ sinh của bạn (person 'self')")
    if not person_b or not person_b.get("birth_datetime_local"):
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            "thiếu giờ sinh người thứ 2 (partner_person_key hoặc partner_birth)")
    out = cps.run_couple_sync(uid, person_a, person_b)
    if out.get("status") == "insufficient_xu":
        raise HTTPException(status.HTTP_402_PAYMENT_REQUIRED, out)
    return out


class HoiTuMotTrangRequest(BaseModel):
    person_key: str = "self"


@router.post("/api/cross-paradigm/hoi-tu-1-trang")
def hoi_tu_mot_trang_self(req: HoiTuMotTrangRequest,
                          caller: dict = Depends(require_caller)) -> dict:
    """Bản Đồ Hội Tụ 1 Trang (0-LLM, 0 xu, chỉ đọc hồ sơ của chính người đăng nhập)."""
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from datetime import datetime as _dt
    from core import doi_gio
    from engine.cross_paradigm.ban_hoi_tu_1_trang import build_ban_hoi_tu_1_trang

    uid = int(caller["user_id"])
    person = _person(uid, req.person_key)
    if not person or not person.get("birth_datetime_local"):
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_ENTITY,
            "thiếu giờ sinh — cập nhật hồ sơ trước khi dựng Bản Đồ Hội Tụ 1 Trang",
        )
    bdt = str(person["birth_datetime_local"]).strip()
    tz_name = str(person.get("timezone") or "Asia/Ho_Chi_Minh").strip()
    raw_gender = str(person.get("gender") or "nam").strip().lower()
    if raw_gender in ("nam", "male", "m"):
        gender = "nam"
    elif raw_gender in ("nữ", "nu", "female", "f"):
        gender = "nữ"
    else:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"giới tính không hợp lệ: {raw_gender}")
    try:
        _dt.fromisoformat(bdt)
        ZoneInfo(doi_gio.mui_hien_tai(tz_name))
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, f"dữ liệu giờ sinh/múi giờ không hợp lệ: {exc}")
    try:
        return build_ban_hoi_tu_1_trang(
            case_label=req.person_key,
            birth_datetime_local=bdt,
            gender=gender,
            timezone=tz_name,
        )
    except (ValueError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))
