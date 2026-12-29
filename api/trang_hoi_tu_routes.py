# -*- coding: utf-8 -*-
"""API router độc lập — Trang Hội Tụ 12 Môn × 3 Trục & Dấu Ấn Ứng Nghiệm.

Không sửa `api/main.py` trong nhánh này; để tích hợp chỉ cần `app.include_router(router)`.
- `POST /api/cross-paradigm/trang-hoi-tu`: 0-LLM, `< 450ms`, đọc theo `optional_caller` (guest xem được,
  chỉ user đã đăng nhập mới tự nạp `ung_nghiem_saved` từ `convergence_journal` của chính mình).
- `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem`: bắt buộc `require_caller` (`401` nếu ẩn danh,
  `403` nếu `guest`), lưu `dung | dang_theo_doi | chua_khop` vào bảng riêng tư `convergence_journal`
  của chính `caller['user_id']` (không tin `user_id` từ body).
- `GET /api/cross-paradigm/trang-hoi-tu/ung-nghiem`: đọc lại dấu ấn đã lưu của chính caller.
"""
from __future__ import annotations

import hashlib
import logging
import threading
import weakref
from datetime import datetime, timezone as _dt_tz
from typing import Any, Literal, Optional
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import Column, Float, MetaData, String, Table, Text, desc, insert, select

from api.service_auth import optional_caller, rate_limit_caller, require_caller

logger = logging.getLogger(__name__)
_ensured_lock = threading.Lock()
_ensured_engines: weakref.WeakSet = weakref.WeakSet()

router = APIRouter(prefix="/api/cross-paradigm", tags=["trang-hoi-tu"])

_VALID_GENDERS: frozenset[str] = frozenset({"nam", "nữ", "nu", "male", "female", "m", "f"})
_VALID_DOMAINS: frozenset[str] = frozenset({
    "tong_quan",
    "su_nghiep",
    "tai_chinh",
    "tinh_cam_gia_dao",
    "suc_khoe",
    "thoi_diem_phuong_vi",
})

_journal_meta = MetaData()
convergence_journal = Table(
    "convergence_journal",
    _journal_meta,
    Column("id", String(64), primary_key=True),
    Column("user_id", String(128), nullable=False, index=True),
    Column("person_key", String(128), nullable=False, default=""),
    Column("outcome", String(32), nullable=False),
    Column("domain", String(48), nullable=False),
    Column("zi_convention", String(16), nullable=False, default="auto"),
    Column("query_topic_hash", String(32), nullable=False, default=""),
    Column("concordance_pct", Float, nullable=True),
    Column("snapshot_digest", String(64), nullable=False, default=""),
    Column("note", Text, nullable=False, default=""),
    Column("created_at_utc", String(40), nullable=False),
)


def _ensure_journal_table() -> None:
    """Chạy `create_all` đúng 1 lần trên mỗi engine (prod Postgres nên khai báo DDL + RLS trong `db/postgres/schema.sql`)."""
    from engine.db import get_engine

    eng = get_engine()
    if eng in _ensured_engines:
        return
    with _ensured_lock:
        if eng not in _ensured_engines:
            _journal_meta.create_all(eng)
            _ensured_engines.add(eng)


def _validate_tz(tz_name: str) -> ZoneInfo:
    from core import doi_gio

    if not isinstance(tz_name, str) or not tz_name.strip():
        raise HTTPException(status_code=422, detail="Múi giờ không được để trống.")
    try:
        return ZoneInfo(doi_gio.mui_hien_tai(tz_name.strip()))
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail=f"Múi giờ không hợp lệ: {tz_name!r}") from exc


def _validate_gender(gender: str) -> str:
    norm = str(gender or "").strip().lower()
    if norm not in _VALID_GENDERS:
        raise HTTPException(status_code=422, detail=f"Giới tính không hợp lệ: {gender!r}")
    return norm


def _is_guest_uid(uid: str) -> bool:
    low = uid.lower()
    return (
        not low
        or low == "guest"
        or low.startswith(("guest_", "guest:", "guest-", "ip:", "anon"))
    )


def _reject_guest(caller: dict) -> str:
    uid = str(caller.get("user_id") or "").strip()
    if (
        caller.get("source") in ("anon", "guest")
        or str(caller.get("role") or "").lower() == "guest"
        or _is_guest_uid(uid)
    ):
        raise HTTPException(
            status_code=403,
            detail="Tài khoản khách (guest) không được lưu Dấu Ấn Ứng Nghiệm. Vui lòng đăng nhập.",
        )
    return uid


def _list_saved(uid: str, limit: int = 20, person_key: str = "") -> list[dict[str, Any]]:
    from engine.db import session_scope

    _ensure_journal_table()
    cap = max(1, min(int(limit), 100))
    pk = (person_key or "").strip()
    with session_scope(uid=uid) as conn:
        stmt = select(convergence_journal).where(convergence_journal.c.user_id == uid)
        if pk:
            stmt = stmt.where(convergence_journal.c.person_key == pk)
        rows = conn.execute(
            stmt.order_by(desc(convergence_journal.c.created_at_utc)).limit(cap)
        ).mappings().all()
    return [dict(r) for r in rows]


class TrangHoiTuRequest(BaseModel):
    birth_datetime_local: str = Field(..., min_length=10, max_length=32)
    gender: str = "nam"
    timezone: str = "Asia/Ho_Chi_Minh"
    person_key: str = Field(default="", max_length=128)
    birth_longitude: Optional[float] = Field(default=None, ge=-180.0, le=180.0)
    birth_province: Optional[str] = Field(default=None, max_length=80)
    birth_mien: Optional[str] = Field(default=None, max_length=32)
    display_name: str = Field(default="", max_length=120)
    zi_convention: Literal["auto", "early", "late"] = "auto"
    query_topic: Optional[str] = Field(default=None, max_length=300)
    as_of_datetime_local: Optional[str] = Field(default=None, max_length=40)
    facing_deg: Optional[float] = Field(default=None, ge=0.0, lt=360.0)
    nhan_tuong_profile: Optional[dict[str, Any]] = None
    case_label: str = Field(default="ho_so_tham_chieu", max_length=80)


class UngNghiemRequest(BaseModel):
    outcome: Literal["dung", "dang_theo_doi", "chua_khop"]
    domain: str = Field(default="tong_quan", max_length=48)
    person_key: str = Field(default="", max_length=128)
    zi_convention: Literal["auto", "early", "late"] = "auto"
    query_topic: str = Field(default="", max_length=300)
    concordance_pct: Optional[float] = Field(default=None, ge=0.0, le=100.0)
    snapshot_digest: str = Field(default="", max_length=64)
    note: str = Field(default="", max_length=500)


@router.post("/trang-hoi-tu")
def post_trang_hoi_tu(
    req: TrangHoiTuRequest,
    caller: dict = Depends(optional_caller),
) -> dict[str, Any]:
    """Dựng Trang Hội Tụ 12 Môn × 3 Trục (schema `v2.0.0`, 0-LLM, Zero-PII)."""
    rate_limit_caller(caller, bucket="trang-hoi-tu", limit=60, window_sec=60)
    _validate_tz(req.timezone)
    gender_norm = _validate_gender(req.gender)

    saved: list[dict[str, Any]] = []
    if caller.get("source") in ("session", "service") and str(caller.get("role") or "").lower() != "guest":
        uid = str(caller.get("user_id") or "").strip()
        if not _is_guest_uid(uid):
            try:
                saved = _list_saved(uid, limit=20, person_key=req.person_key)
            except Exception as exc:
                logger.warning("Không nạp được Dấu Ấn Ứng Nghiệm cho caller=%s: %s", uid, exc)
                saved = []

    from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu

    try:
        return build_trang_hoi_tu(
            birth_datetime_local=req.birth_datetime_local,
            gender=gender_norm,
            timezone=req.timezone,
            birth_longitude=req.birth_longitude,
            birth_province=req.birth_province,
            birth_mien=req.birth_mien,
            display_name=req.display_name,
            zi_convention=req.zi_convention,
            query_topic=req.query_topic,
            as_of_datetime_local=req.as_of_datetime_local,
            facing_deg=req.facing_deg,
            nhan_tuong_profile=req.nhan_tuong_profile,
            ung_nghiem_saved=saved,
            case_label=req.case_label,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/trang-hoi-tu/ung-nghiem")
def post_trang_hoi_tu_ung_nghiem(
    req: UngNghiemRequest,
    caller: dict = Depends(require_caller),
) -> dict[str, Any]:
    """Lưu Dấu Ấn Ứng Nghiệm (`dung | dang_theo_doi | chua_khop`) riêng tư theo caller."""
    uid = _reject_guest(caller)
    rate_limit_caller(caller, bucket="trang-hoi-tu-ung-nghiem", limit=30, window_sec=60)
    if req.domain not in _VALID_DOMAINS:
        raise HTTPException(
            status_code=422,
            detail=f"domain không hợp lệ: {req.domain!r} (cho phép: {sorted(_VALID_DOMAINS)})",
        )

    from engine.db import session_scope

    _ensure_journal_table()
    rec_id = f"uj_{uuid4().hex}"
    now_utc = datetime.now(_dt_tz.utc).isoformat(timespec="seconds")
    topic_hash = (
        hashlib.sha256(req.query_topic.strip().encode("utf-8")).hexdigest()[:16]
        if req.query_topic.strip()
        else ""
    )
    row = {
        "id": rec_id,
        "user_id": uid,
        "person_key": req.person_key.strip(),
        "outcome": req.outcome,
        "domain": req.domain,
        "zi_convention": req.zi_convention,
        "query_topic_hash": topic_hash,
        "concordance_pct": req.concordance_pct,
        "snapshot_digest": req.snapshot_digest.strip(),
        "note": req.note.strip(),
        "created_at_utc": now_utc,
    }
    with session_scope(uid=uid) as conn:
        conn.execute(insert(convergence_journal).values(**row))
    return {"status": "ok", "saved": row}


@router.get("/trang-hoi-tu/ung-nghiem")
def get_trang_hoi_tu_ung_nghiem(
    limit: int = Query(default=20, ge=1, le=100),
    person_key: str = Query(default="", max_length=128),
    caller: dict = Depends(require_caller),
) -> dict[str, Any]:
    """Liệt kê Dấu Ấn Ứng Nghiệm riêng tư của chính caller."""
    uid = _reject_guest(caller)
    return {"status": "ok", "items": _list_saved(uid, limit=limit, person_key=person_key)}


__all__ = ["convergence_journal", "router"]
