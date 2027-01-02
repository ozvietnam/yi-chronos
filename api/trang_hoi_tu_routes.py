# -*- coding: utf-8 -*-
"""API router — Trang Hội Tụ 12 Môn × 3 Trục & Dấu Ấn Ứng Nghiệm.

- Cầu dao bắt buộc (lệnh CEO 30/12): khóa bởi biến môi trường `YI_TRANG_HOI_TU_API_ENABLED`
  (mặc định **TẮT** / trả `503` cho tới khi lô chạy trước & phản biện 4 lớp đạt 100% user đã đăng ký).
- `POST /api/cross-paradigm/trang-hoi-tu`: thuần tất định, không dùng mô hình ngôn ngữ, ưu tiên trả ngay bản đã lưu sẵn trong
  `user_publications` (`< 15ms`) cho user đã đăng nhập khi hồ sơ không đổi và đạt `4L_PASS`.
- `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem`: bắt buộc `require_caller` (`401` nếu ẩn danh,
  `403` nếu `guest`), lưu `dung | dang_theo_doi | chua_khop` vào bảng riêng tư `convergence_journal`
  của chính `caller['user_id']` (không tin `user_id` từ body).
- `GET /api/cross-paradigm/trang-hoi-tu/ung-nghiem`: đọc lại dấu ấn đã lưu của chính caller.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import sqlite3
import threading
import time
import weakref
from datetime import datetime, timezone as _dt_tz
from pathlib import Path
from typing import Any, Literal, Optional
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy import Column, Float, MetaData, String, Table, Text, desc, insert, select

from api.service_auth import optional_caller, rate_limit_caller, require_caller
from engine.cross_paradigm.nhan_tuong_6d import NhanTuong6dPayload
from engine.cross_paradigm.plain_tiers import (
    _PROMPT_LEAK_RES,  # noqa: F401
    _attach_plain_tiers,
    _format_date_vi,  # noqa: F401
    _sanitize_citation_text,  # noqa: F401
    _sanitize_mapping_strings,  # noqa: F401
    _strip_jargon_pct_and_terms,  # noqa: F401
)

logger = logging.getLogger(__name__)
_ensured_lock = threading.Lock()
_ensured_engines: weakref.WeakSet = weakref.WeakSet()

def _require_api_enabled() -> None:
    if not _is_api_enabled():
        raise HTTPException(status_code=503, detail=_GATE_OFF_DETAIL)


router = APIRouter(
    prefix="/api/cross-paradigm",
    tags=["trang-hoi-tu"],
    dependencies=[Depends(_require_api_enabled)],
)

_VALID_GENDERS: frozenset[str] = frozenset({"nam", "nữ", "nu", "male", "female", "m", "f"})
_VALID_DOMAINS: frozenset[str] = frozenset({
    "tong_quan",
    "su_nghiep",
    "tai_chinh",
    "tinh_cam_gia_dao",
    "suc_khoe",
    "thoi_diem_phuong_vi",
})
_PRECOMPUTED_PUB_TYPE = "trang_hoi_tu_v2"
_SAFE_PK_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_TRUTHY_FLAGS: frozenset[str] = frozenset({"1", "true", "yes", "on"})
_GATE_OFF_DETAIL = (
    "Trang Hội Tụ 12 môn đang hoàn tất đợt kiểm định phản biện trước khi mở chính thức. "
    "Bạn vẫn có thể xem từng môn ở menu Trường phái."
)


def _is_api_enabled() -> bool:
    return os.environ.get("YI_TRANG_HOI_TU_API_ENABLED", "0").strip().lower() in _TRUTHY_FLAGS


def _try_read_precomputed_cache(
    *,
    uid: str,
    req: "TrangHoiTuRequest",
    gender_norm: str,
    tz_info: ZoneInfo,
) -> Optional[dict[str, Any]]:
    """Trả ngay bản đã lưu sẵn đạt `4L_PASS` (<15ms) nếu đúng chủ sở hữu và khớp `input_digest` thống nhất."""
    if not (uid.isascii() and uid.isdigit()):
        return None
    if (
        (req.query_topic or "").strip()
        or req.facing_deg is not None
        or req.nhan_tuong_profile
        or req.nhan_tuong_6d is not None
    ):
        return None
    raw_birth = req.birth_datetime_local.strip().replace(" ", "T")
    if raw_birth.endswith("Z") or ("+" in raw_birth[10:]) or ("-" in raw_birth[10:]):
        return None
    pk = (req.person_key or "").strip()
    if not _SAFE_PK_RE.fullmatch(pk) or ".." in pk:
        return None

    from core.chronos import _default_early_zi
    from engine import publications as pub_mod
    from engine.cross_paradigm.trang_hoi_tu import compute_cache_input_digest

    db_path = Path(pub_mod.AUTH_DB)
    pub_root = Path(pub_mod.PUB_ROOT)
    if not db_path.exists() or not pub_root.exists():
        return None

    uid_int = int(uid)
    zi_conv = req.zi_convention
    resolved_zi = ("early" if _default_early_zi() else "late") if zi_conv == "auto" else zi_conv
    as_of_raw = (req.as_of_datetime_local or "").strip()
    if as_of_raw:
        as_of_norm = as_of_raw.replace(" ", "T")
        if as_of_norm.endswith("Z") or ("+" in as_of_norm[10:]) or ("-" in as_of_norm[10:]):
            try:
                as_of_date = datetime.fromisoformat(as_of_norm.replace("Z", "+00:00")).astimezone(tz_info).date().isoformat()
            except ValueError:
                as_of_date = as_of_norm[:10]
        else:
            as_of_date = as_of_norm[:10]
    else:
        as_of_date = datetime.now(tz_info).date().isoformat()
    expected_digest = compute_cache_input_digest(
        user_id=uid_int,
        person_key=pk,
        birth_datetime_local=req.birth_datetime_local,
        timezone=req.timezone,
        birth_province=req.birth_province,
        birth_mien=req.birth_mien,
        birth_longitude=req.birth_longitude,
        gender=gender_norm,
        zi_convention=zi_conv,
        resolved_zi=resolved_zi,
        as_of_date=as_of_date,
    )

    try:
        con = sqlite3.connect(f"{db_path.resolve().as_uri()}?mode=ro", uri=True)
        try:
            row = con.execute(
                "SELECT user_id, notes FROM user_publications "
                "WHERE user_id=? AND person_key=? AND pub_type=? AND status='active'",
                (uid_int, pk, _PRECOMPUTED_PUB_TYPE),
            ).fetchone()
        finally:
            con.close()
        if not row or isinstance(row[0], bool) or int(row[0]) != uid_int or row[1] != "4L_PASS":
            return None
        pub_root_resolved = pub_root.resolve()
        target_dir = (pub_root_resolved / f"u{uid_int}" / pk / _PRECOMPUTED_PUB_TYPE).resolve()
        if not target_dir.is_relative_to(pub_root_resolved):
            return None
        meta_path = (target_dir / "meta.json").resolve()
        data_path = (target_dir / "data.json").resolve()
        if not meta_path.is_relative_to(target_dir) or not data_path.is_relative_to(target_dir):
            return None
        if not meta_path.is_file() or not data_path.is_file():
            return None
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        raw_meta_uid = meta.get("user_id")
        if (
            isinstance(raw_meta_uid, bool)
            or not isinstance(raw_meta_uid, (int, str))
            or int(raw_meta_uid) != uid_int
            or meta.get("person_key") != pk
            or meta.get("engine_used") != _PRECOMPUTED_PUB_TYPE
            or meta.get("critique_verdict") != "4L_PASS"
            or meta.get("input_digest") != expected_digest
        ):
            return None
        cached = json.loads(data_path.read_text(encoding="utf-8"))
        if not isinstance(cached, dict) or cached.get("schema_version") != "2.0.0":
            return None
        return cached
    except Exception as exc:
        logger.warning("Bỏ qua cache Trang Hội Tụ cho caller=%s: %s", uid, type(exc).__name__)
        return None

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
    import unicodedata
    norm = unicodedata.normalize("NFC", str(gender or "")).strip().lower()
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
    nhan_tuong_6d: Optional[NhanTuong6dPayload] = None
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
    """Dựng Trang Hội Tụ 12 Môn × 3 Trục (schema `v2.0.0`, thuần tất định, không dùng mô hình ngôn ngữ, không lưu định danh cá nhân)."""
    t0 = time.perf_counter()
    _require_api_enabled()
    rate_limit_caller(caller, bucket="trang-hoi-tu", limit=60, window_sec=60)
    tz_info = _validate_tz(req.timezone)
    gender_norm = _validate_gender(req.gender)

    saved: list[dict[str, Any]] = []
    authed_uid = ""
    if caller.get("source") in ("session", "service") and str(caller.get("role") or "").lower() != "guest":
        uid = str(caller.get("user_id") or "").strip()
        if not _is_guest_uid(uid):
            authed_uid = uid
            try:
                saved = _list_saved(uid, limit=20, person_key=req.person_key)
            except Exception as exc:
                logger.warning("Không nạp được Dấu Ấn Ứng Nghiệm cho caller=%s: %s", uid, type(exc).__name__)
                saved = []

    if authed_uid:
        cached = _try_read_precomputed_cache(
            uid=authed_uid,
            req=req,
            gender_norm=gender_norm,
            tz_info=tz_info,
        )
        if cached is not None:
            cached["ung_nghiem_saved"] = saved
            cached["from_precomputed_cache"] = True
            cached["latency_ms"] = round((time.perf_counter() - t0) * 1000.0, 2)
            return _attach_plain_tiers(cached)

    from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu

    try:
        out = build_trang_hoi_tu(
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
            nhan_tuong_6d=req.nhan_tuong_6d,
            ung_nghiem_saved=saved,
            case_label=req.case_label,
        )
        out["from_precomputed_cache"] = False
        return _attach_plain_tiers(out)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/trang-hoi-tu/ung-nghiem")
def post_trang_hoi_tu_ung_nghiem(
    req: UngNghiemRequest,
    caller: dict = Depends(require_caller),
) -> dict[str, Any]:
    """Lưu Dấu Ấn Ứng Nghiệm (`dung | dang_theo_doi | chua_khop`) riêng tư theo caller."""
    _require_api_enabled()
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
    _require_api_enabled()
    uid = _reject_guest(caller)
    return {"status": "ok", "items": _list_saved(uid, limit=limit, person_key=person_key)}


__all__ = ["_is_api_enabled", "convergence_journal", "router"]
