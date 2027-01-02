"""API router — Tử Vi domain (tách từ api/main.py 2026-07-15, bước 1 bẻ monolith).

Gồm toàn bộ route /api/tu-vi/* của main.py cũ: lá số (cast), thư viện sao/cục,
vận hạn, analyzer Person-based, Q4 Chiếu Đởm Kinh, cách cục dictionary,
run-all pipeline + PDF report. Logic route GIỮ NGUYÊN từng byte so với main.py —
chỉ đổi decorator @app.<m>("/api/tu-vi/x") → @router.<m>("/x").

Import engine giữ nguyên kiểu local-import-trong-hàm như code gốc (lazy load,
tránh chậm startup).
"""
from __future__ import annotations

import logging
import math
import re
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field, field_validator

from api.schemas import TuViCastRequest, normalize_gender_nfc
from api.service_auth import require_caller, rate_limit_caller  # (#34 dual-auth)
from core.config import ALGORITHM_VERSION

router = APIRouter(prefix="/api/tu-vi", tags=["tu-vi"])

# main.py cũ dùng tên `logger` chưa từng được gán ở module level (latent NameError
# trong các nhánh except của run-all / report-pdf). Ở module này gán tử tế.
logger = logging.getLogger(__name__)

_SAFETY_PUBLIC_TEXT_FIELDS = ("title", "source", "gentle_message")
_SAFETY_PUBLIC_LIST_FIELDS = ("self_care_tips", "which_dai_van")
_SAFETY_PUBLIC_RAW_FIELDS = ("key_phrase_hv", "key_phrase_zh")


def _validate_iso_datetime(value: str, field_name: str = "Ngày giờ sinh") -> datetime:
    from core.doi_gio import norm_iso_z

    try:
        dt = datetime.fromisoformat(norm_iso_z(value))
    except (ValueError, OverflowError):
        raise HTTPException(
            status_code=422,
            detail=f"{field_name} không đúng định dạng ISO 8601 (ví dụ: 1990-05-15T10:30:00).",
        )
    if not (1850 <= dt.year <= 2149):
        raise HTTPException(
            status_code=422,
            detail=f"{field_name} phải nằm trong khoảng năm 1850–2149.",
        )
    return dt


def _validate_timezone(value: str | None) -> str:
    from core import doi_gio

    tz_name = (value or "").strip()
    if not tz_name:
        raise HTTPException(
            status_code=422,
            detail="Múi giờ không được để trống (ví dụ: Asia/Ho_Chi_Minh).",
        )
    if len(tz_name) > 100:
        raise HTTPException(
            status_code=422,
            detail="Múi giờ không hợp lệ (quá dài).",
        )
    try:
        ZoneInfo(doi_gio.mui_hien_tai(tz_name))
    except (ZoneInfoNotFoundError, ValueError, KeyError, OSError):
        raise HTTPException(
            status_code=422,
            detail=f"Múi giờ không hợp lệ: '{tz_name}'.",
        )
    return tz_name


def _public_safety_pattern(pattern: dict) -> dict:
    """Lọc danh sách trường công khai của lời nhắc tự chăm sóc (giữ nguyên cụm nhận biết đường dây nóng trong self_care_tips)."""
    from engine.tu_vi.ngu_uan import sanitize_public_metadata, sanitize_public_text

    out: dict[str, object] = {"id": pattern.get("id", "")}
    for k in _SAFETY_PUBLIC_TEXT_FIELDS:
        if k in pattern and isinstance(pattern[k], str):
            out[k] = sanitize_public_text(pattern[k])
    for k in _SAFETY_PUBLIC_LIST_FIELDS:
        if k in pattern and isinstance(pattern[k], list):
            cleaner = sanitize_public_metadata if k == "self_care_tips" else sanitize_public_text
            out[k] = [cleaner(str(item)) for item in pattern[k]]
    for k in _SAFETY_PUBLIC_RAW_FIELDS:
        if k in pattern and isinstance(pattern[k], str):
            out[k] = pattern[k]
    return out


@router.get("/luu-nguyet")
def tu_vi_luu_nguyet(
    at: str,
    lat: float = Query(21.03, ge=-90.0, le=90.0),
    lon: float = Query(105.85, ge=-180.0, le=180.0),
    tz_hours: float = Query(7.0, ge=-12.0, le=14.0),
    year_start: int | None = Query(None, ge=1850, le=2149),
    year_end: int | None = Query(None, ge=1850, le=2149),
    mui: str | None = None,
) -> dict[str, object]:
    """NHỊP THÁNG (lưu nguyệt) đa-năm: mỗi tháng âm, Tứ Hóa tháng rọi cung chức nào.

    La bàn chú ý (đọc đồng dạng, mệnh là động từ): cho biết cung
    nào được cấu trúc rọi sáng từng tháng, KHÔNG phải bói kết cục.

    Query params (giống /api/natal-universe):
    - at: ISO 8601 giờ sinh ĐỊA PHƯƠNG. Có offset → dùng offset; không → áp tz_hours.
    - lat, lon: nơi sinh (mặc định Hà Nội).
    - tz_hours: múi giờ nếu `at` không có offset (mặc định +7).
    - year_start, year_end: khoảng năm dương (bao gồm 2 đầu, chênh ≤ 30).
    """
    from engine.tu_vi.from_birth import nam_am_lich_hien_tai
    from engine.tu_vi.luu_nguyet import luu_nguyet_rhythm

    _cur_yr = nam_am_lich_hien_tai()
    year_start = _cur_yr if year_start is None else year_start
    year_end = (year_start + 5) if year_end is None else year_end

    at = at.strip()
    if not math.isfinite(tz_hours) or not (-12.0 <= tz_hours <= 14.0):
        raise HTTPException(
            status_code=422,
            detail="Tham số tz_hours phải nằm trong khoảng -12 đến 14.",
        )
    if not (1850 <= year_start <= 2149) or not (1850 <= year_end <= 2149):
        raise HTTPException(
            status_code=422,
            detail="Khoảng năm (year_start, year_end) phải nằm trong 1850–2149.",
        )
    if year_end < year_start:
        raise HTTPException(
            status_code=422,
            detail="Tham số year_end phải lớn hơn hoặc bằng year_start.",
        )
    if year_end - year_start > 30:
        raise HTTPException(
            status_code=422,
            detail="Khoảng năm (year_end - year_start) không được vượt quá 30 năm.",
        )
    _validate_iso_datetime(at, "Thời điểm sinh (at)")
    if tz_hours == 7:                    # người sinh ở Việt Nam 1943–1975: lùi giờ đồng hồ trước (ADR-0040)
        from core.doi_gio import gio_chuan
        at = gio_chuan(at, mui)
    dt = _validate_iso_datetime(at, "Thời điểm sinh (at)")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone(timedelta(hours=tz_hours)))
    def _no_boc_to_cong_su(obj):
        if isinstance(obj, str):
            return re.sub(r"nô bộc", "Cộng sự", obj, flags=re.IGNORECASE)
        if isinstance(obj, list):
            return [_no_boc_to_cong_su(x) for x in obj]
        if isinstance(obj, dict):
            return {
                (re.sub(r"nô bộc", "Cộng sự", k, flags=re.IGNORECASE) if isinstance(k, str) else k): _no_boc_to_cong_su(v)
                for k, v in obj.items()
            }
        return obj

    return _no_boc_to_cong_su(luu_nguyet_rhythm(dt, lat, lon, year_start, year_end))


_LN12_TU_HOA_PHAI_PUBLIC: dict[str, dict[str, str]] = {
    "mac_dinh": {
        "ten": "Số đông sách (mặc định)",
        "nguon": "Hệ quy chiếu Tứ Hóa cổ truyền (bản đối chiếu 1)",
    },
    "toan_thu_gian_the": {
        "ten": "Toàn Thư, bản chữ Hán giản thể",
        "nguon": "Tử Vi Đẩu Số Toàn Thư (bản chữ Hán giản thể)",
    },
    "toan_thu_ban_dich": {
        "ten": "Toàn Thư, bản dịch đầy đủ",
        "nguon": "Tử Vi Đẩu Số Toàn Thư (bản dịch đối chiếu cổ tịch)",
    },
    "trung_chau": {
        "ten": "Hệ phái cổ truyền",
        "nguon": "Tài liệu tham khảo truyền thống (phép an Tứ Hóa)",
    },
    "thien_luong": {
        "ten": "Hệ phái đối chiếu cổ truyền",
        "nguon": "Tài liệu tham khảo truyền thống (bảng an Tứ Hóa)",
    },
}

_LN12_CITATION_TITLE_PUBLIC: dict[str, str] = {
    "toan-thu": "Tử Vi Đẩu Số Toàn Thư (bản Hán / bản dịch đối chiếu)",
    "tan-bien": "Tài liệu tham khảo truyền thống (bảng cung vị)",
    "trung-chau": "Tài liệu tham khảo truyền thống (phép an Tứ Hóa)",
    "dang-son": "Tài liệu tham khảo truyền thống (xử lý tháng nhuận)",
}

_LN12_MD_EMPH_RE = re.compile(r"\*\*([^*\n]+)\*\*|\*([^*\n]+)\*")


def _clean_ln12_text(value: str) -> str:
    s = value
    if "*" in s:
        s = _LN12_MD_EMPH_RE.sub(lambda m: m.group(1) if m.group(1) is not None else m.group(2), s)
    s = re.sub(r"nô bộc", "Cộng Sự", s, flags=re.IGNORECASE)
    return s


def _clean_ln12_values(obj: Any) -> Any:
    if isinstance(obj, str):
        return _clean_ln12_text(obj)
    if isinstance(obj, list):
        return [_clean_ln12_values(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _clean_ln12_values(v) for k, v in obj.items()}
    return obj


def _build_ln12_year_note_vi(
    *,
    explicit_year: bool,
    target_year: int,
    can_chi_nam: str,
    solar_year: int,
    year_param_name: str = "year",
) -> str:
    if explicit_year or target_year == solar_year:
        return ""
    if target_year < solar_year:
        from datetime import date

        from engine.tu_vi.luu_nien_12_thang import _scan_lunar_year_meta, _year_can_chi

        next_year = target_year + 1
        next_stem, next_branch = _year_can_chi(next_year)
        next_cc = f"{next_stem} {next_branch}"
        next_tet_iso = _scan_lunar_year_meta(next_year).get("tet_solar_date") if next_year <= 2100 else None
        if next_tet_iso:
            tet_dmy = date.fromisoformat(next_tet_iso).strftime("%d/%m/%Y")
            return (
                f"Hiện là năm âm lịch {can_chi_nam} {target_year} (trước Tết {next_cc} {tet_dmy}); "
                f"truyền {year_param_name}={next_year} để xem trước năm {next_cc} {next_year}."
            )
        return (
            f"Hiện là năm âm lịch {can_chi_nam} {target_year} (khác năm dương lịch {solar_year}); "
            f"truyền {year_param_name}={next_year} để xem trước năm {next_cc} {next_year}."
        )
    return f"Đang xem năm âm lịch {can_chi_nam} {target_year} (khác năm dương lịch {solar_year})."


def _clean_ln12_public(
    raw: dict[str, Any],
    *,
    explicit_year: bool,
    solar_year: int,
) -> dict[str, object]:
    from engine.tu_vi.public_sanitize import clean_tu_vi_3layer_text

    payload: dict[str, Any] = _clean_ln12_values(raw)

    phai_meta = payload.get("tu_hoa_phai")
    if isinstance(phai_meta, dict):
        ma = phai_meta.get("ma")
        orig_ten = phai_meta.get("ten")
        pub = _LN12_TU_HOA_PHAI_PUBLIC.get(ma) if isinstance(ma, str) else None
        if pub:
            new_ten = pub["ten"]
            phai_meta["ten"] = new_ten
            phai_meta["nguon"] = pub["nguon"]
            if isinstance(orig_ten, str) and orig_ten != new_ten:
                ln_obj = payload.get("luu_nien")
                bt_nam = ln_obj.get("ba_tang_nam") if isinstance(ln_obj, dict) else None
                if isinstance(bt_nam, dict) and isinstance(bt_nam.get("tang_3_nguon_co_hoc"), str):
                    bt_nam["tang_3_nguon_co_hoc"] = bt_nam["tang_3_nguon_co_hoc"].replace(orig_ten, new_ten)
        else:
            if isinstance(phai_meta.get("nguon"), str):
                phai_meta["nguon"] = clean_tu_vi_3layer_text(phai_meta["nguon"], is_source_field=True)
            if isinstance(orig_ten, str):
                cleaned_ten = clean_tu_vi_3layer_text(orig_ten, is_source_field=True)
                phai_meta["ten"] = cleaned_ten
                if cleaned_ten != orig_ten:
                    ln_obj = payload.get("luu_nien")
                    bt_nam = ln_obj.get("ba_tang_nam") if isinstance(ln_obj, dict) else None
                    if isinstance(bt_nam, dict) and isinstance(bt_nam.get("tang_3_nguon_co_hoc"), str):
                        bt_nam["tang_3_nguon_co_hoc"] = bt_nam["tang_3_nguon_co_hoc"].replace(orig_ten, cleaned_ten)

    cits = payload.get("citations")
    if isinstance(cits, list):
        clean_cits = []
        for item in cits:
            if isinstance(item, dict):
                cid = item.get("id")
                if isinstance(cid, str) and cid in _LN12_CITATION_TITLE_PUBLIC:
                    item = {**item, "title_vi": _LN12_CITATION_TITLE_PUBLIC[cid]}
                elif isinstance(item.get("title_vi"), str):
                    item = {**item, "title_vi": clean_tu_vi_3layer_text(item["title_vi"], is_source_field=True)}
            clean_cits.append(item)
        payload["citations"] = clean_cits

    pa = payload.get("phuong_an_nhuan")
    if isinstance(pa, dict) and isinstance(pa.get("nguon_vi"), str):
        pa["nguon_vi"] = "Tài liệu tham khảo truyền thống: trình bày song song hai phương án trước/sau."

    payload["year_note_vi"] = _build_ln12_year_note_vi(
        explicit_year=explicit_year,
        target_year=int(payload["nam_am_lich"]),
        can_chi_nam=str(payload["can_chi_nam"]),
        solar_year=solar_year,
    )
    return payload


@router.get("/luu-nien-12-thang")
def tu_vi_luu_nien_12_thang(
    at: str,
    gender: str = Query("nam"),
    year: int | None = Query(None, ge=1900, le=2100),
    tz: str = Query("Asia/Ho_Chi_Minh"),
    lon: float | None = Query(None, ge=-180.0, le=180.0),
    province: str | None = Query(None),
    tu_hoa_phai: str | None = Query(None),
    early_zi: bool | None = Query(None),
) -> dict[str, object]:
    """Lưu Niên & Vận 12 Tháng Âm Lịch Đón Tết (3 tầng đời thường, không lưu trữ).

    Trả khung năm âm lịch (mốc Tết Việt Nam UTC+7), 12 tháng Lưu Nguyệt và phương án
    song song cho năm nhuận theo tài liệu tham khảo truyền thống.
    """
    # Nội bộ: gọi thẳng tinh_luu_nien_12_thang_tet (không gọi đúp doi_gio.gio_chuan vì
    # cast_la_so_from_birth -> gio_mat_troi đã xử lý múi giờ lịch sử VN ADR-0040).
    # Văn bản hiển thị dùng "Cộng Sự"; khóa cấu trúc giữ nguyên tương thích.
    from engine.tu_vi import from_birth
    from engine.tu_vi.holistic_verifier import validate_birth_longitude
    from engine.tu_vi.luu_nien_12_thang import tinh_luu_nien_12_thang_tet
    from engine.tu_vi.tu_hoa_phai import chuan_phai

    at_clean = at.strip()
    if "T" not in at_clean.replace(" ", "T"):
        raise HTTPException(
            status_code=422,
            detail="Thời điểm sinh (at) cần có cả ngày và giờ (YYYY-MM-DDTHH:MM).",
        )
    _validate_iso_datetime(at_clean, "Thời điểm sinh (at)")

    g_raw = normalize_gender_nfc(gender)
    if g_raw in ("nam", "male", "m"):
        g_norm = "nam"
    elif g_raw in ("nữ", "nu", "female", "f"):
        g_norm = "nữ"
    else:
        raise HTTPException(
            status_code=422,
            detail="Tham số gender chỉ nhận 'nam' hoặc 'nữ'.",
        )

    try:
        lon_ok = validate_birth_longitude(lon)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail="Tham số lon phải là số hữu hạn trong khoảng -180 đến 180.",
        ) from exc

    target_year = from_birth.nam_am_lich_hien_tai() if year is None else year
    if not (1900 <= target_year <= 2100):
        raise HTTPException(
            status_code=422,
            detail="Tham số year phải nằm trong khoảng 1900 đến 2100.",
        )

    try:
        tz_clean = _validate_timezone(tz)
    except HTTPException as exc:
        raise HTTPException(
            status_code=422,
            detail="Tham số múi giờ (tz) không hợp lệ.",
        ) from exc

    phai_clean = tu_hoa_phai.strip() if tu_hoa_phai and tu_hoa_phai.strip() else None
    if phai_clean is not None:
        try:
            phai_clean = chuan_phai(phai_clean)
        except ValueError as exc:
            raise HTTPException(
                status_code=422,
                detail="Phái Tứ Hóa không hợp lệ.",
            ) from exc
    prov_clean = province.strip() if province and province.strip() else None

    try:
        raw = tinh_luu_nien_12_thang_tet(
            birth_datetime_local=at_clean,
            gender=g_norm,
            nam_am_lich=target_year,
            timezone=tz_clean,
            birth_longitude=lon_ok,
            birth_province=prov_clean,
            tu_hoa_phai=phai_clean,
            early_zi=early_zi,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail="Tham số ngày giờ sinh hoặc múi giờ không hợp lệ.",
        ) from exc
    return _clean_ln12_public(
        raw,
        explicit_year=year is not None,
        solar_year=from_birth._bay_gio_vn().year,
    )


_LVS_MODERN_MARKERS: tuple[str, ...] = ("lê văn sửu", "học thuyết âm dương", "âdnh", "quảng tây")
_LVS_INLINE_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("Lê Văn Sửu phê phán việc gán ngũ hành làm công cụ định mệnh/chính trị", "không nên gán ngũ hành làm công cụ định mệnh hay chính trị"),
    ("(lượng hóa của Lê Văn Sửu)", "(mô hình tọa độ nhiệt × ẩm)"),
    ("Lưu ý: luận điểm khí chất sinh học người Việt của Lê Văn Sửu.", "Lưu ý: đây là giả thuyết tham khảo về ngữ âm và ngũ hành."),
    ("Lê Văn Sửu cho bảng Việt khớp cảm quan bản năng hơn, bảng TQ chỉ là quy ước. (tr. 198, Địa lý ngũ quyết)", "Cần lưu ý sự khác biệt quy ước giữa truyền thống Việt và Trung Hoa."),
    ("Lê Văn Sửu p102-103: số thứ tự", "Quy tắc tham khảo: số thứ tự"),
    ("Ngũ hành nền (Lê Văn Sửu — khớp cổ thư)", "Ngũ hành nền (khớp cổ thư)"),
    ("Sách xác nhận: luận Tử Vi", "Cổ pháp xác nhận: luận Tử Vi"),
    (" (Lê Văn Sửu tr. 243–244)", ""),
    (" (Lê Văn Sửu p73-74)", ""),
    (" (Lê Văn Sửu p138-140)", ""),
    (" (Lê Văn Sửu p127-130)", ""),
    (" (Lê Văn Sửu p124-125)", ""),
    (" (Lê Văn Sửu p122,133)", ""),
    (" (Bảng 4-17→4-21)", ""),
    (" (Bảng 4-6/4-8)", ""),
    (" (Hình 3-14)", ""),
    (" (tr.117-118)", ""),
)
_LVS_NAME_RE = re.compile(r"lê văn sửu", flags=re.IGNORECASE)
_LVS_FIG_TABLE_RE = re.compile(r"\b(?:Bảng|Hình)\s+\d+-\d+\b")
_LVS_PAGE_P_RE = re.compile(r"\bp\d{1,3}(?:[-–]\d{1,3})?(?:,\d{1,3})*\b")
_LVS_PAGE_TR_RE = re.compile(r"\btr\.\s*\d{1,3}(?:[-–]\d{1,3})?\b")
_LVS_MULTI_SPACE_RE = re.compile(r"  +")


def _strip_paren_with_marker_linear(text: str, markers: tuple[str, ...]) -> str:
    """Bỏ cặp ngoặc đơn phẳng `(...)` chứa marker trong thời gian tuyến tính O(n) (chống ReDoS)."""
    if "(" not in text or ")" not in text:
        return text
    out: list[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "(":
            next_close = text.find(")", i + 1)
            if next_close == -1:
                out.append(text[i:])
                break
            next_open = text.find("(", i + 1)
            if next_open != -1 and next_open < next_close:
                out.append(text[i:next_open])
                i = next_open
                continue
            seg = text[i + 1:next_close]
            seg_low = seg.lower()
            if any(m in seg_low for m in markers):
                i = next_close + 1
                continue
            out.append(text[i:next_close + 1])
            i = next_close + 1
        else:
            next_open = text.find("(", i)
            if next_open == -1:
                out.append(text[i:])
                break
            out.append(text[i:next_open])
            i = next_open
    return "".join(out)


def _redact_modern_ngu_hanh_public(obj: object) -> object:
    """Ẩn trích dẫn/số trang tác giả hiện đại (Lê Văn Sửu) cho khách ẩn danh; giữ nguyên cổ văn PD."""

    def _clean_source_str(text: str) -> str:
        low = text.lower()
        if not any(m in low for m in _LVS_MODERN_MARKERS):
            return text
        if "châm cứu đại thành" in low:
            return "Dương Kế Châu — Châm cứu đại thành (in 1601) tr. 153"
        if "tuệ tĩnh" in low:
            return "Tuệ Tĩnh (khí hóa ngũ hành)"
        if "ngũ hành nền" in low:
            return "Ngũ hành nền (khớp cổ thư)"
        return "Cổ pháp Ngũ hành (kiến thức nền)"

    def _clean_text(text: str) -> str:
        out = text
        for old, new in _LVS_INLINE_REPLACEMENTS:
            if old in out:
                out = out.replace(old, new)
        low = out.lower()
        if any(m in low for m in _LVS_MODERN_MARKERS):
            out = _strip_paren_with_marker_linear(out, _LVS_MODERN_MARKERS)
            out = _LVS_NAME_RE.sub("học thuật truyền thống", out)
            out = _LVS_FIG_TABLE_RE.sub("", out)
            out = _LVS_PAGE_P_RE.sub("", out)
            out = _LVS_PAGE_TR_RE.sub("", out)
            out = _LVS_MULTI_SPACE_RE.sub(" ", out).strip()
        return out

    def _walk(node: object, key: str = "") -> object:
        if isinstance(node, dict):
            out = {}
            for k, v in node.items():
                if k == "luan_diem_tac_gia" and isinstance(v, str) and any(m in v.lower() for m in _LVS_MODERN_MARKERS):
                    out[k] = None
                else:
                    out[k] = _walk(v, k)
            return out
        if isinstance(node, list):
            return [_walk(item, key) for item in node]
        if isinstance(node, str):
            if key in ("nguon", "dinh_nghia_nguon", "khi_hoa_nguon", "nhiet_am_nguon", "source"):
                return _clean_source_str(node)
            return _clean_text(node)
        return node

    return _walk(obj)


@router.get("/cuc-list")
def tu_vi_cuc_list(request: Request, response: Response) -> dict[str, object]:
    """5 Cục (Thủy 2 · Mộc 3 · Kim 4 · Thổ 5 · Hỏa 6) cho Thư viện Tử Vi.

    Mọi mục đều bám nguồn trích dẫn: hành nền, tính chất ngũ hành và vai trò cơ học.
    Phần chưa có sách xác thực sẽ để trống, không suy diễn.
    """
    from engine.tu_vi.than_cu import list_cuc

    _set_private_headers(response)
    data = list_cuc()
    if not _is_owner_safe(request):
        data = _redact_modern_ngu_hanh_public(data)  # type: ignore[assignment]
    return {"status": "ok", **data}


_PRIVATE_VARY_HEADERS = {
    "Vary": "Cookie, Authorization, X-Session-Token",
    "Cache-Control": "private, no-store",
}
_PD_TU_VI_SOURCES = frozenset({
    "tuvi-dao-tang-zh",
    "tuvi-toan-thu-lht-zh",
    "tu-vi-dau-so-toan-thu-zh",
    "Tử Vi Đạo Tạng (Hán)",
    "Tử Vi Đẩu Số Toàn Thư (bản Hán)",
    "Tử Vi Đẩu Số Toàn Thư (cổ văn)",
})


def _is_owner_safe(request: Request) -> bool:
    try:
        from api.auth import get_current_user

        user = get_current_user(request)
        return isinstance(user, dict) and user.get("role") == "owner"
    except Exception:
        return False


def _set_private_headers(response: Response) -> None:
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = _PRIVATE_VARY_HEADERS["Cache-Control"]


def _filter_pd_items(items: object, source_keys: tuple[str, ...]) -> list:
    if not isinstance(items, list):
        return []
    out = []
    for item in items:
        if not isinstance(item, dict):
            continue
        src = next((str(item.get(k) or "").strip() for k in source_keys if item.get(k)), "")
        if src in _PD_TU_VI_SOURCES:
            out.append(item)
    return out


@router.get("/than-menh")
def tu_vi_than_menh(request: Request, response: Response) -> dict[str, object]:
    """Quan hệ Thân↔Mệnh (đồng cung so với khác cung) cho Thư viện Tử Vi.

    Khách ẩn danh chỉ nhận phần cấu trúc / tư liệu PUBLIC-DOMAIN; nguyên văn sách hiện đại
    chỉ hiển thị cho tài khoản quản trị.
    """
    from engine.tu_vi.than_cu import list_than_menh

    _set_private_headers(response)
    data = list_than_menh()
    if _is_owner_safe(request):
        return {"status": "ok", **data}
    dc = dict(data.get("dong_cung") or {})
    nt = dc.get("nguyen_tac")
    if isinstance(nt, dict) and str(nt.get("source") or "").strip() not in _PD_TU_VI_SOURCES:
        dc["nguyen_tac"] = None
    dc["luan"] = _filter_pd_items(dc.get("luan"), ("source",))
    kc = dict(data.get("khac_cung") or {})
    new_vt = []
    for v in kc.get("vi_tri") or ():
        if not isinstance(v, dict):
            continue
        nv = dict(v)
        ym = _filter_pd_items(nv.get("y_nghia"), ("source",))
        nv["y_nghia"] = ym
        nv["chua_co_nguon"] = len(ym) == 0
        new_vt.append(nv)
    kc["vi_tri"] = new_vt
    return {"status": "ok", "dong_cung": dc, "khac_cung": kc}


@router.get("/vong-sao")
def tu_vi_vong_sao(request: Request, response: Response) -> dict[str, object]:
    """Vòng sao và phụ tinh cho Thư viện Tử Vi.

    Khách ẩn danh chỉ nhận các mục thuộc nguồn PUBLIC-DOMAIN; trích dẫn nguyên văn từ
    sách hiện đại chỉ hiển thị cho tài khoản quản trị.
    """
    from engine.tu_vi.vong_sao import list_vong_sao

    _set_private_headers(response)
    data = list_vong_sao()
    if _is_owner_safe(request):
        return {"status": "ok", **data}
    filtered_stars = []
    for st in data.get("stars") or ():
        if not isinstance(st, dict):
            continue
        items = _filter_pd_items(st.get("items"), ("nguon", "source"))
        cung_items = _filter_pd_items(st.get("cung_items"), ("nguon", "source"))
        ket_hop_items = _filter_pd_items(st.get("ket_hop_items"), ("nguon", "source"))
        if not (items or cung_items or ket_hop_items):
            continue
        filtered_stars.append({
            **st,
            "items": items,
            "cung_items": cung_items,
            "ket_hop_items": ket_hop_items,
        })
    return {
        "status": "ok",
        "stars": filtered_stars,
        "total": len(filtered_stars),
        "disclaimer": data.get("disclaimer"),
    }


class TuViVanHanRequest(BaseModel):
    """Vận hạn grounded — 1 tầng thời gian."""
    birth_datetime_local: str
    gender: str = "nam"
    timezone: str = "Asia/Ho_Chi_Minh"
    tang: str  # dai_van | luu_nien | luu_nguyet | tuan | *_overview | life_arc
    cycle_index: Optional[int] = None   # dai_van
    year: Optional[int] = None          # luu_nien | luu_nguyet | tuan | overview start
    year_end: Optional[int] = None      # luu_nien_overview
    month: Optional[int] = None         # luu_nguyet | tuan | luu_nhat (dương lịch)
    day: Optional[int] = None           # luu_nhat (ngày dương lịch)
    tuan: Optional[int] = None          # tuan (1 thượng · 2 trung · 3 hạ)
    want_llm: bool = True               # có sinh narrative grounded không
    tu_hoa_phai: Optional[str] = None   # bảng Tứ Hóa theo phái; bỏ trống = mặc định
    # life_arc (bức tranh cuộc đời thăng trầm — đường cong KHÍ tất định)
    tu_nam: Optional[int] = None        # life_arc từ năm
    den_nam: Optional[int] = None       # life_arc đến năm
    buoc: str = "thang"                 # life_arc: "thang" | "nam"

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


@router.post("/van-han")
def tu_vi_van_han(request: TuViVanHanRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """Luận vận hạn 1 tầng (Đại Vận, Lưu Niên, Lưu Nguyệt, Tuần) có nguồn đối chiếu.

    Trả phần tính toán cố định (Thể–Dụng, Tứ Hóa rọi cung, sao có nguồn) kèm lời diễn giải
    chỉ biên tập từ nguồn; thiếu nguồn thì để trống, không suy diễn.
    """
    from engine.tu_vi import van_han as vh

    # BỨC TRANH CUỘC ĐỜI THĂNG TRẦM — đường cong KHÍ tất định (0-LLM, không rate-limit).
    # ⚠️ Iron #9: bản đồ KHÍ động↔tĩnh để SOI TÂM, KHÔNG bói giàu-nghèo/thắng-thua.
    if request.tang == "life_arc":
        person = {"birth_datetime_local": request.birth_datetime_local,
                  "gender": request.gender, "timezone": request.timezone,
                  "tu_hoa_phai": request.tu_hoa_phai}
        try:
            from engine.tu_vi.from_birth import nam_am_lich_hien_tai
            _cur_yr = nam_am_lich_hien_tai()
            _tu = request.tu_nam or _cur_yr
            arc = vh.life_arc(person, _tu,
                              request.den_nam or (_tu + 4),
                              buoc=request.buoc)
            return {"status": "ok", **arc}
        except (ValueError, KeyError) as e:
            logger.warning("tu_vi life_arc loi dau vao (%s)", type(e).__name__)
            return {"status": "error", "reason": "Dữ liệu ngày giờ hoặc tham số vận hạn không hợp lệ."}

    # Overview skeleton (tất định, 0-LLM) — thay nguồn cached-analyzer ungrounded của UI cũ.
    if request.tang in ("dai_van_overview", "luu_nien_overview", "luu_nguyet_overview"):
        from engine.tu_vi.from_birth import cast_la_so_from_birth, nam_am_lich_hien_tai
        try:
            la_so = cast_la_so_from_birth(birth_datetime_local=request.birth_datetime_local,
                                          timezone=request.timezone, gender=request.gender,
                                          tu_hoa_phai=request.tu_hoa_phai)
            if request.tang == "dai_van_overview":
                return {"status": "ok", **vh.dai_van_overview(la_so)}
            _cur_yr = nam_am_lich_hien_tai()
            if request.tang == "luu_nguyet_overview":
                return {"status": "ok", **vh.luu_nguyet_overview(la_so, request.year or _cur_yr)}
            start = request.year or _cur_yr
            return {"status": "ok", **vh.luu_nien_overview(la_so, start, request.year_end or start + 4)}
        except (ValueError, KeyError) as e:
            logger.warning("tu_vi van_han overview loi dau vao (%s)", type(e).__name__)
            return {"status": "error", "reason": "Dữ liệu ngày giờ hoặc tham số vận hạn không hợp lệ."}

    kw: dict = {}
    for k in ("cycle_index", "year", "month", "tuan", "day"):
        v = getattr(request, k)
        if v is not None:
            kw[k] = v
    if request.want_llm:
        rate_limit_caller(caller, bucket="tuvi_llm", limit=30, window_sec=3600)
    person = {"birth_datetime_local": request.birth_datetime_local,
              "gender": request.gender, "timezone": request.timezone,
              "tu_hoa_phai": request.tu_hoa_phai}
    try:
        out = vh.van_han_luan(person, request.tang, want_llm=request.want_llm, **kw)
    except (ValueError, KeyError) as e:
        logger.warning("tu_vi van_han_luan loi dau vao (%s)", type(e).__name__)
        return {"status": "error", "reason": "Dữ liệu ngày giờ hoặc tham số vận hạn không hợp lệ."}
    return {"status": "ok", **out}


@router.get("/do-hinh-co")
def tu_vi_do_hinh_co(request: Request, response: Response) -> dict[str, object]:
    """Bốn đồ hình âm dương cổ (Thái cực, Tiên thiên, Hậu thiên, Hà Đồ) phục vụ minh họa tương tác."""
    from engine.tu_vi.do_hinh_co import do_hinh_payload

    _set_private_headers(response)
    data = do_hinh_payload()
    if not _is_owner_safe(request):
        data = _redact_modern_ngu_hanh_public(data)  # type: ignore[assignment]
    return {"status": "ok", **data}


@router.get("/star-profiles")
def tu_vi_star_profiles(request: Request, response: Response) -> dict[str, object]:
    """Hồ sơ sâu 14 chính tinh (cùng thế Vô Chính Diệu) và kiến thức nền Âm Dương Ngũ Hành.

    Gộp 3 tầng: (1) thuộc tính cổ truyền (hành, âm dương, hóa khí, chủ về,
    tích cực/tiêu cực); (2) góc nhìn Ngũ Uẩn 5 lớp trường phái Tử Vi Bôn Ba;
    (3) bảng miếu-vượng-đắc-hãm tại 12 chi ("độ khó bài học" theo từng đất cung).
    """
    import json as _json
    import unicodedata as _ud
    from pathlib import Path as _Path

    from engine.tinh_hoa.hinh_tuong_hien_dai import TRUONG_BAT_BUOC, lay_hinh_tuong_sao
    from engine.tu_vi import list_chinh_tinh
    from engine.tu_vi import ngu_uan as ngu_uan_mod
    from engine.tu_vi.mieu_vuong_ham import level_at
    from engine.tu_vi.ngu_hanh_nen import HANH_CHI, vong_sinh_khac

    def _hinh_tuong_public(ten_sao: str) -> dict[str, str] | None:
        raw_ht = lay_hinh_tuong_sao(ten_sao)
        if not isinstance(raw_ht, dict):
            return None
        return {k: raw_ht[k].strip() for k in TRUONG_BAT_BUOC if isinstance(raw_ht.get(k), str) and raw_ht[k].strip()} or None

    def _slug(s: str) -> str:
        nfkd = _ud.normalize("NFD", s)
        s2 = "".join(c for c in nfkd if not _ud.combining(c))
        return s2.lower().strip().replace(" ", "_").replace("đ", "d")

    deep_dir = _Path(__file__).resolve().parents[1] / "data/yi_wiki/tu_vi_star_deep"

    def _deep_profile(star_vi: str) -> dict | None:
        """Chuyên khảo luận giải sâu đa phái (build từ atoms 6 nguồn) nếu đã có."""
        p = deep_dir / f"{_slug(star_vi)}.json"
        if not p.exists():
            return None
        try:
            raw_deep = _json.loads(p.read_text(encoding="utf-8"))
            return ngu_uan_mod.sanitize_public_obj(raw_deep)
        except (OSError, _json.JSONDecodeError):
            return None

    def _strip_internal_meta(obj: object) -> object:
        if isinstance(obj, dict):
            return {k: _strip_internal_meta(v) for k, v in obj.items() if k != "founder_verified"}
        if isinstance(obj, list):
            return [_strip_internal_meta(item) for item in obj]
        return obj

    chi_12 = list(HANH_CHI.keys())
    profiles = []
    for s in list_chinh_tinh():
        tvbb = _strip_internal_meta(ngu_uan_mod.get_star_profile(s.ten_vi))
        profiles.append({
            "co_ban": ngu_uan_mod.sanitize_public_obj(s.to_dict()),
            "ngu_uan": tvbb,  # None nếu dataset chưa có sao này
            # Chân dung v3 8 lớp (l1..l8) — thư viện không có vị trí cụ thể nên
            # mieu_ham_level=None → l4 trả CẢ HAI nhánh đắc/hãm, active=None.
            "v3": _strip_internal_meta(ngu_uan_mod.get_star_v3(s.ten_vi)),  # None nếu record chưa có
            "sao_o_dau_thi": ngu_uan_mod.sao_o_dau_thi(s.ten_vi),
            "mieu_ham_12_chi": {chi: level_at(s.ten_vi, chi) for chi in chi_12},
            "luan_giai_sau": _strip_internal_meta(_deep_profile(s.ten_vi)),  # None nếu chưa build
            "hinh_tuong": _hinh_tuong_public(s.ten_vi),
        })
    # Vô Chính Diệu — "tính cách thứ 15" (chỉ có trong dataset hiện đại)
    vcd = _strip_internal_meta(ngu_uan_mod.get_star_profile("Vô Chính Diệu"))
    if vcd:
        profiles.append({
            "co_ban": {"ten_vi": "Vô Chính Diệu", "ten_zh": "無正曜",
                       "ngu_hanh": None, "am_duong": None, "hoa_khi": None,
                       "keywords": vcd.get("tom_gon") or [],
                       "tich_cuc": None, "tieu_cuc": None, "chu_ve": []},
            "ngu_uan": vcd,
            "v3": _strip_internal_meta(ngu_uan_mod.get_star_v3("Vô Chính Diệu")),
            "sao_o_dau_thi": ngu_uan_mod.sao_o_dau_thi("Vô Chính Diệu"),
            "mieu_ham_12_chi": {},
            "hinh_tuong": None,
        })
    # Phụ tinh có chân dung v3 (Kình Dương, Văn Xương, Lộc Tồn...) — tự động
    # theo dataset (list_phu_tinh_with_v3), KHÔNG hard-code tên. Không có bảng
    # miếu-vượng-hãm 12 chi trong engine (đúng bản chất: phụ tinh an theo năm/
    # giờ sinh, không theo cục như chính tinh) → mieu_ham_12_chi rỗng, khí
    # vượng/suy nằm trong v3.khi_vuong_suy (dẫn nguồn sách, xem doc ngu_uan.py).
    from engine.tu_vi.concept_dict import lookup as _concept_lookup
    for ten in ngu_uan_mod.list_phu_tinh_with_v3():
        pv3 = _strip_internal_meta(ngu_uan_mod.get_star_v3(ten))
        raw = _strip_internal_meta(ngu_uan_mod.get_star_profile(ten) or {})
        cd = _concept_lookup(ten) or {}
        profiles.append({
            "co_ban": {"ten_vi": ten, "ten_zh": None,
                       "ngu_hanh": None, "am_duong": None,
                       "hoa_khi": ngu_uan_mod.sanitize_public_text(cd["definition"]) if isinstance(cd.get("definition"), str) else cd.get("definition"),
                       "keywords": raw.get("tom_gon") or [],
                       "tich_cuc": None, "tieu_cuc": None, "chu_ve": [],
                       "is_phu_tinh": True},
            "ngu_uan": raw,
            "v3": pv3,
            "sao_o_dau_thi": ngu_uan_mod.sao_o_dau_thi(ten),
            "mieu_ham_12_chi": {},
            "hinh_tuong": _hinh_tuong_public(ten),
        })
    from engine.hermes_guard import DISCLAIMER
    _set_private_headers(response)
    nen_tang = vong_sinh_khac()
    if not _is_owner_safe(request):
        # Fail-closed theo allowlist: khách ẩn danh chỉ nhận thuộc tính cơ bản & bảng miếu hãm 12 chi,
        # không trả nguồn hiện đại (tuvibonba, tu_vi_star_deep, l3_atoms_nguon, sao_noi_dung_synth, Lê Văn Sửu).
        nen_tang = _redact_modern_ngu_hanh_public(nen_tang)  # type: ignore[assignment]
        profiles = [
            {
                "co_ban": p["co_ban"],
                "ngu_uan": None,
                "v3": None,
                "sao_o_dau_thi": None,
                "mieu_ham_12_chi": p["mieu_ham_12_chi"],
                "hinh_tuong": p["hinh_tuong"],
            }
            for p in profiles
        ]
    return {
        "status": "ok",
        "nen_tang": nen_tang,
        "profiles": profiles,
        "paradigm_note": (
            "Sao không tốt không xấu — mỗi sao là một dạng lực sống; "
            "miếu hay hãm là độ khó của bài học tại từng đất cung, không phải lời khen chê."
        ),
        "disclaimer": DISCLAIMER,
    }


_HOUR_BRANCH_BY_HOUR = (
    "Tý", "Sửu", "Sửu", "Dần", "Dần", "Mão", "Mão",
    "Thìn", "Thìn", "Tỵ", "Tỵ", "Ngọ", "Ngọ",
    "Mùi", "Mùi", "Thân", "Thân", "Dậu", "Dậu",
    "Tuất", "Tuất", "Hợi", "Hợi", "Tý",
)


def _hour_branch_from_hour(hour: int) -> str:
    """Map 0..23 to địa chi hour."""
    return _HOUR_BRANCH_BY_HOUR[hour]


@router.post("/cast")
def tu_vi_cast(request: TuViCastRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """Cast a full Tử Vi lá số.

    Two input modes:
    - Direct (lunar_month + lunar_day + hour_branch + year_stem + year_branch + gender)
    - Convenient (birth_datetime_local — auto-converts via core.chronos)
    """
    from engine.tu_vi import cast_la_so
    from engine.tu_vi.hoa_linh_phai import cac_loi as hoa_linh_cac_loi
    from engine.tu_vi.tu_hoa_phai import chuan_phai, lua_chon

    try:
        tu_hoa_phai = chuan_phai(request.tu_hoa_phai)
    except ValueError as e:
        logger.warning("tu_vi tu_hoa_phai loi dau vao (%s)", type(e).__name__)
        return {"status": "error", "reason": "Phái Tứ Hóa không hợp lệ."}

    # Resolve inputs.
    birth_dt: Optional[str] = None
    if request.birth_datetime_local:
        birth_dt = request.birth_datetime_local.strip()
        _validate_iso_datetime(birth_dt)
        from core.true_solar_time import gio_mat_troi
        from engine.tu_vi.from_birth import normalize_aware_birth_local
        from engine.yi_wiki.lich_conversion import SolarDateTime, solar_to_lunar

        # Chuẩn hóa ISO có offset (Z/z/+09:00...) giữ nguyên mốc +07:00 lịch sử VN, rồi lùi giờ 1943–1975
        # (ADR-0040) và chỉnh giờ mặt trời thật nếu biết nơi sinh (#35).
        try:
            birth_dt = normalize_aware_birth_local(birth_dt, request.timezone)
        except ValueError as exc:
            logger.warning("tu_vi_cast loi dau vao (%s)", type(exc).__name__)
            raise HTTPException(status_code=422, detail="Múi giờ hoặc ngày giờ sinh không hợp lệ.") from exc
        _bdt = gio_mat_troi(birth_dt, request.timezone,
                            birth_longitude=request.birth_longitude, birth_province=request.birth_province)

        local_dt = _validate_iso_datetime(_bdt)
        # lich_conversion handles 早子時: hour≥23 → lunar day of next day (#13 fix)
        solar = SolarDateTime(
            year=local_dt.year, month=local_dt.month, day=local_dt.day,
            hour=local_dt.hour, minute=local_dt.minute,
        )
        lunar = solar_to_lunar(solar)
        from engine.tu_vi.from_birth import thang_an_sao
        lunar_day = lunar.lunar_day
        lunar_month = thang_an_sao(lunar.lunar_month, lunar_day, lunar.is_leap_month)
        # Hour branch from local datetime hour.
        hour_branch = _hour_branch_from_hour(local_dt.hour)
        # Can-chi NĂM theo ÂM LỊCH (mùng 1 Tết). KHÔNG lấy chronos.ganzhi.year — đó là mốc
        # Lập Xuân của Bát Tự; người sinh giữa Lập Xuân và Tết sẽ sai Cục → trôi 14 chính tinh.
        from engine.tu_vi.from_birth import nam_can_chi_am_lich
        lunar_year = lunar.lunar_year
        year_stem, year_branch = nam_can_chi_am_lich(lunar_year)
    else:
        # Direct mode — require all fields.
        missing = [k for k, v in {
            "lunar_month": request.lunar_month,
            "lunar_day": request.lunar_day,
            "hour_branch": request.hour_branch,
            "year_stem": request.year_stem,
            "year_branch": request.year_branch,
        }.items() if v is None]
        if missing:
            return {"status": "error", "missing_fields": missing}
        lunar_month = request.lunar_month
        lunar_day = request.lunar_day
        hour_branch = request.hour_branch
        year_stem = request.year_stem
        year_branch = request.year_branch
        lunar_year = None

    result = cast_la_so(
        lunar_month=lunar_month,
        lunar_day=lunar_day,
        hour_branch=hour_branch,
        year_stem=year_stem,
        year_branch=year_branch,
        gender=request.gender,
        tu_hoa_phai=tu_hoa_phai,
    )
    if request.birth_datetime_local:
        from engine.tu_vi.from_birth import ghi_thang_nhuan
        ghi_thang_nhuan(result, lunar.lunar_month, lunar.is_leap_month)

    # Optional layers.
    response: dict[str, object] = {
        "algorithm_version": ALGORITHM_VERSION,
        "input_resolved": {
            "lunar_month": lunar_month,
            "lunar_day": lunar_day,
            "hour_branch": hour_branch,
            "year_stem": year_stem,
            "year_branch": year_branch,
            "lunar_year": lunar_year,
            "gender": request.gender,
        },
        "la_so": result,
        # Các phái chép Tứ Hóa của can năm sinh thế nào, đang theo phái nào (màn hình cho chọn).
        "tu_hoa_lua_chon": lua_chon(year_stem, tu_hoa_phai),
        # Hỏa Tinh, Linh Tinh: lá an theo Trung Châu; kèm chỗ hai sao đứng theo sách khác để màn hình ghi chú.
        "hoa_linh_cac_loi": hoa_linh_cac_loi(year_stem, year_branch, hour_branch, request.gender),
    }

    if request.include_interpretation:
        from engine.tu_vi import interpret_la_so

        response["interpretation"] = interpret_la_so(result)

    # Lưu trú sao for target_year if provided.
    if request.target_year is not None and birth_dt:
        from engine.tu_vi import luu_tru_for_year

        # Tuổi trong luu_tru tính theo năm ÂM LỊCH (sinh tháng 1–2 dương trước Tết = năm trước)
        birth_year = lunar_year or _validate_iso_datetime(birth_dt).year
        response["luu_tru_year"] = luu_tru_for_year(
            la_so=result,
            target_year=request.target_year,
            birth_year=birth_year,
        )

    # ── GIẢI MÃ ĐỊA BÀN: nguyệt vận (lưu nguyệt) per-cung ────────────────────────
    # Lưu nguyệt cần 1 lưu niên → mặc định NĂM HIỆN TẠI (target_year ghi đè). Tháng 1
    # khởi Đẩu Quân lưu niên, thuận. Hiện "T.x" mỗi ô như giáo cụ địa bàn.
    try:
        from engine.tu_vi.an_sao import nguyet_van_per_cung
        from engine.tu_vi.from_birth import nam_am_lich_hien_tai
        from engine.tu_vi.luu_tru import year_to_ganzhi
        _nv_year = request.target_year or nam_am_lich_hien_tai()
        _, _ln_branch = year_to_ganzhi(_nv_year)
        result["nguyet_van"] = nguyet_van_per_cung(
            _ln_branch, result["lunar_month"], result["hour_branch"])
        result["nguyet_van_year"] = _nv_year
    except Exception:
        pass   # nguyệt vận là lớp phụ trợ — lỗi KHÔNG chặn lá số chính

    # ── Thân cư + Cục nền + trục Mệnh→Thân — GROUNDED, có nguồn ──────────────────
    try:
        from engine.tu_vi.than_cu import doc_cuc, doc_than_cu
        response["than_cu"] = doc_than_cu(result, limit=2)   # kèm menh_than_axis (#3)
        response["cuc_luan"] = doc_cuc(result)               # #2: Cục = ngũ hành nền
    except Exception:
        pass

    # ── Song Lá Giờ Dạ Tý (23:00–00:00): đối chiếu Lá A sang ngày mới vs Lá B giữ ngày gốc ─
    if birth_dt:
        try:
            from engine.tu_vi.song_la_gio_ty import dung_song_la_da_ty, la_khung_da_ty
            if la_khung_da_ty(
                birth_dt,
                timezone=request.timezone,
                birth_longitude=request.birth_longitude,
                birth_province=request.birth_province,
            ):
                response["song_la_da_ty"] = dung_song_la_da_ty(
                    birth_datetime_local=birth_dt,
                    gender=request.gender,
                    timezone=request.timezone,
                    birth_longitude=request.birth_longitude,
                    birth_province=request.birth_province,
                    tu_hoa_phai=tu_hoa_phai,
                )
        except Exception:
            pass

    return _replace_no_boc_cast_public(response)

# ─── Generic Tử Vi Analyzer endpoints ────────────────────────────────────────
# (Person-based: works for any person_key in founder's user_persons namespace
#  or any directly-passed birth datetime.)

class _AnalyzeRequest(BaseModel):
    """Request for generic Tử Vi analyzer."""
    # Either provide person_key (looks up from user_persons of current user)
    person_key: Optional[str] = None
    # OR provide birth directly
    birth_datetime_local: Optional[str] = None
    gender: Optional[str] = None
    name: Optional[str] = "Người"
    timezone: str = "Asia/Ho_Chi_Minh"
    # peek=True: CHỈ dò bản đã lưu (không sinh mới, không trừ xu) — cho UI tự hiện kết quả cũ.
    peek: bool = False
    # Analysis options (None = mặc định theo năm âm lịch hiện tại)
    luu_nien_start: Optional[int] = None
    luu_nien_end: Optional[int] = None
    luu_nguyet_year: Optional[int] = None
    phu_top_n: int = 5
    force: bool = False  # bypass cache
    tu_hoa_phai: Optional[str] = None   # bảng Tứ Hóa khách chọn; chỉ bài đọc sâu và đọc theo chủ đề dùng

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


def _normalize_tu_vi_gender(raw: object) -> str:
    """Chuẩn hóa giới tính Tử Vi: nhận 'nam', 'nữ', 'nu' (NFC); từ chối giá trị lạ bằng 422 tiếng Việt."""
    g = normalize_gender_nfc(raw)
    if g == "nam":
        return "nam"
    if g in ("nữ", "nu"):
        return "nữ"
    raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.")


_ALLOWED_ANALYZE_KINDS = frozenset({
    "cach_cuc", "dai_van", "luu_nien", "luu_nguyet",
    "phu_match", "phu_reading", "cung_reading", "phe_menh", "all",
})


def _resolve_person_from_request(req: _AnalyzeRequest, request: Request):
    """Resolve Person from request — either person_key (user_persons) or direct.

    Sets `user_id` on the returned Person so cache is scoped per-user, preventing
    collision when multiple users use the same `person_key` (e.g. 'self').
    """
    from engine.tu_vi.analyzer import Person
    from api.auth import get_current_user
    user = get_current_user(request)
    uid = user["user_id"] if user else None

    if req.birth_datetime_local and (req.gender is not None or not req.person_key):
        bdt = req.birth_datetime_local.strip()
        _validate_iso_datetime(bdt)
        tz_name = _validate_timezone(req.timezone)
        g_norm = _normalize_tu_vi_gender(req.gender)
        from engine.tu_vi.analyzer import _chu_ky
        # Khách chưa đăng nhập không có chỗ lưu riêng: đặt khoá theo chính lá số, nếu không hai khách cùng khoá "self"
        # sẽ nhận bài của nhau.
        khach = f"khach_{_chu_ky(bdt, g_norm, tz_name)}" if uid is None else None
        return Person(
            person_key=khach or req.person_key or f"adhoc_{int(time.time())}",
            name=req.name or "Người",
            birth_datetime_local=bdt,
            gender=g_norm,
            timezone=tz_name,
            user_id=uid,
        )
    if req.person_key:
        # Look up from current user's user_persons
        from api.auth import AUTH_DB
        import sqlite3
        # Legacy '_founder' shortcut now restricted to the owner — previously
        # it returned anh's hardcoded birth profile to ANY caller (including
        # guests) which let kinhdich.online be used as an oracle backed by
        # anh's personal chart. Owner-only keeps the legacy cache working
        # for anh's own browser while closing the leak.
        if req.person_key == "_founder":
            if not user or user.get("role") != "owner":
                raise HTTPException(404, "person_key not found")
            return Person(
                person_key="_founder",
                name="Anh (Founder)",
                birth_datetime_local="1988-06-05T23:30:00",
                gender="nam",
                user_id=uid,
            )
        if not user:
            raise HTTPException(401, "Login required to use person_key")
        db = sqlite3.connect(AUTH_DB)
        try:
            row = db.execute(
                "SELECT name, gender, birth_datetime_local, timezone FROM user_persons WHERE user_id=? AND person_key=?",
                (user["user_id"], req.person_key),
            ).fetchone()
        finally:
            db.close()
        if not row:
            raise HTTPException(404, f"person_key '{req.person_key}' not found")
        return Person(
            person_key=req.person_key,
            name=row[0],
            gender=_normalize_tu_vi_gender(row[1] or "nam"),
            birth_datetime_local=row[2] or "",
            timezone=_validate_timezone(row[3] or "Asia/Ho_Chi_Minh"),
            user_id=uid,
        )
    raise HTTPException(400, "Must provide person_key OR birth_datetime_local+gender")


@router.post("/analyze/{kind}")
def yi_tuvi_analyze(kind: str, req: _AnalyzeRequest, request: Request) -> dict:
    """Run 1 specific Tử Vi analysis.

    kind: 'cach_cuc' | 'dai_van' | 'luu_nien' | 'luu_nguyet' | 'phu_match' | 'phu_reading' | 'cung_reading' | 'phe_menh' | 'all'
    """
    from api.auth import get_current_user
    from engine.tu_vi.analyzer import TuViAnalyzer

    if kind not in _ALLOWED_ANALYZE_KINDS:
        raise HTTPException(400, f"Loại phân tích không hợp lệ: {kind}.")

    person = _resolve_person_from_request(req, request)
    analyzer = TuViAnalyzer(person, force=req.force)

    try:
        if kind == "cach_cuc":
            return _replace_no_boc_analyze_public({"status": "ok", "kind": kind, **analyzer.discover_cach_cuc()})
        elif kind == "dai_van":
            return _replace_no_boc_analyze_public({"status": "ok", "kind": kind, **analyzer.dai_van_annotate()})
        elif kind == "luu_nien":
            from engine.tu_vi.from_birth import nam_am_lich_hien_tai
            _ln_s = nam_am_lich_hien_tai() if req.luu_nien_start is None else req.luu_nien_start
            _ln_e = (_ln_s + 4) if req.luu_nien_end is None else req.luu_nien_end
            return _replace_no_boc_analyze_public({"status": "ok", "kind": kind, **analyzer.luu_nien(_ln_s, _ln_e)})
        elif kind == "luu_nguyet":
            from engine.tu_vi.from_birth import nam_am_lich_hien_tai
            _ln_y = nam_am_lich_hien_tai() if req.luu_nguyet_year is None else req.luu_nguyet_year
            return _replace_no_boc_analyze_public({"status": "ok", "kind": kind, **analyzer.luu_nguyet(_ln_y)})
        elif kind == "phu_match":
            return _replace_no_boc_analyze_public({"status": "ok", "kind": kind, **analyzer.phu_match()})
        elif kind == "phu_reading":
            return _replace_no_boc_analyze_public({"status": "ok", "kind": kind, **analyzer.phu_reading(req.phu_top_n)})
        elif kind == "cung_reading":
            return _sanitize_cung_reading_public({"status": "ok", "kind": kind, **analyzer.cung_reading()})
        elif kind == "phe_menh":
            res = analyzer.phe_menh()
            if isinstance(res, dict) and res.get("status") == "error":
                raise HTTPException(
                    status_code=503,
                    detail="Chưa tạo được bài luận lúc này, vui lòng thử lại sau.",
                )
            return {"status": "ok", "kind": kind, **res}
        else:  # kind == "all"
            from engine.tu_vi.from_birth import nam_am_lich_hien_tai
            _cur_ln = nam_am_lich_hien_tai()
            _ln_s = _cur_ln if req.luu_nien_start is None else req.luu_nien_start
            _ln_e = (_ln_s + 4) if req.luu_nien_end is None else req.luu_nien_end
            _ln_y = _cur_ln if req.luu_nguyet_year is None else req.luu_nguyet_year
            raw = analyzer.run_all(
                luu_nien_years=(_ln_s, _ln_e),
                luu_nguyet_year=_ln_y,
                phu_top_n=req.phu_top_n,
            )
            user = get_current_user(request)
            is_owner = bool(user and user.get("role") == "owner")
            raw_stages = raw.get("stages") or {}
            clean_stages: dict[str, dict] = {}
            for st_name, st_val in raw_stages.items():
                st_out = dict(st_val) if isinstance(st_val, dict) else {"ok": False}
                if not st_out.get("ok"):
                    st_out["error"] = "Chưa hoàn tất chặng phân tích này."
                if not is_owner:
                    st_out.pop("cost_usd", None)
                clean_stages[st_name] = st_out
            if not clean_stages or all(not s.get("ok") for s in clean_stages.values()):
                raise HTTPException(
                    status_code=500,
                    detail="Chưa phân tích được lá số lúc này, vui lòng thử lại sau.",
                )
            overall = "ok" if all(s.get("ok") for s in clean_stages.values()) else "partial"
            out = {**raw, "status": overall, "kind": kind, "stages": clean_stages}
            if not is_owner:
                out.pop("total_cost_usd", None)
                out.pop("person", None)
            return out
    except HTTPException:
        raise
    except Exception as exc:
        from engine.ai.providers.base import ProviderError
        if isinstance(exc, ProviderError):
            logger.warning("yi_tuvi_analyze hết lượt/lỗi nhà cung cấp cho kind=%s", kind)
            raise HTTPException(
                status_code=503,
                detail="Máy viết đang tạm hết lượt hoặc bận, vui lòng thử lại sau.",
            )
        logger.warning("yi_tuvi_analyze lỗi cho kind=%s (%s)", kind, type(exc).__name__)
        raise HTTPException(
            status_code=500,
            detail="Chưa phân tích được lúc này, vui lòng thử lại sau.",
        )


@router.get("/analyze/{person_key}/{kind}")
def yi_tuvi_analyze_get(person_key: str, kind: str, request: Request) -> dict:
    """Đọc kết quả luận giải đã lưu cho từng tài khoản (không chạy tính toán mới).

    Mỗi tài khoản chỉ đọc được dữ liệu thuộc phạm vi của chính mình.
    """
    from engine.tu_vi.analyzer import _cache_load, _chu_ky
    from api.auth import AUTH_DB, get_current_user
    if not re.fullmatch(r"[\w-]{1,120}", person_key) or not re.fullmatch(r"[\w-]{1,80}", kind):
        raise HTTPException(404, "not found")       # khoá thành tên thư mục: chặn «..» và dấu «/»
    user = get_current_user(request)
    if person_key.startswith("_") and (not user or user.get("role") != "owner"):
        raise HTTPException(403, "owner-only for special person keys")
    if not user and not person_key.startswith("khach_"):
        return {"status": "not_cached", "kind": kind, "message": "Đăng nhập để xem lại bài đã lưu"}
    uid = user["user_id"] if user else None
    ky = None
    if user:
        import sqlite3
        db = sqlite3.connect(AUTH_DB)
        try:
            row = db.execute("SELECT birth_datetime_local, gender, timezone FROM user_persons WHERE user_id=? AND person_key=?",
                             (uid, person_key)).fetchone()
        finally:
            db.close()
        g_raw = normalize_gender_nfc(row[1] or "nam") if row else "nam"
        g_ky = "nữ" if g_raw in ("nữ", "nu") else g_raw
        ky = _chu_ky(row[0], g_ky, row[2]) if row and row[0] else None
    cached = _cache_load(person_key, kind, uid, ky)
    if cached:
        out = {"status": "ok", "cached": True, "kind": kind, **cached}
        if kind == "cung_reading":
            return _sanitize_cung_reading_public(out)
        if kind in ("dai_van", "luu_nien", "luu_nguyet", "cach_cuc", "phu_match", "phu_reading"):
            return _replace_no_boc_analyze_public(out)
        return out
    return {"status": "not_cached", "kind": kind, "message": f"No cached '{kind}' for {person_key}"}


_CR_SOURCE_MAP = {
    "Q1 Phú Thái Vi": "Phú Thái Vi",
    "Q3": "Tử Vi Đẩu Số Toàn Thư (Quyển 3)",
}
_CR_PARENS_REF_RE = re.compile(
    r"(?<!\s)[ \t]*+\([^()]{0,120}\b(?:Q[1-4]\s+p0\d{3}|p0\d{3}(?:[-–]p0\d{3})?)\b[^()]{0,120}\)",
    re.IGNORECASE,
)
_CR_LINE_ID_RE = re.compile(r"\br\d{3}[-_]l\d{3}\b", re.IGNORECASE)
_CR_PAGE_CODE_RE = re.compile(r"\bQ([1-4])\s+p0*(\d+)(?:[-–]p0*(\d+))?", re.IGNORECASE)
_CR_BARE_PAGE_RE = re.compile(r"\bp0(\d{3})(?:[-–]p0(\d{3}))?\b", re.IGNORECASE)


_CR_NO_BOC_RE = re.compile(r"(?<!\w)nô\s+bộc(?!\w)", re.IGNORECASE)


def _cr_replace_no_boc(m: re.Match[str]) -> str:
    return "CỘNG SỰ" if m.group(0).isupper() else "Cộng sự"


def _replace_no_boc_analyze_public(obj: Any) -> Any:
    """Đổi nhãn giá trị 'Nô Bộc' sang 'Cộng sự' trên các endpoint /analyze/* (giữ nguyên khóa dict)."""
    import unicodedata

    if isinstance(obj, str):
        return _CR_NO_BOC_RE.sub(_cr_replace_no_boc, unicodedata.normalize("NFC", obj))
    if isinstance(obj, list):
        return [_replace_no_boc_analyze_public(x) for x in obj]
    if isinstance(obj, dict):
        return {k: _replace_no_boc_analyze_public(v) for k, v in obj.items()}
    return obj


def _replace_no_boc_cast_public(obj: Any) -> Any:
    """Đổi nhãn 'Nô Bộc' sang 'Cộng sự' trên /api/tu-vi/cast (giữ khóa dict và câu giải thích từ cổ #2284)."""
    import unicodedata
    from engine.tu_vi.public_sanitize import _NO_BOC_LABEL_RE, _replace_no_boc_label

    def _walk(node: Any) -> Any:
        if isinstance(node, str):
            return _NO_BOC_LABEL_RE.sub(_replace_no_boc_label, unicodedata.normalize("NFC", node))
        if isinstance(node, list):
            return [_walk(x) for x in node]
        if isinstance(node, tuple):
            return tuple(_walk(x) for x in node)
        if isinstance(node, dict):
            return {k: _walk(v) for k, v in node.items()}
        return node

    return _walk(obj)


def _clean_cung_reading_str(s: str) -> str:
    import unicodedata

    txt = unicodedata.normalize("NFC", str(s))
    if "Q" in txt or "q" in txt or "p0" in txt or "P0" in txt or "r0" in txt or "health" in txt.lower():
        txt = _CR_PARENS_REF_RE.sub("", txt)
        txt = _CR_PAGE_CODE_RE.sub(
            lambda m: f"Quyển {m.group(1)} tr. {m.group(2)}" + (f"–{m.group(3)}" if m.group(3) else ""),
            txt,
        )
        txt = _CR_BARE_PAGE_RE.sub(
            lambda m: f"tr. {int(m.group(1))}" + (f"–{int(m.group(2))}" if m.group(2) else ""),
            txt,
        )
        txt = _CR_LINE_ID_RE.sub("", txt)
        txt = re.sub(r"\bcảnh báo health\b", "lưu ý sức khỏe", txt, flags=re.IGNORECASE)
        txt = re.sub(r"\bQ([1-4])\b", r"Quyển \1", txt)
        txt = re.sub(r"[ \t]{2,}", " ", txt).strip(" ,;—-")
    return _CR_NO_BOC_RE.sub(_cr_replace_no_boc, txt)


def _sanitize_cung_reading_public(obj: Any) -> Any:
    """Làm sạch mã nội bộ (Q1..Q4, p0xxx, rXXX-lXXX, cảnh báo health) và nhãn Nô Bộc ở biên HTTP cung_reading."""
    import unicodedata

    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k == "line_id":
                continue
            target_k = _CR_NO_BOC_RE.sub(_cr_replace_no_boc, unicodedata.normalize("NFC", k)) if isinstance(k, str) else k
            if k == "source" and isinstance(v, str) and v in _CR_SOURCE_MAP:
                out[target_k] = _CR_NO_BOC_RE.sub(_cr_replace_no_boc, unicodedata.normalize("NFC", _CR_SOURCE_MAP[v]))
            elif k == "source" and isinstance(v, str):
                out[target_k] = _clean_cung_reading_str(v)
            else:
                out[target_k] = _sanitize_cung_reading_public(v)
        return out
    if isinstance(obj, list):
        return [_sanitize_cung_reading_public(x) for x in obj]
    if isinstance(obj, str):
        return _clean_cung_reading_str(obj)
    return obj


# ─── Cách cục dictionary (từ thâm nhuần Q1) ──────────────────────────────────


@router.get("/q4/thien-quan-archetype/{hour}/{khac}")
def yi_tuvi_thien_quan_archetype(hour: str, khac: str) -> dict:
    """Lấy 1 hình mẫu Thiên Quán Phân Cung theo giờ và khắc (Quyển 4)."""
    from engine.tu_vi.thien_quan_typology import get_archetype
    a = get_archetype(hour, khac)
    if not a:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy hình mẫu cho ({hour}, {khac}).")
    return _sanitize_q4_public({"status": "ok", "archetype": a})


_Q4_DROP_KEYS = frozenset({
    "engine_notes",
    "star_name_reconciliation_2026_06_23",
    "note_2026_06_23",
})
_Q4_PAGE_LINE_RE = re.compile(r"[ \t]{0,4}\((?:Q4\s+)?p\d{3,4}(?:[-–]p\d{3,4})?(?:\s+r\d{3}(?:[-–][lr]\d{3})?)?\)", re.IGNORECASE)
_Q4_BARE_REF_RE = re.compile(r"\bQ4\s+p\d{3,4}(?:\s+r\d{3}(?:[-–][lr]\d{3})?)?\s*[—–-]*\s*", re.IGNORECASE)
_Q4_SOURCE_LABEL = "Tử Vi Đẩu Số Toàn Thư — Quyển 4"
_Q4_WARNING_CONVENTION_VI = (
    "Lưu ý học thuật: Chiếu Đởm Kinh dùng quy ước âm – dương đảo so với chính thống "
    "(Giáp, Bính, Mậu, Canh, Nhâm là ÂM; trong khi chính thống coi là DƯƠNG)."
)


def _clean_q4_str(s: str) -> str:
    out = _Q4_PAGE_LINE_RE.sub("", s) if "(" in s else s
    if "Q4" in out or "q4" in out:
        out = _Q4_BARE_REF_RE.sub("", out)
    out = out.replace("Mismatch (", "Lệch cực (")
    out = out.replace("(default)", "(mặc định)")
    out = out.replace("— psych safety alert", "").strip()
    return out


def _sanitize_q4_public(obj):
    """Làm sạch nhật ký nhập liệu/mã trang/khóa đối soát nội bộ khỏi các tuyến công khai /api/tu-vi/q4/*."""
    if isinstance(obj, str):
        return _clean_q4_str(obj)
    if isinstance(obj, list):
        return [_sanitize_q4_public(v) for v in obj]
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in _Q4_DROP_KEYS or k.startswith("note_2026_"):
                continue
            if k in ("source", "source_ref") and isinstance(v, str):
                out[k] = _Q4_SOURCE_LABEL
            elif k == "source_refs" and isinstance(v, list):
                out[k] = [_Q4_SOURCE_LABEL if isinstance(x, str) else _sanitize_q4_public(x) for x in v]
            elif k == "warning_convention" and isinstance(v, str):
                out[k] = _Q4_WARNING_CONVENTION_VI
            elif k == "source_book" and isinstance(v, str):
                out[k] = v.replace("trong Q4", "trong Quyển 4")
            else:
                out[k] = _sanitize_q4_public(v)
        return out
    return obj


@router.get("/q4/chieu-dom-kinh-phi-tinh")
def yi_tuvi_chieu_dom_phi_tinh() -> dict:
    """Cấu trúc 18 Phi Tinh (Chiếu Đởm Kinh — góc nhìn khác dòng chính thống)."""
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "data/tu_vi/chieu_dom_kinh_18_phi_tinh.json"
    return _sanitize_q4_public({"status": "ok", **json.loads(p.read_text())})


@router.post("/q4/chieu-dom-kinh/cast")
def yi_tuvi_chieu_dom_cast(req: _AnalyzeRequest, request: Request) -> dict:
    """Lập lá số Chiếu Đởm Kinh — 18 Phi Tinh song song với Tử Vi Đẩu Số chính thống.

    Theo Quyển 4 — phép an sao riêng của Chiếu Đởm Kinh.
    """
    from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh
    from core.chronos import calculate_chronos_state, gio_lap_la

    person = _resolve_person_from_request(req, request)
    chronos = calculate_chronos_state(person.birth_datetime_local, person.timezone)
    d_str, m_str, _ = chronos.almanac.lunar_date.split("/")
    from engine.tu_vi.from_birth import nam_can_chi_am_lich, thang_an_sao
    year_parts = nam_can_chi_am_lich(int(chronos.almanac.lunar_date.split("/")[2]))  # năm ÂM LỊCH
    hour = gio_lap_la(person.birth_datetime_local, person.timezone).hour
    BRANCHES = ["Tý","Sửu","Dần","Mão","Thìn","Tỵ","Ngọ","Mùi","Thân","Dậu","Tuất","Hợi"]
    hour_branch = "Tý" if hour >= 23 or hour < 1 else BRANCHES[((hour + 1) // 2) % 12]

    result = cast_chieu_dom_kinh(
        year_stem=year_parts[0],
        year_branch=year_parts[1],
        lunar_month=thang_an_sao(int(m_str), int(d_str), chronos.almanac.lunar_is_leap_month),
        hour_branch=hour_branch,
        gender=person.gender,
    )
    return _sanitize_q4_public({"status": "ok", **result})


# ─── Cung Phu Thê — Bắc phái Trung Châu (Vương Đình Chi) ────────────────────


@router.post("/cung-phu-the/bac-phai")
def yi_tuvi_cung_phu_the_bac_phai(req: _AnalyzeRequest, request: Request) -> dict:
    """Luận cung Phu Thê theo BẮC PHÁI Trung Châu.

    Cơ sở tham chiếu: Trung Châu Tử Vi Đẩu Số 2 (Vương Đình Chi, mục 5.3).
    14 chính tinh × 12 cung Địa Chi + 24 tổ hợp đôi.

    Đầu ra: dữ liệu có cấu trúc và bản tóm tắt.
    Mở công khai — tra cứu từ dữ liệu gốc có sẵn.
    """
    from engine.tu_vi.phu_the import chiem_phu_the, cung_lien_quan, quy_luat_phu_the, tom_tat
    from engine.tu_vi.analyzer import TuViAnalyzer

    person = _resolve_person_from_request(req, request)
    analyzer = TuViAnalyzer(person)
    la_so = analyzer.la_so

    # Pass gender để personalize filter gender-conditional paradigm
    import unicodedata
    gender = unicodedata.normalize("NFC", str(person.gender or "nam")).lower().strip()
    if gender not in ("nam", "nu", "nữ"):
        gender = "nam"
    result = chiem_phu_the(la_so, gender=gender)
    if "error" in result:
        return {"status": "error", "message": result["error"]}

    summary_md = tom_tat(la_so)

    quy_luat = quy_luat_phu_the(la_so)

    # Cross-reference panel (replace placeholder "Cần xem kèm: ..."):
    # render thật Mệnh + Phúc Đức + Đại vận hiện tại + Thái Dương/Thái Âm miếu hãm
    birth_year = None
    try:
        from engine.tu_vi.from_birth import nam_am_lich
        birth_year = nam_am_lich(str(person.birth_datetime_local or "").strip(), getattr(person, "timezone", None))
    except Exception:
        pass
    cross_ref = cung_lien_quan(la_so, gender=gender, birth_year=birth_year)

    # Đặc điểm BẠN ĐỜI qua sao chính diệu Phu Thê (mới 2026-06-08)
    try:
        from engine.tu_vi.phu_the_partner_traits import build_partner_traits
        partner_traits = build_partner_traits(la_so, gender=gender)
    except Exception:
        partner_traits = None

    # Khối đọc sâu Ngũ Uẩn cho đúng trục lá số đang luận:
    # Mệnh là gốc vận hành của bản thân, Phu Thê là quan hệ một-một.
    try:
        from engine.tu_vi.interpretation import interpret_la_so

        full_interpretation = interpret_la_so(la_so)
        readings = full_interpretation.get("palace_readings", [])

        def _palace_reading(name: str) -> dict | None:
            return next((r for r in readings if r.get("palace_name") == name), None)

        ngu_uan_focus = {
            "menh": _palace_reading("Mệnh"),
            "phu_the": _palace_reading("Phu Thê"),
            "school": "Quán chiếu Ngũ Uẩn",
            "note": (
                "Đọc Mệnh để hiểu cơ chế bản thân; đọc Phu Thê để hiểu cơ chế "
                "quan hệ thân mật. Đây là bản đồ vận hành, không phải bản án."
            ),
        }
    except Exception:
        ngu_uan_focus = None

    from engine.tu_vi.public_sanitize import clean_tu_vi_3layer_text

    def _clean_bac_phai_public(obj, *, is_source: bool = False):
        if isinstance(obj, str):
            s = obj
            for old, new in (
                ("Bắc phái Trung Châu", "Bắc phái cổ truyền"),
                ("Bắc Phái Trung Châu", "Bắc phái cổ truyền"),
                ("Vương Đình Chi, Trương Khai Quyển, Lục Bân Triệu", "các tác giả hệ phái cổ truyền"),
                ("Vương Đình Chi, Trương Khai Quyển, Lục Bặc Nghiệp", "các tác giả hệ phái cổ truyền"),
                ("Trương Khai Quyển", "tác giả hệ phái cổ truyền"),
                ("Lục Bân Triệu", "tác giả hệ phái cổ truyền"),
                ("Lục Bặc Nghiệp", "tác giả hệ phái cổ truyền"),
            ):
                if old in s:
                    s = s.replace(old, new)
            s = clean_tu_vi_3layer_text(s, is_source_field=is_source)
            for old, new in (
                ("voi_tai_an_giap_an", "Tài Ấm Giáp Ấn"),
                ("voi tai an giap an", "Tài Ấm Giáp Ấn"),
                ("Tài Ấn Giáp Ấn", "Tài Ấm Giáp Ấn"),
                ("Bách Quan Triều Củng", "đủ sao hỗ trợ hai bên"),
                ("người dưới quyền", "cộng sự"),
                ("Tử Vi Bôn Ba", "Tổng hợp thực hành hiện đại"),
            ):
                if old in s:
                    s = s.replace(old, new)
            s = re.sub(r"nô bộc", "Cộng sự", s, flags=re.IGNORECASE)
            return s
        if isinstance(obj, list):
            return [_clean_bac_phai_public(x, is_source=is_source) for x in obj]
        if isinstance(obj, dict):
            out = {}
            for k, v in obj.items():
                child_src = is_source or (k in ("source", "nguon", "citation"))
                cleaned_v = _clean_bac_phai_public(v, is_source=child_src)
                if k == "thay_to_su" and isinstance(cleaned_v, list):
                    cleaned_v = list(dict.fromkeys(cleaned_v))
                out[k] = cleaned_v
            return out
        return obj

    thay_to_su_clean = _clean_bac_phai_public(result["thay_to_su"])
    if isinstance(thay_to_su_clean, list):
        thay_to_su_clean = list(dict.fromkeys(thay_to_su_clean))

    return {
        "status": "ok",
        "person_key": person.person_key,
        "school": _clean_bac_phai_public(result["school"]),
        "thay_to_su": thay_to_su_clean,
        "data": _clean_bac_phai_public(result),
        "summary_markdown": _clean_bac_phai_public(summary_md),
        "quy_luat": _clean_bac_phai_public(quy_luat),
        "cross_reference": _clean_bac_phai_public(cross_ref),
        "partner_traits": _clean_bac_phai_public(partner_traits),
        "ngu_uan_focus": _clean_bac_phai_public(ngu_uan_focus),
        "la_so": la_so,  # Full chart cho UI render 12 ô đối chiếu
    }


class _ChuDeRequest(_AnalyzeRequest):
    chu_de: str = "su_nghiep"


@router.post("/chu-de/doi-tam")
def tu_vi_chu_de_doi_tam(req: _ChuDeRequest, request: Request) -> dict:
    """Đọc theo chủ đề (dời tâm) — lấy cung của chủ đề làm tâm, đọc trọn tam phương tứ chính của cung đó.

    Cổ pháp Trung Châu đọc tam phương tứ chính theo điểm tham chiếu (không chỉ từ Mệnh).
    Tính toán cố định theo công thức, không gọi mô hình ngôn ngữ; chỉ lấy lời sách đã đối chiếu. Miễn phí.
    """
    from engine.tu_vi.chu_de import CHU_DE, doc_doi_tam, doi_tam_source_text
    from engine.tu_vi.from_birth import cast_la_so_from_birth

    if req.chu_de not in CHU_DE:
        raise HTTPException(status_code=422, detail=f"Chủ đề không hỗ trợ. Có: {sorted(CHU_DE)}")
    person = _resolve_person_from_request(req, request)
    try:
        la_so = cast_la_so_from_birth(birth_datetime_local=person.birth_datetime_local,
                                      gender=person.gender, timezone=person.timezone, tu_hoa_phai=req.tu_hoa_phai)
    except (ValueError, KeyError) as e:
        logger.warning("tu_vi chu_de doi_tam loi dau vao (%s)", type(e).__name__)
        raise HTTPException(status_code=422, detail="Dữ liệu ngày giờ sinh không hợp lệ.") from e
    from engine.tu_vi.public_sanitize import sanitize_tu_vi_3layer_public
    blk = doc_doi_tam(la_so, req.chu_de)

    def _plain_doi_tam(obj):
        if isinstance(obj, str):
            return (
                re.sub(r"nô bộc", "Cộng sự", obj, flags=re.IGNORECASE)
                .replace("Tam phương tứ chính", "Ba cung liên quan")
                .replace("tam phương tứ chính", "ba cung liên quan")
                .replace("Tam phương", "Ba cung liên quan")
                .replace("tam phương", "ba cung liên quan")
            )
        if isinstance(obj, list):
            return [_plain_doi_tam(x) for x in obj]
        if isinstance(obj, dict):
            return {k: _plain_doi_tam(v) for k, v in obj.items()}
        return obj

    payload = sanitize_tu_vi_3layer_public({"status": "ok", **blk, "source_text": doi_tam_source_text(blk)})
    return _plain_doi_tam(payload)


@router.get("/chu-de/danh-sach")
def tu_vi_chu_de_list() -> dict:
    """Danh sách chủ đề đọc-theo-chủ-đề (slug · tên · icon · cung tâm)."""
    from engine.tu_vi.chu_de import CHU_DE, _CUNG_VI
    return {"status": "ok", "chu_de": [
        {"slug": k, "ten": v["ten"], "icon": v.get("icon"),
         "cung_tam": _CUNG_VI.get(v["cung_chinh"], v["cung_chinh"]),
         "goc_nhin": v.get("goc_nhin")}
        for k, v in CHU_DE.items()]}


class _LuanCungRequest(_AnalyzeRequest):
    branch: str = ""


# ── XU gate cho nhóm Chiếu Đởm Kinh (thống nhất 1 hệ tiền = XU, Anh chốt 2026-07-27) ──
# Thay cổng gói VIP cũ (user_subscriptions). Nguyên tắc SIẾT TIỀN + KẾT QUẢ:
#   owner miễn phí · ĐÃ CÓ bản lưu → xem lại MIỄN PHÍ (không trừ lần 2) ·
#   sinh MỚI → trừ xu, và CHỈ trừ khi sinh THÀNH CÔNG (lỗi = không mất tiền).
CDK_XU = {"cung": 10, "noi_tam": 10, "luu_nien": 30, "dai_han": 30, "toan_bo": 99}


def _cdk_has_cache(person, cache_key: str) -> bool:
    """Đã có bản luận lưu sẵn cho (người, mục) này chưa → cho xem lại miễn phí."""
    try:
        from engine.tu_vi.cdk_cung_analyzer import _cache_path
        return _cache_path(person.person_key, person.user_id, cache_key).exists()
    except Exception:
        return False


def _xu_precheck(user: dict, price: int, has_cache: bool) -> Optional[dict]:
    """None = cho chạy. Owner / đã có bản lưu → miễn. Còn lại phải đủ xu."""
    if user.get("role") == "owner" or has_cache:
        return None
    from engine import xu_wallet
    bal = xu_wallet.get_balance(user["user_id"])
    if bal < price:
        return {"status": "error", "reason": "insufficient_xu",
                "message": f"Không đủ xu — cần {price} xu, ví đang có {bal} xu.",
                "need": price, "have": bal}
    return None


def _xu_charge(user: dict, price: int, reason: str, result: dict) -> dict:
    """Trừ xu khi SINH MỚI thành công. Owner / bản cache → không trừ."""
    if user.get("role") == "owner" or result.get("status") != "ok":
        return result
    fresh = (not result.get("from_cache")) and result.get("fresh_calls", 1) > 0
    if not fresh:
        result["xu_spent"] = 0
        return result
    from engine import xu_wallet
    sp = xu_wallet.spend(user["user_id"], price, reason)
    result["xu_spent"] = price if sp.get("ok") else 0
    result["xu_balance"] = sp.get("balance")
    return result


@router.post("/q4/cdk/luan-cung")
def yi_tuvi_cdk_luan_cung(req: _LuanCungRequest, request: Request) -> dict:
    """Luận giải sâu 1 cung Chiếu Đởm Kinh — trừ xu (10 xu/cung).

    Chủ hệ thống miễn phí. Đã luận cung này rồi → xem lại miễn phí (đã lưu sẵn).
    """
    from engine.tu_vi.cdk_cung_analyzer import luan_cdk_cung, BRANCHES_ORDER
    from api.auth import get_current_user

    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Phải đăng nhập để dùng tính năng này.")

    if not req.branch or req.branch not in BRANCHES_ORDER:
        raise HTTPException(
            status_code=422,
            detail=f"Cung địa chi không hợp lệ. Chỉ nhận một trong: {', '.join(BRANCHES_ORDER)}.",
        )

    person = _resolve_person_from_request(req, request)
    price = CDK_XU["cung"]
    blocked = _xu_precheck(user, price, _cdk_has_cache(person, req.branch) and not req.force)
    if blocked:
        return blocked

    result = luan_cdk_cung(person, req.branch, force=req.force)
    return _xu_charge(user, price, f"cdk_cung:{req.branch}", result)


@router.post("/q4/cdk/luan-noi-tam")
def yi_tuvi_cdk_luan_noi_tam(req: _AnalyzeRequest, request: Request) -> dict:
    """Luận NỘI TÂM tổng thể theo Chiếu Đởm Kinh (Bắc phái / 18 Phi Tinh).

    Khác luận từng cung (tập trung tình huống thực tế): đây là giọng Chiếu Đởm Kinh — trầm-sâu-từ-bi,
    soi cốt cách tâm hồn, chỗ khắc khoải và sức mạnh ngầm (đọc đồng dạng,
    không dự đoán định mệnh). Trừ 10 xu, tài khoản quản trị miễn phí, có lưu tạm.
    """
    import json as _json
    from engine.ai.don_bai import bo_muc_noi_bo
    from engine.tu_vi import cdk_noi_tam
    from engine.tu_vi.from_birth import cast_chieu_dom_from_birth
    from engine.tu_vi.cdk_cung_analyzer import _cache_path
    from api.auth import get_current_user

    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Phải đăng nhập để dùng tính năng này.")

    person = _resolve_person_from_request(req, request)
    price = CDK_XU["noi_tam"]
    # CACHE: đã luận nội tâm rồi → trả bản cũ MIỄN PHÍ (siết tiền + giữ kết quả).
    cache_p = _cache_path(person.person_key, person.user_id, "NOI_TAM")
    if not req.force and cache_p.exists():
        try:
            cached = _json.loads(cache_p.read_text(encoding="utf-8"))
            cached["luan"] = bo_muc_noi_bo(cached.get("luan") or "")
            cached["from_cache"] = True
            cached["xu_spent"] = 0
            return cached
        except Exception:
            pass
    # peek=true → CHỈ dò bản cũ (frontend tự hiện khi mở panel), KHÔNG sinh mới, KHÔNG trừ xu.
    if req.peek:
        return {"status": "not_cached"}
    blocked = _xu_precheck(user, price, False)
    if blocked:
        return blocked
    try:
        chart = cast_chieu_dom_from_birth(
            birth_datetime_local=person.birth_datetime_local,
            timezone=person.timezone, gender=person.gender)
    except Exception as exc:
        logger.warning("cdk nội tâm: lỗi lập lá số CĐK (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Không lập được lá số Chiếu Đởm Kinh, vui lòng kiểm tra lại thông tin ngày giờ sinh.",
        ) from exc

    try:
        luan = cdk_noi_tam.luan(chart)
    except Exception as e:                 # mọi máy viết đều hỏng → KHÔNG tính tiền
        logger.warning("cdk nội tâm: không viết được (%s)", type(e).__name__)
        luan = ""
    if len(luan) < 200:
        return {"status": "error", "message": "Chưa viết được bài này, anh/chị thử lại sau ít phút (không trừ xu)."}
    out = {
        "status": "ok", "luan": luan,
        "menh_branch": chart.get("menh_branch"),
        "paradigm_note": "Góc nhìn Chiếu Đởm Kinh — đọc đồng dạng nội tâm, không dự đoán định mệnh.",
    }
    if luan:                               # LƯU để lần sau mở lại không mất + không trả tiền nữa
        try:
            cache_p.parent.mkdir(parents=True, exist_ok=True)
            cache_p.write_text(_json.dumps(out, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass
    return _xu_charge(user, price, "cdk_noi_tam", out)


@router.post("/q4/cdk/eval-cach-cuc")
def yi_tuvi_cdk_eval_cach_cuc(req: _AnalyzeRequest, request: Request) -> dict:
    """Eval 6 cách cục Chiếu Đởm Kinh cho lá số cụ thể.

    Miễn phí — tính toán cố định theo công thức, không gọi mô hình ngôn ngữ.
    """
    from engine.tu_vi.cdk_cach_cuc_matcher import evaluate_cdk_cach_cuc
    from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh
    from core.chronos import calculate_chronos_state, gio_lap_la

    person = _resolve_person_from_request(req, request)
    chronos = calculate_chronos_state(person.birth_datetime_local, person.timezone)
    _d, m_str, _y = chronos.almanac.lunar_date.split("/")
    from engine.tu_vi.from_birth import nam_can_chi_am_lich, thang_an_sao
    year_parts = nam_can_chi_am_lich(int(chronos.almanac.lunar_date.split("/")[2]))  # năm ÂM LỊCH
    hour = gio_lap_la(person.birth_datetime_local, person.timezone).hour
    BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
    hour_branch = "Tý" if hour >= 23 or hour < 1 else BRANCHES[((hour + 1) // 2) % 12]
    chart = cast_chieu_dom_kinh(
        year_stem=year_parts[0], year_branch=year_parts[1],
        lunar_month=thang_an_sao(int(m_str), int(_d), chronos.almanac.lunar_is_leap_month),
        hour_branch=hour_branch, gender=person.gender,
    )
    return _sanitize_q4_public(evaluate_cdk_cach_cuc(chart, hour_branch))


@router.post("/q4/cdk/luan-luu-nien")
def yi_tuvi_cdk_luan_luu_nien(req: _AnalyzeRequest, request: Request) -> dict:
    """Luận Lưu Niên 10 năm tới — 30 xu (tài khoản quản trị miễn phí; đã luận rồi thì xem lại miễn phí)."""
    from engine.tu_vi.cdk_cung_analyzer import luan_luu_nien_10_nam
    from api.auth import get_current_user

    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Phải đăng nhập để dùng tính năng này.")

    person = _resolve_person_from_request(req, request)
    price = CDK_XU["luu_nien"]
    blocked = _xu_precheck(user, price, _cdk_has_cache(person, "LUU_NIEN_10_NAM") and not req.force)
    if blocked:
        return blocked
    result = luan_luu_nien_10_nam(person, num_years=10, force=req.force)
    return _xu_charge(user, price, "cdk_luu_nien", result)


@router.post("/q4/cdk/luan-dai-han")
def yi_tuvi_cdk_luan_dai_han(req: _AnalyzeRequest, request: Request) -> dict:
    """Luận chi tiết 8 vòng Đại Hạn CDK (80 năm) — 30 xu (tài khoản quản trị miễn phí; đã luận rồi thì xem lại miễn phí)."""
    from engine.tu_vi.cdk_cung_analyzer import luan_dai_han_8_vong
    from api.auth import get_current_user

    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Phải đăng nhập để dùng tính năng này.")

    person = _resolve_person_from_request(req, request)
    price = CDK_XU["dai_han"]
    blocked = _xu_precheck(user, price, _cdk_has_cache(person, "DAI_HAN_8_VONG") and not req.force)
    if blocked:
        return blocked
    result = luan_dai_han_8_vong(person, force=req.force)
    return _xu_charge(user, price, "cdk_dai_han", result)


@router.post("/q4/cdk/luan-toan-bo")
def yi_tuvi_cdk_luan_toan_bo(req: _AnalyzeRequest, request: Request) -> dict:
    """Luận TOÀN BỘ 12 cung CDK trong 1 phiên (2 đợt × 6 cung song song).

    Nhanh hơn 12 lượt gọi rời; tự động lưu lại từng cung để xem lại tức thì.
    Trừ 1 lần (99 xu, không nhân 12); tài khoản quản trị miễn phí; đã luận đủ 12 cung thì xem lại miễn phí.
    """
    from engine.tu_vi.cdk_cung_analyzer import luan_toan_bo_cung, BRANCHES_ORDER
    from api.auth import get_current_user

    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Phải đăng nhập để dùng tính năng này.")

    person = _resolve_person_from_request(req, request)
    price = CDK_XU["toan_bo"]
    # Đủ 12 cung đã có bản lưu (và không ép luận lại) → không sinh mới → miễn phí.
    all_cached = (not req.force) and all(_cdk_has_cache(person, b) for b in BRANCHES_ORDER)
    blocked = _xu_precheck(user, price, all_cached)
    if blocked:
        return blocked

    result = luan_toan_bo_cung(person, force=req.force)
    # fresh_calls > 0 = có sinh mới → tính tiền 1 lần; toàn bộ từ cache → miễn.
    return _xu_charge(user, price, "cdk_toan_bo", result)


@router.get("/q4/nhap-cot-tien-kinh")
def yi_tuvi_nhap_cot_tien() -> dict:
    """Nhập Cốt Tiên Kinh tổng đoán 4-chữ per 18 Phi Tinh."""
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "data/tu_vi/nhap_cot_tien_kinh_tong_doan.json"
    return _sanitize_q4_public({"status": "ok", **json.loads(p.read_text())})


@router.get("/q4/chieu-dom-kinh-cach-cuc")
def yi_tuvi_chieu_dom_cach_cuc() -> dict:
    """6 cách cục mới của Chiếu Đởm Kinh."""
    import json
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "data/tu_vi/chieu_dom_kinh_cach_cuc.json"
    return _sanitize_q4_public({"status": "ok", **json.loads(p.read_text())})

def _nguoi_doc_sau(person_key: Optional[str], request: Request, tu_hoa_phai: Optional[str] = None):
    """(tài khoản, hồ sơ đã lưu của chính tài khoản ấy). Bài viết ở nền nên phải gắn với một hồ sơ để còn quay lại tìm."""
    from api.auth import get_current_user
    user = get_current_user(request)
    if not user:
        raise HTTPException(401, "Login required")
    if not person_key or not re.fullmatch(r"[\w-]{1,120}", person_key):
        raise HTTPException(422, "Xin chọn một hồ sơ đã lưu ngày sinh")
    person = _resolve_person_from_request(_AnalyzeRequest(person_key=person_key), request)
    if not person.birth_datetime_local:
        raise HTTPException(422, "Hồ sơ này chưa có ngày giờ sinh")
    from engine.tu_vi.tu_hoa_phai import chuan_phai
    try:
        person.tu_hoa_phai = chuan_phai(tu_hoa_phai)
    except ValueError as e:
        logger.warning("tu_vi nguoi_doc_sau tu_hoa_phai loi dau vao (%s)", type(e).__name__)
        raise HTTPException(422, "Phái Tứ Hóa không hợp lệ.")
    return user, person


@router.post("/phe-menh-sau")
def yi_tuvi_phe_menh_sau(req: _AnalyzeRequest, request: Request) -> dict:
    """Bài đọc sâu 10 phần, 99 xu, xử lý nền: trả lời ngay trạng thái đang xử lý; hỏi tiếp ở /phe-menh-sau/tinh-trang.

    Tài khoản quản trị miễn phí. Đã có bài thì xem lại miễn phí. Xu chỉ trừ khi bài viết xong đủ mười phần.
    """
    from engine import xu_wallet
    from engine.tu_vi import doc_sau_nen

    user, person = _nguoi_doc_sau(req.person_key, request, req.tu_hoa_phai)
    hien = doc_sau_nen.tinh_trang(person)
    if hien["status"] == "processing" or (hien["status"] == "ok" and not req.force):
        return hien
    price = 0 if user.get("role") == "owner" else xu_wallet.XU_COST.get("deep", 99)
    blocked = _xu_precheck(user, price, False)
    if blocked:
        return blocked
    try:
        return doc_sau_nen.xep(person, gia=price, viet_lai=req.force)
    except Exception as e:
        logging.getLogger(__name__).warning("không gửi được bài đọc sâu sang hàng đợi: %s", type(e).__name__)
        raise HTTPException(503, "Máy viết bài tạm chưa sẵn sàng, chưa trừ xu. Xin thử lại sau ít phút.")


@router.get("/phe-menh-sau/tinh-trang")
def yi_tuvi_phe_menh_sau_tinh_trang(person_key: str, request: Request, tu_hoa_phai: Optional[str] = None) -> dict:
    """Bài đọc sâu của hồ sơ này đang ở đâu: ok (kèm bài) · processing · error · empty. Chỉ đọc, không trừ xu."""
    from engine.tu_vi import doc_sau_nen
    return doc_sau_nen.tinh_trang(_nguoi_doc_sau(person_key, request, tu_hoa_phai)[1])


@router.post("/safety-check")
def yi_tuvi_safety_check(req: _AnalyzeRequest, request: Request) -> dict:
    """Phát hiện các dấu hiệu cần lưu ý chăm sóc bản thân trong lá số (Quyển 1 & Quyển 3).

    Không dự đoán định mệnh — chỉ gợi mở dấu hiệu nhắc tự quan tâm và chăm sóc bản thân.
    """
    from engine.tu_vi.psychological_safety import detect_safety_patterns
    from engine.tu_vi.analyzer import TuViAnalyzer
    person = _resolve_person_from_request(req, request)
    analyzer = TuViAnalyzer(person)
    year_stem = analyzer.la_so["year_stem"]  # can năm ÂM LỊCH, đúng với lá số đã lập
    patterns = [_public_safety_pattern(p) for p in detect_safety_patterns(analyzer.la_so, year_stem)]
    return {
        "status": "ok",
        "year_stem": year_stem,
        "patterns_triggered": patterns,
        "note": "Đây là 'dấu hiệu nhắc mình quan tâm bản thân' theo nguyên tắc đọc đồng dạng, không phải dự đoán định mệnh hay nguy cơ. Cổ nhân dùng để gợi mở tự chăm sóc, không phải hù dọa.",
        "hotlines": {
            "vi": "Đường Dây Cứu Sống 1800-1567 · Tâm Lý Xanh (online)",
            "vn_psychological_emergency": "Bệnh viện Tâm thần TW · cấp cứu 115",
        },
    }


@router.post("/chart-strength")
def yi_tuvi_chart_strength(req: _AnalyzeRequest, request: Request) -> dict:
    """Tính sức mạnh tổng thể lá số dựa trên Miếu Vượng Hãm (bảng «Tử Vi Đẩu Số Tân Biên»).

    Mỗi chính tinh tại cung tương ứng có 1 mức độ sáng (miếu, vượng, đắc, bình, lạc, hãm).
    Tổng điểm phản ánh khái quát "khí thế" của lá số theo bảng độ sáng cổ.
    """
    from engine.tu_vi.mieu_vuong_ham import chart_strength
    from engine.tu_vi.analyzer import TuViAnalyzer
    person = _resolve_person_from_request(req, request)
    analyzer = TuViAnalyzer(person)
    result = chart_strength(analyzer.la_so)
    return {"status": "ok", "source": "Toàn Thư quyển 2", **result}


@router.post("/dau-quan")
def yi_tuvi_dau_quan(req: _AnalyzeRequest, request: Request) -> dict:
    """Tính Đẩu Quân (斗君) per lưu niên + 12 tháng lưu nguyệt.

    Đẩu Quân là sao theo thời gian — đi qua các cung mỗi tháng/năm, tham chiếu
    xu hướng của giai đoạn đó (Quyển 2 & Quyển 3).

    Returns Đẩu Quân năm + 12 tháng + diễn giải per palace.
    """
    from engine.tu_vi.dau_quan import (
        compute_dau_quan,
        compute_dau_quan_for_months,
        display_dau_quan_palace,
        interpret_dau_quan,
        BRANCHES,
    )
    from engine.tu_vi.analyzer import TuViAnalyzer
    from core.chronos import calculate_chronos_state, gio_lap_la

    from engine.tu_vi import from_birth

    # Validate year before expensive chart computation
    explicit_year = req.luu_nguyet_year is not None
    year = from_birth.nam_am_lich_hien_tai() if req.luu_nguyet_year is None else req.luu_nguyet_year
    if not (1850 <= year <= 2149):
        raise HTTPException(
            status_code=422,
            detail="Năm lưu nguyệt phải nằm trong khoảng 1850–2149.",
        )

    person = _resolve_person_from_request(req, request)
    analyzer = TuViAnalyzer(person)
    la_so = analyzer.la_so

    # Need lunar_month + hour_branch from birth
    chronos = calculate_chronos_state(person.birth_datetime_local, person.timezone)
    d_str, m_str, _ = chronos.almanac.lunar_date.split("/")
    lunar_month = from_birth.thang_an_sao(int(m_str), int(d_str), chronos.almanac.lunar_is_leap_month)

    hour = gio_lap_la(person.birth_datetime_local, person.timezone).hour
    hour_branch = "Tý" if hour >= 23 or hour < 1 else BRANCHES[((hour + 1) // 2) % 12]

    # Get year branch via Ganzhi
    from core.chronos import calculate_chronos_state as ccs
    year_chronos = ccs(f"{year}-06-15T12:00:00", "Asia/Ho_Chi_Minh")
    can_chi_nam = year_chronos.ganzhi.year
    year_branch = can_chi_nam.split()[1]
    year_note_vi = _build_ln12_year_note_vi(
        explicit_year=explicit_year,
        target_year=year,
        can_chi_nam=can_chi_nam,
        solar_year=from_birth._bay_gio_vn().year,
        year_param_name="luu_nguyet_year",
    )

    dq_year = compute_dau_quan(year_branch, lunar_month, hour_branch)
    dq_months = compute_dau_quan_for_months(year_branch, lunar_month, hour_branch)

    # Build palace lookup: branch_index → palace_name
    palace_at_branch = {p["branch_index"]: p["name"] for p in la_so["palaces"]}

    # Annotate each month with palace + interpretation
    for m in dq_months:
        bi = m["dau_quan_branch_index"]
        raw_palace = palace_at_branch.get(bi, "?")
        palace = display_dau_quan_palace(raw_palace)
        m["palace"] = palace
        # Default to cát interpretation — UI shows both
        interp = interpret_dau_quan(raw_palace, has_cat=True)
        m["interp_cat"] = interp["interpretation"]
        interp_h = interpret_dau_quan(raw_palace, has_cat=False)
        m["interp_hung"] = interp_h["interpretation"]
        m["source_ref"] = interp["source"]

    return {
        "status": "ok",
        "year": year,
        "year_branch": year_branch,
        "year_note_vi": year_note_vi,
        "lunar_month_birth": lunar_month,
        "hour_branch_birth": hour_branch,
        "dau_quan_year": {
            **dq_year,
            "palace": display_dau_quan_palace(palace_at_branch.get(dq_year["dau_quan_branch_index"], "?")),
        },
        "dau_quan_months": dq_months,
        "paradigm_note": "Đẩu Quân (Quyển 3) — đi qua cung X, gặp cát/hung tinh tại đó tham chiếu xu hướng của tháng/năm. Không đọc cứng — chỉ là 1 lớp trong nhiều lớp (Đại Vận, Lưu Niên, Tiểu Hạn, Đẩu Quân).",
    }


@router.post("/case-studies/match")
def yi_tuvi_case_studies_match(req: _AnalyzeRequest, request: Request) -> dict:
    """Đối chiếu lá số với các mẫu lá số lịch sử (quyển 3–4 Trần Đoàn và Khang Tiết).

    Trả về tối đa 3 nhân vật lịch sử có nét tương đồng về bố cục sao.
    Chỉ đọc đồng dạng tham khảo, không phán định số phận.
    """
    from engine.tu_vi.case_matcher import match_cases
    person = _resolve_person_from_request(req, request)
    from engine.tu_vi.analyzer import TuViAnalyzer
    analyzer = TuViAnalyzer(person)
    la_so = analyzer.la_so
    result = match_cases(la_so, top_n=3)
    return {"status": "ok", **result}


@router.get("/dinh-ly-goc")
def tu_vi_dinh_ly_goc() -> dict[str, object]:
    """Lô 6 Định Lý Gốc Trung Đạo theo Khuôn 5 Tầng (`decisions/0052`).

    Dữ liệu tĩnh thuần tiếng Việt đời thường cho ngăn mở rộng 'Vì sao?', không gọi AI, không chứa dữ liệu cá nhân.
    """
    from engine.tinh_hoa.dinh_ly_goc import KHUON_5_TANG, doc_dinh_ly_goc

    return {
        "status": "ok",
        "khuon_5_tang": list(KHUON_5_TANG),
        "dinh_ly": doc_dinh_ly_goc(),
    }


class _BirthGeoRequest(_AnalyzeRequest):
    """Yêu cầu phân tích Tử Vi theo ngày sinh kèm kinh độ/tỉnh thành tùy chọn để đồng bộ Giờ Mặt Trời thật."""

    birth_longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0, allow_inf_nan=False)
    birth_province: Optional[str] = Field(default=None, max_length=64)

    @field_validator("birth_longitude", mode="before")
    @classmethod
    def _reject_bool_lon(cls, value: object) -> object:
        if value is None:
            return None
        if isinstance(value, bool):
            raise ValueError("Kinh độ sinh không nhận giá trị boolean.")
        return value


@router.post("/cap-truc")
def tu_vi_cap_truc(req: _BirthGeoRequest, request: Request) -> dict[str, object]:
    """Tổng hợp chân dung thống nhất qua 4 cặp trục đời thường + hình tượng hiện đại 2027 (`decisions/0053`, `0054`).

    Thuần tính toán tất định, không gọi AI, không lưu dữ liệu cá nhân.
    """
    from engine.tinh_hoa.cap_truc import tong_hop_cap_truc
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    from engine.tu_vi.holistic_verifier import align_solar_clock_for_birth
    from engine.tu_vi.tu_hoa_phai import chuan_phai

    person = _resolve_person_from_request(req, request)
    try:
        phai = chuan_phai(req.tu_hoa_phai)
    except ValueError as e:
        logger.warning("tu_vi cap_truc tu_hoa_phai loi dau vao (%s)", type(e).__name__)
        raise HTTPException(422, "Phái Tứ Hóa không hợp lệ.")
    prov = (req.birth_province or "").strip() or None
    tz = person.timezone or "Asia/Ho_Chi_Minh"
    try:
        dt_local_iso, _, _, _ = align_solar_clock_for_birth(
            person.birth_datetime_local,
            tz,
            birth_province=prov,
        )
        la_so = cast_la_so_from_birth(
            birth_datetime_local=dt_local_iso,
            timezone=tz,
            gender=person.gender,
            birth_longitude=req.birth_longitude,
            birth_province=prov,
            tu_hoa_phai=phai,
        )
    except ValueError as e:
        logger.warning("tu_vi cap_truc loi dau vao (%s)", type(e).__name__)
        raise HTTPException(422, "Ngày giờ sinh, múi giờ hoặc kinh độ sinh không hợp lệ.")
    return tong_hop_cap_truc(la_so)


@router.post("/holistic-verify")
def tu_vi_holistic_verify(req: _BirthGeoRequest, request: Request) -> dict[str, object]:
    """Kiểm chứng toàn cục lá số Tử Vi bằng quy tắc tất định, không suy diễn rời từng sao và không lưu dữ liệu cá nhân."""
    from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth
    from engine.tu_vi.tu_hoa_phai import chuan_phai

    person = _resolve_person_from_request(req, request)
    try:
        phai = chuan_phai(req.tu_hoa_phai)
    except ValueError as e:
        logger.warning("tu_vi holistic_verify tu_hoa_phai loi dau vao (%s)", type(e).__name__)
        raise HTTPException(422, "Phái Tứ Hóa không hợp lệ.")
    try:
        return verify_holistic_tu_vi_from_birth(
            birth_datetime_local=person.birth_datetime_local,
            gender=person.gender,
            timezone=person.timezone or "Asia/Ho_Chi_Minh",
            birth_longitude=req.birth_longitude,
            birth_province=(req.birth_province or "").strip() or None,
            tu_hoa_phai=phai,
        )
    except ValueError as e:
        logger.warning("tu_vi holistic_verify loi dau vao (%s)", type(e).__name__)
        raise HTTPException(422, "Ngày giờ sinh, múi giờ hoặc kinh độ sinh không hợp lệ.")
