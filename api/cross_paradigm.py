"""API authed-self cho orchestrator liên-phái (web YI-Chronos).

#55 hôn nhân song phái (1 lá, 12 khía cạnh) + #56 so đôi đích danh (2 lá). Đối ứng
kênh service-keyed AppChat ở `api/sync.py`. CÙNG lõi (`engine.cross_paradigm.service`)
→ cùng ví xu TRUNG TÂM, cùng cache "một việc một lần" (Iron #4), không double-charge.

Privacy: các tuyến lưu hồ sơ/tính xu dùng `require_caller` (session cookie / X-API-Key) — KHÁCH
ẩn danh → 401; riêng các tuyến công khai 0-LLM, Zero-PII (`/api/cross-paradigm/tong-van-2027`,
`/api/cross-paradigm/tam-su-6-the*`, `/api/cross-paradigm/bu-khuyet-tang-7`) dùng `optional_caller` +
`rate_limit_caller`. User chỉ luận
trên person CỦA CHÍNH MÌNH (resolve theo user_id của caller) → không IDOR.
"""
from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import text

from api.service_auth import optional_caller, rate_limit_caller, require_caller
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
    """Hợp nhất song phái (12 khía cạnh) cho lá số của chính người dùng. Phí: 30 xu."""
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
    """Phân tích tình duyên nữ mệnh cho lá số của chính người dùng. Phí: 30 xu (có lưu kết quả ngắn hạn)."""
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
    """Phác họa chân dung biểu tượng người phối ngẫu theo khí chất cung Phu Thê (tham khảo đồng dạng).

    Không tiên đoán ngoại hình người thật, mà gợi mở nét tính cách phù hợp với cấu trúc lá số.
    Phí: 50 xu; nếu chưa bật tạo ảnh thì vẫn trả mô tả đầy đủ không lỗi.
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
    """Gieo một quẻ Mai Hoa cho câu hỏi quyết định tình duyên (tham khảo đồng dạng, tất định).

    Không thu thêm phí sau khi đã mở mục tình duyên; không phán nên hay không nên cưới/chia.
    """
    from engine.tinh_duyen.gieo_que_quyet_dinh import gieo_que_tinh_duyen
    cau_hoi = (req.cau_hoi or "").strip()
    if not cau_hoi:
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_ENTITY,
                            "thiếu câu hỏi quyết định — cổ nhân dặn không nghi không bói.")
    return gieo_que_tinh_duyen(cau_hoi, req.seed_numbers)


@router.post("/api/cross-paradigm/tinh-duyen/narrate")
def tinh_duyen_narrate(req: TinhDuyenRequest,
                       caller: dict = Depends(require_caller)) -> dict:
    """Diễn đạt mềm mại kết quả tình duyên đã tính sẵn — không thu thêm phí khi kết quả còn trong thời hạn lưu ngắn hạn."""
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
    """Đối chiếu hai lá số đích danh: người thứ hai chọn từ hồ sơ đã lưu hoặc nhập tạm (không lưu trữ). Phí: 30 xu."""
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
    """Bản đồ hội tụ một trang (miễn phí, chỉ đọc hồ sơ của chính người đăng nhập)."""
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
    import unicodedata
    raw_gender = unicodedata.normalize("NFC", str(person.get("gender") or "nam")).strip().lower()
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


class TongVan2027Request(BaseModel):
    birth_datetime_local: str = Field(..., min_length=10, max_length=32)
    gender: str = Field(default="nam", max_length=20)
    timezone: str = Field(default="Asia/Ho_Chi_Minh", max_length=64)
    birth_province: Optional[str] = Field(default=None, max_length=80)
    birth_longitude: Optional[float] = Field(default=None, strict=True)
    birth_mien: Optional[str] = Field(default=None, max_length=16)


@router.post("/api/cross-paradigm/tong-van-2027")
def post_tong_van_2027(
    req: TongVan2027Request,
    caller: dict = Depends(optional_caller),
) -> dict:
    """Dựng Tổng Vận Đinh Mùi 2027 liên thông Bát Tự – Hà Lạc – Mai Hoa."""
    import math
    import time
    import unicodedata
    from datetime import datetime as _dt
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from core import doi_gio
    from engine.cross_paradigm.tong_van_2027 import build_tong_van_dinh_mui_2027

    t0 = time.perf_counter()
    rate_limit_caller(caller, bucket="tong-van-2027", limit=60, window_sec=60)
    code_422 = status.HTTP_422_UNPROCESSABLE_CONTENT

    bdt = str(req.birth_datetime_local or "").strip()
    bdt_norm = doi_gio.norm_iso_z(bdt)
    try:
        parsed_dt = _dt.fromisoformat(bdt_norm)
    except ValueError as exc:
        raise HTTPException(code_422, "Định dạng giờ sinh không hợp lệ.") from exc
    if not (1900 <= parsed_dt.year <= 2100):
        raise HTTPException(code_422, "Năm sinh cần nằm trong khoảng 1900–2100.")

    tz_name = str(req.timezone or "Asia/Ho_Chi_Minh").strip() or "Asia/Ho_Chi_Minh"
    try:
        ZoneInfo(doi_gio.mui_hien_tai(tz_name))
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise HTTPException(code_422, "Múi giờ không hợp lệ.") from exc

    norm_g = unicodedata.normalize("NFC", str(req.gender or "")).strip().lower()
    if norm_g in ("nam", "male", "m"):
        gender_norm = "nam"
    elif norm_g in ("nữ", "nu", "female", "f"):
        gender_norm = "nữ"
    else:
        raise HTTPException(code_422, "Giới tính không hợp lệ (chỉ nhận nam hoặc nữ).")

    mien_raw = unicodedata.normalize("NFC", str(req.birth_mien or "")).strip().lower()
    if mien_raw and mien_raw not in ("bac", "nam"):
        raise HTTPException(code_422, "Vùng miền sinh không hợp lệ (chỉ nhận 'bac' hoặc 'nam').")

    if req.birth_longitude is not None:
        if (
            isinstance(req.birth_longitude, bool)
            or not math.isfinite(req.birth_longitude)
            or not (-180.0 <= req.birth_longitude <= 180.0)
        ):
            raise HTTPException(code_422, "Kinh độ ngoài biên [-180, 180].")

    prov = str(req.birth_province or "").strip() or None
    try:
        out = build_tong_van_dinh_mui_2027(
            birth_datetime_local=bdt_norm,
            gender=gender_norm,
            timezone=tz_name,
            birth_province=prov,
            birth_longitude=req.birth_longitude,
            birth_mien=(mien_raw or None),
        )
    except (ValueError, OverflowError) as exc:
        raise HTTPException(code_422, str(exc)) from exc
    out["timezone"] = tz_name
    out["status"] = "ok"
    out["latency_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
    return out


class TamSuSauTheRequest(BaseModel):
    card_id: str = Field(..., min_length=1, max_length=64)
    birth_datetime_local: Optional[str] = Field(default=None, max_length=40)
    gender: Optional[str] = Field(default=None, max_length=20)
    full_birth_name: Optional[str] = Field(default=None, max_length=120)
    current_name: Optional[str] = Field(default=None, max_length=120)
    as_of_iso: Optional[str] = Field(default=None, max_length=40)
    reference_year: Optional[int] = Field(default=None, ge=1900, le=2100, strict=True)
    timezone: str = Field(default="Asia/Ho_Chi_Minh", max_length=64)
    birth_province: Optional[Any] = None
    birth_longitude: Optional[Any] = None


def _validate_optional_date_or_datetime(raw: Optional[str], field_label: str, code_422: int) -> Optional[str]:
    """Kiểm tra chuỗi ngày YYYY-MM-DD hoặc ISO datetime hợp lệ trong biên 1900–2100 (không lặp lại dữ liệu gốc)."""
    import re
    from datetime import date as _date
    from datetime import datetime as _dt
    from core import doi_gio

    if raw is None:
        return None
    s = str(raw).strip()
    if not s:
        return None
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            d = _date.fromisoformat(s)
        except ValueError as exc:
            raise HTTPException(code_422, f"Định dạng {field_label} chưa hợp lệ.") from exc
        if not (1900 <= d.year <= 2100):
            raise HTTPException(code_422, f"Năm trong {field_label} cần nằm trong khoảng 1900–2100.")
        return d.isoformat()
    norm = doi_gio.norm_iso_z(s.replace(" ", "T"))
    try:
        parsed = _dt.fromisoformat(norm)
    except ValueError as exc:
        raise HTTPException(code_422, f"Định dạng {field_label} chưa hợp lệ.") from exc
    if not (1900 <= parsed.year <= 2100):
        raise HTTPException(code_422, f"Năm trong {field_label} cần nằm trong khoảng 1900–2100.")
    return norm


@router.get("/api/cross-paradigm/tam-su-6-the/cards")
def get_tam_su_6_the_cards(
    caller: dict = Depends(optional_caller),
) -> dict:
    """Trả danh sách 6 Thẻ Tâm Sự Đời Thực thuần tất định, không dùng mô hình ngôn ngữ (công khai, không yêu cầu đăng nhập)."""
    from engine.cross_paradigm.tam_su_6_the import list_tam_su_cards

    rate_limit_caller(caller, bucket="tam-su-6-the-cards", limit=120, window_sec=60)
    return {"cards": list_tam_su_cards(), "zero_llm": True}


@router.post("/api/cross-paradigm/tam-su-6-the")
def post_tam_su_6_the(
    req: TamSuSauTheRequest,
    caller: dict = Depends(optional_caller),
) -> dict:
    """Giải đáp thuần tất định, không dùng mô hình ngôn ngữ, Zero-PII cho 1 trong 6 Thẻ Tâm Sự Đời Thực (decisions/0062)."""
    import unicodedata
    from datetime import datetime as _dt
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    import math
    from core import doi_gio
    from core.true_solar_time import province_mien
    from engine.cross_paradigm.tam_su_6_the import list_tam_su_cards, resolve_tam_su_card

    rate_limit_caller(caller, bucket="tam-su-6-the", limit=60, window_sec=60)
    code_422 = status.HTTP_422_UNPROCESSABLE_CONTENT

    card_id = str(req.card_id or "").strip()
    valid_ids = {card["id"] for card in list_tam_su_cards()}
    if card_id not in valid_ids:
        raise HTTPException(code_422, "Thẻ tâm sự chưa hợp lệ. Vui lòng chọn một trong 6 thẻ có sẵn.")

    tz_name = str(req.timezone or "Asia/Ho_Chi_Minh").strip() or "Asia/Ho_Chi_Minh"
    try:
        local_tz = ZoneInfo(doi_gio.mui_hien_tai(tz_name))
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise HTTPException(code_422, "Múi giờ chưa hợp lệ.") from exc

    birth_longitude_clean: Optional[float] = None
    if req.birth_longitude is not None:
        raw_lon = req.birth_longitude
        if (
            isinstance(raw_lon, bool)
            or not isinstance(raw_lon, (int, float))
            or not math.isfinite(raw_lon)
            or not (-180.0 <= float(raw_lon) <= 180.0)
        ):
            raise HTTPException(code_422, "Kinh độ ngoài biên [-180, 180].")
        birth_longitude_clean = float(raw_lon)

    birth_province_clean: Optional[str] = None
    if req.birth_province is not None:
        if not isinstance(req.birth_province, str) or len(req.birth_province) > 80:
            raise HTTPException(code_422, "Tỉnh/thành sinh chưa hợp lệ.")
        birth_province_clean = req.birth_province.strip() or None
    birth_mien = province_mien(birth_province_clean)

    gender_norm: Optional[str] = None
    if req.gender is not None and str(req.gender).strip():
        g_raw = unicodedata.normalize("NFC", str(req.gender)).strip().lower()
        if g_raw in ("nam", "male", "m"):
            gender_norm = "nam"
        elif g_raw in ("nữ", "nu", "female", "f"):
            gender_norm = "nữ"
        else:
            raise HTTPException(code_422, "Giới tính chưa hợp lệ (chỉ nhận nam hoặc nữ).")

    birth_dt_clean = _validate_optional_date_or_datetime(
        req.birth_datetime_local, "ngày giờ sinh", code_422
    )
    if birth_dt_clean:
        birth_dt_clean = doi_gio.gio_chuan(birth_dt_clean, tz_name, birth_mien)
        if len(birth_dt_clean) > 10:
            parsed_birth = _dt.fromisoformat(birth_dt_clean)
            if parsed_birth.tzinfo is not None and not (
                doi_gio.o_viet_nam(tz_name)
                and (
                    doi_gio.nam_co_doi_gio(parsed_birth.year)
                    or (parsed_birth.year == 1942 and parsed_birth.month == 12)
                )
            ):
                birth_dt_clean = parsed_birth.astimezone(local_tz).isoformat()
    as_of_clean = _validate_optional_date_or_datetime(
        req.as_of_iso, "thời điểm tham chiếu", code_422
    )
    full_name_clean = str(req.full_birth_name).strip() if req.full_birth_name and str(req.full_birth_name).strip() else None
    current_name_clean = str(req.current_name).strip() if req.current_name and str(req.current_name).strip() else None

    try:
        return resolve_tam_su_card(
            card_id,
            birth_datetime_local=birth_dt_clean,
            gender=gender_norm,
            full_birth_name=full_name_clean,
            current_name=current_name_clean,
            as_of_iso=as_of_clean,
            reference_year=req.reference_year,
            timezone=tz_name,
            birth_province=birth_province_clean,
            birth_longitude=birth_longitude_clean,
        )
    except (ValueError, ZoneInfoNotFoundError, OverflowError) as exc:
        raise HTTPException(code_422, "Thông tin đầu vào chưa hợp lệ để mở thẻ tâm sự.") from exc


_TANG_7_MAX_COMPANIONS = 12


class BuKhuyetTang7Request(BaseModel):
    """Yêu cầu công khai 0-LLM, Zero-PII cho Tầng 7 (`decisions/0063`).

    Dùng kiểu lỏng ở biên Pydantic để mọi lỗi kiểm định (kể cả trên app độc lập không gắn handler riêng)
    đều đi qua nhánh trả `422` an toàn, không phản chiếu họ tên hay ngày sinh gốc.
    """

    self_profile: Optional[Any] = None
    companions: Optional[Any] = None
    reference_year: Optional[Any] = None
    timezone: Optional[Any] = "Asia/Ho_Chi_Minh"
    as_of_iso: Optional[Any] = None


def _validate_tang_7_tz(raw_tz: Any, default_tz: str, code_422: int) -> tuple[str, Any]:
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from core import doi_gio

    if raw_tz is None:
        tz_name = default_tz
    elif isinstance(raw_tz, str):
        tz_name = raw_tz.strip() or default_tz
    else:
        raise HTTPException(code_422, "Múi giờ chưa hợp lệ.")
    if len(tz_name) > 64:
        raise HTTPException(code_422, "Múi giờ chưa hợp lệ.")
    try:
        tz_obj = ZoneInfo(doi_gio.mui_hien_tai(tz_name))
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise HTTPException(code_422, "Múi giờ chưa hợp lệ.") from exc
    return tz_name, tz_obj


def _sanitize_tang_7_profile(
    raw: Any,
    *,
    is_companion: bool,
    default_tz: str,
    default_tz_obj: Any,
    code_422: int,
) -> Optional[dict[str, Any]]:
    import math
    import unicodedata
    from datetime import datetime as _dt
    from core import doi_gio
    from engine.cross_paradigm.bu_khuyet_tang_7 import _normalize_relation

    label = "hồ sơ người đồng hành" if is_companion else "hồ sơ cá nhân"
    if raw is None:
        if is_companion:
            raise HTTPException(code_422, f"Định dạng {label} chưa hợp lệ.")
        return None
    if not isinstance(raw, dict):
        raise HTTPException(code_422, f"Định dạng {label} chưa hợp lệ.")

    cleaned: dict[str, Any] = {}

    if raw.get("timezone") is not None:
        eff_tz, local_tz = _validate_tang_7_tz(raw.get("timezone"), default_tz, code_422)
    else:
        eff_tz, local_tz = default_tz, default_tz_obj
    cleaned["timezone"] = eff_tz

    birth_mien_clean: Optional[str] = None
    if raw.get("birth_mien") is not None:
        raw_mien = raw.get("birth_mien")
        if not isinstance(raw_mien, str) or len(raw_mien) > 16:
            raise HTTPException(code_422, "Vùng miền sinh chưa hợp lệ (chỉ nhận 'bac' hoặc 'nam').")
        mien_norm = unicodedata.normalize("NFC", raw_mien).strip().lower()
        if mien_norm and mien_norm not in ("bac", "nam"):
            raise HTTPException(code_422, "Vùng miền sinh chưa hợp lệ (chỉ nhận 'bac' hoặc 'nam').")
        birth_mien_clean = mien_norm or None
        if birth_mien_clean is not None:
            cleaned["birth_mien"] = birth_mien_clean

    if raw.get("birth_longitude") is not None:
        raw_lon = raw.get("birth_longitude")
        if (
            isinstance(raw_lon, bool)
            or not isinstance(raw_lon, (int, float))
            or not math.isfinite(raw_lon)
            or not (-180.0 <= float(raw_lon) <= 180.0)
        ):
            raise HTTPException(code_422, "Kinh độ ngoài biên [-180, 180].")
        cleaned["birth_longitude"] = float(raw_lon)

    if raw.get("gender") is not None:
        raw_gender = raw.get("gender")
        if not isinstance(raw_gender, str) or len(raw_gender) > 20:
            raise HTTPException(code_422, "Giới tính chưa hợp lệ (chỉ nhận nam hoặc nữ).")
        g_norm = unicodedata.normalize("NFC", raw_gender).strip().lower()
        if g_norm:
            if g_norm in ("nam", "male", "m"):
                cleaned["gender"] = "nam"
            elif g_norm in ("nữ", "nu", "female", "f"):
                cleaned["gender"] = "nữ"
            else:
                raise HTTPException(code_422, "Giới tính chưa hợp lệ (chỉ nhận nam hoặc nữ).")

    raw_bdt = raw.get("birth_datetime_local")
    if raw_bdt is not None:
        if not isinstance(raw_bdt, str) or len(raw_bdt) > 40:
            raise HTTPException(code_422, "Định dạng ngày giờ sinh chưa hợp lệ.")
        raw_birth_str = raw_bdt.strip()
    else:
        raw_birth_str = ""
    if not raw_birth_str and raw.get("birth_date") is not None:
        raw_bd = raw.get("birth_date")
        if not isinstance(raw_bd, str) or len(raw_bd) > 40:
            raise HTTPException(code_422, "Định dạng ngày sinh chưa hợp lệ.")
        raw_birth_str = raw_bd.strip()
    if raw_birth_str:
        bdt_clean = _validate_optional_date_or_datetime(raw_birth_str, "ngày giờ sinh", code_422)
        if bdt_clean:
            bdt_clean = doi_gio.gio_chuan(bdt_clean, eff_tz, birth_mien_clean)
            if len(bdt_clean) > 10:
                parsed_birth = _dt.fromisoformat(bdt_clean)
                if parsed_birth.tzinfo is not None and not (
                    doi_gio.o_viet_nam(eff_tz)
                    and (
                        doi_gio.nam_co_doi_gio(parsed_birth.year)
                        or (parsed_birth.year == 1942 and parsed_birth.month == 12)
                    )
                ):
                    bdt_clean = parsed_birth.astimezone(local_tz).isoformat()
            cleaned["birth_datetime_local"] = bdt_clean

    raw_name = raw.get("full_birth_name")
    if raw_name is not None:
        if not isinstance(raw_name, str) or len(raw_name) > 120:
            raise HTTPException(code_422, "Họ tên chưa hợp lệ.")
        name_clean = raw_name.strip()
    else:
        name_clean = ""
    if not name_clean and raw.get("name") is not None:
        alt_name = raw.get("name")
        if not isinstance(alt_name, str) or len(alt_name) > 120:
            raise HTTPException(code_422, "Họ tên chưa hợp lệ.")
        name_clean = alt_name.strip()
    if name_clean:
        cleaned["full_birth_name"] = name_clean

    if raw.get("current_name") is not None:
        raw_cur = raw.get("current_name")
        if not isinstance(raw_cur, str) or len(raw_cur) > 120:
            raise HTTPException(code_422, "Tên gọi hiện tại chưa hợp lệ.")
        cur_clean = raw_cur.strip()
        if cur_clean:
            cleaned["current_name"] = cur_clean

    if raw.get("name_order") is not None:
        raw_order = raw.get("name_order")
        if not isinstance(raw_order, str) or len(raw_order) > 16:
            raise HTTPException(code_422, "Thứ tự họ tên chưa hợp lệ.")
        order_clean = raw_order.strip().lower()
        if order_clean:
            if order_clean not in ("vn", "western"):
                raise HTTPException(code_422, "Thứ tự họ tên chưa hợp lệ.")
            cleaned["name_order"] = order_clean

    if is_companion:
        raw_rel = raw.get("relation")
        if raw_rel is not None:
            if not isinstance(raw_rel, str) or len(raw_rel) > 32:
                raise HTTPException(code_422, "Vai trò người đồng hành chưa hợp lệ.")
            rel_str = raw_rel.strip()
        else:
            rel_str = ""
        if not rel_str and raw.get("role") is not None:
            raw_role = raw.get("role")
            if not isinstance(raw_role, str) or len(raw_role) > 32:
                raise HTTPException(code_422, "Vai trò người đồng hành chưa hợp lệ.")
            rel_str = raw_role.strip()
        if rel_str:
            try:
                cleaned["relation"] = _normalize_relation(rel_str)
            except ValueError as exc:
                raise HTTPException(
                    code_422,
                    "Vai trò người đồng hành chưa hợp lệ (chỉ nhận spouse, child hoặc partner).",
                ) from exc
        else:
            cleaned["relation"] = "spouse"

    return cleaned


@router.post("/api/cross-paradigm/bu-khuyet-tang-7")
def post_bu_khuyet_tang_7(
    req: BuKhuyetTang7Request,
    caller: dict = Depends(optional_caller),
) -> dict:
    """Tổng hợp thuần tất định, không dùng mô hình ngôn ngữ, Zero-PII bù khuyết Ngũ hành & Thần Số Tầng 7 (`decisions/0063`)."""
    from zoneinfo import ZoneInfoNotFoundError
    from engine.cross_paradigm.bu_khuyet_tang_7 import build_tang_7_companions_summary

    rate_limit_caller(caller, bucket="bu-khuyet-tang-7", limit=60, window_sec=60)
    code_422 = status.HTTP_422_UNPROCESSABLE_CONTENT

    tz_name, default_tz_obj = _validate_tang_7_tz(req.timezone, "Asia/Ho_Chi_Minh", code_422)

    ref_year: Optional[int] = None
    if req.reference_year is not None:
        if (
            isinstance(req.reference_year, bool)
            or not isinstance(req.reference_year, int)
            or not (1900 <= req.reference_year <= 2100)
        ):
            raise HTTPException(code_422, "Năm tham chiếu cần là số nguyên trong khoảng 1900–2100.")
        ref_year = req.reference_year

    as_of_clean: Optional[str] = None
    if req.as_of_iso is not None:
        if not isinstance(req.as_of_iso, str) or len(req.as_of_iso) > 40:
            raise HTTPException(code_422, "Định dạng thời điểm tham chiếu chưa hợp lệ.")
        as_of_clean = _validate_optional_date_or_datetime(
            req.as_of_iso, "thời điểm tham chiếu", code_422
        )

    self_clean = _sanitize_tang_7_profile(
        req.self_profile,
        is_companion=False,
        default_tz=tz_name,
        default_tz_obj=default_tz_obj,
        code_422=code_422,
    )

    companions_clean: list[dict[str, Any]] = []
    if req.companions is not None:
        if not isinstance(req.companions, list):
            raise HTTPException(code_422, "Danh sách người đồng hành chưa đúng định dạng.")
        if len(req.companions) > _TANG_7_MAX_COMPANIONS:
            raise HTTPException(
                code_422,
                f"Mỗi lần đối chiếu hỗ trợ tối đa {_TANG_7_MAX_COMPANIONS} hồ sơ người đồng hành.",
            )
        for item in req.companions:
            sanitized = _sanitize_tang_7_profile(
                item,
                is_companion=True,
                default_tz=tz_name,
                default_tz_obj=default_tz_obj,
                code_422=code_422,
            )
            if sanitized is not None:
                companions_clean.append(sanitized)

    try:
        return build_tang_7_companions_summary(
            self_clean,
            companions_clean,
            reference_year=ref_year,
            timezone=tz_name,
            as_of_iso=as_of_clean,
        )
    except (ValueError, ZoneInfoNotFoundError, OverflowError) as exc:
        raise HTTPException(code_422, "Thông tin đầu vào chưa hợp lệ để đối chiếu Tầng 7.") from exc


@router.get("/api/cross-paradigm/nganh-nghe-ngu-hanh-2027")
def get_nganh_nghe_ngu_hanh_2027(
    response: Response,
    q: Optional[str] = Query(default=None, max_length=120),
    hanh: Optional[str] = Query(default=None, max_length=32),
    hanh_tranh: Optional[str] = Query(default=None, max_length=32),
    vi_the: Optional[str] = Query(default=None, max_length=64),
    caller: dict = Depends(optional_caller),
) -> dict:
    """Tra cứu bảng chuẩn Ngũ hành ↔ Ngành nghề hiện đại 2027 (tất định, không lưu dữ liệu cá nhân)."""
    import time
    from engine.tinh_hoa.nganh_nghe_ngu_hanh_2027 import danh_muc_api_nganh_nghe_2027

    t0 = time.perf_counter()
    rate_limit_caller(caller, bucket="nganh-nghe-2027", limit=120, window_sec=60)
    response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"
    response.headers["Vary"] = "Accept-Encoding"
    payload = danh_muc_api_nganh_nghe_2027(
        q=q,
        hanh=hanh,
        hanh_tranh=hanh_tranh,
        vi_the=vi_the,
    )
    payload["status"] = "ok"
    payload["latency_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
    return payload


@router.get("/api/cross-paradigm/cau-noi-tam-tinh")
def get_cau_noi_tam_tinh(
    response: Response,
    da_co_ten: bool = Query(default=False),
    da_co_nghe: bool = Query(default=False),
    da_co_noi_o: bool = Query(default=False),
    da_xac_nhan_ung_nghiem: bool = Query(default=False),
    da_co_tam_su: bool = Query(default=False),
    da_co_nguoi_thuong: bool = Query(default=False),
    da_xem_tu_soi: bool = Query(default=False),
    do_tuoi: Optional[int] = Query(default=None, ge=1, le=120),
    gioi_tinh: Optional[str] = Query(default=None, max_length=16),
    nhip_id: Optional[str] = Query(default=None, max_length=48),
    tam_su: Optional[str] = Query(default=None, max_length=48),
    bo_qua: Optional[str] = Query(default=None, max_length=160),
    max_bridges: int = Query(default=2, ge=1, le=2),
    caller: dict = Depends(optional_caller),
) -> dict:
    """Lấy tối đa 1–2 cầu nối tâm tình tất định theo độ chín 9 tầng (không lưu dữ liệu cá nhân)."""
    import time
    from engine.tinh_hoa.cau_noi_tam_tinh import chon_cau_noi_tam_tinh

    t0 = time.perf_counter()
    rate_limit_caller(caller, bucket="cau-noi-tam-tinh", limit=120, window_sec=60)
    response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"
    response.headers["Vary"] = "Accept-Encoding"
    deferred = [part.strip() for part in (bo_qua or "").split(",") if part.strip()]
    payload = chon_cau_noi_tam_tinh(
        da_co_ten=da_co_ten,
        da_co_nghe=da_co_nghe,
        da_co_noi_o=da_co_noi_o,
        da_xac_nhan_ung_nghiem=da_xac_nhan_ung_nghiem,
        da_co_tam_su=da_co_tam_su,
        da_co_nguoi_thuong=da_co_nguoi_thuong,
        da_xem_tu_soi=da_xem_tu_soi,
        do_tuoi=do_tuoi,
        gioi_tinh=gioi_tinh,
        nhip_id=nhip_id,
        tam_su=tam_su,
        bo_qua_ids=deferred,
        max_bridges=max_bridges,
    )
    payload["status"] = "ok"
    payload["latency_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
    return payload
