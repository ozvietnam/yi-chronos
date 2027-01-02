"""API router độc lập — Phong Thủy Dương Trạch & Trạch Nhật (`/api/phong-thuy/*`).

Không sửa `api/main.py` trong nhánh này; để tích hợp chỉ cần `app.include_router(router)`.
Mọi điểm tính toán đều tất định (0-LLM), phân tách rõ `TIER_A_DERIVABLE` (vật lý kiến trúc,
toán học Lạc Thư, góc 24 sơn) và `TIER_C_HERITAGE_CONSENSUS` (Bát Trạch, Phi Tinh, Trạch Nhật
*Hiệp Kỷ Biện Phương Thư* — `PUBLIC-DOMAIN`). Mọi ngày giờ nội địa đi qua `core.doi_gio` (`ADR-0040`).
"""
from __future__ import annotations

import json
import logging
import re
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Optional
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from api.service_auth import optional_caller, rate_limit_caller

router = APIRouter(prefix="/api/phong-thuy", tags=["phong-thuy"])

_VALID_GENDERS: frozenset[str] = frozenset({"nam", "nữ", "nu", "male", "female", "m", "f"})
_logger = logging.getLogger(__name__)
_HIEP_KY_PACK_PATH = (
    Path(__file__).resolve().parents[1]
    / "engine"
    / "yi_wiki"
    / "packs"
    / "pack_trach_nhat_hiep_ky_mo_rong.json"
)
_HIEP_KY_LICENSE_LABEL = "cổ thư phạm vi công cộng"


@lru_cache(maxsize=2)
def _load_hiep_ky_cards_cached(pack_path: Path) -> tuple[tuple[dict[str, object], ...], dict[str, str]]:
    raw = json.loads(pack_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("Gói thẻ Hiệp Kỷ không phải đối tượng JSON hợp lệ.")
    raw_cards = raw.get("rule_cards")
    if not isinstance(raw_cards, list):
        raise ValueError("Trường rule_cards trong gói thẻ Hiệp Kỷ không phải danh sách.")
    cards = tuple(
        c
        for c in raw_cards
        if isinstance(c, dict)
        and c.get("school") == "phong_thuy"
        and c.get("sub_school") == "trach_nhat"
    )
    slug_by_id = {
        str(c["card_id"]): str(c.get("monograph_slug") or "")
        for c in cards
        if c.get("card_id") is not None
    }
    return cards, slug_by_id


def _get_hiep_ky_cards() -> tuple[tuple[dict[str, object], ...], dict[str, str]]:
    try:
        return _load_hiep_ky_cards_cached(_HIEP_KY_PACK_PATH)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        _logger.warning("Không nạp được gói thẻ Hiệp Kỷ Trạch Nhật (%s).", type(exc).__name__)
        return (), {}


def _enrich_trach_nhat_items(items: list[dict[str, object]]) -> list[dict[str, object]]:
    from engine.yi_wiki.chart_facts_trach_nhat import extract_trach_nhat_facts, hiep_ky_signals
    from engine.yi_wiki.strata12 import route_progressive_reading

    cards, slug_by_id = _get_hiep_ky_cards()
    enriched: list[dict[str, object]] = []
    for day_payload in items:
        try:
            signals = hiep_ky_signals(day_payload)
        except (ValueError, TypeError, KeyError) as exc:
            _logger.warning("Lỗi tính tín hiệu Hiệp Kỷ Trạch Nhật (%s).", type(exc).__name__)
            signals = {}
        hiep_ky_cards: list[dict[str, object]] = []
        if cards and signals:
            try:
                facts = extract_trach_nhat_facts(day_payload, include_school_active=True)
                if facts:
                    routed = route_progressive_reading("phong_thuy", facts, cards, is_paid_reading=True)
                    for card in routed.get("tier1_cards", ()):
                        card_id = str(card.get("card_id") or "")
                        hiep_ky_cards.append(
                            {
                                "card_id": card_id,
                                "monograph_slug": slug_by_id.get(card_id, ""),
                                "statement_vi": str(card.get("active_statement_vi") or ""),
                                "why_root_vi": str(card.get("why_root_vi") or ""),
                                "is_reversed": bool(card.get("is_reversed")),
                                "source_license_label": _HIEP_KY_LICENSE_LABEL,
                            }
                        )
            except (ValueError, TypeError, KeyError) as exc:
                _logger.warning("Lỗi định tuyến thẻ Hiệp Kỷ Trạch Nhật (%s).", type(exc).__name__)
                hiep_ky_cards = []
        enriched.append(
            {
                **day_payload,
                "hiep_ky_signals": signals,
                "hiep_ky_cards": hiep_ky_cards,
            }
        )
    return enriched


def _validate_tz(timezone: str) -> ZoneInfo:
    from core import doi_gio

    try:
        return ZoneInfo(doi_gio.mui_hien_tai(timezone))
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"Múi giờ không hợp lệ: {timezone!r}") from exc


_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _format_param_error_vi(exc: Exception) -> str:
    msg = str(exc)
    low = msg.lower()
    if (
        "must be in range" in low
        or "invalid isoformat" in low
        or "day is out of range" in low
        or "month must be in" in low
        or "year must be in" in low
        or "date value out of range" in low
    ):
        return "Ngày không hợp lệ (ví dụ ngày 29/02 chỉ có ở năm nhuận; vui lòng dùng định dạng YYYY-MM-DD)."
    return f"Tham số không hợp lệ: {msg}"


def _validate_gender(gender: str) -> str:
    import unicodedata
    norm = unicodedata.normalize("NFC", str(gender or "")).strip().lower()
    if norm not in _VALID_GENDERS:
        raise HTTPException(status_code=422, detail=f"Giới tính không hợp lệ: {gender!r}")
    return norm


def _current_year_vn() -> int:
    return max(2027, datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).year)


class DuongTrachRequest(BaseModel):
    facing_deg: float = Field(..., ge=0.0, lt=360.0, description="Góc hướng mặt tiền (Bắc=0°, thuận kim đồng hồ)")
    birth_year: Optional[int] = Field(default=1988, ge=1900, le=2100)
    birth_datetime_local: Optional[str] = Field(default=None, description="ISO nếu muốn xét chính xác Lập Xuân")
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: str = "nam"
    survey_year: int = Field(default_factory=_current_year_vn, ge=1864, le=2100)
    solar_month_index: int = Field(default=1, ge=1, le=12)
    lat_deg: float = Field(default=21.03, ge=-60.0, le=60.0)
    lon_deg: float = Field(default=105.85, ge=-180.0, le=180.0)
    magnetic_declination_deg: float = Field(default=0.0, ge=-30.0, le=30.0)
    overhang_ratio: float = Field(default=0.45, ge=0.0, le=3.0)
    trung_cung_mode: str = "classical"


@router.get("/paradigm")
def phong_thuy_paradigm() -> dict[str, object]:
    """Khung nhận thức luận & danh mục nguồn PUBLIC-DOMAIN."""
    from engine.phong_thuy import PARADIGM_GUARD, list_24_son

    return {
        "status": "ok",
        "paradigm_guard": PARADIGM_GUARD,
        "son_24_count": len(list_24_son()),
        "sources": [
            {"ten": "Táng Thư & Dương Trạch cổ", "license": "PUBLIC-DOMAIN"},
            {"ten": "Bát Trạch Minh Cảnh", "license": "PUBLIC-DOMAIN"},
            {"ten": "Hiệp Kỷ Biện Phương Thư & Ngọc Hạp Ký", "license": "PUBLIC-DOMAIN"},
            {"ten": "Quỹ đạo Mặt Trời & Gió mùa Việt Nam", "epistemic_tier": "TIER_A_DERIVABLE"},
        ],
    }


@router.get("/la-ban")
def phong_thuy_la_ban(
    deg: float = Query(..., ge=0.0, lt=360.0),
    declination: float = Query(0.0, ge=-30.0, le=30.0),
) -> dict[str, object]:
    """Tra cứu 24 sơn, Tam Nguyên Long, đối sơn Tọa–Hướng và ranh Không Vong."""
    from engine.phong_thuy import la_ban_lookup, list_24_son

    return {"status": "ok", **la_ban_lookup(deg, magnetic_declination_deg=declination), "son_24": list_24_son()}


@router.get("/phi-tinh")
def phong_thuy_phi_tinh(
    year: Optional[int] = Query(None, ge=1864, le=2100),
    solar_month: int = Query(1, ge=1, le=12),
) -> dict[str, object]:
    """Bàn Cửu Cung Phi Tinh theo năm & tháng tiết khí trên ma phương Lạc Thư 3×3."""
    from engine.phong_thuy import phi_tinh_chart

    target_year = _current_year_vn() if year is None else year
    return {"status": "ok", **phi_tinh_chart(target_year, solar_month)}


@router.post("/duong-trach")
def phong_thuy_duong_trach(
    req: DuongTrachRequest,
    caller: dict = Depends(optional_caller),
) -> dict[str, object]:
    """Phân tích tổng hợp Dương Trạch: 24 sơn · Bát Trạch · Phi Tinh · Vật lý kiến trúc."""
    rate_limit_caller(caller, bucket="phong-thuy-duong-trach", limit=60, window_sec=60)
    from core.doi_gio import gio_chuan
    from engine.phong_thuy import analyze_duong_trach

    _validate_tz(req.timezone)
    gender_norm = _validate_gender(req.gender)
    if req.trung_cung_mode not in ("classical", "balanced"):
        raise HTTPException(status_code=422, detail="trung_cung_mode phải là 'classical' hoặc 'balanced'")
    if req.birth_datetime_local:
        try:
            year_or_birth: int | str = gio_chuan(req.birth_datetime_local, req.timezone)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    elif req.birth_year is not None:
        year_or_birth = req.birth_year
    else:
        raise HTTPException(status_code=422, detail="Cần truyền birth_year hoặc birth_datetime_local")

    try:
        res = analyze_duong_trach(
            req.facing_deg,
            year_or_birth=year_or_birth,
            gender=gender_norm,
            survey_year=req.survey_year,
            solar_month_index=req.solar_month_index,
            lat_deg=req.lat_deg,
            lon_deg=req.lon_deg,
            magnetic_declination_deg=req.magnetic_declination_deg,
            overhang_ratio=req.overhang_ratio,
            trung_cung_mode=req.trung_cung_mode,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"status": "ok", **res}


@router.get("/trach-nhat")
def phong_thuy_trach_nhat(
    start_date: Optional[str] = Query(default=None),
    start: Optional[str] = Query(default=None, description="Bí danh của start_date (YYYY-MM-DD)"),
    days: int = Query(14, ge=1, le=60),
    timezone: str = Query("Asia/Ho_Chi_Minh"),
    birth_year: Optional[int] = Query(None, ge=1900, le=2100),
    caller: dict = Depends(optional_caller),
) -> dict[str, object]:
    """Quét bảng Trạch Nhật (*Hiệp Kỷ Biện Phương Thư*) trên lịch thiên văn `sxtwl` (`core.tiet_khi`)."""
    rate_limit_caller(caller, bucket="phong-thuy-trach-nhat", limit=60, window_sec=60)
    from engine.phong_thuy import scan_trach_nhat_range

    tz = _validate_tz(timezone)
    if start_date is not None and start is not None and start_date.strip() != start.strip():
        raise HTTPException(status_code=422, detail="Vui lòng chỉ truyền một trong hai tham số start_date hoặc start.")
    raw_start = start_date if start_date is not None else start
    if raw_start is not None:
        cleaned_start = raw_start.strip()
        if not _ISO_DATE_RE.fullmatch(cleaned_start):
            raise HTTPException(
                status_code=422,
                detail="Ngày không hợp lệ (vui lòng dùng đúng định dạng YYYY-MM-DD).",
            )
        try:
            eff_start = date.fromisoformat(cleaned_start).isoformat()
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=_format_param_error_vi(exc)) from exc
    else:
        eff_start = datetime.now(tz).date().isoformat()
    try:
        res = scan_trach_nhat_range(eff_start, days, timezone=timezone, birth_year=birth_year)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=_format_param_error_vi(exc)) from exc
    enriched_res = {**res, "items": _enrich_trach_nhat_items(res["items"])}
    return {"status": "ok", **enriched_res}


@router.get("/tet-xuat-hanh")
def phong_thuy_tet_xuat_hanh(
    target_date: str = Query(..., description="Ngày dương lịch YYYY-MM-DD (vd. 2027-02-06)"),
    purpose: str = Query("xuat_hanh", description="xuat_hanh | khai_truong | mo_hang"),
    timezone: str = Query("Asia/Ho_Chi_Minh"),
    birth_year: Optional[int] = Query(None, ge=1900, le=2100),
    caller: dict = Depends(optional_caller),
) -> dict[str, object]:
    """Đánh giá ngày Xuất Hành / Khai Trương / Mở Hàng (gồm Hỷ–Tài Thần & Hạc Thần 60 Hoa Giáp)."""
    rate_limit_caller(caller, bucket="phong-thuy-tet-xuat-hanh", limit=60, window_sec=60)
    from engine.phong_thuy.tet_xuat_hanh import evaluate_tet_day

    _validate_tz(timezone)
    try:
        res = evaluate_tet_day(target_date, purpose=purpose, timezone=timezone, birth_year=birth_year)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=_format_param_error_vi(exc)) from exc
    return {"status": "ok", **res}


_THE_DUNG_PLAIN_VI: dict[str, str] = {
    "TY_HOA": "Nền đồng điệu, dễ phối hợp bước đầu",
    "DUNG_SINH_THE": "Nguồn hỗ trợ nuôi dưỡng thế hiện tại",
    "DUNG_KHAC_THE": "Ngoại cảnh tạo sức ép, cần đi chậm và kiểm soát rủi ro",
    "THE_KHAC_DUNG": "Chủ thể đủ lực xoay xở, cần chủ động kiên nhẫn",
    "THE_SINH_DUNG": "Chủ thể dồn lực ra ngoài, cần dự phòng nguồn hồi phục",
}


@router.get("/tet-que-dau-xuan")
def phong_thuy_tet_que_dau_xuan(
    target_date: str = Query("2027-02-06", description="Ngày dương lịch YYYY-MM-DD"),
    hour_branch: str = Query("Thìn", description="Chi giờ khởi quẻ (Tý..Hợi)"),
    topic_vi: str = Query("", max_length=120, description="Chủ đề đầu xuân (tùy chọn)"),
    timezone: str = Query("Asia/Ho_Chi_Minh"),
    caller: dict = Depends(optional_caller),
) -> dict[str, object]:
    """Gieo quẻ đầu xuân tất định bằng Mai Hoa Niên–Nguyệt–Nhật–Thời (không gọi mô hình trả phí)."""
    rate_limit_caller(caller, bucket="phong-thuy-tet-que", limit=60, window_sec=60)
    from engine.phong_thuy.tet_xuat_hanh import gieo_que_dau_xuan

    _validate_tz(timezone)
    try:
        res = gieo_que_dau_xuan(target_date, hour_branch, topic_vi=topic_vi, timezone=timezone)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=_format_param_error_vi(exc)) from exc
    public_res = {
        **res,
        "the_dung_relation": _THE_DUNG_PLAIN_VI.get(res.get("the_dung_relation", ""), res.get("the_dung_relation")),
        "bien_relation": _THE_DUNG_PLAIN_VI.get(res.get("bien_relation", ""), res.get("bien_relation")),
    }
    return {"status": "ok", **public_res}


@router.get("/tet-phuong-vi-2027")
def phong_thuy_tet_phuong_vi_2027(
    birth_year: int = Query(1990, ge=1900, le=2100, description="Năm sinh gia chủ"),
    gender: str = Query("nam", description="nam | nữ"),
    survey_year: int = Query(2027, ge=1900, le=2100, description="Năm Tết khảo sát"),
    solar_month_index: int = Query(1, ge=1, le=12, description="Tháng tiết khí (1 = tháng Dần đầu xuân)"),
    timezone: str = Query("Asia/Ho_Chi_Minh"),
    caller: dict = Depends(optional_caller),
) -> dict[str, object]:
    """Tổng hợp phương vị Phong Thủy đầu năm (Bát Trạch cá nhân, Hỷ/Tài Mùng 1 và Phi Tinh năm)."""
    rate_limit_caller(caller, bucket="phong-thuy-tet-phuong-vi", limit=60, window_sec=60)
    from engine.phong_thuy.tet_xuat_hanh import analyze_tet_feng_shui_2027

    norm_gender = _validate_gender(gender)
    _validate_tz(timezone)
    try:
        res = analyze_tet_feng_shui_2027(
            birth_year,
            norm_gender,
            survey_year=survey_year,
            solar_month_index=solar_month_index,
            timezone=timezone,
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"Tham số không hợp lệ: {exc}") from exc
    return {"status": "ok", **res}


_TAM_HINH_SUU_MUI_TUAT: frozenset[str] = frozenset({"Sửu", "Mùi", "Tuất"})
_TAM_HINH_DAN_TY_THAN: frozenset[str] = frozenset({"Dần", "Tỵ", "Thân"})
_TU_HINH_BRANCHES: frozenset[str] = frozenset({"Thìn", "Ngọ", "Dậu", "Hợi"})


def _xong_dat_luu_y_hinh_hai(host_branch: str, guest_branch: str, year_branch: str) -> list[str]:
    """Liệt kê cảnh báo Hình / Hại / Trực Thái Tuế cho tuổi khách mà bộ lọc mặc định Lục Xung không loại."""
    from engine.bat_tu.luu_nien import LUC_HAI

    notes: list[str] = []
    # Lưu ý: `engine/phong_thuy/xong_dat.py` CHỈ loại cứng Lục Xung để giữ bất biến 3.600/216.000 cặp
    # (test_xong_dat.py & test_dot182_xong_dat_216k.py); các quan hệ Hình/Hại/Thái Tuế được gắn nhãn rõ tại đây.
    if guest_branch == year_branch:
        notes.append(f"Trực Thái Tuế năm ({year_branch})")
    if guest_branch != year_branch and {guest_branch, year_branch} <= _TAM_HINH_SUU_MUI_TUAT:
        if host_branch in _TAM_HINH_SUU_MUI_TUAT and host_branch not in {guest_branch, year_branch}:
            notes.append("Đủ bộ Tam Hình (Sửu–Mùi–Tuất)")
        else:
            notes.append(f"Tương Hình năm ({guest_branch}–{year_branch})")
    if guest_branch != year_branch and {guest_branch, year_branch} <= _TAM_HINH_DAN_TY_THAN:
        if host_branch in _TAM_HINH_DAN_TY_THAN and host_branch not in {guest_branch, year_branch}:
            notes.append("Đủ bộ Tam Hình (Dần–Tỵ–Thân)")
        else:
            notes.append(f"Tương Hình năm ({guest_branch}–{year_branch})")
    if {guest_branch, year_branch} == {"Tý", "Mão"}:
        notes.append("Tương Hình năm (Tý–Mão)")
    if frozenset({guest_branch, year_branch}) in LUC_HAI:
        notes.append(f"Lục Hại năm ({guest_branch}–{year_branch})")
    if guest_branch == host_branch and guest_branch in _TU_HINH_BRANCHES:
        notes.append(f"Tự Hình với chủ nhà ({guest_branch})")
    elif guest_branch != host_branch and {guest_branch, host_branch} == {"Tý", "Mão"}:
        notes.append("Tương Hình với chủ nhà (Tý–Mão)")
    elif guest_branch != host_branch and (
        {guest_branch, host_branch} <= _TAM_HINH_SUU_MUI_TUAT
        or {guest_branch, host_branch} <= _TAM_HINH_DAN_TY_THAN
    ):
        notes.append(f"Tương Hình với chủ nhà ({guest_branch}–{host_branch})")
    if frozenset({guest_branch, host_branch}) in LUC_HAI:
        notes.append(f"Lục Hại với chủ nhà ({guest_branch}–{host_branch})")
    return list(dict.fromkeys(notes))


@router.get("/xong-dat")
def phong_thuy_xong_dat(
    host_year: int = Query(..., ge=1900, le=2100, description="Năm sinh âm/dương đại diện gia chủ"),
    target_year: int = Query(2027, ge=1900, le=2100),
    min_guest_year: int = Query(1955, ge=1900, le=2100),
    max_guest_year: int = Query(2010, ge=1900, le=2100),
    top_k: int = Query(8, ge=0, le=30),
    include_base_rate: bool = Query(False),
    caller: dict = Depends(optional_caller),
) -> dict[str, object]:
    """Gợi ý tuổi Xông Đất / Mở Hàng đầu xuân không Lục Xung, kèm nhãn lưu ý Hình/Hại/Thái Tuế."""
    rate_limit_caller(caller, bucket="phong-thuy-xong-dat", limit=60, window_sec=60)
    from engine.phong_thuy.xong_dat import audit_xong_dat_base_rates, recommend_xong_dat_for_host

    try:
        res = recommend_xong_dat_for_host(
            host_year,
            target_year=target_year,
            min_guest_year=min_guest_year,
            max_guest_year=max_guest_year,
            top_k=top_k,
        )
        host_branch = str(res["host"]["branch"])
        year_branch = str(res["target_can_chi"]).split()[-1]
        for guest_row in res.get("top_guests", []):
            guest_branch = str(guest_row["guest"]["branch"])
            guest_row["luu_y_hinh_hai"] = _xong_dat_luu_y_hinh_hai(host_branch, guest_branch, year_branch)
        res["luu_y_pham_vi_loc"] = (
            "Bộ lọc mặc định chỉ loại Lục Xung (bất biến 3.600 cặp); "
            "tuổi dính Tam Hình/Tương Hình (vd. Sửu–Mùi–Tuất), Lục Hại, Tự Hình hoặc Trực Thái Tuế "
            "vẫn có thể xuất hiện và được gắn nhãn tại trường luu_y_hinh_hai."
        )
        if include_base_rate:
            res["base_rate_3600"] = audit_xong_dat_base_rates(target_year)
        def _strip_meta(obj: object) -> object:
            if isinstance(obj, list):
                return [_strip_meta(x) for x in obj]
            if isinstance(obj, dict):
                return {
                    k: _strip_meta(v)
                    for k, v in obj.items()
                    if k not in ("epistemic_tier", "license_scope")
                }
            return obj

        res = _strip_meta(res)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"Tham số không hợp lệ: {exc}") from exc
    return {"status": "ok", **res}


__all__ = ["router"]
