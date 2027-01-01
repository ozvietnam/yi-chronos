# -*- coding: utf-8 -*-
"""API router — Trang Hội Tụ 12 Môn × 3 Trục & Dấu Ấn Ứng Nghiệm.

- Cầu dao bắt buộc (lệnh CEO 30/12): khóa bởi biến môi trường `YI_TRANG_HOI_TU_API_ENABLED`
  (mặc định **TẮT** / trả `503` cho tới khi lô chạy trước & phản biện 4 lớp đạt 100% user đã đăng ký).
- `POST /api/cross-paradigm/trang-hoi-tu`: 0-LLM, ưu tiên trả ngay bản đã lưu sẵn trong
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
import math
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
    if (req.query_topic or "").strip() or req.facing_deg is not None or req.nhan_tuong_profile:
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


_PROMPT_LEAK_RES: tuple[tuple[re.Pattern[str], str], ...] = (
    # Giữ ngữ cảnh ngoặc sách cổ sạch, không để lại ", xác suất tham chiếu )" — neo (?<!\s) tránh ReDoS O(n^2)
    (re.compile(r",\s*xác suất tham chiếu\s+ADR-\d{4}\b", re.IGNORECASE), ""),
    (re.compile(r"(?<!\s)[ \t]*+—[ \t]*+đa thanh theo[ \t]++ADR-\d{4}\.?", re.IGNORECASE), " (đa góc nhìn tham chiếu)."),
    (re.compile(r"(?<!\s)[ \t]*+\([ \t]*+ADR-\d{4}[ \t]*+\)", re.IGNORECASE), ""),
    (re.compile(r"\bADR-\d{4}\s*:?[ \t]*+", re.IGNORECASE), ""),
    # Câu nhắc nội bộ Bát Tự (không cắt cụt chữ "và")
    (re.compile(r"Khi chạm biên cực vượng\s*\([^)]*\),\s*nêu song song hai nhà và\s*KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*", re.IGNORECASE), "Khi chạm biên cực vượng, nên đọc song song hai góc nhìn tham chiếu."),
    (re.compile(r";\s*giữ nguyên hành điều tiết(?: đã tính)? của máy chủ[^.;]*[.;]?\s*", re.IGNORECASE), "; giữ nguyên cách tính nền và đối chiếu thêm."),
    (re.compile(r"Giữ nguyên hành điều tiết(?: đã tính)? của máy chủ và đọc song song", re.IGNORECASE), "Giữ nguyên cách tính nền và đọc song song"),
    (re.compile(r"\(\s*máy chủ giữ nguyên\s*\)", re.IGNORECASE), "(giữ theo cách tính nền)"),
    (re.compile(r"Khi chạm biên ngoại lệ,\s*KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    (re.compile(r"(?:trong mọi trường hợp\s*)?KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    # Câu nhắc nội bộ Tử Vi / Thiết Bản / Hà Lạc / múi giờ
    (re.compile(r"bắt buộc ép chuẩn múi giờ lịch sử(?:\s*UTC\+8)?\s*và\s*(?:hiện cảnh báo|gắn nhãn)[^.;]*", re.IGNORECASE), "cần đối chiếu múi giờ lịch sử (UTC+8 trước 1975 tại miền Nam) và thận trọng trước sai số giờ sinh"),
    (re.compile(r"Khi can năm là Mậu, Canh hoặc Nhâm,\s*bắt buộc gắn rõ tên bảng phái đang tra trong 5 bảng[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    (re.compile(r"bắt buộc gắn rõ tên bảng phái đang tra trong 5 bảng[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    (re.compile(r"Khi câu dự thảo chứa từ ngữ tuyệt đối hóa[^.;]*[.;]?", re.IGNORECASE), "Nội dung luôn trình bày dưới dạng xác suất tham khảo kèm bước tự chủ cụ thể."),
    (re.compile(r"dừng khẳng định và yêu cầu dò sâu ±khắc;\s*tuyệt đối không bịa số điều văn\.?", re.IGNORECASE), "cần dừng khẳng định và rà soát lại độ lệch giờ sinh."),
    (re.compile(r"tuyệt đối KHÔNG bịa số điều văn[^.;]*[.;]?\s*", re.IGNORECASE), ""),
    (re.compile(r"bắt buộc giữ trạng thái thiếu giờ và điểm trung tính 50/100", re.IGNORECASE), "cần giữ trạng thái thiếu giờ và mức trung tính để tránh suy đoán"),
    (re.compile(r"hãy mở song song quy ước tháng trước và tháng sau", re.IGNORECASE), "nên đối chiếu song song quy ước tháng trước và tháng sau"),
    (re.compile(r"bắt buộc trình bày song phương án", re.IGNORECASE), "cần đối chiếu song phương án"),
    (re.compile(r"bắt buộc giữ can năm âm cũ", re.IGNORECASE), "cần giữ can năm âm cũ"),
    (re.compile(r"hãy hiển thị cụm Cổ Hán", re.IGNORECASE), "nên tách bạch cụm Cổ Hán"),
    (re.compile(r"hãy nhắc ngay rằng", re.IGNORECASE), "cần nhớ rằng"),
    (re.compile(r"hãy xác định cung Lưu Niên theo đúng địa chi năm mới và\s*", re.IGNORECASE), "với mỗi năm âm lịch, "),
    (re.compile(r"\bmáy chủ\b", re.IGNORECASE), "hệ thống"),
    (re.compile(r"[ \t]{2,}"), " "),
)


def _format_date_vi(iso_date: str) -> str:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(iso_date or "").strip())
    return f"{m.group(3)}/{m.group(2)}/{m.group(1)}" if m else str(iso_date or "").strip()


def _sanitize_citation_text(text: str) -> str:
    s = str(text or "")
    for rx, repl in _PROMPT_LEAK_RES:
        s = rx.sub(repl, s)
    s = re.sub(r"\(\s*\)", "", s)
    s = re.sub(r",[ \t]*\)", ")", s)
    s = re.sub(r"[ \t]+([.,;:])", r"\1", s)
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = re.sub(r"[—-]\s*$", "", s)
    return s.strip(" .;,—-")


def _strip_jargon_pct_and_terms(text: str) -> str:
    """Loại bỏ từ khóa kỹ thuật / % thập phân khỏi dòng tóm tắt mặt tiền Tầng 1."""
    s = _sanitize_citation_text(text)
    s = re.sub(r"\b\d+(?:[.,]\d+)?%", "", s)
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip(" ·,;-")


def _sanitize_mapping_strings(obj: Any, keys: tuple[str, ...]) -> Any:
    if not isinstance(obj, dict):
        return obj
    out = dict(obj)
    for k in keys:
        if isinstance(out.get(k), str):
            out[k] = _sanitize_citation_text(out[k])
    return out


def _attach_plain_tiers(out: dict[str, Any]) -> dict[str, Any]:
    """Gắn Tầng 1 (100% tiếng Việt đời thường, 0 Hán Việt nghề, 0 câu lệnh hệ thống) và lọc Tầng 2/3."""
    if not isinstance(out, dict):
        return out
    result = dict(out)
    overview = _sanitize_mapping_strings(
        result.get("overview") if isinstance(result.get("overview"), dict) else {},
        ("dominant_tempo_vi", "concordance_tie_note_vi", "nhan_tuong_note_vi"),
    )
    if isinstance(overview.get("nhan_tuong_doi_chieu_15s"), dict):
        overview["nhan_tuong_doi_chieu_15s"] = _sanitize_mapping_strings(
            overview["nhan_tuong_doi_chieu_15s"],
            ("tieu_de_15s", "nhan_trang_thai_vi", "hat_giong_luc_sinh_vi", "mot_cau_doi_chieu_15s", "mot_viec_hom_nay_vi"),
        )
    result["overview"] = overview

    for top_key in ("adr0042_note", "paradigm_guard"):
        if isinstance(result.get(top_key), str):
            result[top_key] = _sanitize_citation_text(result[top_key])

    if isinstance(result.get("active_convention"), dict):
        result["active_convention"] = _sanitize_mapping_strings(result["active_convention"], ("note_vi",))

    if isinstance(result.get("divergences"), list):
        result["divergences"] = [
            _sanitize_mapping_strings(it, ("chu_de", "goc_nhin_a", "goc_nhin_b", "ly_do", "cach_dung"))
            for it in result["divergences"]
        ]

    if isinstance(result.get("actions"), list):
        result["actions"] = [
            _sanitize_mapping_strings(it, ("can_cu_phai", "viec_nen_lam", "viec_nen_tranh"))
            for it in result["actions"]
        ]

    tempo_raw = str(overview.get("dominant_tempo_vi") or "").lower()
    if "tiết giảm" in tempo_raw:
        tempo_mode = "tiet_giam"
        headline = "Thời điểm này hợp làm gọn việc chính và giữ sức bền."
        tempo_plain = "Ưu tiên hoàn tất 1–2 việc quan trọng nhất, giảm bớt cam kết dàn trải để không bị quá tải."
        tension_plain = "Dễ ôm dồn nhiều việc cùng lúc hoặc tự tạo áp lực phải chốt nhanh khi thông tin chưa đủ."
        action_now = "Chọn đúng một việc ưu tiên trong tuần, cắt bớt hai đầu việc chưa cấp thiết và giữ giờ nghỉ đều."
    elif "bồi dưỡng" in tempo_raw:
        tempo_mode = "boi_duong"
        headline = "Thời điểm này hợp bồi dưỡng nền tảng và giảm tải."
        tempo_plain = "Ưu tiên nghỉ ngơi đủ, củng cố sức khỏe và rèn lại các việc căn bản trước khi nhận thêm trách nhiệm mới."
        tension_plain = "Dễ mệt mỏi âm ỉ vì cố gánh thêm việc khi năng lượng dự trữ chưa kịp hồi phục."
        action_now = "Sắp xếp lại lịch ngủ nghỉ sớm hơn, tạm hoãn một việc chưa gấp và dành thời gian hồi sức thật sự."
    else:
        tempo_mode = "can_bang"
        headline = "Thời điểm này hợp giữ nhịp ổn định và củng cố nền tảng."
        tempo_plain = "Không cần đổi hướng gấp; tập trung làm đều đặn những việc đã có kết quả và rà lại kẽ hở."
        tension_plain = "Dễ phân tâm trước nhiều luồng ý kiến trái chiều hoặc chờ đợi quá lâu trước khi bắt tay làm."
        action_now = "Rà soát lại lịch tuần, chốt một mốc kiểm tra rõ ràng và giữ thói quen làm việc sâu mỗi ngày."

    if overview.get("concordance_tied") is True:
        tension_plain = f"{tension_plain} Các góc nhìn hiện có sự khác biệt nhẹ nên rất cần tự đối chiếu với thực tế."

    # ── decisions/0054: Hình ảnh dễ liên tưởng (cặp Thiên nhiên + Đời sống hiện đại 2027) ──
    school_details_raw = result.get("school_details") if isinstance(result.get("school_details"), dict) else {}
    bt_raw = school_details_raw.get("bat_tu") if isinstance(school_details_raw.get("bat_tu"), dict) else {}
    tv_raw = school_details_raw.get("tu_vi") if isinstance(school_details_raw.get("tu_vi"), dict) else {}
    hl_raw = school_details_raw.get("ha_lac") if isinstance(school_details_raw.get("ha_lac"), dict) else {}
    km_raw = school_details_raw.get("ky_mon") if isinstance(school_details_raw.get("ky_mon"), dict) else {}

    if bt_raw.get("adr0042_extreme") is True:
        imagery_nature = "dòng sông lớn đầy nước chảy giữa hai vách núi"
        imagery_modern = "trạm thủy điện cao áp chạy gần mức tối đa"
        imagery_vi = (
            "Giống một dòng sông lớn giữa hai vách núi — tựa trạm thủy điện cao áp chạy gần công suất tối đa: "
            "rất khỏe để tạo lực đẩy, nhưng cần mở van xả bớt việc phụ để giữ bờ vững và máy mát."
        )
    elif bt_raw.get("adr0042_weak_zone") is True:
        imagery_nature = "dòng suối nhỏ cần mưa nguồn và bờ cỏ giữ nước"
        imagery_modern = "chiếc điện thoại đang bật chế độ tiết kiệm pin"
        imagery_vi = (
            "Giống dòng suối nhỏ cần giữ nguồn nước — tựa chiếc điện thoại đang bật chế độ tiết kiệm pin: "
            "rất hợp làm sâu từng việc một, nhưng dễ hụt hơi nếu ôm dồn nhiều tác vụ nền cùng lúc."
        )
    elif tempo_mode == "tiet_giam":
        imagery_nature = "con đê cần mở cửa xả bớt nước lũ"
        imagery_modern = "trình duyệt mở quá nhiều cửa sổ chạy nền"
        imagery_vi = (
            "Giống con đê cần xả bớt áp lực nước — tựa trình duyệt mở quá nhiều cửa sổ làm máy nóng: "
            "đóng bớt những việc chưa cấp thiết là đầu óc sáng và mọi việc chạy mượt ngay."
        )
    elif tempo_mode == "boi_duong":
        imagery_nature = "hồ tích nước cuối mùa khô chờ đầy dòng"
        imagery_modern = "viên pin dưới ngưỡng an toàn cần cắm sạc lại"
        imagery_vi = (
            "Giống hồ tích nước đang chờ đầy dòng — tựa viên pin cần sạc đầy trước chặng dài: "
            "hãy ưu tiên nghỉ ngơi và bồi lại nền sức khỏe thay vì vội bật thêm dự án nặng."
        )
    else:
        imagery_nature = "dòng sông chảy êm giữa hai bờ kè vững"
        imagery_modern = "đài kiểm soát giữ nhịp đều các luồng di chuyển"
        imagery_vi = (
            "Giống dòng sông chảy êm giữa hai bờ kè vững — tựa đài kiểm soát giữ nhịp đều từng chặng: "
            "thuận nhất khi đi ổn định, dễ vấp khi phanh gấp hoặc tăng ga theo cảm xúc."
        )
    if overview.get("concordance_tied") is True:
        imagery_vi = f"{imagery_vi} Hiện các góc nhìn đang ngang nhau như hai bản đồ song song, rất nên tự đối chiếu thực tế."

    # ── decisions/0053 Vòng 2: Nội tâm sâu (Chiếu Đởm) & Cửa sáng hành động (Kỳ Môn / Hà Lạc) ──
    sat_cnt = tv_raw.get("sat_count_at_menh")
    sat_num = (
        float(sat_cnt)
        if isinstance(sat_cnt, (int, float)) and not isinstance(sat_cnt, bool) and math.isfinite(sat_cnt)
        else 0.0
    )
    bt_dir = bt_raw.get("direction") if isinstance(bt_raw.get("direction"), str) else ""
    tv_dir = tv_raw.get("direction") if isinstance(tv_raw.get("direction"), str) else ""
    if sat_num >= 2:
        inner_mirror_vi = (
            "Khi gặp chuyện bất ngờ, bên trong dễ bật chế độ cảnh giác cao hoặc tự ép mình xử lý thật nhanh. "
            "Một nhịp dừng ngắn để thở sâu trước khi trả lời sẽ giúp bạn chọn cách phản hồi bình tĩnh hơn."
        )
    elif bt_dir and tv_dir and bt_dir != tv_dir:
        inner_mirror_vi = (
            "Bên trong đang có hai nhịp kéo nhẹ ngược chiều: một bên muốn giữ chắc, một bên muốn xoay chuyển nhanh. "
            "Khi còn dao động, hãy viết hai lựa chọn cạnh nhau trên giấy thay vì ép mình chốt vội."
        )
    elif tempo_mode == "boi_duong" or sat_num >= 1:
        inner_mirror_vi = (
            "Bên trong có phần nhạy cảm hơn với áp lực lặp lại hàng ngày. "
            "Giữ nhịp nghỉ rõ ràng và tách bạch giờ làm với giờ thư giãn sẽ giúp lòng nhẹ và sáng hơn."
        )
    else:
        inner_mirror_vi = (
            "Nền nội tâm đang khá đều; chỗ dễ làm bạn xao nhãng nhất là những lo xa chưa xảy ra. "
            "Mỗi khi thấy đầu óc rối, quay về hoàn tất một việc nhỏ ngay trước mắt sẽ lấy lại nhịp rất nhanh."
        )

    windows = result.get("auspicious_windows")
    raw_top_date = windows[0].get("date") if isinstance(windows, list) and windows and isinstance(windows[0], dict) else ""
    top_day_raw = raw_top_date if isinstance(raw_top_date, str) else ""
    top_day = _format_date_vi(top_day_raw) if top_day_raw else ""
    day_clause = f" Gợi ý ngày thuận gần nhất: {top_day}." if top_day else ""

    hl_match = hl_raw.get("menh_hop_cach") if isinstance(hl_raw.get("menh_hop_cach"), str) else ""
    if hl_match in ("khanh_tuong", "phu_quy"):
        hl_clause = " Cấu trúc nền ban đầu có độ gắn kết cao, hợp gom lực đi sâu vào một hướng rõ ràng."
    elif hl_match == "trung_binh":
        hl_clause = " Cấu trúc nền ở mức cân đối vừa phải, tiến đều từng chặng sẽ chắc tay hơn đi vội."
    elif hl_match == "khong_hop_cach":
        hl_clause = " Cấu trúc nền có vài nét lệch pha, nên chia nhỏ mục tiêu và kiểm chứng thực tế từng bước."
    else:
        hl_clause = ""

    axes_active = overview.get("axes_active") if isinstance(overview.get("axes_active"), list) else []
    km_cnt = km_raw.get("cach_cuc_count")
    has_km_pattern = isinstance(km_cnt, int) and not isinstance(km_cnt, bool) and km_cnt >= 1
    if "t_query" in axes_active:
        if has_km_pattern:
            action_window_vi = (
                "Câu hỏi bạn vừa đặt có dấu hiệu cần đọc kỹ cả mặt thuận lẫn vướng mắc — hãy thử một bước nhỏ "
                f"trong phạm vi kiểm soát và rà kỹ rủi ro trước khi cam kết dài.{hl_clause}{day_clause}"
            )
        else:
            action_window_vi = (
                "Câu hỏi bạn vừa đặt đang ở nhịp mở nhẹ, chưa có tín hiệu thúc ép quá mạnh — hãy thu thập thêm "
                f"dữ kiện thực tế trước khi cam kết dài.{hl_clause}{day_clause}"
            )
    else:
        action_window_vi = (
            "Nếu đang đứng trước một quyết định cụ thể, hãy gõ câu hỏi ngắn ở ô phía trên "
            f"để mở thêm góc soi thời điểm hành động.{hl_clause}{day_clause}"
        )

    plain_by_mode: dict[str, dict[str, str]] = {
        "tiet_giam": {
            "su_nghiep": "Thu gọn đầu việc còn 1–2 mục tiêu then chốt để làm chắc tay, hạn chế mở thêm việc phụ song song.",
            "tai_chinh": "Rà soát các khoản chi lặp lại, cắt phần chưa cần thiết và ưu tiên giữ dòng tiền mặt an toàn.",
            "tinh_cam_gia_dao": "Giảm bớt tranh luận chuyện nhỏ; trao đổi ngắn gọn, thẳng thắn và dành thêm khoảng lặng lắng nghe.",
            "suc_khoe": "Cắt giảm thức khuya và áp lực dồn cuối ngày; nếu cơ thể báo mệt kéo dài, hãy đi khám bác sĩ.",
            "thoi_diem_phuong_vi": f"Ưu tiên góc làm việc gọn thoáng và dời việc lớn sang ngày bạn rảnh chủ động.{day_clause}",
        },
        "boi_duong": {
            "su_nghiep": "Dành nhịp học thêm kỹ năng nền và hoàn thiện quy trình sẵn có thay vì vội ôm dự án lớn mới.",
            "tai_chinh": "Ưu tiên bồi đắp quỹ dự phòng và tích lũy đều, tránh đặt cược lớn khi chưa có biên an toàn.",
            "tinh_cam_gia_dao": "Hâm nóng sự gắn kết bằng những cuộc trò chuyện chậm rãi và sự quan tâm cụ thể mỗi ngày.",
            "suc_khoe": "Ngủ đủ giấc, ăn ấm bụng và vận động nhẹ đều đặn; nếu có dấu hiệu bất thường kéo dài, hãy đi khám bác sĩ.",
            "thoi_diem_phuong_vi": f"Chọn không gian yên tĩnh, đủ ánh sáng tự nhiên để nạp lại sức tập trung.{day_clause}",
        },
        "can_bang": {
            "su_nghiep": "Tập trung hoàn thiện 1–2 đầu việc cốt lõi để tạo kết quả nhìn thấy được, tránh phân tán sức lực.",
            "tai_chinh": "Giữ quỹ dự phòng rõ ràng, rà lại khoản chi định kỳ và cân nhắc kỹ trước khi cam kết dài hạn.",
            "tinh_cam_gia_dao": "Nói rõ mong muốn bằng lời nhẹ nhàng, lắng nghe trọn ý và tránh suy đoán từ một vài tín hiệu lẻ.",
            "suc_khoe": "Giữ giờ ngủ đều, ăn uống vừa phải và vận động nhẹ theo mùa; nếu có dấu hiệu bất thường kéo dài, hãy đi khám bác sĩ.",
            "thoi_diem_phuong_vi": f"Ưu tiên không gian thoáng sáng và sắp xếp việc lớn vào ngày rảnh chủ động.{day_clause}",
        },
    }
    plain_by_domain = plain_by_mode[tempo_mode]

    raw_domains = result.get("domains")
    domains_in = raw_domains if isinstance(raw_domains, dict) else {}
    domains_out: dict[str, Any] = {}
    for key, dom in domains_in.items():
        if not isinstance(dom, dict):
            domains_out[key] = dom
            continue
        dc = dict(dom)
        if isinstance(dc.get("summary_vi"), str):
            dc["summary_vi"] = _sanitize_citation_text(dc["summary_vi"])
        dc["plain_summary_vi"] = plain_by_domain.get(key) or _strip_jargon_pct_and_terms(dc.get("summary_vi", ""))
        cites = dc.get("citations") or []
        if isinstance(cites, list):
            clean_cites = []
            for c in cites:
                if not isinstance(c, dict):
                    clean_cites.append(c)
                    continue
                cc = dict(c)
                if "statement_vi" in cc and isinstance(cc["statement_vi"], str):
                    cc["statement_vi"] = _sanitize_citation_text(cc["statement_vi"])
                clean_cites.append(cc)
            dc["citations"] = clean_cites
        domains_out[key] = dc

    school_details = result.get("school_details")
    if isinstance(school_details, dict):
        clean_sd: dict[str, Any] = {}
        for sk, sv in school_details.items():
            if isinstance(sv, dict) and isinstance(sv.get("summary_vi"), str):
                clean_sd[sk] = _sanitize_mapping_strings(sv, ("summary_vi",))
            else:
                clean_sd[sk] = sv
        result["school_details"] = clean_sd

    if isinstance(raw_domains, dict):
        result["domains"] = domains_out
    result["plain_overview"] = {
        "headline_vi": headline,
        "imagery_vi": imagery_vi,
        "imagery_nature_vi": imagery_nature,
        "imagery_modern_vi": imagery_modern,
        "tempo_vi": tempo_plain,
        "tension_vi": tension_plain,
        "action_now_vi": f"{action_now}{day_clause}",
    }
    result["plain_depth"] = {
        "inner_mirror_vi": inner_mirror_vi,
        "action_window_vi": action_window_vi,
    }
    return result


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
                logger.warning("Không nạp được Dấu Ấn Ứng Nghiệm cho caller=%s: %s", uid, exc)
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
