from __future__ import annotations

import json
import logging
import math
import mimetypes
import os
import re
import time
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from typing import Any, Literal, Optional
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, available_timezones

from fastapi import FastAPI, Request, Response, HTTPException, Depends, Query
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from api.schemas import (
    normalize_gender_nfc,
    CalculateRequest,
    CalendarConvertRequest,
    CompareBasicRequest,
    FeedbackRequest,
    AiCouncilRequest,
    AiCritiqueResolveRequest,
    AiKanbanCouncilRequest,
    AiPromptUpdateRequest,
    AiProviderKeyRequest,
    AiProviderNotesRequest,
    AiProviderTestRequest,
    DyadAnalysisRequest,
    LexiconConceptCreateRequest,
    LexiconCorpusRegisterRequest,
    LexiconDistillRequest,
    LexiconIngestRequest,
    LexiconInterpretRequest,
    LexiconMappingCreateRequest,
    LexiconResolveItemRequest,
    LexiconResolveConflictRequest,
    PersonCreateRequest,
    PersonLayerUpdateRequest,
    PersonNoteRequest,
    PersonUpdateRequest,
    RelationshipCreateRequest,
    YiHermesChatRequest,
    YiHermesContentUpdateRequest,
    YiHermesFactAddRequest,
    YiHermesGlossaryUpsertRequest,
    YiHermesSoulUpdateRequest,
    YiHermesSummaryAddRequest,
    BatTuCastRequest,
    BatTuKhongGioSinhRequest,
    HaLacCastRequest,
    KyMonCastRequest,
    LienHoaCastRequest,
    LucHaoCastRequest,
    LucHaoFeedbackRequest,
    LucHaoSaveCaseRequest,
    PersonalProfileRequest,
)
from collectors.jpl_horizons import get_earth_position, get_planet_positions
from collectors.noaa_swpc import get_current_kp
from core import doi_gio
from core.chronos import calculate_chronos_state, parse_local_datetime
from core.config import ALGORITHM_VERSION, ZIWEI_RULESET_ID, ZIWEI_RULESET_LABEL, ZIWEI_SCHOOL
from core.hexagram import (
    classify_moving_lines,
    get_hexagram_by_binary,
    hexagram_to_vector,
    list_hexagrams,
)
from core.hexagram_texts import (
    explain_by_policy,
    get_auto_audit_report,
    get_hexagram_interpretation_v2,
    get_source_matrix,
    get_hexagram_text,
    get_source_coverage,
)
from core.lunar_calendar import leap_month_of_year, lunar_to_solar, solar_to_lunar
from core.yi64.derivations.derived_hexagrams import (
    compute_all_derived,
    derived_summary_dict,
)
from core.yi64.derivations.diep_granularity import compute_diep_sequence_for_datetime
from core.yi64.derivations.mai_hoa_nntt import (
    METHOD_ID as MAI_HOA_NNTT_METHOD_ID,
    SOURCE_REF as MAI_HOA_NNTT_SOURCE_REF,
    derivation_summary as mai_hoa_nntt_summary,
    derive_line_states as mai_hoa_nntt_lines,
)
from core.yi64.narrative import build_narrative
from core.yi64.transforms import lines_to_binary, moving_lines_from_states
from engine.gps_engine import compute_gps_day
from engine.vu_tru_luc import HA_NOI, chup as chup_luc
from engine.gps_storage import (
    BackDatingError,
    DuplicatePredictionError,
    FeedbackTooEarlyError,
    GpsDisabledError,
    PredictionAccessError,
    PredictionLogError,
    compute_accuracy_stats,
    list_predictions,
    register_predictions,
    submit_feedback,
)
from engine.family_system import FamilyMember, compute_family_resonance
from engine.personal_quai import compute_natal_hexagram
from engine.van_trong_van import compute_van_trong_van
from data.database import init_db, store_json
from engine.personal import BirthProfile, build_personal_vector, generate_milestone_prompts
from engine.lien_hoa import cast_lien_hoa
from engine.luc_hao import InteractionSignal, cast_luc_hao
from engine.resonance import calculate_sync_score
from engine.scoring import calculate_scores
from engine.eclipses import compute_eclipses
from engine.life_timeline import compute_life_timeline
from engine.lunar_returns import compute_lunar_returns
from engine.progressions import (
    compute_progressed_chart,
    compute_progressed_moon_timeline,
)
from engine.returns import compute_solar_returns
from engine.sky import calculate_sky_chart
from engine.natal_universe import build_natal
from engine.solar_arc import compute_solar_arc_hits
from engine.transit_timeline import compute_transit_hits

# Trước 2026-12-04 file này dùng `logging`/`logger` ở 3 nhánh xử lý lỗi mà không import
# ở cấp module → đúng lúc cần ghi cảnh báo thì lại nổ NameError (che mất lỗi thật).
logger = logging.getLogger(__name__)


# Lỗi của `init_db()` mà chờ một chút rồi thử lại là qua (xem `_init_db_startup`).
_DB_INIT_RETRIABLE = ("already exists", "database is locked")


def _init_db_startup(
    budget_s: float = 20.0,
    pause_s: float = 0.25,
    max_pause_s: float = 2.0,
    *,
    clock=time.monotonic,
    sleep=time.sleep,
) -> None:
    """`init_db()` chịu được cảnh nhiều worker cùng tạo bảng lúc khởi động.

    Đo trên máy chủ thật 2026-12-04: 9 worker khởi động cùng lúc trên DB còn trống, worker
    thua cuộc nhận `table gps_prediction already exists` → lifespan hỏng → gunicorn master
    tắt hẳn → Docker phải dựng lại container (mỗi lần deploy đều sập 1 nhịp rồi mới lên).
    `create_all` kiểm-rồi-mới-tạo, nên thử lại là qua: bảng nào có rồi thì bỏ qua. Worker khác
    đang giữ khoá ghi (`database is locked`) cũng vậy.

    Thử lại theo TỔNG THỜI GIAN chứ không theo số lần: đo với đĩa chậm (mỗi CREATE TABLE ~0,6 s)
    thì 5 lần thử là không đủ, 14/18 worker vẫn chết. `budget_s` phải nhỏ hơn hẳn `timeout` của
    gunicorn (180 s) — trong lúc chờ, worker không gửi nhịp tim cho tiến trình chủ.

    Trước 2026-12-23 DB trống lại sau MỖI lần deploy vì docker-compose.prod.yml ghi 3 gạch
    (`sqlite:///Users/...` = đường dẫn tương đối, nằm trong container). Nay 4 gạch, DB nằm ở ổ
    lưu bền (ADR-0027); hàm này vẫn cần cho lần khởi động đầu và mỗi khi thêm bảng mới.
    """
    deadline = clock() + budget_s
    attempt = 0
    while True:
        attempt += 1
        try:
            init_db()
            return
        except Exception as exc:
            message = str(exc).lower()
            if not any(marker in message for marker in _DB_INIT_RETRIABLE):
                raise                                  # lỗi thật (không mở được tệp, hết đĩa…): báo ngay
            pause = min(pause_s * attempt, max_pause_s)
            if clock() + pause > deadline:
                raise                                  # hết hạn chờ: để gunicorn báo lỗi khởi động như cũ
            logger.warning("init_db() đụng worker khác đang tạo bảng (lần %d) — thử lại sau %.2f giây", attempt, pause)
            sleep(pause)


def _lam_nong() -> None:
    import asyncio
    import logging
    try:
        from api.tu_vi_3layer import BirthInput, render_from_birth
        asyncio.run(render_from_birth(BirthInput(birth_datetime_local="2000-01-01T12:00", gender="nam")))
    except Exception as exc:
        logging.getLogger("yi.startup").warning("làm nóng phần đọc lá số hỏng (không ảnh hưởng trang): %s", type(exc).__name__)
    try:
        from engine.yi_library.restored_books import warm_search_index
        warm_search_index(public_only=True)
    except Exception as exc:
        logging.getLogger("yi.startup").warning("làm nóng chỉ mục sách công cộng hỏng (không ảnh hưởng trang): %s", type(exc).__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    _init_db_startup()
    # P1 (review 2026-06-21): bật WAL mọi SQLite → reader + writer song song, giảm
    # 'database is locked' dưới tải đa-worker. WAL persistent → 1 lần lúc startup là đủ
    # cho MỌI connection (kể cả ~135 raw sqlite3.connect). Non-fatal nếu lỗi.
    try:
        import logging
        from pathlib import Path
        from core.sqlite_tune import enable_wal_all
        _n_wal = enable_wal_all(Path(__file__).resolve().parents[1] / "data")
        logging.getLogger("yi.startup").info("SQLite WAL: bật %d file", _n_wal)
    except Exception as exc:
        import logging
        logging.warning("enable_wal_all() failed at startup (non-fatal): %s", type(exc).__name__)
    # Bootstrap founder Person profile on first startup (idempotent)
    try:
        from engine.yi_hermes.persons import ensure_founder
        ensure_founder()
    except Exception as exc:
        # Don't break app startup if founder profile init fails
        import logging
        logging.warning("ensure_founder() failed at startup: %s", type(exc).__name__)
    # Bootstrap YI-Lexicon core seed (idempotent — skips existing concepts)
    try:
        from engine.yi_lexicon.core_seed import seed_all
        seed_all()
    except Exception as exc:
        import logging
        logging.warning("yi_lexicon seed_all() failed at startup: %s", type(exc).__name__)
    # Seed mã khuyến mãi mặc định (idempotent — OZFREIGHT 50 xu)
    try:
        from engine.promo_codes import seed_default_codes
        seed_default_codes()
    except Exception as exc:
        import logging
        logging.warning("promo seed_default_codes() failed at startup: %s", type(exc).__name__)
    # Làm nóng phần đọc lá số: lượt ĐẦU của mỗi tiến trình phải nạp từ điển + kho câu sách, đo trên
    # máy chủ thật là 5 giây so với 0,9 giây. Chạy nền để không làm chậm lúc khởi động.
    if os.environ.get("YI_LAM_NONG", "1") == "1" and not os.environ.get("PYTEST_CURRENT_TEST"):
        import threading
        threading.Thread(target=_lam_nong, daemon=True, name="lam-nong").start()
    yield


app = FastAPI(title="YI-CHRONOS MVP", version=ALGORITHM_VERSION, lifespan=lifespan)


def _sanitize_validation_json(obj: Any, *, _depth: int = 0) -> Any:
    """Chuyển float không hữu hạn (NaN/Inf) hoặc bytes sang chuỗi và bỏ khóa 'input' để HTTP 422 không nổ 500 hay phản chiếu dữ liệu người dùng."""
    if _depth > 64:
        return "<nested>"
    if isinstance(obj, float):
        return str(obj) if not math.isfinite(obj) else obj
    if isinstance(obj, (bytes, bytearray)):
        return obj.decode("utf-8", errors="replace")
    if isinstance(obj, dict):
        out: dict[Any, Any] = {}
        for k, v in obj.items():
            safe_k = (
                str(k)
                if isinstance(k, float) and not math.isfinite(k)
                else (k.decode("utf-8", errors="replace") if isinstance(k, (bytes, bytearray)) else k)
            )
            if safe_k == "input":
                continue
            out[safe_k] = _sanitize_validation_json(v, _depth=_depth + 1)
        return out
    if isinstance(obj, (list, tuple)):
        return [_sanitize_validation_json(v, _depth=_depth + 1) for v in obj]
    return obj


@app.exception_handler(RequestValidationError)
async def _safe_request_validation_handler(_request: Request, exc: RequestValidationError) -> JSONResponse:
    try:
        safe_errors = jsonable_encoder(_sanitize_validation_json(exc.errors()))
    except RecursionError:
        safe_errors = [{"type": "value_error", "loc": ["body"], "msg": "Dữ liệu gửi lên lồng quá sâu."}]
    return JSONResponse(status_code=422, content={"detail": _sanitize_validation_json(safe_errors)})


_cors_env = os.environ.get("YI_CHRONOS_CORS_ORIGINS", "")
_CORS_ORIGINS = [o.strip() for o in _cors_env.split(",") if o.strip()] or [
    "http://localhost:5173",
    "http://localhost:5174",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Nén gzip ở tầng app ──────────────────────────────────────────────────────
# Traefik phía trước KHÔNG nén (đo 2026-12-04: file JS chính 240 KB, JSON thuật ngữ
# 703 KB đi nguyên khối). Chỉ nén nội dung dạng chữ; ảnh/PDF/font/EPUB vốn đã nén sẵn
# nên đi thẳng, và request có `Range` (tua PDF/video, tải nối tiếp) cũng đi thẳng để
# câu trả lời 206 Partial Content không bị vỡ.
from starlette.middleware.gzip import GZipMiddleware  # noqa: E402

_GZIP_SKIP_TYPES = (
    # Luồng gửi dần từng mẩu: bộ nén gom mẩu nhỏ lại, không đẩy ra ngay → nhìn như bị treo.
    # `application/jsonl` là kiểu FastAPI tự đặt cho endpoint viết bằng `yield` (từ bản 0.137).
    "text/event-stream", "application/x-ndjson", "application/jsonl",
    "image/png", "image/jpeg", "image/webp", "image/gif", "image/avif",
    "video/", "audio/", "font/",
    "application/pdf", "application/zip", "application/gzip", "application/epub+zip",
    "application/vnd.openxmlformats", "application/octet-stream",
)


class _SelectiveGZip:
    """GZipMiddleware của Starlette + hai lối đi thẳng (theo `Range` và theo loại nội dung).

    Chỉ dựa vào giao diện công khai của `GZipMiddleware` (hàm khởi tạo + lời gọi ASGI) nên
    không phụ thuộc phiên bản Starlette (máy dev và máy chủ thật chạy hai bản khác nhau).

    LƯU Ý khi thêm endpoint gửi dần từng mẩu (vd chữ của LLM hiện ra dần): phải dùng
    `text/event-stream`, `application/x-ndjson` hoặc `application/jsonl`. Loại khác (text/plain,
    application/json) sẽ bị bộ nén giữ lại tới khi luồng kết thúc.
    """

    def __init__(self, app, minimum_size: int = 1024, compresslevel: int = 6) -> None:
        self.app = app
        self.minimum_size = minimum_size
        self.compresslevel = compresslevel

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http" or any(k == b"range" for k, _ in scope["headers"]):
            await self.app(scope, receive, send)
            return
        app = self.app

        async def routed_app(scope_, receive_, gzip_send) -> None:
            target = gzip_send

            async def route(message) -> None:
                nonlocal target
                if message["type"] == "http.response.start":
                    content_type = ""
                    for key, value in message.get("headers") or ():
                        if key.lower() == b"content-type":
                            content_type = value.decode("latin-1").strip().lower()
                            break
                    target = send if content_type.startswith(_GZIP_SKIP_TYPES) else gzip_send
                await target(message)

            await app(scope_, receive_, route)

        async def send_compressed(message) -> None:
            # Bản đã nén và bản gốc là HAI dãy byte khác nhau, nên câu trả lời đã nén:
            #  - không mời tải nối tiếp (`Accept-Ranges`): request có `Range` đi lối KHÔNG nén ở
            #    trên, ghép phần đó vào một bản nén đang tải dở sẽ ra tệp hỏng;
            #  - chỉ mang ETag yếu (`W/`): đủ để hỏi lại "còn mới không" (304), nhưng không được
            #    dùng làm `If-Range` để nối tiếp.
            if message["type"] == "http.response.start":
                headers = list(message.get("headers") or ())
                if any(k.lower() == b"content-encoding" and v.strip().lower() == b"gzip" for k, v in headers):
                    fixed = []
                    for key, value in headers:
                        name = key.lower()
                        if name == b"accept-ranges":
                            continue
                        if name == b"etag" and not value.startswith(b"W/"):
                            value = b"W/" + value
                        fixed.append((key, value))
                    message = {**message, "headers": fixed}
            await send(message)

        gzip_app = GZipMiddleware(
            routed_app, minimum_size=self.minimum_size, compresslevel=self.compresslevel
        )
        await gzip_app(scope, receive, send_compressed)


class _SecurityHeaders:
    """Gắn các header bảo mật trình duyệt cơ bản cho mọi phản hồi HTTP."""

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        req_headers = {k.lower(): v for k, v in (scope.get("headers") or ())}
        xfp_raw = req_headers.get(b"x-forwarded-proto", b"").decode("latin-1")
        xfp_first = xfp_raw.split(",")[0].strip().lower()
        is_https = scope.get("scheme") == "https" or xfp_first == "https"

        async def send_with_headers(message) -> None:
            if message["type"] == "http.response.start":
                headers = list(message.get("headers") or ())
                existing = {k.lower() for k, _ in headers}
                defaults = [
                    (b"x-content-type-options", b"nosniff"),
                    (b"x-frame-options", b"SAMEORIGIN"),
                    (b"referrer-policy", b"strict-origin-when-cross-origin"),
                ]
                if is_https:
                    defaults.append((b"strict-transport-security", b"max-age=31536000; includeSubDomains"))
                for k, v in defaults:
                    if k not in existing:
                        headers.append((k, v))
                message = {**message, "headers": headers}
            await send(message)

        await self.app(scope, receive, send_with_headers)


app.add_middleware(_SecurityHeaders)
app.add_middleware(_SelectiveGZip, minimum_size=1024, compresslevel=6)

# Multi-user auth (tính năng tích hợp của YI):
# - Founder (anh) đăng nhập 1 lần, mọi panel dùng profile anh
# - User mới (gia đình/khách) đăng ký, có namespace persons + quẻ history riêng
# - Owner thấy mọi tab, user thường ẩn dev tabs (Cài đặt, Lexicon, ...)
from api.auth import require_owner, router as auth_router  # noqa: E402
from api.service_auth import require_caller, rate_limit_caller  # noqa: E402  (#34 dual-auth)
from api.admin import router as admin_router  # noqa: E402
from api.atomization import router as atomization_router  # noqa: E402
from api.tu_vi_3layer import router as tu_vi_3layer_router  # noqa: E402
from api.thiet_ban import router as thiet_ban_router  # noqa: E402
from api.hoang_cuc import router as hoang_cuc_router  # noqa: E402
from api.sync import router as sync_router  # noqa: E402
from api.cross_paradigm import router as cross_paradigm_router  # noqa: E402  (#55/#56)
from api.tu_vi_routes import router as tu_vi_router  # noqa: E402  (tách domain Tử Vi khỏi main)
from api.buoc_di import router as buoc_di_router
from api.gio_sinh import router as gio_sinh_router
from api.topup import router as topup_router
from api.wiki_strata12 import router as wiki_strata12_router
from api.phong_thuy_routes import router as phong_thuy_router
from api.nhan_tuong_routes import router as nhan_tuong_router
from api.thiet_ban_tam_thuc_routes import router as thiet_ban_tam_thuc_router
from api.trang_hoi_tu_routes import router as trang_hoi_tu_router
from api.bat_tu_holistic import router as bat_tu_holistic_router
app.include_router(auth_router)
app.include_router(sync_router)
app.include_router(admin_router)
app.include_router(atomization_router)
app.include_router(tu_vi_3layer_router)
app.include_router(thiet_ban_router)
app.include_router(hoang_cuc_router)
app.include_router(cross_paradigm_router)
app.include_router(tu_vi_router)
app.include_router(buoc_di_router)
app.include_router(gio_sinh_router)
app.include_router(topup_router)
app.include_router(wiki_strata12_router)
app.include_router(phong_thuy_router)
app.include_router(nhan_tuong_router)
app.include_router(thiet_ban_tam_thuc_router)
app.include_router(trang_hoi_tu_router)
app.include_router(bat_tu_holistic_router)

# ⭐ Serve figures from restored books — khóa chặt phần mở rộng ảnh, chống path traversal & chỉ mở công khai corpus PD đã duyệt
from fastapi.staticfiles import StaticFiles
from pathlib import Path as _Path
_YI_ROOT = _Path(os.environ.get("YI_PROJECT_ROOT", str(_Path(__file__).resolve().parents[1])))
_FIGURES_ROOT = _YI_ROOT / "data" / "yi_restored"
_PUBLIC_FIGURE_CORPORA: frozenset[str] = frozenset({"thieu-khang-tiet-tq"})
_ALLOWED_FIGURE_EXTS: frozenset[str] = frozenset({".png", ".jpg", ".jpeg", ".webp"})
import re as _re
_SAFE_CORPUS_RE = _re.compile(r"^[A-Za-z0-9_-]{1,80}$")
_SAFE_FIG_NAME_RE = _re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
_PRIVATE_VARY_HEADERS = {
    "Vary": "Cookie, Authorization, X-Session-Token",
    "Cache-Control": "private, no-store",
}


def _is_owner_safe(request: Request) -> bool:
    """Fail-closed check cho quyền chủ trang (role == 'owner')."""
    try:
        from api.auth import get_current_user
        user = get_current_user(request)
        return isinstance(user, dict) and user.get("role") == "owner"
    except Exception:  # noqa: BLE001
        return False


@app.get("/figures/{corpus_id}/figures/{filename}")
def serve_restored_figure(corpus_id: str, filename: str, request: Request):
    """Phục vụ ảnh minh hoạ sách phục chế: chặn đọc .md/.json/.svg, chống symlink chéo corpus, khóa non-PD."""
    if not _SAFE_CORPUS_RE.fullmatch(corpus_id) or not _SAFE_FIG_NAME_RE.fullmatch(filename) or ".." in filename:
        raise HTTPException(status_code=404, detail="Not found")
    if _Path(filename).suffix.lower() not in _ALLOWED_FIGURE_EXTS:
        raise HTTPException(status_code=404, detail="Not found")
    is_owner = _is_owner_safe(request)
    if corpus_id not in _PUBLIC_FIGURE_CORPORA and not is_owner:
        raise HTTPException(
            status_code=403,
            detail="Chỉ chủ trang mới được xem hình minh hoạ tài liệu nội bộ.",
            headers=_PRIVATE_VARY_HEADERS,
        )
    base_root = _FIGURES_ROOT.resolve()
    raw_corpus_dir = base_root / corpus_id
    raw_figures_dir = raw_corpus_dir / "figures"
    if raw_corpus_dir.is_symlink() or raw_figures_dir.is_symlink():
        raise HTTPException(status_code=404, detail="Not found")
    corpus_dir = raw_figures_dir.resolve()
    if corpus_dir != raw_figures_dir or not corpus_dir.is_relative_to(base_root):
        raise HTTPException(status_code=404, detail="Not found")
    target = (corpus_dir / filename).resolve()
    if (
        not target.is_relative_to(corpus_dir)
        or target.suffix.lower() not in _ALLOWED_FIGURE_EXTS
        or not target.is_file()
    ):
        raise HTTPException(status_code=404, detail="Not found")
    from fastapi.responses import FileResponse
    headers = {
        "X-Content-Type-Options": "nosniff",
        "Vary": "Cookie, Authorization, X-Session-Token",
    }
    if is_owner and corpus_id not in _PUBLIC_FIGURE_CORPORA:
        headers["Cache-Control"] = "private, no-store"
    return FileResponse(str(target), headers=headers)

# Workbench static — section-aware research project (đúng nguyên tắc 2026-06-09)
_WORKBENCH_ROOT = _YI_ROOT / "client" / "workbench"
if _WORKBENCH_ROOT.exists():
    app.mount("/workbench", StaticFiles(directory=str(_WORKBENCH_ROOT), html=True), name="workbench")


def _derive_hexagram_state(state) -> dict[str, object]:
    """Derive primary + 5 derived hexagrams via Mai Hoa Niên-Nguyệt-Nhật-Thời.

    Replaces previous ad-hoc cycle-index trigram math. Source:
    Thiệu Khang Tiết — Mai Hoa Dịch Số Toàn Tập.
    """
    line_states = mai_hoa_nntt_lines(state)
    binary = lines_to_binary(line_states)
    moving_lines_tuple = moving_lines_from_states(line_states)
    moving_lines = list(moving_lines_tuple)
    moving_line_policy = classify_moving_lines(moving_lines)

    derived = compute_all_derived(binary, moving_lines_tuple)
    primary_hex = get_hexagram_by_binary(binary)
    transformed_hex = get_hexagram_by_binary(derived["bien"].binary_code)
    transformed_binary = derived["bien"].binary_code

    explanation = explain_by_policy(
        hexagram_name=primary_hex.name_vi,
        transformed_name=transformed_hex.name_vi,
        moving_lines=moving_lines,
        moving_line_policy=moving_line_policy,
    )

    return {
        # Backward-compatible fields (existing UI / tests rely on these).
        "hexagram": primary_hex,
        "binary": binary,
        "moving_lines": moving_lines,
        "moving_line_policy": moving_line_policy,
        "transformed_binary": transformed_binary,
        "transformed_hexagram": transformed_hex,
        "explanation": explanation,
        # New: full Mai Hoa NNTT provenance + 5 derived hexagrams.
        "method_id": MAI_HOA_NNTT_METHOD_ID,
        "source_ref": MAI_HOA_NNTT_SOURCE_REF,
        "derivation": mai_hoa_nntt_summary(state),
        "derived_hexagrams": derived_summary_dict(binary, moving_lines_tuple),
    }


def build_universe_snapshot(datetime_local: str | None = None, timezone_name: str = "Asia/Ho_Chi_Minh") -> dict[str, object]:
    state = calculate_chronos_state(datetime_local, timezone_name)
    kp = get_current_kp()
    scores = calculate_scores(state, float(kp["kp_index"]))
    yi = _derive_hexagram_state(state)
    hexagram = yi["hexagram"]
    transformed = yi["transformed_hexagram"]
    binary = yi["binary"]
    payload = {
        "timestamp_utc": state.timestamp_utc,
        "timezone": state.timezone,
        "ganzhi": state.ganzhi.model_dump(),
        "solar_term": state.solar_term.model_dump(),
        "moon_phase": {
            "name": state.moon_phase.name,
            "illumination": state.moon_phase.illumination,
        },
        "almanac": state.almanac.model_dump(),
        "space_weather": kp,
        "yi_state": {
            "hexagram_id": hexagram.id,
            "king_wen_index": hexagram.king_wen_index,
            "hexagram_name": hexagram.name_vi,
            "hexagram_binary": binary,
            "upper_trigram": hexagram.upper_trigram,
            "lower_trigram": hexagram.lower_trigram,
            "moving_lines": yi["moving_lines"],
            "moving_line_policy": yi["moving_line_policy"],
            "transformed_binary": yi["transformed_binary"],
            "transformed_hexagram_name": transformed.name_vi,
            "yi_vector": hexagram_to_vector(binary),
            "source_ref": hexagram.source_ref,
            "interpretation": yi["explanation"],
        },
        "scores": scores,
        "algorithm_version": ALGORITHM_VERSION,
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
        "ziwei_ruleset_label": ZIWEI_RULESET_LABEL,
    }
    # Trước 2026-12-04 MỖI lượt gọi /api/universe-now và /api/personal-profile đều ghi ~14 KB
    # vào bảng universe_snapshot, mà không đoạn code nào đọc lại bảng đó → mặc định tắt.
    # Cần lưu vết thì bật YI_STORE_UNIVERSE_SNAPSHOT=1.
    if os.environ.get("YI_STORE_UNIVERSE_SNAPSHOT", "").strip().lower() in ("1", "true", "yes"):
        store_json("universe_snapshot", "snapshot_id", payload, ALGORITHM_VERSION, key=f"u_{uuid4().hex}")
    return payload


@app.get("/api/health")
def health() -> dict[str, str]:
    return {
        "status": "ok",
        "algorithm_version": ALGORITHM_VERSION,
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
    }


@app.get("/api/version")
def version() -> dict:
    """H3 — version contract cho freshness §5bis.

    AppChat so `algo_version` (+ per-method) với bản đã cache; khác → refetch.
    Nhẹ, không auth (chỉ là số version, không phải data user)."""
    from engine.algo_version import version_info
    return version_info()


@app.get("/api/ruleset/active")
def active_ruleset() -> dict[str, str]:
    return {
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
        "ziwei_ruleset_label": ZIWEI_RULESET_LABEL,
        "algorithm_version": ALGORITHM_VERSION,
        "status": "active",
    }


@app.post("/calculate")
def calculate(request: CalculateRequest) -> dict[str, object]:
    try:
        state = calculate_chronos_state(request.datetime_local, request.timezone)
    except (ValueError, ZoneInfoNotFoundError, OverflowError):
        raise HTTPException(status_code=422, detail="Ngày giờ hoặc múi giờ không hợp lệ.")
    yi = _derive_hexagram_state(state)
    hexagram = yi["hexagram"]
    transformed = yi["transformed_hexagram"]
    response = {
        **state.model_dump(),
        "yi_state": {
            "hexagram_id": hexagram.id,
            "king_wen_index": hexagram.king_wen_index,
            "hexagram_name": hexagram.name_vi,
            "hexagram_binary": yi["binary"],
            "upper_trigram": hexagram.upper_trigram,
            "lower_trigram": hexagram.lower_trigram,
            "moving_lines": yi["moving_lines"],
            "moving_line_policy": yi["moving_line_policy"],
            "transformed_binary": yi["transformed_binary"],
            "transformed_hexagram_name": transformed.name_vi,
            "source_ref": hexagram.source_ref,
            "interpretation": yi["explanation"],
        },
        "algorithm_version": ALGORITHM_VERSION,
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
        "ziwei_ruleset_label": ZIWEI_RULESET_LABEL,
    }
    if request.question_text and request.interaction_signal:
        response["luc_hao_state"] = cast_luc_hao(
            datetime_local=request.datetime_local,
            timezone=request.timezone,
            question_text=request.question_text,
            interaction=InteractionSignal(**request.interaction_signal.model_dump()),
        )
    return response


@app.get("/api/universe-now")
def universe_now(
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
) -> dict[str, object]:
    payload = build_universe_snapshot()
    payload["sky"] = calculate_sky_chart(lat=lat, lon=lon).to_dict()
    co_noi = lat is not None and lon is not None
    thoi_tiet = payload["space_weather"]
    # Khi NOAA lỗi và không còn số thật nào đủ gần, máy chủ điền 2.0 cho đủ chỗ. Số ấy không phải số đo,
    # nên không được đem ra gọi là "từ trường đang yên".
    kp_that = None if str(thoi_tiet.get("source") or "").endswith("_FALLBACK") else float(thoi_tiet["kp_index"])
    luc = chup_luc(
        lat=lat if co_noi else HA_NOI[0],
        lon=lon if co_noi else HA_NOI[1],
        kp=kp_that,
    )
    if luc["tu_truong"]:
        luc["tu_truong"]["so_cu"] = bool(thoi_tiet.get("stale"))
    payload["luc"] = luc
    # Độ sáng của trăng lấy từ vị trí thật của Mặt trăng và Mặt trời, thay cho phép chia đều.
    payload["moon_phase"]["illumination"] = luc["mat_trang"]["phan_sang"]
    return payload


class LucRequest(BaseModel):
    """Một thời điểm cần chụp ba vòng quay (thường là giờ sinh của người đang xem)."""

    at: str = Field(description="Giờ địa phương dạng ISO 8601, ví dụ 1990-05-17T08:30")
    timezone: str = "Asia/Ho_Chi_Minh"
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)


@app.post("/api/vu-tru/luc")
def vu_tru_luc(request: LucRequest) -> dict[str, object]:
    """Ba vòng quay và bốn trụ của một thời điểm bất kỳ, kèm vị trí các hành tinh lúc ấy.

    Dùng POST để ngày giờ sinh không nằm trên đường dẫn. Không lưu gì lại.
    """
    try:
        local_dt = parse_local_datetime(request.at, request.timezone)
        mui = doi_gio.mui_dung(local_dt, request.timezone)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ hoặc múi giờ không đọc được.") from exc
    if not 1900 <= local_dt.year <= 2100:
        raise HTTPException(status_code=422, detail="Chỉ tính được từ năm 1900 đến 2100.")
    co_noi = request.lat is not None and request.lon is not None
    luc = chup_luc(
        local_dt,
        mui_gio=mui,
        lat=request.lat if co_noi else HA_NOI[0],
        lon=request.lon if co_noi else HA_NOI[1],
    )
    sky = calculate_sky_chart(dt_utc=local_dt.astimezone(timezone.utc)).to_dict()
    return {"luc": luc, "sky": sky}


@app.get("/api/sky-now")
def sky_now(
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
    at: str | None = None,
) -> dict[str, object]:
    """Western astrology state of the sky.

    Query params:
    - lat, lon: observer coordinates (degrees). Both required for ASC/MC.
    - at: ISO 8601 UTC timestamp (e.g. "2026-05-10T15:00:00Z"). Defaults to now.
    """
    dt_utc = None
    if at:
        cleaned = at.strip()
        if not cleaned:
            raise HTTPException(
                status_code=422,
                detail="Thời điểm 'at' không hợp lệ (định dạng ISO 8601, ví dụ: 2026-05-10T15:00:00Z).",
            )
        if cleaned.endswith(("Z", "z")):
            cleaned = cleaned[:-1] + "+00:00"
        try:
            dt_utc = datetime.fromisoformat(cleaned)
            if dt_utc.tzinfo is None:
                dt_utc = dt_utc.replace(tzinfo=timezone.utc)
            else:
                dt_utc = dt_utc.astimezone(timezone.utc)
        except (ValueError, OverflowError) as exc:
            raise HTTPException(
                status_code=422,
                detail="Thời điểm 'at' không hợp lệ (định dạng ISO 8601, ví dụ: 2026-05-10T15:00:00Z).",
            ) from exc
    try:
        return calculate_sky_chart(dt_utc=dt_utc, lat=lat, lon=lon).to_dict()
    except (ValueError, OverflowError) as exc:
        raise HTTPException(
            status_code=422,
            detail="Thời điểm 'at' nằm ngoài phạm vi lịch thiên văn hỗ trợ.",
        ) from exc


@app.get("/api/natal-universe")
def natal_universe(
    at: str,
    lat: float = Query(default=21.03, ge=-90.0, le=90.0),
    lon: float = Query(default=105.85, ge=-180.0, le=180.0),
    tz_hours: float = 7.0,
    year: int | None = None,
    mui: str | None = None,
) -> dict[str, object]:
    """Lá số trên nền vũ trụ: bầu trời THẬT lúc sinh + địa bàn Tử Vi KÝ HIỆU.

    Gộp vị trí hoàng đạo thật của 10 thiên thể (skyfield/DE440s) + 12 cung địa chi
    (neo tiết khí = vị trí thật Mặt Trời) + cung Mệnh. Tôn trọng giả tướng: nền thật
    + lớp ký hiệu suy TỪ nền, không rắc sao Tử Vi lên trời thật.

    Query params:
    - at: ISO 8601 giờ sinh ĐỊA PHƯƠNG. Có offset → dùng offset; không → áp tz_hours.
    - lat, lon: nơi sinh (mặc định Hà Nội).
    - tz_hours: múi giờ nếu `at` không có offset (mặc định +7).
    """
    try:
        if tz_hours == 7:                    # người sinh ở Việt Nam 1943–1975: lùi giờ đồng hồ trước (ADR-0040)
            at = doi_gio.gio_chuan(at, mui)
        dt = datetime.fromisoformat(at.strip().replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone(timedelta(hours=tz_hours)))
        return build_natal(dt, lat=lat, lon=lon, target_year=year)
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Thời điểm sinh hoặc múi giờ không hợp lệ.") from exc




def _parse_birth_utc(birth_at: str) -> datetime:
    cleaned = str(birth_at or "").strip().replace("Z", "+00:00")
    if not cleaned:
        raise HTTPException(status_code=422, detail="Thời điểm birth_at không được để trống.")
    try:
        dt = datetime.fromisoformat(cleaned)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.astimezone(timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Thời điểm birth_at không hợp lệ (định dạng ISO 8601).") from exc
    return dt


def _call_astro(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Thời điểm hoặc phạm vi tính thiên văn không hợp lệ.") from exc


def _require_span_years(span_years: int) -> int:
    if not 1 <= span_years <= 120:
        raise HTTPException(status_code=422, detail="Tham số span_years phải trong khoảng 1–120.")
    return span_years


@app.get("/api/transit-hits")
def transit_hits(
    birth_at: str,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
    span_years: int = 90,
) -> dict[str, object]:
    """Compute transit hits from slow planets to natal personal points.

    Query params:
    - birth_at: ISO 8601 (UTC if no offset).
    - lat, lon: birth location for ASC/MC contacts (optional).
    - span_years: 1..120, defaults 90.
    """
    birth_dt = _parse_birth_utc(birth_at)
    span_years = _require_span_years(span_years)
    hits = _call_astro(compute_transit_hits, birth_dt, lat=lat, lon=lon, span_years=span_years)
    return {
        "birth_utc": birth_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "span_years": span_years,
        "has_location": lat is not None and lon is not None,
        "ephemeris_source": "JPL DE440s",
        "hits": [h.to_dict() for h in hits],
    }


@app.get("/api/progressed-chart")
def progressed_chart(
    birth_at: str,
    at_age: float,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
) -> dict[str, object]:
    """Secondary progression chart at given age (1 day = 1 year)."""
    import math as _math

    birth_dt = _parse_birth_utc(birth_at)
    if not _math.isfinite(at_age) or not 0 <= at_age <= 120:
        raise HTTPException(status_code=422, detail="Tham số at_age phải trong khoảng 0–120.")
    chart = _call_astro(compute_progressed_chart, birth_dt, at_age_years=at_age, lat=lat, lon=lon)
    return {
        "birth_utc": birth_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "at_age": at_age,
        "ephemeris_source": "JPL DE440s",
        "chart": chart.to_dict(),
    }


@app.get("/api/progressed-moon-timeline")
def progressed_moon_timeline(
    birth_at: str,
    span_years: int = 90,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
    response: Response = None,  # type: ignore[assignment]
) -> dict[str, object]:
    """Progressed Moon's sign across a lifespan."""
    birth_dt = _parse_birth_utc(birth_at)
    span_years = _require_span_years(span_years)
    phases = _call_astro(compute_progressed_moon_timeline, birth_dt, span_years=span_years)
    # Phép tính tất định JPL DE440s; chỉ lưu đệm ở trình duyệt (private) vì query có birth_at.
    if response is not None:
        response.headers["Cache-Control"] = "private, max-age=86400"
    return {
        "birth_utc": birth_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "span_years": span_years,
        "ephemeris_source": "JPL DE440s",
        "phases": [p.to_dict() for p in phases],
    }


@app.get("/api/lunar-returns")
def lunar_returns(
    birth_at: str,
    from_at: str | None = None,
    count: int = 12,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
) -> dict[str, object]:
    """Next `count` lunar returns starting at or after `from_at` (default now)."""
    birth_dt = _parse_birth_utc(birth_at)
    from_dt = _parse_birth_utc(from_at) if from_at else None
    if not 1 <= count <= 60:
        raise HTTPException(status_code=422, detail="Tham số count phải trong khoảng 1–60.")
    rs = _call_astro(compute_lunar_returns, birth_dt, from_dt=from_dt, count=count, lat=lat, lon=lon)
    return {
        "birth_utc": birth_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "from_utc": from_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z") if from_dt else None,
        "count": count,
        "ephemeris_source": "JPL DE440s",
        "returns": [r.to_dict() for r in rs],
    }


@app.get("/api/solar-arc-hits")
def solar_arc_hits(
    birth_at: str,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
    span_years: int = 90,
) -> dict[str, object]:
    """Solar arc directions: arc'd planet aspects to natal points."""
    birth_dt = _parse_birth_utc(birth_at)
    span_years = _require_span_years(span_years)
    hits = _call_astro(compute_solar_arc_hits, birth_dt, lat=lat, lon=lon, span_years=span_years)
    return {
        "birth_utc": birth_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "span_years": span_years,
        "has_location": lat is not None and lon is not None,
        "ephemeris_source": "JPL DE440s",
        "hits": [h.to_dict() for h in hits],
    }


@app.get("/api/eclipses")
def eclipses_api(
    birth_at: str,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
    span_years: int = 90,
    only_activated: bool = True,
    response: Response = None,  # type: ignore[assignment]
) -> dict[str, object]:
    """Solar/lunar eclipses + activation against natal points."""
    birth_dt = _parse_birth_utc(birth_at)
    span_years = _require_span_years(span_years)
    es = _call_astro(compute_eclipses, birth_dt, lat=lat, lon=lon, span_years=span_years, only_activated=only_activated)
    # Phép tính tất định JPL DE440s; chỉ lưu đệm ở trình duyệt (private) vì query có birth_at.
    if response is not None:
        response.headers["Cache-Control"] = "private, max-age=86400"
    return {
        "birth_utc": birth_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "span_years": span_years,
        "only_activated": only_activated,
        "ephemeris_source": "JPL DE440s",
        "eclipses": [e.to_dict() for e in es],
    }


@app.get("/api/solar-returns")
def solar_returns(
    birth_at: str,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
    span_years: int = 90,
) -> dict[str, object]:
    """Compute exact Solar Return moments + chart for each year of life."""
    birth_dt = _parse_birth_utc(birth_at)
    span_years = _require_span_years(span_years)
    rs = _call_astro(compute_solar_returns, birth_dt, lat=lat, lon=lon, span_years=span_years)
    return {
        "birth_utc": birth_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "span_years": span_years,
        "has_location": lat is not None and lon is not None,
        "ephemeris_source": "JPL DE440s",
        "returns": [r.to_dict() for r in rs],
    }


@app.get("/api/life-timeline")
def life_timeline(
    birth_at: str,
    span_years: int = 90,
    lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    lon: float | None = Query(default=None, ge=-180.0, le=180.0),
) -> dict[str, object]:
    """Compute astrological life milestones from birth.

    Query params:
    - birth_at: ISO 8601 (UTC if no offset). E.g. "1985-07-20T03:30:00Z".
    - span_years: how far ahead to scan (default 90).
    """
    birth_dt = _parse_birth_utc(birth_at)
    span_years = _require_span_years(span_years)
    milestones = _call_astro(compute_life_timeline, birth_dt, span_years=span_years)
    return {
        "birth_utc": birth_dt.replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "span_years": span_years,
        "ephemeris_source": "JPL DE440s",
        "milestones": [m.to_dict() for m in milestones],
    }


@app.get("/api/planet-positions")
def planet_positions() -> dict[str, object]:
    return get_planet_positions()


@app.get("/api/gps-day")
def gps_day(
    birth_datetime_local: str,
    target_date: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    min_score: int = 55,
) -> dict[str, object]:
    """Compute GPS recommendations for a specific date (preview, no persistence)."""
    from datetime import date as _date

    tz = _normalize_timezone(timezone)
    if not 0 <= min_score <= 100:
        raise HTTPException(status_code=422, detail="min_score phải trong khoảng 0–100.")
    try:
        natal = compute_natal_hexagram(str(birth_datetime_local).strip(), tz)
        target = _date.fromisoformat(str(target_date).strip())
        gps = compute_gps_day(natal, target, tz, min_score_for_trigger=min_score)
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh, ngày đích hoặc múi giờ không hợp lệ.") from exc
    return gps.to_dict()


@app.post("/api/gps-pre-register")
def gps_pre_register(payload: dict, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """Pre-register every trigger of a future GPS day as immutable predictions.

    payload: { birth_datetime_local, target_date, timezone, min_score }
    """
    from datetime import date as _date

    birth_datetime_local = payload.get("birth_datetime_local")
    target_date = payload.get("target_date")
    timezone = _normalize_timezone(payload.get("timezone"))
    if not birth_datetime_local or not target_date:
        return {"status": "error", "message": "birth_datetime_local and target_date required"}
    min_score = _strict_int_in_range(payload.get("min_score"), 70, 0, 100, "min_score")
    try:
        natal = compute_natal_hexagram(str(birth_datetime_local).strip(), timezone)
        target = _date.fromisoformat(str(target_date).strip())
        gps = compute_gps_day(natal, target, timezone, min_score_for_trigger=min_score)
    except (TypeError, ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh, ngày đích hoặc múi giờ không hợp lệ.") from exc
    try:
        receipts = register_predictions(gps, owner_user_id=str(caller["user_id"]))
    except GpsDisabledError as e:
        return {"status": "gps_disabled", "message": str(e), "runtime_mode": gps.runtime_mode}
    except BackDatingError as e:
        return {"status": "back_dating_rejected", "message": str(e)}
    except DuplicatePredictionError as e:
        return {"status": "duplicate", "message": str(e)}
    return {
        "status": "registered",
        "profile_hash": gps.profile_hash,
        "for_date": gps.date_local,
        "registered_count": len(receipts),
        "receipts": receipts,
        "runtime_mode": gps.runtime_mode,
    }


@app.get("/api/gps-predictions")
def gps_predictions(
    profile_hash: str,
    status: str | None = None,
    limit: int = 200,
    caller: dict = Depends(require_caller),
) -> dict[str, object]:
    """List immutable predictions for a profile (scoped to caller)."""
    rows = list_predictions(
        profile_hash,
        status=status,
        limit=limit,
        owner_user_id=str(caller["user_id"]),
        is_owner=bool(caller.get("is_owner")),
    )
    return {"profile_hash": profile_hash, "count": len(rows), "predictions": rows}


@app.post("/api/gps-prediction-feedback")
def gps_prediction_feedback(payload: dict, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """Submit feedback for an expired prediction.

    payload: { prediction_id, response_enum, confidence_enum, actual_outcome }
    """
    prediction_id = payload.get("prediction_id")
    response_enum = payload.get("response_enum")
    confidence_enum = payload.get("confidence_enum", "unsure")
    actual_outcome = payload.get("actual_outcome")
    if not prediction_id or not response_enum:
        return {"status": "error", "message": "prediction_id and response_enum required"}
    try:
        receipt = submit_feedback(
            prediction_id,
            response_enum,
            confidence_enum,
            actual_outcome,
            owner_user_id=str(caller["user_id"]),
            is_owner=bool(caller.get("is_owner")),
        )
    except PredictionAccessError as e:
        raise HTTPException(status_code=403, detail=str(e)) from e
    except FeedbackTooEarlyError as e:
        return {"status": "too_early", "message": str(e)}
    except PredictionLogError as e:
        return {"status": "error", "message": str(e)}
    except ValueError as e:
        return {"status": "invalid_input", "message": str(e)}
    return {"status": "stored", **receipt}


@app.get("/api/gps-accuracy")
def gps_accuracy(profile_hash: str, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """Rolling accuracy metrics for a profile's GPS predictions (scoped to caller)."""
    return compute_accuracy_stats(
        profile_hash,
        owner_user_id=str(caller["user_id"]),
        is_owner=bool(caller.get("is_owner")),
    )


def _normalize_timezone(raw: object) -> str:
    if raw is None:
        return "Asia/Ho_Chi_Minh"
    if not isinstance(raw, str):
        raise HTTPException(status_code=422, detail="Múi giờ không hợp lệ.")
    return raw.strip() or "Asia/Ho_Chi_Minh"


def _strict_int_in_range(raw: object, default: int, lo: int, hi: int, label: str) -> int:
    val = default if raw is None else raw
    if isinstance(val, bool) or not isinstance(val, int):
        raise HTTPException(status_code=422, detail=f"{label} phải là số nguyên.")
    if not lo <= val <= hi:
        raise HTTPException(status_code=422, detail=f"{label} phải trong khoảng {lo}–{hi}.")
    return val


def _parse_family_members(raw: object) -> list:
    if not raw:
        return []
    if not isinstance(raw, list):
        raise HTTPException(status_code=422, detail="Danh sách members phải là mảng.")
    members: list = []
    for m in raw:
        if not isinstance(m, dict):
            raise HTTPException(status_code=422, detail="Mỗi phần tử trong members phải là đối tượng JSON.")
        role = m.get("role", "self")
        name = m.get("name", "")
        if not isinstance(role, str) or not isinstance(name, str):
            raise HTTPException(status_code=422, detail="Trường role/name của thành viên phải là chuỗi.")
        if "birth_year" not in m:
            raise HTTPException(status_code=422, detail="Thiếu birth_year cho thành viên gia đình.")
        birth_year = _strict_int_in_range(m.get("birth_year"), 0, 1, 9999, "birth_year")
        member_tz = _normalize_timezone(m.get("timezone"))
        try:
            ZoneInfo(doi_gio.mui_hien_tai(member_tz))
        except (ZoneInfoNotFoundError, KeyError, ValueError) as exc:
            raise HTTPException(status_code=422, detail="Múi giờ thành viên không hợp lệ.") from exc
        member_dt = m.get("birth_datetime_local")
        if member_dt is not None:
            if not isinstance(member_dt, str):
                raise HTTPException(status_code=422, detail="birth_datetime_local thành viên phải là chuỗi.")
            member_dt = member_dt.strip() or None
            if member_dt:
                try:
                    datetime.fromisoformat(member_dt)
                except ValueError as exc:
                    raise HTTPException(status_code=422, detail="birth_datetime_local thành viên không hợp lệ.") from exc
        members.append(
            FamilyMember(
                role=role,
                name=name,
                birth_year=birth_year,
                birth_datetime_local=member_dt,
                timezone=member_tz,
            )
        )
    return members


def _parse_optional_start_dt(start_iso: str | None, timezone: str) -> datetime | None:
    """Chuyển chuỗi start_date tùy chọn kèm múi giờ hợp lệ; sai định dạng trả HTTP 422."""
    if start_iso is None:
        return None
    if not isinstance(start_iso, str):
        raise HTTPException(status_code=422, detail="Ngày bắt đầu không hợp lệ (định dạng YYYY-MM-DD).")
    cleaned = start_iso.strip()
    if not cleaned:
        return None
    try:
        tz = ZoneInfo(doi_gio.mui_hien_tai(timezone))
    except (ZoneInfoNotFoundError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Múi giờ không hợp lệ.") from exc
    try:
        parsed = datetime.fromisoformat(cleaned)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Ngày bắt đầu không hợp lệ (định dạng YYYY-MM-DD).") from exc
    return parsed.astimezone(tz) if parsed.tzinfo is not None else parsed.replace(tzinfo=tz)


@app.post("/api/van-trong-van-with-family")
def van_trong_van_with_family(payload: dict) -> dict[str, object]:
    """30-day outlook with optional family overlay per day.

    payload: {
      birth_datetime_local, timezone, start_date (YYYY-MM-DD), span_days,
      members: [...] (optional, same shape as /api/family-resonance)
    }
    """
    birth_local = payload.get("birth_datetime_local")
    timezone = _normalize_timezone(payload.get("timezone"))
    if not birth_local:
        raise HTTPException(status_code=422, detail="Thiếu ngày giờ sinh (birth_datetime_local).")
    span_days = _strict_int_in_range(payload.get("span_days"), 30, 1, 366, "span_days")

    start_dt = _parse_optional_start_dt(payload.get("start_date"), timezone)
    family = _parse_family_members(payload.get("members"))
    try:
        natal = compute_natal_hexagram(str(birth_local).strip(), timezone)
        result = compute_van_trong_van(
            natal,
            start_date=start_dt,
            span_days=span_days,
            timezone_name=timezone,
            family_members=family or None,
        )
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh, khoảng ngày hoặc múi giờ không hợp lệ.") from exc
    return {"status": "ok", **result.to_dict()}


@app.post("/api/gps-day-with-family")
def gps_day_with_family(payload: dict) -> dict[str, object]:
    """GPS preview for one date with optional family overlay per trigger."""
    from datetime import date as _date

    birth_local = payload.get("birth_datetime_local")
    target_date = payload.get("target_date")
    timezone = _normalize_timezone(payload.get("timezone"))
    if not birth_local or not target_date:
        raise HTTPException(status_code=422, detail="Thiếu ngày giờ sinh (birth_datetime_local) hoặc ngày mục tiêu (target_date).")
    min_score = _strict_int_in_range(payload.get("min_score"), 55, 0, 100, "min_score")
    family = _parse_family_members(payload.get("members"))
    try:
        target = _date.fromisoformat(str(target_date).strip())
        natal = compute_natal_hexagram(str(birth_local).strip(), timezone)
        gps = compute_gps_day(
            natal, target, timezone,
            min_score_for_trigger=min_score,
            family_members=family or None,
        )
    except (TypeError, ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Thông số ngày giờ, múi giờ hoặc điểm tối thiểu không hợp lệ.") from exc
    return {"status": "ok", **gps.to_dict()}


@app.post("/api/gps-pre-register-with-family")
def gps_pre_register_with_family(payload: dict, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """Pre-register predictions for a future date — family-aware variant."""
    from datetime import date as _date

    birth_local = payload.get("birth_datetime_local")
    target_date = payload.get("target_date")
    timezone = _normalize_timezone(payload.get("timezone"))
    if not birth_local or not target_date:
        raise HTTPException(status_code=422, detail="Thiếu ngày giờ sinh (birth_datetime_local) hoặc ngày mục tiêu (target_date).")
    min_score = _strict_int_in_range(payload.get("min_score"), 70, 0, 100, "min_score")
    family = _parse_family_members(payload.get("members"))
    try:
        target = _date.fromisoformat(str(target_date).strip())
        natal = compute_natal_hexagram(str(birth_local).strip(), timezone)
        gps = compute_gps_day(
            natal, target, timezone,
            min_score_for_trigger=min_score,
            family_members=family or None,
        )
    except (TypeError, ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Thông số ngày giờ, múi giờ hoặc điểm tối thiểu không hợp lệ.") from exc
    try:
        receipts = register_predictions(gps, owner_user_id=str(caller["user_id"]))
    except GpsDisabledError as e:
        return {"status": "gps_disabled", "message": str(e), "runtime_mode": gps.runtime_mode}
    except BackDatingError as e:
        return {"status": "back_dating_rejected", "message": str(e)}
    except DuplicatePredictionError as e:
        return {"status": "duplicate", "message": str(e)}
    return {
        "status": "registered",
        "profile_hash": gps.profile_hash,
        "for_date": gps.date_local,
        "registered_count": len(receipts),
        "receipts": receipts,
        "runtime_mode": gps.runtime_mode,
        "family_aware": bool(family),
    }


@app.post("/api/family-resonance")
def family_resonance(payload: dict) -> dict[str, object]:
    """Compute multi-actor household hexagram analysis.

    payload:
      {
        "members": [
          {"role": "self|spouse|child|parent|sibling|boss", "name": str,
           "birth_year": int,
           "birth_datetime_local": "YYYY-MM-DDTHH:MM:SS" (optional),
           "timezone": "Asia/Ho_Chi_Minh" (optional)},
          ...
        ],
        "wedding_datetime_local": "YYYY-MM-DDTHH:MM:SS" (optional),
        "wedding_timezone": "Asia/Ho_Chi_Minh" (optional)
      }
    """
    raw_members = payload.get("members")
    if not raw_members or not isinstance(raw_members, list):
        raise HTTPException(status_code=422, detail="Danh sách thành viên gia đình không được để trống.")
    members = _parse_family_members(raw_members)
    wedding_local = payload.get("wedding_datetime_local")
    wedding_tz = _normalize_timezone(payload.get("wedding_timezone"))
    try:
        ZoneInfo(doi_gio.mui_hien_tai(wedding_tz))
    except (ZoneInfoNotFoundError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Múi giờ cưới không hợp lệ.") from exc
    if wedding_local is not None:
        if not isinstance(wedding_local, str):
            raise HTTPException(status_code=422, detail="wedding_datetime_local phải là chuỗi ngày giờ hợp lệ.")
        wedding_local = wedding_local.strip() or None
        if wedding_local:
            try:
                datetime.fromisoformat(wedding_local)
            except ValueError as exc:
                raise HTTPException(status_code=422, detail="Ngày giờ cưới không hợp lệ.") from exc
    try:
        result = compute_family_resonance(
            members,
            wedding_datetime_local=wedding_local,
            wedding_timezone=wedding_tz,
        )
    except (TypeError, ValueError, KeyError, OverflowError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(status_code=422, detail="Thông tin thành viên hoặc ngày cưới không hợp lệ.") from exc
    return {"status": "ok", **result.to_dict()}


@app.get("/api/personal-quai")
def personal_quai(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict[str, object]:
    """Compute quẻ bản mệnh + 5 derived charts from birth Mai Hoa NNTT."""
    tz = _normalize_timezone(timezone)
    try:
        natal = compute_natal_hexagram(str(birth_datetime_local).strip(), tz)
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    return natal.to_dict()


@app.get("/api/van-trong-van")
def van_trong_van(
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    start_date: str | None = None,
    span_days: int = 30,
) -> dict[str, object]:
    """30-day forward outlook of compatibility with quẻ bản mệnh."""
    tz = _normalize_timezone(timezone)
    if not 1 <= span_days <= 366:
        raise HTTPException(status_code=422, detail="Số ngày span_days phải trong khoảng 1–366.")
    start_dt = _parse_optional_start_dt(start_date, tz)
    try:
        natal = compute_natal_hexagram(str(birth_datetime_local).strip(), tz)
        result = compute_van_trong_van(
            natal, start_date=start_dt, span_days=span_days, timezone_name=tz
        )
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh, khoảng ngày hoặc múi giờ không hợp lệ.") from exc
    return result.to_dict()


@app.get("/api/yi-narrative")
def yi_narrative(
    datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict[str, object]:
    """6-hexagram timeline narrative for the given moment (Mai Hoa NNTT)."""
    try:
        state = calculate_chronos_state(datetime_local, timezone)
    except (ValueError, ZoneInfoNotFoundError, OverflowError):
        raise HTTPException(status_code=422, detail="Ngày giờ hoặc múi giờ không hợp lệ.")
    n = build_narrative(state)
    return {
        "timezone": timezone,
        "local_datetime": state.local_datetime,
        "ganzhi": state.ganzhi.model_dump(),
        "lunar_date": state.almanac.lunar_date,
        **n.to_dict(),
    }


@app.get("/api/yi-diep-sequence")
def yi_diep_sequence(
    datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
    diep_count: int = Query(5, ge=1, le=12),
) -> dict[str, object]:
    """Lá/cánh hoa — N sub-hexagrams within an hour (default 5)."""
    try:
        seq = compute_diep_sequence_for_datetime(datetime_local, timezone, diep_count=diep_count)
    except (ValueError, ZoneInfoNotFoundError, OverflowError):
        raise HTTPException(
            status_code=422,
            detail="Ngày giờ, múi giờ hoặc số diệp không hợp lệ (số diệp phải là ước của 60 từ 1 đến 12: 1, 2, 3, 4, 5, 6, 10, 12).",
        )
    return {
        "timezone": timezone,
        **seq.to_dict(),
    }


@app.get("/api/hexagrams-master")
def hexagrams_master() -> dict[str, object]:
    records = [
        {
            "king_wen_index": item.king_wen_index,
            "legacy_binary_id": item.id,
            "name_vi": item.name_vi,
            "name_en": item.name_en,
            "binary": item.binary,
            "upper_trigram": item.upper_trigram,
            "lower_trigram": item.lower_trigram,
            "source_ref": item.source_ref,
        }
        for item in sorted(list_hexagrams(), key=lambda h: h.king_wen_index)
    ]
    return {"count": len(records), "records": records}


@app.get("/api/hexagram-text/{name_vi}")
def hexagram_text(name_vi: str) -> dict[str, object]:
    record = get_hexagram_text(name_vi)
    if not record:
        return {"status": "not_found", "name_vi": name_vi}
    return {"status": "ok", "record": record}


@app.get("/api/hexagram-interpretation-v2/{king_wen_index}")
def hexagram_interpretation_v2(king_wen_index: int) -> dict[str, object]:
    record = get_hexagram_interpretation_v2(king_wen_index=king_wen_index)
    if not record:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy quẻ số {king_wen_index}.")
    return {"status": "ok", "record": record}


@app.get("/api/hexagram-by-slug/{slug}")
def hexagram_by_slug(slug: str) -> dict[str, object]:
    """Resolve a hexagram slug (e.g. '3-thuy-loi-truan') to full interpretation."""
    from core.yi64.slugs import king_wen_from_slug, slug_for

    king_wen_index = king_wen_from_slug(slug)
    if king_wen_index is None:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy quẻ với mã '{slug}'.")
    record = get_hexagram_interpretation_v2(king_wen_index=king_wen_index)
    if not record:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy luận giải cho quẻ '{slug}'.")
    return {
        "status": "ok",
        "slug": slug,
        "canonical_slug": slug_for(king_wen_index),
        "king_wen_index": king_wen_index,
        "record": record,
    }


@app.get("/api/hexagram-slugs")
def hexagram_slugs() -> dict[str, object]:
    """Return the full {king_wen: slug} table — useful for client-side routing/sitemaps."""
    from core.yi64.slugs import slug_table

    return {"status": "ok", "slugs": slug_table()}


@app.get("/api/hexagram-source-coverage")
def hexagram_source_coverage() -> dict[str, object]:
    report = get_source_coverage()
    return {"status": "ok", "report": report}


@app.get("/api/hexagram-source-matrix")
def hexagram_source_matrix() -> dict[str, object]:
    report = get_source_matrix()
    return {"status": "ok", "report": report}


@app.get("/api/hexagram-auto-audit")
def hexagram_auto_audit() -> dict[str, object]:
    report = get_auto_audit_report()
    return {"status": "ok", "report": report}


@app.get("/api/calendar-leap-month")
def calendar_leap_month(year: int) -> dict[str, int | None]:
    if year < 1900 or year > 2100:
        raise HTTPException(status_code=422, detail="Năm phải nằm trong khoảng 1900–2100.")
    return {"year": year, "leap_month": leap_month_of_year(year)}


def _parse_required_local_datetime(value: str | None, tz_name: str) -> datetime:
    if value is None or not str(value).strip():
        raise HTTPException(status_code=422, detail="Vui lòng nhập ngày giờ hợp lệ.")
    try:
        return parse_local_datetime(str(value).strip(), tz_name)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Định dạng ngày giờ hoặc múi giờ chưa hợp lệ.") from exc


def _chuan_hoa_gioi_tinh_ha_lac(raw: str | None) -> str:
    import unicodedata

    val = unicodedata.normalize("NFC", str(raw or "")).strip().lower()
    if val == "nam":
        return "nam"
    if val in ("nữ", "nu"):
        return "nữ"
    raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.")


@app.post("/api/calendar-convert")
def calendar_convert(request: CalendarConvertRequest) -> dict[str, object]:
    local_dt = _parse_required_local_datetime(request.datetime_local, request.timezone)
    zone = local_dt.tzinfo
    tz_offset_hours = local_dt.utcoffset().total_seconds() / 3600 if local_dt.utcoffset() else 7.0

    if request.source_calendar == "solar":
        if not (1850 <= local_dt.year <= 2149):
            raise HTTPException(
                status_code=422,
                detail="Ngày dương lịch phải nằm trong khoảng năm 1850–2149.",
            )
        try:
            lunar = solar_to_lunar(local_dt.day, local_dt.month, local_dt.year, tz_offset_hours)
        except (ValueError, OverflowError, KeyError) as exc:
            raise HTTPException(status_code=422, detail="Ngày dương lịch không hợp lệ.") from exc
        if not (1 <= lunar.day <= 30 and 1 <= lunar.month <= 12):
            raise HTTPException(status_code=422, detail="Ngày dương lịch ngoài biên quy đổi.")
        tz_suffix = local_dt.replace(microsecond=0).isoformat()[19:]
        converted_iso = (
            f"{lunar.year:04d}-{lunar.month:02d}-{lunar.day:02d}"
            f"T{local_dt.hour:02d}:{local_dt.minute:02d}:{local_dt.second:02d}{tz_suffix}"
        )
        res_payload: dict[str, object] = {
            "source_calendar": "solar",
            "target_calendar": "lunar",
            "source_datetime_local": local_dt.replace(microsecond=0).isoformat(),
            "converted_datetime_local": converted_iso,
            "is_leap_month": lunar.is_leap,
            "timezone": request.timezone,
            "ziwei_school": ZIWEI_SCHOOL,
            "ziwei_ruleset_id": ZIWEI_RULESET_ID,
        }
        if local_dt.hour >= 23:
            from datetime import timedelta as _td

            try:
                nxt = local_dt.date() + _td(days=1)
                lunar_zi = solar_to_lunar(nxt.day, nxt.month, nxt.year, tz_offset_hours)
            except (ValueError, OverflowError, KeyError) as exc:
                raise HTTPException(status_code=422, detail="Ngày dương lịch ngoài biên quy đổi.") from exc
            civil_s = f"{lunar.day:02d}/{lunar.month:02d}{' nhuận' if lunar.is_leap else ''}/{lunar.year}"
            zi_s = f"{lunar_zi.day:02d}/{lunar_zi.month:02d}{' nhuận' if lunar_zi.is_leap else ''}/{lunar_zi.year}"
            res_payload["early_zi_lunar_date"] = zi_s
            res_payload["early_zi_note"] = (
                f"Âm lịch dân sự {civil_s} · theo phép Tý sớm (từ 23:00) khi lập lá số tính sang {zi_s}."
            )
        return res_payload

    if not (1850 <= local_dt.year <= 2149):
        raise HTTPException(
            status_code=422,
            detail="Ngày âm lịch phải nằm trong khoảng năm 1850–2149.",
        )
    try:
        day, month, year = lunar_to_solar(
            local_dt.day,
            local_dt.month,
            local_dt.year,
            request.is_leap_month,
            tz_offset_hours,
        )
    except ValueError as exc:
        msg = str(exc)
        if "Invalid lunar leap month" in msg:
            msg = "Tháng này không phải tháng nhuận của năm âm lịch đã chọn."
        raise HTTPException(status_code=400, detail=msg) from exc
    converted = datetime(year, month, day, local_dt.hour, local_dt.minute, local_dt.second, tzinfo=zone)
    return {
        "source_calendar": "lunar",
        "target_calendar": "solar",
        "source_datetime_local": local_dt.replace(microsecond=0).isoformat(),
        "converted_datetime_local": converted.replace(microsecond=0).isoformat(),
        "is_leap_month": request.is_leap_month,
        "timezone": request.timezone,
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
    }


@app.post("/api/compare-basic")
def compare_basic(request: CompareBasicRequest) -> dict[str, object]:
    birth_str = (request.birth_datetime_local or "").strip()
    local_dt = _parse_required_local_datetime(birth_str, request.timezone)
    utc_dt = local_dt.astimezone(timezone.utc)
    chronos = calculate_chronos_state(birth_str, request.timezone)
    planets = get_earth_position(utc_dt)

    earth = next((planet for planet in planets.get("planets", []) if planet.get("name_vi") == "Trái Đất"), None)
    moon_name_map = {
        "new_moon": "Sóc",
        "waxing_crescent": "Trăng non",
        "first_quarter": "Thượng huyền",
        "waxing_gibbous": "Trăng gần tròn",
        "full_moon": "Vọng",
        "waning_gibbous": "Trăng khuyết dần",
        "last_quarter": "Hạ huyền",
        "waning_crescent": "Tàn nguyệt",
    }
    moon_phase_label = moon_name_map.get(chronos.moon_phase.name, chronos.moon_phase.name)
    score = 0
    checks = []

    checks.append(
        {
            "id": "time_frame",
            "label": "Khung thời gian",
            "status": "matched",
            "detail": f"{chronos.ganzhi.hour} · {chronos.solar_term.name_vi}",
        }
    )
    score += 1

    moon_status = "matched" if chronos.moon_phase.illumination >= 0 else "unknown"
    checks.append(
        {
            "id": "moon_phase",
            "label": "Pha Trăng",
            "status": moon_status,
            "detail": f"{moon_phase_label} ({chronos.moon_phase.illumination:.3f})",
        }
    )
    score += 1 if moon_status == "matched" else 0

    # NASA lỗi → collector trả vị trí XẤP XỈ cục bộ (`stale`): Trái Đất lệch tới 13°, hành tinh
    # khác lệch 67–157° so với lịch thiên văn. Số đó không được ghi "matched", không cộng điểm
    # tin cậy, và không in ra như một số đo.
    earth_measured = bool(earth) and not planets.get("stale")
    earth_status = "matched" if earth_measured else "unknown"
    if earth_measured:
        earth_detail = f"r={earth['distance_au']:.4f} AU, lon={earth['ecliptic_longitude_deg']:.2f}°"
    elif earth:
        earth_detail = "Chưa lấy được số liệu NASA lúc này — chưa đối chiếu được"
    else:
        earth_detail = "Không có dữ liệu Trái Đất"
    checks.append(
        {
            "id": "earth_position",
            "label": "Vector Trái Đất",
            "status": earth_status,
            "detail": earth_detail,
        }
    )
    score += 1 if earth_measured else 0

    checks.append(
        {
            "id": "almanac_consistency",
            "label": "Lịch vạn niên cơ bản",
            "status": "matched",
            "detail": f"Âm lịch {chronos.almanac.lunar_date} · Trực {chronos.almanac.truc_of_day} · {chronos.almanac.weekday_vi}",
        }
    )
    score += 1

    status_vi_map = {"matched": "Khớp", "mismatch": "Lệch", "unknown": "Chưa rõ"}
    confidence = round(score / max(len(checks), 1), 3)
    report_lines = [
        "# Báo cáo so sánh cơ bản",
        f"- Hệ quy chiếu: {ZIWEI_RULESET_LABEL}",
        f"- Thời điểm sinh: {local_dt.replace(microsecond=0).isoformat()}",
        f"- Múi giờ: {request.timezone}",
        f"- Nguồn thiên văn: {planets.get('source', 'UNKNOWN')}",
        f"- Lịch vạn niên: âm lịch {chronos.almanac.lunar_date} · trực {chronos.almanac.truc_of_day}",
        "",
    ]
    for check in checks:
        lbl = status_vi_map.get(str(check["status"]), str(check["status"]))
        report_lines.append(f"- [{lbl}] {check['label']}: {check['detail']}")

    return {
        "birth_datetime_local": local_dt.replace(microsecond=0).isoformat(),
        "timezone": request.timezone,
        "location_ref": request.location_ref,
        "confidence": confidence,
        "checks": checks,
        "report_markdown": "\n".join(report_lines),
        "algorithm_version": ALGORITHM_VERSION,
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
        "ziwei_ruleset_label": ZIWEI_RULESET_LABEL,
    }


@app.post("/api/personal-profile")
def personal_profile(request: PersonalProfileRequest) -> dict[str, object]:
    # Guard: guest / chưa có active person → birth rỗng → tránh 500 (fromisoformat '')
    if not (request.birth_datetime_local or "").strip():
        return {"error": "no_birth", "message": "Chưa có dữ liệu sinh thần để tính cộng hưởng cá nhân."}
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from api.schemas import normalize_gender_nfc

    if request.gender_optional is not None and str(request.gender_optional).strip():
        g_norm = normalize_gender_nfc(request.gender_optional)
        if g_norm not in ("nam", "nữ"):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.")
    try:
        ZoneInfo(doi_gio.mui_hien_tai(request.timezone))
        profile = BirthProfile(**request.model_dump())
        personal_vector = build_personal_vector(profile)
        universe = build_universe_snapshot(timezone_name=request.timezone)
    except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    sync_score = calculate_sync_score(personal_vector, universe["scores"])
    user_id = f"user_{uuid4().hex}"
    store_json("user_profile", "user_id", {**request.model_dump(), **personal_vector}, ALGORITHM_VERSION, key=user_id)
    store_json("personal_profile_cache", "user_id", personal_vector, ALGORITHM_VERSION, key=user_id)
    prompts = []
    for prompt in generate_milestone_prompts(profile):
        row = {**prompt, "user_id": user_id, "algorithm_version": ALGORITHM_VERSION}
        store_json("milestone_prompt", "prompt_id", row, ALGORITHM_VERSION, key=prompt["prompt_id"])
        prompts.append(prompt)
    return {
        "user_id": user_id,
        "personal_vector": {
            "five_element_bias": personal_vector["five_element_bias"],
            "pillar_summary": personal_vector["pillar_summary"],
        },
        "sync_score": sync_score,
        "milestone_prompts": prompts,
        "algorithm_version": ALGORITHM_VERSION,
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
        "ziwei_ruleset_label": ZIWEI_RULESET_LABEL,
    }


@app.post("/api/feedback")
def feedback(request: FeedbackRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    payload = {
        **request.model_dump(),
        "user_id": str(caller["user_id"]),
        "algorithm_version": ALGORITHM_VERSION,
    }
    feedback_id = store_json("feedback_event", "feedback_id", payload, ALGORITHM_VERSION, key=f"f_{uuid4().hex}")
    return {"status": "stored", "feedback_id": feedback_id, "algorithm_version": ALGORITHM_VERSION}


@app.post("/api/luc-hao/cast")
def luc_hao_cast(request: LucHaoCastRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    result = cast_luc_hao(
        datetime_local=request.datetime_local,
        timezone=request.timezone,
        question_text=request.question_text,
        interaction=InteractionSignal(**request.interaction_signal.model_dump()),
    )
    return {
        "timezone": request.timezone,
        "algorithm_version": ALGORITHM_VERSION,
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
        "ziwei_ruleset_label": ZIWEI_RULESET_LABEL,
        "luc_hao_state": result,
    }


@app.post("/api/luc-hao/save-case")
def luc_hao_save_case(request: LucHaoSaveCaseRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    payload = {
        "user_id": str(caller["user_id"]),
        "question_text": request.question_text,
        "timezone": request.timezone,
        "luc_hao_state": request.luc_hao_state,
        "interaction_signal": request.interaction_signal.model_dump(),
        "saved_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    case_id = store_json("luc_hao_case", "case_id", payload, ALGORITHM_VERSION, key=f"lh_{uuid4().hex}")
    return {"status": "stored", "case_id": case_id, "algorithm_version": ALGORITHM_VERSION}


@app.post("/api/luc-hao/feedback")
def luc_hao_feedback(request: LucHaoFeedbackRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    payload = {
        **request.model_dump(),
        "user_id": str(caller["user_id"]),
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    feedback_id = store_json("luc_hao_feedback", "feedback_id", payload, ALGORITHM_VERSION, key=f"lf_{uuid4().hex}")
    return {"status": "stored", "feedback_id": feedback_id, "algorithm_version": ALGORITHM_VERSION}


@app.post("/api/lien-hoa/cast")
def lien_hoa_cast(request: LienHoaCastRequest) -> dict[str, object]:
    raw_birth = (request.birth_datetime_local or "").strip()
    bt_chart = None
    tz_now = None
    cast_raw = None
    if raw_birth:
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
        from core import doi_gio
        from engine.bat_tu import cast_bat_tu

        tz_birth = (request.timezone or "Asia/Ho_Chi_Minh").strip() or "Asia/Ho_Chi_Minh"
        try:
            tz_now = doi_gio.mui_hien_tai(tz_birth)
            ZoneInfo(doi_gio.mui_hien_tai(tz_birth))
        except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
            raise HTTPException(status_code=422, detail="Múi giờ không hợp lệ.") from exc
        try:
            bt_chart = cast_bat_tu(
                birth_datetime_local=raw_birth,
                timezone=tz_birth,
                gender=request.gender,
            )
            cast_raw = (request.cast_datetime_local or "").strip() or None
        except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
            raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc giờ gieo quẻ không hợp lệ.") from exc

    result = cast_lien_hoa(
        number_right_hand=request.number_right_hand,
        number_left_hand=request.number_left_hand,
        question_text=request.question_text,
        gender=request.gender,
    )
    resp: dict[str, object] = {
        "algorithm_version": ALGORITHM_VERSION,
        "ziwei_school": ZIWEI_SCHOOL,
        "ziwei_ruleset_id": ZIWEI_RULESET_ID,
        "ziwei_ruleset_label": ZIWEI_RULESET_LABEL,
        "lien_hoa_state": result,
    }
    if bt_chart is not None and tz_now is not None:
        from zoneinfo import ZoneInfoNotFoundError
        from engine.lien_hoa.cross import cross_check_lien_hoa_bat_tu

        try:
            resp["bat_tu_cross"] = cross_check_lien_hoa_bat_tu(
                result,
                bt_chart,
                cast_datetime_local=cast_raw,
                timezone=tz_now,
            )
        except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
            raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc giờ gieo quẻ không hợp lệ.") from exc
    return resp


@app.get("/api/mai-hoa/day-hours")
def mai_hoa_day_hours(
    date: str,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict[str, object]:
    """Lập trọn 12 quẻ Mai Hoa cho 12 canh giờ (Tý → Hợi) của một ngày dương lịch (0-LLM, Zero-PII)."""
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    from core import doi_gio
    from engine.mai_hoa.cast import cast_mai_hoa_day_hours

    tz_raw = (timezone or "Asia/Ho_Chi_Minh").strip() or "Asia/Ho_Chi_Minh"
    tz_clean = doi_gio.mui_hien_tai(tz_raw)
    try:
        ZoneInfo(doi_gio.mui_hien_tai(tz_raw))
    except (ZoneInfoNotFoundError, ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Múi giờ không hợp lệ.") from exc
    try:
        rows = cast_mai_hoa_day_hours(date, timezone=tz_clean)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Ngày phải đúng định dạng YYYY-MM-DD.") from exc
    return {
        "status": "ok",
        "date": str(date).strip(),
        "timezone": tz_clean,
        "hours": rows,
    }


# ─── Thần Số Học (Numerology) ────────────────────────────────────────────────


class ThanSoCastRequest(BaseModel):
    name: str
    birth_date: str  # 'YYYY-MM-DD'
    system: str = "pythagorean"  # 'pythagorean' | 'chaldean'
    include_chaldean: bool = True
    include_dong_phuong: bool = False
    target_year: int | None = Field(default=None, ge=1900, le=2100)
    target_month: int | None = Field(default=None, ge=1, le=12)
    target_day: int | None = Field(default=None, ge=1, le=31)
    current_name: str | None = None
    name_order: str = "vn"  # 'vn' | 'western'
    as_of: str | None = None  # 'YYYY-MM-DD'


def _require_iso_date(raw: str, label: str = "Ngày sinh") -> str:
    """Kiểm nhanh chuỗi YYYY-MM-DD trước khi gọi engine/PDF để trả HTTP 422 sớm."""
    from datetime import date as _date

    cleaned = str(raw or "").strip()
    try:
        _date.fromisoformat(cleaned)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=f"{label} không hợp lệ (định dạng YYYY-MM-DD).") from exc
    return cleaned


@app.post("/api/than-so/cast")
def than_so_cast(request: ThanSoCastRequest) -> dict[str, object]:
    """Lập lá số Thần Số Học Pythagoras từ TÊN + NGÀY SINH.

    Paradigm đọc đồng dạng (Iron Rule #4/#6) — KHÔNG predict.
    """
    from engine.than_so import cast_than_so

    birth_date = _require_iso_date(request.birth_date)
    if request.target_day is not None:
        import calendar as _cal
        from datetime import date as _date_ts

        if request.as_of is not None and str(request.as_of).strip():
            as_of_dt = _date_ts.fromisoformat(_require_iso_date(request.as_of, "Ngày mốc"))
        else:
            as_of_dt = _date_ts.today()
        chk_year = request.target_year if request.target_year is not None else as_of_dt.year
        chk_month = request.target_month if request.target_month is not None else as_of_dt.month
        max_day = _cal.monthrange(chk_year, chk_month)[1]
        if request.target_day > max_day:
            raise HTTPException(
                status_code=422,
                detail=f"Ngày mục tiêu không hợp lệ (tháng {chk_month}/{chk_year} chỉ có {max_day} ngày).",
            )
    try:
        from engine.than_so.public_clean import sanitize_than_so_obj

        return sanitize_than_so_obj(
            cast_than_so(
                name=request.name,
                birth_date=birth_date,
                system=request.system,
                include_chaldean=request.include_chaldean,
                include_dong_phuong=request.include_dong_phuong,
                target_year=request.target_year,
                target_month=request.target_month,
                target_day=request.target_day,
                current_name=request.current_name,
                name_order=request.name_order,
                as_of=request.as_of,
            )
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Thông tin họ tên hoặc ngày sinh không hợp lệ.") from exc


@app.get("/api/than-so/glossary")
def than_so_glossary() -> dict[str, object]:
    """Bảng ý nghĩa số 1-9 + master 11/22/33 (cho UI tra cứu)."""
    from engine.than_so.constants import METHOD_ID, number_meanings
    from engine.than_so.public_clean import sanitize_than_so_obj

    return sanitize_than_so_obj({"method_id": METHOD_ID, "numbers": number_meanings()})


class ThanSoPdfRequest(BaseModel):
    name: str
    birth_date: str
    current_name: str | None = None
    name_order: str = "vn"
    target_year: int | None = Field(default=None, ge=1900, le=2100)


@app.post("/api/than-so/report-pdf")
def than_so_report_pdf(request: ThanSoPdfRequest):
    """Xuất PDF lá số Thần Số Học Pythagoras — artifact báo cáo."""
    from fastapi.responses import Response

    birth_date = _require_iso_date(request.birth_date)
    from engine.than_so.report_pdf import generate_than_so_pdf, safe_filename

    try:
        pdf_bytes = generate_than_so_pdf(
            name=request.name,
            birth_date=birth_date,
            current_name=request.current_name,
            name_order=request.name_order,
            target_year=request.target_year,
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Thông tin họ tên hoặc ngày sinh không hợp lệ.") from exc
    filename = safe_filename(request.name, birth_date)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
        },
    )


class ThanSoCompatRequest(BaseModel):
    name_a: str
    birth_date_a: str
    name_b: str
    birth_date_b: str
    name_order_a: str = "vn"
    name_order_b: str = "vn"
    relationship_type: str = Field(default="partner", max_length=40)  # spouse|partner|family|colleague|friend
    target_year: int | None = Field(default=None, ge=1900, le=2100)


@app.post("/api/than-so/compatibility")
def than_so_compatibility(request: ThanSoCompatRequest) -> dict[str, object]:
    """So sánh tương hợp Pythagoras (multi-aspect) — đọc đồng dạng, không predict."""
    from engine.than_so.compatibility import analyze_compatibility

    birth_date_a = _require_iso_date(request.birth_date_a, "Ngày sinh người A")
    birth_date_b = _require_iso_date(request.birth_date_b, "Ngày sinh người B")
    try:
        from engine.than_so.public_clean import sanitize_than_so_obj

        return sanitize_than_so_obj(
            analyze_compatibility(
                name_a=request.name_a,
                birth_date_a=birth_date_a,
                name_b=request.name_b,
                birth_date_b=birth_date_b,
                name_order_a=request.name_order_a,
                name_order_b=request.name_order_b,
                relationship_type=request.relationship_type,
                target_year=request.target_year,
            )
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Thông tin họ tên hoặc ngày sinh không hợp lệ.") from exc


@app.post("/api/than-so/compatibility-pdf")
def than_so_compatibility_pdf(request: ThanSoCompatRequest):
    """Xuất PDF báo cáo tương hợp Pythagoras."""
    from fastapi.responses import Response

    birth_date_a = _require_iso_date(request.birth_date_a, "Ngày sinh người A")
    birth_date_b = _require_iso_date(request.birth_date_b, "Ngày sinh người B")
    from engine.than_so.compatibility import analyze_compatibility
    from engine.than_so.report_pdf import generate_compatibility_pdf, safe_compat_filename

    try:
        report = analyze_compatibility(
            name_a=request.name_a,
            birth_date_a=birth_date_a,
            name_b=request.name_b,
            birth_date_b=birth_date_b,
            name_order_a=request.name_order_a,
            name_order_b=request.name_order_b,
            relationship_type=request.relationship_type,
            target_year=request.target_year,
        )
        pdf_bytes = generate_compatibility_pdf(report)
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Thông tin họ tên hoặc ngày sinh không hợp lệ.") from exc
    filename = safe_compat_filename(request.name_a, request.name_b)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
        },
    )


def _is_gender_error(exc: Exception) -> bool:
    """Chỉ nhận đúng lỗi giới tính do engine phát ra, tránh bắt nhầm input chứa chữ 'gender'."""
    return isinstance(exc, ValueError) and str(exc).startswith("gender must be ")


def _validate_gender_alias(v: object) -> str:
    """Chuẩn hóa giới tính NFC (nam/male/m hoặc nữ/nu/female/f); từ chối giá trị lạ."""
    g = normalize_gender_nfc(v)
    if g in ("nam", "male", "m"):
        return "nam"
    if g in ("nữ", "nu", "female", "f"):
        return "nữ"
    raise ValueError("Giới tính chỉ nhận 'nam' hoặc 'nữ'.")


@app.post("/api/bat-tu/cast")
def bat_tu_cast(request: BatTuCastRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """Cast a Bát Tự chart (Tứ trụ + Thập thần + Ngũ hành balance)."""
    from engine.bat_tu import cast_bat_tu
    from core.true_solar_time import province_mien, resolve_longitude

    try:
        result = cast_bat_tu(
            birth_datetime_local=request.birth_datetime_local,
            timezone=request.timezone,
            gender=request.gender,
            birth_longitude=resolve_longitude(
                birth_longitude=request.birth_longitude, birth_province=request.birth_province
            ),
            birth_mien=province_mien(request.birth_province),
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        if _is_gender_error(exc):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "bat_tu_state": sanitize_bat_tu_public(result),
    }


class BatTuLuanGiaiRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: str = "nam"
    current_age: int | None = Field(default=None, ge=0, le=150)  # for Đại Vận current cycle detection
    reference_year: int = Field(default=2027, ge=1, le=9999)
    # Nơi sinh (tuỳ chọn): có thì trụ giờ tính theo giờ mặt trời thật, như cổng /api/bat-tu/cast.
    birth_province: str | None = None
    birth_longitude: float | None = None

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)

    @field_validator("reference_year", mode="before")
    @classmethod
    def _validate_reference_year(cls, value: object) -> object:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("reference_year phải là số nguyên trong khoảng 1–9999.")
        return value


class BatTuLuuNienRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: str = "nam"
    current_age: int | None = Field(default=None, ge=0, le=150)
    target_year: int | None = Field(default=None, ge=1900, le=2100)  # default = current year
    include_luu_nguyet: bool = True
    # Nơi sinh (tuỳ chọn): có thì trụ giờ tính theo giờ mặt trời thật, như cổng /api/bat-tu/cast.
    birth_province: str | None = None
    birth_longitude: float | None = None

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


class BatTuLifeDomainRequest(BaseModel):
    """Generic request for Hôn nhân / Sự nghiệp endpoints."""
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: str = "nam"
    # Nơi sinh (tuỳ chọn): có thì trụ giờ tính theo giờ mặt trời thật, như cổng /api/bat-tu/cast.
    birth_province: str | None = None
    birth_longitude: float | None = None

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


def _lap_la_bat_tu(request) -> dict:
    """Lập lá Tứ Trụ cho các cổng luận: cùng một cách với cổng /api/bat-tu/cast, kể cả phần nơi sinh."""
    from core.true_solar_time import province_mien, resolve_longitude
    from engine.bat_tu import cast_bat_tu

    tinh = getattr(request, "birth_province", None)
    try:
        return cast_bat_tu(
            birth_datetime_local=request.birth_datetime_local,
            timezone=request.timezone,
            gender=request.gender,
            birth_longitude=resolve_longitude(birth_longitude=getattr(request, "birth_longitude", None), birth_province=tinh),
            birth_mien=province_mien(tinh),
        )
    except (ValueError, KeyError, OverflowError, ZoneInfoNotFoundError) as exc:
        if _is_gender_error(exc):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc


@app.post("/api/bat-tu/luan-giai")
def bat_tu_luan_giai(request: BatTuLuanGiaiRequest) -> dict[str, object]:
    """Luận giải tổng hợp Bát Tự — synthesize Tứ Trụ + Thập Thần + Cách Cục +
    Trường Sinh + Đại Vận + Dụng Thần into a paradigm-tone narrative.

    Source: Thiệu Vĩ Hoa & Trần Viên — Dự đoán theo Tứ trụ (Chương 1-3).
    Paradigm: Tử Bình KHÔNG predict, đọc đồng dạng → tri mệnh → Bổ cân bằng.
    """
    from engine.bat_tu import cast_bat_tu, compose_luan_giai

    state = _lap_la_bat_tu(request)
    # Không gửi tuổi thì lấy tuổi máy đại vận đã tính (tuổi tròn theo ngày sinh), không tự trừ năm ở đây.
    age = request.current_age
    if age is None:
        age = (state.get("dai_van") or {}).get("current_age")

    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    luan = compose_luan_giai(state, current_age=age, reference_year=request.reference_year)
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "bat_tu_state": state,
        "luan_giai": luan,
    })


@app.post("/api/bat-tu/luu-nien")
def bat_tu_luu_nien(request: BatTuLuuNienRequest) -> dict[str, object]:
    """Lưu Niên — phân tích năm hiện tại đi qua lá số + 12 tháng (Lưu Nguyệt).

    Source: Thiệu Vĩ Hoa & Trần Viên — Dự đoán theo Tứ trụ.
    Paradigm: Lưu Niên phản chiếu cấu hình khí năm hiện tại, KHÔNG predict.
    """
    from engine.bat_tu import analyze_luu_nien, cast_bat_tu

    state = _lap_la_bat_tu(request)
    # Không gửi tuổi thì máy lưu niên tự lấy: năm đang xét trừ năm sinh, cả hai tính theo trụ năm (tr. 652).
    luu = analyze_luu_nien(
        state,
        current_age=request.current_age,
        target_year=request.target_year,
        timezone=request.timezone,
        include_luu_nguyet=request.include_luu_nguyet,
    )
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "bat_tu_state": state,
        "luu_nien": luu,
    })


@app.post("/api/bat-tu/hon-nhan")
def bat_tu_hon_nhan(request: BatTuLifeDomainRequest) -> dict[str, object]:
    """Hôn nhân — phân tích Cung Phối + Tài/Quan tinh + Đào hoa + thời điểm.

    Paradigm: KHÔNG dự đoán lấy ai/khi nào — đọc cấu trúc khí.
    Source: Thiệu Vĩ Hoa Q. 4-6.
    """
    from engine.bat_tu import analyze_hon_nhan, cast_bat_tu

    state = _lap_la_bat_tu(request)
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    hn = analyze_hon_nhan(state)
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "bat_tu_state": state,
        "hon_nhan": hn,
    })


class GieoDuyenProfileRequest(BaseModel):
    birth_year: int = Field(ge=1800, le=2200)
    gender: str = "nam"

    _norm_gender = field_validator("gender", mode="before")(_validate_gender_alias)


class CompatibleYearsRequest(BaseModel):
    birth_year: int = Field(ge=1800, le=2200)
    gender: Optional[str] = None
    span: int = Field(default=10, ge=1, le=100)
    top: int = Field(default=6, ge=1, le=50)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


class MarriageYearsRequest(BaseModel):
    birth_datetime_local: str
    gender: Literal["nam", "nữ"] = "nam"
    timezone: str = "Asia/Ho_Chi_Minh"
    from_year: Optional[int] = Field(default=None, ge=1800, le=2200)
    count: int = Field(default=3, ge=1, le=50)
    scan: int = Field(default=6, ge=1, le=120)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


class CompatBatchRequest(BaseModel):
    anchor: dict                  # compat_key(...) của user
    candidates: list[dict]        # mỗi item: compat_key(...) + 'id'


@app.post("/api/bat-tu/profile-derived")
def bat_tu_profile_derived(request: GieoDuyenProfileRequest) -> dict[str, object]:
    """G1 — nạp âm + cung mệnh Bát Trạch (cụm A gieo duyên). Hàm thuần."""
    from engine.algo_version import algo_version
    from engine.bat_tu.gieo_duyen import profile_derived

    return {
        "algo_version": algo_version("profile_derived"),
        "profile_derived": profile_derived(request.birth_year, request.gender),
    }


@app.post("/api/bat-tu/compatible-years")
def bat_tu_compatible_years(request: CompatibleYearsRequest) -> dict[str, object]:
    """G2 — tuổi (năm sinh) hợp với user (cụm B). Hàm thuần."""
    from engine.algo_version import algo_version
    from engine.bat_tu.gieo_duyen import PARADIGM_GUARD, compatible_years

    if not (1800 <= request.birth_year <= 2200):
        raise HTTPException(status_code=422, detail="Năm sinh phải nằm trong khoảng 1800–2200.")
    if not (1 <= request.span <= 100) or not (1 <= request.top <= 50):
        raise HTTPException(status_code=422, detail="Tham số span (1–100) hoặc top (1–50) không hợp lệ.")
    if request.gender is not None and request.gender.strip() and request.gender not in ("nam", "nữ"):
        raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.")
    items = compatible_years(request.birth_year, request.gender,
                             span=request.span, top=request.top)
    return {
        "algo_version": algo_version("compatible_years"),
        "paradigm_guard": PARADIGM_GUARD,
        "compatible_years": items,
    }


@app.post("/api/bat-tu/marriage-years")
def bat_tu_marriage_years(request: MarriageYearsRequest) -> dict[str, object]:
    """G3 — năm dương lịch tốt để kết hôn (cụm C). Cần giờ sinh. Hàm thuần."""
    from engine.algo_version import algo_version
    from engine.bat_tu.gieo_duyen import PARADIGM_GUARD, marriage_years

    try:
        items = marriage_years(
            request.birth_datetime_local, request.gender, request.timezone,
            from_year=request.from_year, count=request.count, scan=request.scan,
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        if _is_gender_error(exc):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    return {
        "algo_version": algo_version("marriage_years"),
        "paradigm_guard": PARADIGM_GUARD,
        "marriage_years": items,
    }


@app.post("/api/bat-tu/compat-batch")
def bat_tu_compat_batch(request: CompatBatchRequest) -> dict[str, object]:
    """G4 — chấm 1 anchor với N ứng viên (cụm D). 1 lời gọi cho N người."""
    from engine.algo_version import algo_version
    from engine.bat_tu.gieo_duyen import PARADIGM_GUARD, compat_batch

    def _check_key(item: object, label: str) -> None:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("year_branch"), str)
            or not item["year_branch"].strip()
            or not isinstance(item.get("nap_am_element"), str)
            or not item["nap_am_element"].strip()
        ):
            raise HTTPException(
                status_code=422,
                detail=f"{label} thiếu khóa tương hợp hợp lệ (cần year_branch và nap_am_element).",
            )

    _check_key(request.anchor, "anchor")
    for idx, cand in enumerate(request.candidates):
        _check_key(cand, f"candidates[{idx}]")
    try:
        scores = compat_batch(request.anchor, request.candidates)
    except (KeyError, TypeError, ValueError) as exc:
        raise HTTPException(
            status_code=422,
            detail="Dữ liệu khóa tương hợp (anchor/candidates) không hợp lệ.",
        ) from exc
    return {
        "algo_version": algo_version("couple_match"),
        "paradigm_guard": PARADIGM_GUARD,
        "scores": scores,
        "count": len(scores),
    }


@app.post("/api/bat-tu/su-nghiep")
def bat_tu_su_nghiep(request: BatTuLifeDomainRequest) -> dict[str, object]:
    """Sự nghiệp — recommend nghề từ Cách Cục + Dụng Thần + Thập Thần patterns.

    Paradigm: KHÔNG predict, đọc cấu trúc khí → recommend hành phù hợp.
    Source: Thiệu Vĩ Hoa Q. 2 + Q. 4.
    """
    from engine.bat_tu import analyze_su_nghiep, cast_bat_tu

    state = _lap_la_bat_tu(request)
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    sn = analyze_su_nghiep(state)
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "bat_tu_state": state,
        "su_nghiep": sn,
    })


@app.post("/api/bat-tu/tai-van")
def bat_tu_tai_van(request: BatTuLifeDomainRequest) -> dict[str, object]:
    """Tài Vận — phân tích Tài tinh + DM balance + 6 patterns + Đại Vận tài timing.

    Hoàn thành 'tam thân': Hôn nhân ✅ + Sự nghiệp ✅ + Tài vận ✅.
    Source: Thiệu Vĩ Hoa Q. 4-6.
    Paradigm: KHÔNG predict tài lộc khi nào, đọc cấu hình khí tài.
    """
    from engine.bat_tu import analyze_tai_van, cast_bat_tu

    state = _lap_la_bat_tu(request)
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    tv = analyze_tai_van(state)
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "bat_tu_state": state,
        "tai_van": tv,
    })


@app.post("/api/bat-tu/suc-khoe")
def bat_tu_suc_khoe(request: BatTuLifeDomainRequest) -> dict[str, object]:
    """Sức Khỏe — ngũ hành thừa/thiếu → tạng phủ (Trung y) + Đại Vận cảnh báo + dietary."""
    from engine.bat_tu import analyze_suc_khoe, cast_bat_tu

    state = _lap_la_bat_tu(request)
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    sk = analyze_suc_khoe(state)
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "bat_tu_state": state,
        "suc_khoe": sk,
    })


def _reject_bool_longitude(value: object) -> object:
    if isinstance(value, bool):
        raise ValueError("Kinh độ sinh không nhận giá trị boolean.")
    return value


class BatTuCompatibilityRequest(BaseModel):
    person_a_birth: str
    person_b_birth: str
    person_a_gender: str = "nam"
    person_b_gender: str = "nữ"
    timezone: str = "Asia/Ho_Chi_Minh"
    person_a_timezone: str | None = None   # hai người sinh hai nơi thì đồng hồ có thể khác nhau (ADR-0040)
    person_b_timezone: str | None = None
    # Nơi sinh (tuỳ chọn): có thì trụ giờ/ngày và kiểm Dạ Tý đều tính theo giờ mặt trời thật.
    person_a_province: str | None = Field(default=None, max_length=80)
    person_a_longitude: float | None = Field(default=None, ge=-180.0, le=180.0, allow_inf_nan=False)
    person_b_province: str | None = Field(default=None, max_length=80)
    person_b_longitude: float | None = Field(default=None, ge=-180.0, le=180.0, allow_inf_nan=False)
    relationship_type: str = "spouse"

    _norm_gender = field_validator("person_a_gender", "person_b_gender", mode="before")(normalize_gender_nfc)
    _no_bool_lon = field_validator("person_a_longitude", "person_b_longitude", mode="before")(_reject_bool_longitude)


@app.post("/api/bat-tu/compatibility")
def bat_tu_compatibility(request: BatTuCompatibilityRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """So 2 lá số Bát Tự (vợ-chồng / partner / cha-con / sibling).

    Source: Nạp Âm + 5 hợp Can + Lục/Tam hợp chi.
    Paradigm: KHÔNG predict ly hôn/hạnh phúc, đọc cấu hình tương tác.
    """
    from core.true_solar_time import province_mien, resolve_longitude
    from engine.bat_tu import analyze_compatibility, cast_bat_tu

    tz_a = request.person_a_timezone or request.timezone
    tz_b = request.person_b_timezone or request.timezone
    lon_a = resolve_longitude(
        birth_longitude=request.person_a_longitude, birth_province=request.person_a_province
    )
    mien_a = province_mien(request.person_a_province)
    lon_b = resolve_longitude(
        birth_longitude=request.person_b_longitude, birth_province=request.person_b_province
    )
    mien_b = province_mien(request.person_b_province)
    try:
        chart_a = cast_bat_tu(
            birth_datetime_local=request.person_a_birth,
            timezone=tz_a,
            gender=request.person_a_gender,
            birth_longitude=lon_a,
            birth_mien=mien_a,
        )
        chart_b = cast_bat_tu(
            birth_datetime_local=request.person_b_birth,
            timezone=tz_b,
            gender=request.person_b_gender,
            birth_longitude=lon_b,
            birth_mien=mien_b,
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        if _is_gender_error(exc):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    result = analyze_compatibility(chart_a, chart_b, request.relationship_type)

    # Đợt 8 thực chứng: sinh 23:00–23:59 (Dạ Tý) khiến ~60% cặp lật nhãn khi đổi quy ước.
    # `cast_bat_tu` đã kiểm giờ Dạ Tý trên giờ mặt trời thật sau chuẩn ADR-0040 (không gọi `gio_chuan` lặp).
    is_da_ty_a = "da_ty_dual_convention" in chart_a
    is_da_ty_b = "da_ty_dual_convention" in chart_b
    if is_da_ty_a or is_da_ty_b:
        alt_a = (
            cast_bat_tu(
                birth_datetime_local=request.person_a_birth,
                timezone=tz_a,
                gender=request.person_a_gender,
                birth_longitude=lon_a,
                birth_mien=mien_a,
                day_pillar_convention="late_zi",
            )
            if is_da_ty_a
            else chart_a
        )
        alt_b = (
            cast_bat_tu(
                birth_datetime_local=request.person_b_birth,
                timezone=tz_b,
                gender=request.person_b_gender,
                birth_longitude=lon_b,
                birth_mien=mien_b,
                day_pillar_convention="late_zi",
            )
            if is_da_ty_b
            else chart_b
        )
        alt_ov = analyze_compatibility(alt_a, alt_b, request.relationship_type)["overall"]
        early_ov = result["overall"]
        changed = early_ov["label"] != alt_ov["label"]
        affected = [lbl for lbl, flag in (("A", is_da_ty_a), ("B", is_da_ty_b)) if flag]
        who_vi = "người " + " và ".join(affected)
        if changed:
            note_vi = (
                f"Lưu ý giờ Dạ Tý ({who_vi} sinh 23:00–23:59): theo quy ước sang ngày mới là "
                f"«{early_ov['label']}» ({early_ov['score']} điểm), còn giữ ngày cũ là "
                f"«{alt_ov['label']}» ({alt_ov['score']} điểm) — nên đọc song song cả hai cách."
            )
        else:
            note_vi = (
                f"Lưu ý giờ Dạ Tý ({who_vi} sinh 23:00–23:59): ở cặp này cả hai quy ước "
                f"sang ngày mới ({early_ov['score']} điểm) và giữ ngày cũ ({alt_ov['score']} điểm) "
                f"đều cho nhãn «{early_ov['label']}»."
            )
        result["da_ty_dual_convention"] = {
            "affected_parties": affected,
            "early_zi": {"score": early_ov["score"], "label": early_ov["label"]},
            "late_zi": {"score": alt_ov["score"], "label": alt_ov["label"]},
            "label_changed": changed,
            "note_vi": note_vi,
        }
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "chart_a": sanitize_bat_tu_public(chart_a),
        "chart_b": sanitize_bat_tu_public(chart_b),
        "compatibility": sanitize_bat_tu_public(result),
    }


class BatTuBaoMenhPDFRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: str = "nam"
    current_age: int | None = Field(default=None, ge=0, le=150)
    # Nơi sinh (tuỳ chọn): có thì trụ giờ/ngày Tứ Trụ tính theo giờ mặt trời thật, như cổng /api/bat-tu/cast.
    birth_province: str | None = Field(default=None, max_length=80)
    birth_longitude: float | None = Field(default=None, ge=-180.0, le=180.0, allow_inf_nan=False)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)

    @field_validator("birth_longitude", mode="before")
    @classmethod
    def _reject_bool_birth_longitude(cls, value: object) -> object:
        if isinstance(value, bool):
            raise ValueError("Kinh độ sinh không nhận giá trị boolean.")
        return value


@app.post("/api/bat-tu/bao-menh-pdf")
def bat_tu_bao_menh_pdf(request: BatTuBaoMenhPDFRequest):
    """Báo Mệnh PDF — compose all luận giải vào 1 PDF artifact (Bookflow v2.0)."""
    import logging
    import re
    from zoneinfo import ZoneInfoNotFoundError
    from fastapi.responses import Response

    from engine.bat_tu.bao_menh_pdf import generate_bao_menh_pdf

    try:
        pdf_bytes = generate_bao_menh_pdf(
            birth_datetime_local=request.birth_datetime_local,
            timezone=request.timezone,
            gender=request.gender,
            current_age=request.current_age,
            birth_province=request.birth_province,
            birth_longitude=request.birth_longitude,
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(
            status_code=422,
            detail="Ngày giờ sinh hoặc tham số không hợp lệ.",
        ) from exc
    except Exception as exc:
        logging.getLogger(__name__).error("Lỗi tạo Báo Mệnh PDF: %s", type(exc).__name__)
        raise HTTPException(
            status_code=500,
            detail="Không thể tạo báo cáo PDF lúc này.",
        ) from exc
    safe_birth = (
        re.sub(
            r"[^A-Za-z0-9._-]+",
            "_",
            request.birth_datetime_local.replace(":", "-").replace("T", "_"),
        ).strip("._-")[:48]
        or "la-so"
    )
    filename = f"BaoMenh_{safe_birth}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
        },
    )


@app.post("/api/bat-tu/luc-than")
def bat_tu_luc_than(request: BatTuLifeDomainRequest) -> dict[str, object]:
    """Lục Thân — Cha + Mẹ + Anh chị em + Vợ/Chồng + Con cái analysis qua Thập Thần."""
    from engine.bat_tu import analyze_luc_than, cast_bat_tu

    state = _lap_la_bat_tu(request)
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    lt = analyze_luc_than(state)
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "bat_tu_state": state,
        "luc_than": lt,
    })


class BatTuAIChatRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: str = "nam"
    # Nơi sinh (tuỳ chọn): có thì trụ giờ/ngày tính theo giờ mặt trời thật, như cổng /api/bat-tu/cast.
    birth_province: str | None = Field(default=None, max_length=80)
    birth_longitude: float | None = Field(default=None, ge=-180.0, le=180.0, allow_inf_nan=False)
    question: str
    history: list[dict] | None = None
    provider_preferred: list[str] | None = None

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)
    _no_bool_lon = field_validator("birth_longitude", mode="before")(_reject_bool_longitude)


@app.post("/api/bat-tu/ai-chat", dependencies=[Depends(require_caller)])
def bat_tu_ai_chat(request: BatTuAIChatRequest) -> dict[str, object]:
    """AI Chat về lá số Bát Tự — Q&A với mô hình ngôn ngữ (cần đăng nhập), context = full luận giải.

    Paradigm: LLM bị strict guard không được predict, chỉ đọc cấu hình khí.
    """
    from engine.bat_tu import chat_about_chart, compose_luan_giai

    state = _lap_la_bat_tu(request)
    luan = compose_luan_giai(state)
    result = chat_about_chart(
        state,
        request.question,
        history=request.history,
        luan_giai=luan,
        provider_preferred=request.provider_preferred,
    )
    return {
        "algorithm_version": ALGORITHM_VERSION,
        **result,
    }


class HaLacLuanGiaiRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: str = "nam"
    current_age: int | None = Field(default=None, ge=0, le=150)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


_HALAC_PUBLIC_CHU_DICH_SRC = "Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)"
_HALAC_SOURCE_KEYS: frozenset[str] = frozenset({"source", "loi_hao_source", "nguon", "source_ref"})
_HALAC_PUBLIC_KEY_RENAMES: dict[str, str] = {
    "cross_link_NGO_TAT_TO": "cross_link_doi_chieu_co_truyen",
}
_HALAC_NGO_TAT_TO_SRC_RE = re.compile(
    r"Chu\s{1,3}Dịch\s{0,2}\(chữ\s{1,3}Hán\s{1,3}cổ\)\s{0,2}[·•-]\s{0,2}"
    r"Ngô\s{1,3}Tất\s{1,3}Tố,?\s{0,2}«Kinh\s{1,3}Dịch\s{1,3}trọn\s{1,3}bộ»"
    r"(?:[ \t]{0,2}tr\.?[ \t]{0,2}\d{1,4})?",
    re.IGNORECASE,
)
_HALAC_MODERN_BOOK_RE = re.compile(
    r"Ngô\s{1,3}Tất\s{1,3}Tố,?\s{0,2}«Kinh\s{1,3}Dịch\s{1,3}trọn\s{1,3}bộ»"
    r"(?:[ \t]{0,2}tr\.?[ \t]{0,2}\d{1,4})?"
    r"|«?Kinh\s{1,3}Dịch\s{1,3}trọn\s{1,3}bộ»?",
    re.IGNORECASE,
)
_HALAC_NGO_TAT_TO_CROSSLINK_RE = re.compile(
    r"\(Ngô\s{1,3}Tất\s{1,3}Tố\s{1,3}và\s{1,3}([^)]{1,80})\)",
    re.IGNORECASE,
)
_HALAC_NGO_TAT_TO_RE = re.compile(r"Ngô\s{1,3}Tất\s{1,3}Tố", re.IGNORECASE)
_HALAC_MD_PAGE_RE = re.compile(
    r"[ \t]{0,2}(?:(?<=^)|(?<=[\s(\[,;—–_]))"
    r"(?:p\.?[ \t]{0,2}\d{1,4}(?:[-–]\d{1,4})?|tr\.?[ \t]{0,2}\d{1,4}(?:[-–]\d{1,4})?)"
    r"(?=[_)\]\s.,;:]|$)",
    re.IGNORECASE,
)


def _clean_ha_lac_public_text(text: str, *, is_source_key: bool = False) -> str:
    """Làm sạch trích dẫn Ngô Tất Tố / Kinh Dịch trọn bộ / số trang Markdown (`_... p.132_`)."""
    import unicodedata

    if not text:
        return text
    s = unicodedata.normalize("NFC", text)
    low = s.lower()
    if "ngô" in low or "kinh dịch" in low:
        s = _HALAC_NGO_TAT_TO_SRC_RE.sub(_HALAC_PUBLIC_CHU_DICH_SRC, s)
        s = _HALAC_NGO_TAT_TO_CROSSLINK_RE.sub(r"(Chu Dịch nguyên bản chữ Hán cổ và \1)", s)
        s = _HALAC_MODERN_BOOK_RE.sub(_HALAC_PUBLIC_CHU_DICH_SRC, s)
        s = _HALAC_NGO_TAT_TO_RE.sub(_HALAC_PUBLIC_CHU_DICH_SRC, s)
        low = s.lower()
    if "p." in low or "p " in low or "tr." in low or "tr " in low:
        s = _HALAC_MD_PAGE_RE.sub("", s)
    if is_source_key:
        s = s.strip().rstrip(",").strip()
    return s


def _clean_ha_lac_public_obj(obj: Any, *, key_name: str | None = None) -> Any:
    if isinstance(obj, str):
        return _clean_ha_lac_public_text(obj, is_source_key=(key_name in _HALAC_SOURCE_KEYS))
    if isinstance(obj, list):
        return [_clean_ha_lac_public_obj(v) for v in obj]
    if isinstance(obj, dict):
        out: dict[Any, Any] = {}
        for k, v in obj.items():
            new_key = _HALAC_PUBLIC_KEY_RENAMES.get(k, k) if isinstance(k, str) else k
            out[new_key] = _clean_ha_lac_public_obj(v, key_name=new_key if isinstance(new_key, str) else None)
        return out
    return obj


def _sanitize_ha_lac_luan_giai_public(obj: Any) -> Any:
    """Làm sạch đầu ra công khai cho POST /api/ha-lac/luan-giai và /api/ha-lac/luan-giai-sau."""
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public

    return _clean_ha_lac_public_obj(sanitize_bat_tu_public(obj))


@app.post("/api/ha-lac/luan-giai")
def ha_lac_luan_giai_endpoint(request: HaLacLuanGiaiRequest) -> dict[str, object]:
    """Bát Tự Hà Lạc — luận giải tổng hợp (Học Năng 1974 paradigm).

    Output: 2 quẻ (Tiên thiên + Hậu thiên) + comparison + 12 hào trajectory +
    current stage + Bổ Hướng.

    Paradigm: KHÔNG predict, đọc cấu trúc khí 84-90 năm cuộc đời.
    """
    from engine.ha_lac import cast_ha_lac, compose_ha_lac_luan_giai

    birth_str = (request.birth_datetime_local or "").strip()
    _parse_required_local_datetime(birth_str, request.timezone)
    gender = _chuan_hoa_gioi_tinh_ha_lac(request.gender)
    try:
        state = cast_ha_lac(
            birth_datetime_local=birth_str,
            timezone=request.timezone,
            gender=gender,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    age = request.current_age
    if age is None:
        from engine.ha_lac import tuoi_ha_lac
        age = tuoi_ha_lac(state)          # năm sinh là tuổi 1, như sách đếm («Tám chữ Hà Lạc», tr. 40, 43)
    luan = compose_ha_lac_luan_giai(state, current_age=age)
    return _sanitize_ha_lac_luan_giai_public({
        "algorithm_version": ALGORITHM_VERSION,
        "ha_lac_state": state,
        "luan_giai": luan,
    })


@app.post("/api/ha-lac/cast")
def ha_lac_cast(request: HaLacCastRequest, caller: dict = Depends(require_caller)) -> dict[str, object]:
    """Cast Bát Tự Hà Lạc — derives 2 personal hexagrams + decade trajectory.

    Cross-module: Bát Tự → 2 Kinh Dịch hexagrams + lifetime decade walk.
    """
    from engine.ha_lac import cast_ha_lac

    try:
        result = cast_ha_lac(
            birth_datetime_local=request.birth_datetime_local,
            timezone=request.timezone,
            gender=request.gender,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return _sanitize_ha_lac_luan_giai_public({
        "algorithm_version": ALGORITHM_VERSION,
        "ha_lac_state": result,
    })


@app.get("/api/chu-de-catalog")
def chu_de_catalog_list(http_request: Request, truong_phai: str | None = None, keyword: str | None = None) -> dict[str, object]:
    """Chủ Đề Catalog — quản trị 30+ sách Đông phương theo CHỦ ĐỀ. Owner-only."""
    from api.auth import require_owner

    require_owner(http_request)
    from engine.yi_research.chu_de_catalog import (
        CATALOG, search_chu_de, list_chu_de_by_truong_phai, get_summary_stats,
    )
    if keyword:
        results = search_chu_de(keyword)
    elif truong_phai:
        results = list_chu_de_by_truong_phai(truong_phai)
    else:
        results = list(CATALOG)
    return {
        "stats": get_summary_stats(),
        "results": [c.to_dict() for c in results],
    }


@app.get("/api/chu-de-catalog/{chu_de_id}")
def chu_de_catalog_detail(chu_de_id: str, http_request: Request) -> dict[str, object]:
    """Detail 1 chủ đề + markdown render. Owner-only."""
    from api.auth import require_owner

    require_owner(http_request)
    from engine.yi_research.chu_de_catalog import get_chu_de, render_chu_de_markdown
    c = get_chu_de(chu_de_id)
    if not c:
        return {"error": f"Không có chủ đề id={chu_de_id}"}
    return {
        "chu_de": c.to_dict(),
        "markdown": render_chu_de_markdown(c),
    }


@app.post("/api/bat-tu/luan-giai-soi-nhieu-sach")
def bat_tu_luan_giai_soi_nhieu_sach(request: HaLacCastRequest) -> dict[str, object]:
    """Luận Giải Tứ Trụ SOI 4 SÁCH paradigm (Anh duyệt 2026-06-02).

    Pull tứ trụ → cross-reference 4 sách CỐT (TTT + Thiệu Vĩ Hoa + Tử Bình + Hoàng Tuấn)
    → render luận giải tường minh với citation rõ ràng từng nguồn.
    """
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.luan_giai_soi_nhieu_sach import (
        luan_giai_tu_tru_soi_nhieu_sach,
        render_full_markdown,
    )

    try:
        tu_tru = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    luan = luan_giai_tu_tru_soi_nhieu_sach(tu_tru)
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "tu_tru": tu_tru,
        "luan_giai_soi_nhieu_sach": luan,
        "markdown": render_full_markdown(luan),
    })


@app.get("/api/bat-tu/glossary")
def bat_tu_glossary_list() -> dict[str, object]:
    """List tất cả thuật ngữ Bát Tự trong glossary (paradigm 'Ấn Tỷ ánh sáng')."""
    from engine.bat_tu.concept_glossary import GLOSSARY, public_concept_dict
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    return sanitize_bat_tu_public({
        "count": len(GLOSSARY),
        "concepts": [public_concept_dict(cd) for cd in GLOSSARY.values()],
    })


@app.get("/api/bat-tu/glossary/{key}")
def bat_tu_glossary_lookup(key: str) -> dict[str, object]:
    """Lookup 1 thuật ngữ → full definition + trích sách + render markdown."""
    from engine.bat_tu.concept_glossary import glossary_explain, public_concept_dict, render_concept_markdown
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    cd = glossary_explain(key, depth="full")
    if not cd:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy thuật ngữ '{key}'")
    return sanitize_bat_tu_public({
        "concept": public_concept_dict(cd),
        "markdown": render_concept_markdown(key),
    })


class DongYRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: Literal["nam", "nữ"] = "nam"
    chan_thuong: str = ""

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


_VN_TZ = timezone(timedelta(hours=7))


def _current_year_vn() -> int:
    return datetime.now(_VN_TZ).year


class MonthlyHealthRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: str = "nam"
    year: int = Field(default_factory=_current_year_vn, ge=1900, le=2100)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


class MonthlyHealthStrictRequest(MonthlyHealthRequest):
    """Chỉ nhận đúng 'nam' hoặc 'nữ' (NFC) cho các tuyến Đông Y không có hợp đồng 'nu' cũ."""
    gender: Literal["nam", "nữ"] = "nam"


_AVAILABLE_TIMEZONES: frozenset[str] = frozenset(available_timezones())


@app.post("/api/dong-y/cau-noi-suc-khoe")
def dong_y_cau_noi_suc_khoe(request: MonthlyHealthRequest) -> dict[str, object]:
    """CẦU NỐI sức khỏe HAI MẮT: Tử Vi (CÁI GÌ — tạng/bệnh đích danh) × Bát Tự/Đông y
    (KHI NÀO — lịch tháng áp lực + Ngũ Vận Lục Khí). Gọi hai hệ sẵn có rồi GHÉP + đối
    chiếu chéo tạng (khớp = tin cao). Iron #9: dưỡng–phòng, KHÔNG đoán ngày dữ/tử vong."""
    from engine.dong_y.cau_noi_suc_khoe import cau_noi_suc_khoe
    try:
        tz = _normalize_timezone(request.timezone)
        if tz not in _AVAILABLE_TIMEZONES:
            raise ZoneInfoNotFoundError(tz)
        return cau_noi_suc_khoe(
            birth_datetime_local=request.birth_datetime_local, gender=request.gender,
            timezone=tz, year=request.year)
    except (ValueError, KeyError, OverflowError, ZoneInfoNotFoundError) as exc:
        if _is_gender_error(exc):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc


@app.post("/api/dong-y/monthly-health")
def dong_y_monthly_health(request: MonthlyHealthStrictRequest) -> dict[str, object]:
    """Lịch sức khỏe 12 tháng cá nhân — Bát Tự Lưu Nguyệt × Đông Y × chân dung sức khỏe."""
    from engine.bat_tu import extract_tu_tru
    from engine.dong_y.health_monthly_view import build_monthly_health_view, render_monthly_view_markdown
    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    tu_tru = {"pillars": base["pillars"]}
    view = build_monthly_health_view(tu_tru, current_year=request.year)
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "tu_tru": base,
        "monthly_view": view,
        "markdown": render_monthly_view_markdown(view),
    }


class WeeklyPlanRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: Literal["nam", "nữ"] = "nam"
    start_date: str | None = None

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


@app.post("/api/dong-y/ha-lac-tat-ach")
def dong_y_ha_lac_tat_ach(request: MonthlyHealthRequest) -> dict[str, object]:
    """Hà Lạc Tật Ách — đọc tạng phủ qua 2 quẻ + hào nguyên đường."""
    from engine.ha_lac import cast_ha_lac
    from engine.ha_lac.tat_ach import analyze_ha_lac_tat_ach, render_ha_lac_tat_ach_markdown
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.constants import STEM_ELEMENT as SE
    birth_str = (request.birth_datetime_local or "").strip()
    _parse_required_local_datetime(birth_str, request.timezone)
    gender = _chuan_hoa_gioi_tinh_ha_lac(request.gender)
    base = extract_tu_tru(birth_str, request.timezone)
    dm_el = SE.get(base["pillars"]["day"]["stem"], "")
    try:
        ha_lac = cast_ha_lac(
            birth_datetime_local=birth_str,
            timezone=request.timezone,
            gender=gender,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    result = analyze_ha_lac_tat_ach(ha_lac, day_master_element=dm_el)
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "result": result.to_dict(),
        "markdown": render_ha_lac_tat_ach_markdown(result),
    }


@app.post("/api/dong-y/synthesis")
def dong_y_synthesis(request: MonthlyHealthRequest) -> dict[str, object]:
    """Health Synthesis — báo cáo tổng hợp 4 trường phái."""
    from engine.dong_y.health_synthesis import build_health_synthesis, render_synthesis_markdown
    try:
        result = build_health_synthesis(
            birth_datetime_local=request.birth_datetime_local,
            timezone=request.timezone,
            gender=request.gender,
            current_year=request.year,
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        if _is_gender_error(exc):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "result": result.to_dict(),
        "markdown": render_synthesis_markdown(result),
    }


@app.post("/api/dong-y/today-brief")
def dong_y_today_brief(request: WeeklyPlanRequest) -> dict[str, object]:
    """Brief sức khỏe HÔM NAY — chỉ 1 ngày từ weekly_planner.

    UI auto-load khi vào tab Sức khỏe → hiển thị card "Hôm nay" trên đầu.
    """
    from engine.dong_y.weekly_planner import build_weekly_plan
    from datetime import datetime, timezone, timedelta

    # Today VN
    vn_tz = timezone(timedelta(hours=7))
    today_str = request.start_date or datetime.now(vn_tz).strftime("%Y-%m-%d")

    try:
        weekly = build_weekly_plan(
            birth_datetime_local=request.birth_datetime_local,
            timezone=request.timezone,
            gender=request.gender,
            start_date=today_str,
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        if _is_gender_error(exc):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    today_data = weekly.days[0] if weekly.days else None

    return {
        "algorithm_version": ALGORITHM_VERSION,
        "date": today_str,
        "day_master": weekly.day_master,
        "day_master_element": weekly.day_master_element,
        "today": today_data,
    }


@app.post("/api/dong-y/weekly-plan")
def dong_y_weekly_plan(request: WeeklyPlanRequest) -> dict[str, object]:
    """Lịch dưỡng sinh 7 ngày cá nhân hóa."""
    from engine.dong_y.weekly_planner import build_weekly_plan, render_weekly_markdown
    try:
        result = build_weekly_plan(
            birth_datetime_local=request.birth_datetime_local,
            timezone=request.timezone,
            gender=request.gender,
            start_date=request.start_date,
        )
    except (ValueError, OverflowError, ZoneInfoNotFoundError) as exc:
        if _is_gender_error(exc):
            raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "result": result.to_dict(),
        "markdown": render_weekly_markdown(result),
    }


@app.post("/api/dong-y/benh-tat-ttt")
def dong_y_benh_tat_ttt(request: MonthlyHealthStrictRequest) -> dict[str, object]:
    """Bệnh tật theo Trích Thiên Tủy chương 25 (Nhâm Thiết Tiều).

    Kỳ thần nhập ngũ tạng = bệnh hung. Khách thần du lục kinh = bệnh nhẹ.
    Cross với Day Master + kỵ thần để cá nhân hóa.
    """
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.phu_uc_route import route_phu_uc
    from engine.bat_tu.constants import STEM_ELEMENT as SE
    from engine.dong_y.benh_tat_ttt import analyze_benh_tat_ttt, render_benh_tat_ttt_markdown

    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    tu_tru = {"pillars": base["pillars"]}
    dm_stem = base["pillars"]["day"]["stem"]
    dm_el = SE.get(dm_stem, "")

    # Get kỵ thần từ Phù-Ức
    phu_uc = route_phu_uc(tu_tru)
    ky_than_els = phu_uc.ky_than_elements or []

    result = analyze_benh_tat_ttt(dm_el, ky_than_els)
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "day_master_element": dm_el,
        "ky_than_elements": ky_than_els,
        "result": result.to_dict(),
        "markdown": render_benh_tat_ttt_markdown(result),
    }


@app.post("/api/dong-y/ngu-van-luc-khi")
def dong_y_ngu_van_luc_khi(request: MonthlyHealthRequest) -> dict[str, object]:
    """Ngũ Vận Lục Khí — vận khí năm + Lục Dâm cảnh báo (Lê Văn Sửu).

    Paradigm Hoàng Đế Nội Kinh — tính trung vận + khí trời năm,
    cross với Day Master để cảnh báo 6 tà khí ngoài.
    """
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.luu_nien import compute_luu_nien_pillar_by_year
    from engine.dong_y.ngu_van_luc_khi import compute_ngu_van_luc_khi, render_ngu_van_luc_khi_markdown
    from engine.bat_tu.constants import STEM_ELEMENT as SE

    try:
        _validate_gender_alias(request.gender)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Giới tính chỉ nhận 'nam' hoặc 'nữ'.") from exc
    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    dm_stem = base["pillars"]["day"]["stem"]
    dm_el = SE.get(dm_stem, "")

    year_pillar = compute_luu_nien_pillar_by_year(request.year)
    result = compute_ngu_van_luc_khi(
        can_nam=year_pillar["stem"],
        chi_nam=year_pillar["branch"],
        year=request.year,
        day_master_element=dm_el,
    )
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "year_pillar": year_pillar,
        "day_master_element": dm_el,
        "result": result.to_dict(),
        "markdown": render_ngu_van_luc_khi_markdown(result),
    }


@app.get("/api/dong-y/paradigm")
def dong_y_paradigm_overview() -> dict[str, object]:
    """Tổng quan Tượng Số Bát Quái tham khảo dưỡng sinh (đã lọc nguồn hiện đại & nhãn nội bộ)."""
    return {
        "yeu_linh": (
            "Bát quái vi thể, ngũ hành vi dụng; "
            "Tỷ loại thủ tướng, dĩ tượng định số; "
            "Biện chứng thi trị, bình hoành âm dương."
        ),
        "yeu_linh_giai": (
            "Bát quái là thể (gốc), ngũ hành là dụng (cách dùng). "
            "Lấy tượng theo phân loại, dùng tượng để định số. "
            "Tham khảo điều hòa lối sống, giữ cân bằng âm dương."
        ),
        "phuong_phap_lap_so": [
            {
                "phuong_phap": "1. Theo tượng bát quái (bộ phận cơ thể)",
                "vi_du": "Vùng chân tương ứng quẻ Chấn (4), phối hợp số 0 trước/sau.",
                "case": "Tài liệu cổ truyền minh họa chuỗi số gắn với tượng quẻ Chấn để thư giãn, không phải bằng chứng điều trị.",
            },
            {
                "phuong_phap": "2. Theo lý luận tàng tượng (tạng chủ)",
                "vi_du": "Vùng da liên hệ hành Kim / quẻ Đoài (2) theo học thuyết tàng tượng.",
                "case": "Ví dụ tham khảo cổ truyền mang tính biểu tượng, không thay thế khám da liễu.",
            },
            {
                "phuong_phap": "3. Theo phép quân – thần – tá – sứ",
                "vi_du": "Chuỗi tượng số phối hợp 640.30.80 theo quy ước ngũ hành tương sinh.",
                "case": "6 (Khảm/Thận) + 4 (Chấn/Can) + 30 (Ly/Tâm) + 80 (Khôn/Tỳ).",
            },
            {
                "phuong_phap": "4. Theo kinh lạc tuần hành",
                "vi_du": "Tham khảo tượng quẻ Cấn (7) tương ứng đường kinh Vị theo quy ước Đông Y.",
                "case": "Chỉ dùng đối chiếu học thuyết kinh lạc, không khẳng định chữa khỏi bệnh.",
            },
            {
                "phuong_phap": "5. Theo quy luật ngũ hành sinh khắc",
                "vi_du": "650.30.820 minh họa chuỗi tương sinh Thủy → Mộc → Hỏa → Thổ → Kim.",
                "case": "6 (Thủy) → 5 (Mộc) → 3 (Hỏa) → 8 (Thổ) → 2 (Kim).",
            },
        ],
        "quy_tac_so_0": {
            "y_nghia": "Trong hệ quy chiếu tượng số, số 0 đại diện cho trạng thái cân bằng trung hòa.",
            "quy_tac": [
                "Số 0 chẵn (00, 0000): quy ước thiên âm (làm dịu, thư giãn).",
                "Số 0 lẻ (0, 000): quy ước thiên ôn dương (khích lệ tinh thần).",
                "Số 0 đặt trước con số: quy ước thiên về âm.",
                "Số 0 đặt sau con số: quy ước thiên về dương.",
            ],
            "vi_du": [
                "0002 (000 trước 2): ví dụ cân bằng theo tượng Đoài.",
                "20.0000 (0000 sau): ví dụ điều tiết theo tượng dương.",
                "003: ví dụ làm dịu theo quy ước Thủy điều tiết Hỏa.",
            ],
            "quy_tac_nang_cao": [
                "Số 0 đặt sau: cách ghi phổ biến nhất (mặc định).",
                "Theo quy ước cổ truyền, một số trường hợp lặp 0 ở cả trước và sau để tăng độ tập trung khi thiền định.",
                "Người cơ địa dễ nóng theo Đông Y thường tránh đặt 0 ở đầu.",
                "Số 0 chẵn (00, 0000): thiên âm (làm dịu).",
                "Số 0 lẻ (0, 000): thiên dương (ấm áp).",
            ],
        },
        "luu_y_khi_niem": [
            "Đây là phương pháp tập trung tinh thần / thư giãn tham khảo; nếu thấy khó chịu ở đầu, dạ dày hoặc tim thì dừng ngay.",
            "Không gò bó tư thế hay thời gian; phù hợp lúc nghỉ ngơi yên tĩnh.",
            "Duy trì sinh hoạt điều độ, ngủ đủ giấc và vận động nhẹ song song.",
            "Nếu xuất hiện triệu chứng bất thường kéo dài, cần đi khám bác sĩ chuyên khoa.",
            "Không kết hợp với các bài tập thở gắng sức nếu chưa có người hướng dẫn.",
            "Điều chỉnh nhịp đọc chậm rãi, thoải mái theo thể trạng từng người.",
            "Tốc độ vừa phải, ngừng nhẹ ở dấu chấm để giữ tâm trí thư thả.",
            "Mức độ cảm nhận thư giãn khác nhau tùy từng người, không phải thước đo chữa bệnh.",
            "Nội dung mang tính văn hóa – dưỡng sinh cổ truyền, không khẳng định chữa khỏi bất kỳ bệnh lý nào.",
            "Mọi bệnh cấp tính hoặc mạn tính cần tuân theo phác đồ y học hiện đại.",
        ],
        "chong_chi_dinh": (
            "Không áp dụng cho người đang rối loạn tâm thần hoặc suy giảm nhận thức. "
            "Nội dung chỉ mang tính tham khảo dưỡng sinh, không thay thế chẩn đoán hay điều trị y khoa."
        ),
        "mien_tru_y_khoa": (
            "Tuyên bố miễn trừ y khoa: đây là tư liệu văn hóa Đông phương dùng để thư giãn tinh thần, "
            "KHÔNG phải phương pháp chữa bệnh và KHÔNG thay thế khám chữa bệnh tại cơ sở y tế."
        ),
        "source": "Hệ quy chiếu Tượng Số Bát Quái cổ truyền (tham khảo dưỡng sinh)",
    }


_DONG_Y_BAD_LINE_RE = re.compile(
    r"(?:case\s+\d+|dòng\s+\d+|bỏ\s+kính|khỏi\s+hẳn|(?:phút|giờ|ngày)\s+(?:khỏi|hết)|mấy\s+phút\s*→)",
    re.I,
)
_DONG_Y_INTERNAL_TAG_RE = re.compile(r"\s*\((?:Q\d+|DEFAULT)\)", re.I)
_DONG_Y_SRC_FOOTER_RE = re.compile(
    r"_Source:\s*['\"]?Chữa bệnh theo Chu Dịch['\"]?.*?_",
    re.S | re.I,
)


def _sanitize_dong_y_text(text: str) -> str:
    text = _DONG_Y_SRC_FOOTER_RE.sub(
        "_Nguồn tham khảo: Hoàng Đế Nội Kinh & cơ sở tượng số Bát Quái "
        "(hệ quy chiếu cổ điển phạm vi công cộng)._",
        text,
    )
    text = _DONG_Y_INTERNAL_TAG_RE.sub("", text)
    text = text.replace("Chữa bệnh theo Chu Dịch", "tượng số Bát Quái cổ truyền")
    text = re.sub(r"\bLý\s+Ngọc\s+Sơn\b|\bLý\s+Kiện\s+Dân\b", "hệ quy chiếu cổ truyền", text)
    text = text.replace(
        "### 📋 6 Lưu ý khi niệm (cốt từ sách)",
        "### 📋 Lưu ý tham khảo khi niệm",
    )
    clean_lines: list[str] = []
    in_notes = False
    note_idx = 0
    for line in text.splitlines():
        if _DONG_Y_BAD_LINE_RE.search(line):
            continue
        if line.startswith("### 📋 Lưu ý tham khảo khi niệm"):
            in_notes = True
            note_idx = 0
            clean_lines.append(line)
            continue
        if in_notes and line.startswith("### "):
            in_notes = False
        if in_notes and re.match(r"^\d+\.\s+", line):
            note_idx += 1
            line = re.sub(r"^\d+\.\s+", f"{note_idx}. ", line)
        clean_lines.append(line)
    return "\n".join(clean_lines)


def _sanitize_dong_y_obj(obj: object, *, key: str = "") -> object:
    if isinstance(obj, str):
        if key in ("trich_sach", "case") and _DONG_Y_BAD_LINE_RE.search(obj):
            return "Tư liệu tham khảo văn hóa – dưỡng sinh cổ truyền (không khẳng định chữa khỏi bệnh)."
        return _sanitize_dong_y_text(obj)
    if isinstance(obj, list):
        out = []
        for item in obj:
            if isinstance(item, str) and _DONG_Y_BAD_LINE_RE.search(item):
                continue
            out.append(_sanitize_dong_y_obj(item, key=key))
        return out
    if isinstance(obj, dict):
        return {k: _sanitize_dong_y_obj(v, key=str(k)) for k, v in obj.items()}
    return obj


@app.post("/api/dong-y/full")
def dong_y_full_analysis(request: DongYRequest) -> dict[str, object]:
    """Đông Y full — Tạng phủ + Kinh lạc + Âm dương + Liệu pháp tượng số.

    4 module: tang_phu_chan_doan + kinh_lac + am_duong + lieu_phap_tuong_so.
    🪷 Iron Rule #4+6: KHÔNG predict, chỉ đọc cấu trúc thân thể.
    """
    from engine.bat_tu import extract_tu_tru
    from engine.dong_y.tang_phu_chan_doan import chan_doan_tang_phu, render_tang_phu_markdown
    from engine.dong_y.kinh_lac_overview import tra_kinh_lac, render_kinh_lac_markdown
    from engine.dong_y.am_duong_can_bang import evaluate_am_duong_can_bang, render_am_duong_markdown
    from engine.dong_y.lieu_phap_tuong_so import tim_tuong_so, render_tuong_so_markdown

    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    tu_tru = {"pillars": base["pillars"]}

    # 1. Tạng phủ chẩn đoán
    tang_phu = chan_doan_tang_phu(request.chan_thuong)

    # 2. Kinh lạc (lookup theo primary tạng)
    kinh_lac = tra_kinh_lac(tang_phu.primary_tang) if tang_phu.primary_tang else None

    # 3. Âm dương cân bằng
    am_duong = evaluate_am_duong_can_bang(tu_tru, chan_thuong=request.chan_thuong)

    # 4. Liệu pháp tượng số
    tuong_so = tim_tuong_so(request.chan_thuong)

    return {
        "algorithm_version": ALGORITHM_VERSION,
        "tu_tru": base,
        "tang_phu_chan_doan": _sanitize_dong_y_obj({
            "result": tang_phu.to_dict(),
            "markdown": render_tang_phu_markdown(tang_phu),
        }),
        "kinh_lac": _sanitize_dong_y_obj({
            "result": kinh_lac.to_dict() if kinh_lac else None,
            "markdown": render_kinh_lac_markdown(kinh_lac) if kinh_lac else "_(Không tra được kinh)_",
        }),
        "am_duong": _sanitize_dong_y_obj({
            "result": am_duong.to_dict(),
            "markdown": render_am_duong_markdown(am_duong),
        }),
        "lieu_phap_tuong_so": _sanitize_dong_y_obj({
            "result": tuong_so.to_dict(),
            "markdown": render_tuong_so_markdown(tuong_so),
        }),
        "iron_rule_note": (
            "🪷 Nguyên tắc đọc đồng dạng: 4 phần đọc cấu trúc thân thể theo góc nhìn "
            "Bát Quái, Hoàng Đế Nội Kinh và tượng số cổ truyền (tham khảo dưỡng sinh). "
            "Không dự đoán, không thay thế y học hiện đại."
        ),
        "sources": [
            "Hệ quy chiếu Tượng Số Bát Quái cổ truyền (tham khảo dưỡng sinh)",
            "Hoàng Đế Nội Kinh (hệ quy chiếu chung)",
            "Bộ máy tính Bát Tự",
        ],
    }


class SucKhoeSauRequest(BaseModel):
    birth_datetime_local: str
    timezone: str = "Asia/Ho_Chi_Minh"
    gender: Literal["nam", "nữ"] = "nam"
    chan_thuong: str = ""
    current_age: int | None = Field(default=None, ge=0, le=150)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


@app.post("/api/bat-tu/suc-khoe-sau")
def bat_tu_suc_khoe_sau(request: SucKhoeSauRequest) -> dict[str, object]:
    """Sức Khỏe SÂU — tích hợp Bát Tự + Đông y + chấn thương cụ thể.

    Anh duyệt 2026-06-02: trang sức khỏe riêng. Engine tích hợp Phù-Ức +
    Nguyên Lưu + chấn thương input → lời khuyên thực tiễn (dinh dưỡng, vận động).
    🪷 KHÔNG predict — chỉ đọc cấu trúc thân thể.
    """
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.suc_khoe_sau import analyze_suc_khoe_sau, render_suc_khoe_sau_markdown
    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    tu_tru = {"pillars": base["pillars"]}
    result = analyze_suc_khoe_sau(
        tu_tru,
        chan_thuong=request.chan_thuong,
        current_age=request.current_age,
    )
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "tu_tru": base,
        "suc_khoe_sau": result.to_dict(),
        "markdown": render_suc_khoe_sau_markdown(result),
    }


@app.post("/api/bat-tu/nguyen-luu-trace")
def bat_tu_nguyen_luu_trace(request: HaLacCastRequest) -> dict[str, object]:
    """Trace Nguyên Lưu (TTT chương 19) — dòng chảy ngũ hành trong 4 trụ."""
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.nguyen_luu_trace import trace_nguyen_luu, render_nguyen_luu_markdown
    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    tu_tru = {"pillars": base["pillars"]}
    result = trace_nguyen_luu(tu_tru)
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "tu_tru": base,
        "nguyen_luu": result.to_dict(),
        "markdown": render_nguyen_luu_markdown(result),
    }


@app.post("/api/bat-tu/benh-thuoc")
def bat_tu_benh_thuoc(request: HaLacCastRequest) -> dict[str, object]:
    """Detect Bệnh-Thuốc (TTT chương 18) — phát hiện bệnh + tìm thần thuốc."""
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.benh_thuoc_detector import detect_benh_thuoc, render_benh_thuoc_markdown
    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    tu_tru = {"pillars": base["pillars"]}
    result = detect_benh_thuoc(tu_tru)
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "tu_tru": base,
        "benh_thuoc": result.to_dict(),
        "markdown": render_benh_thuoc_markdown(result),
    }


@app.post("/api/bat-tu/tong-cach-route")
def bat_tu_tong_cach_route(request: HaLacCastRequest) -> dict[str, object]:
    """Route Tòng Cách — 4 path khi Day Master cực đoan (TTT chương 17 bậc 2).

    Anh duyệt 2026-06-02 sau thâm nhuần TTT chương 17. Engine check trước
    Phù-Ức bình thường: nếu match Tòng Cách → đảo paradigm.

    4 path: Tòng Tài / Tòng Sát / Tòng Vượng / Tòng Cường.
    Nếu không match → trả is_tong=False với lý do.
    """
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.tong_cach_route import route_tong_cach, render_tong_markdown

    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    tu_tru = {"pillars": base["pillars"]}
    result = route_tong_cach(tu_tru)
    return {
        "algorithm_version": ALGORITHM_VERSION,
        "tu_tru": base,
        "tong_cach": result.to_dict(),
        "markdown": render_tong_markdown(result),
    }


@app.post("/api/bat-tu/phu-uc-route")
def bat_tu_phu_uc_route(request: HaLacCastRequest) -> dict[str, object]:
    """Route Phù-Ức (Trợ vs Sinh) — 8 path theo Trích Thiên Tủy.

    Anh duyệt 2026-06-02: paradigm 'Ấn Tỷ ánh sáng' — engine generalize
    cho mọi lá số. Trả về Dụng-Kỵ thần + trích sách + hành động cụ thể.
    """
    from engine.bat_tu import extract_tu_tru
    from engine.bat_tu.phu_uc_route import route_phu_uc, render_phu_uc_markdown

    try:
        base = extract_tu_tru(request.birth_datetime_local, _normalize_timezone(request.timezone))
    except (ValueError, KeyError, OverflowError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    tu_tru = {"pillars": base["pillars"]}
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    result = route_phu_uc(tu_tru)
    return sanitize_bat_tu_public({
        "algorithm_version": ALGORITHM_VERSION,
        "tu_tru": base,
        "phu_uc": result.to_dict(),
        "markdown": render_phu_uc_markdown(result),
    })


@app.post("/api/bat-tu/khong-gio-sinh")
def bat_tu_khong_gio_sinh(request: BatTuKhongGioSinhRequest) -> dict[str, object]:
    """Quét 12 canh giờ (`Tý..Hợi`) khi khách không rõ giờ sinh — KHÔNG bịa `12:00 Ngọ`."""
    from engine.bat_tu.khong_gio_sinh import danh_gia_khong_gio_sinh

    try:
        return danh_gia_khong_gio_sinh(
            request.birth_date,
            gender=request.gender,
            timezone=request.timezone,
            include_late_ty_2330=request.include_late_ty_2330,
            include_ha_lac=request.include_ha_lac,
        )
    except (ValueError, OverflowError) as exc:
        msg = str(exc)
        if _is_gender_error(exc):
            detail = "Giới tính chỉ nhận 'nam' hoặc 'nữ'."
        elif "Múi giờ" in msg:
            detail = "Múi giờ không hợp lệ."
        elif "Năm sinh" in msg:
            detail = "Năm sinh nằm ngoài phạm vi hỗ trợ (0002–9998)."
        else:
            detail = "Ngày sinh không hợp lệ (định dạng YYYY-MM-DD, ví dụ: 1990-03-14)."
        raise HTTPException(status_code=422, detail=detail) from exc


@app.post("/api/ha-lac/luan-giai-sau")
def ha_lac_luan_giai_sau(request: HaLacCastRequest) -> dict[str, object]:
    """Luận giải SÂU Hà Lạc — render paradigm thành narrative tường minh.

    Paradigm Anh (2026-06-02): 'Engine ra được cách cục, chứ chưa luận giải sâu được.'
    → Module này = bước cuối: cast() → engine output → narrative tường minh.

    3 lớp luận giải cho cả Tiên Thiên + Hậu Thiên:
    1. LỚP NỀN: bản chất + nên thế nào + tượng + key paradigm + case study
    2. LỚP HÀO NĐ: case study cho hào nguyên đường (hoặc generic guidance)
    3. LỚP IRON RULE CROSS-LINK: paradigm cổ ↔ Iron Rule project
    + Tổng synthesis THỂ-DỤNG (đặc biệt cho founder paradigm).
    """
    from engine.ha_lac import cast_ha_lac
    from engine.ha_lac.luan_giai_sau import render_full_luan_giai

    tz_norm = _normalize_timezone(request.timezone)
    try:
        cast_result = cast_ha_lac(
            birth_datetime_local=request.birth_datetime_local,
            timezone=tz_norm,
            gender=request.gender,
        )
    except (ValueError, OverflowError, KeyError) as exc:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc múi giờ không hợp lệ.") from exc
    luan = render_full_luan_giai(cast_result)
    return _sanitize_ha_lac_luan_giai_public({
        "algorithm_version": ALGORITHM_VERSION,
        "ha_lac_state": cast_result,
        "luan_giai_sau": luan,
    })


def _gio_ky_mon(request: KyMonCastRequest) -> dict[str, int]:
    """Giờ trên đồng hồ → giờ lập bàn: lùi theo đồng hồ Việt Nam 1943–1975 như mọi lá số (ADR-0040)."""
    try:
        giay = datetime(request.year, request.month, request.day, request.hour, request.minute)
    except ValueError:
        raise HTTPException(422, "Ngày giờ không có thật, bạn xem lại ngày, tháng, giờ, phút.") from None
    luc = datetime.fromisoformat(doi_gio.gio_chuan(giay.isoformat(), request.timezone))
    return {"year": luc.year, "month": luc.month, "day": luc.day, "hour": luc.hour, "minute": luc.minute}


@app.post("/api/ky-mon/cast")
def ky_mon_cast(request: KyMonCastRequest) -> dict[str, object]:
    """Cast a Kỳ Môn Độn Giáp chart (奇門遁甲).

    Trường phái thứ 6 của YI-Chronos. Tổ sư: Lưu Bá Ôn (1311-1375).
    Paradigm: ĐỌC ĐỒNG DẠNG, không predict (Iron Rule #4 + #6).

    Returns 9 cung × 8 môn × 9 tinh × 8 thần — bản đồ năng lượng thời-không.
    Nếu có `task`, thêm field `task_analysis` (3 hướng tốt + 2 hướng tránh
    + cách cục liên quan task) — per Đàm Liên Chương I phần V.
    """
    from engine.ky_mon import cast as cast_ky_mon, analyze_for_task

    result = cast_ky_mon(**_gio_ky_mon(request), method=request.method)

    if request.task:
        result["task_analysis"] = analyze_for_task(result, request.task)

    return {
        "algorithm_version": ALGORITHM_VERSION,
        "ky_mon_state": result,
    }


@app.get("/api/ky-mon/wiki")
def ky_mon_wiki() -> dict[str, object]:
    """Return full KMDG wiki — categories: cung, mon, tinh, than, structure, to_su."""
    from engine.ky_mon import WIKI
    from engine.ky_mon.public_sanitize import sanitize_ky_mon_public

    return {"status": "ok", "wiki": sanitize_ky_mon_public(WIKI)}


@app.get("/api/ky-mon/tasks")
def ky_mon_tasks() -> dict[str, object]:
    """Return 15 task list cho UI dropdown (per Đàm Liên cổ điển)."""
    from engine.ky_mon import list_tasks

    return {"status": "ok", "tasks": list_tasks()}


@app.post("/api/ky-mon/personal-reading")
def ky_mon_personal_reading(request: KyMonCastRequest) -> dict[str, object]:
    """Đọc lá số sinh cá nhân theo Đàm Liên — luận paradigm tác động user.

    Cast bàn KMDG tại khoảnh khắc sinh + run interpret_personal_chart →
    return list of insights specific to user's birth chart.

    Paradigm: KMDG cross-paradigm reading — đọc cấu trúc thời-không tại
    khoảnh khắc ra đời (theo Iron Rule #4 'đọc đồng dạng'), không predict.
    """
    from engine.ky_mon import cast as cast_ky_mon, interpret_personal_chart
    from engine.ky_mon.public_sanitize import sanitize_ky_mon_public

    state = cast_ky_mon(**_gio_ky_mon(request), method=request.method)
    insights = interpret_personal_chart(state)

    return {
        "algorithm_version": ALGORITHM_VERSION,
        "ky_mon_state": sanitize_ky_mon_public(state),
        "personal_insights": sanitize_ky_mon_public(insights),
    }


@app.get("/api/ky-mon/founder-birth-data")
def ky_mon_founder_birth(request: Request) -> dict[str, object]:
    """Founder default birth data — owner-only (contains personal birth datetime)."""
    from api.auth import require_owner
    from engine.ky_mon import list_founder_data

    require_owner(request)
    return {"status": "ok", "data": list_founder_data()}


@app.get("/api/ky-mon/combo-patterns")
def ky_mon_combo_patterns() -> dict[str, object]:
    """Return danh sách 14+ combo Môn × Tinh × Thần patterns."""
    from engine.ky_mon import list_combo_patterns
    from engine.ky_mon.public_sanitize import sanitize_ky_mon_public

    return {"status": "ok", "patterns": sanitize_ky_mon_public(list_combo_patterns())}


class KyMonCellDeepRequest(BaseModel):
    """Luận sâu 1 cell trong bàn KMDG."""
    cung_vn: str
    mon_vn: str | None = None
    tinh_vn: str | None = None
    than_vn: str | None = None
    thien_can: str | None = None
    dia_can: str | None = None


@app.post("/api/ky-mon/cell-deep")
def ky_mon_cell_deep(request: KyMonCellDeepRequest) -> dict[str, object]:
    """Luận sâu 1 cell (cung + môn + tinh + thần) — micro-readings từ Đàm Liên.

    Trả về: mon_deep + tinh_deep + than_deep + triple_combo (nếu có) + overall.
    """
    import unicodedata
    from engine.ky_mon import interpret_cell_deep
    from engine.ky_mon.constants import CUNG_VN
    from engine.ky_mon.public_sanitize import sanitize_ky_mon_public

    cung_norm = unicodedata.normalize("NFC", (request.cung_vn or "").strip())
    valid_cungs = set(CUNG_VN.values())
    if cung_norm not in valid_cungs:
        raise HTTPException(
            status_code=422,
            detail=(
                "Cung không hợp lệ (chỉ nhận 9 cung: Khảm, Cấn, Chấn, Tốn, "
                "Ly, Khôn, Đoài, Càn, Trung)."
            ),
        )
    result = interpret_cell_deep(
        cung_vn=cung_norm,
        mon_vn=request.mon_vn,
        tinh_vn=request.tinh_vn,
        than_vn=request.than_vn,
        thien_can=request.thien_can,
        dia_can=request.dia_can,
    )
    return {"status": "ok", "cell_deep": sanitize_ky_mon_public(result)}


@app.get("/api/ky-mon/element-deep/{kind}/{name}")
def ky_mon_element_deep(kind: str, name: str) -> dict[str, object]:
    """Luận sâu 1 element (mon/tinh/than) — for UI quick lookup.

    kind: 'mon' | 'tinh' | 'than'
    name: VN name (Khai, Thiên Phụ, Trị Phù, ...)
    """
    from engine.ky_mon import MON_DEEP, TINH_DEEP, THAN_DEEP
    from engine.ky_mon.public_sanitize import sanitize_ky_mon_public

    labels = {"mon": "Bát Môn", "tinh": "Cửu Tinh", "than": "Bát Thần"}
    pool = {"mon": MON_DEEP, "tinh": TINH_DEEP, "than": THAN_DEEP}.get(kind)
    if pool is None:
        raise HTTPException(
            status_code=404,
            detail="Loại mục tra cứu không hợp lệ (chỉ hỗ trợ 'mon', 'tinh', 'than').",
        )
    data = pool.get(name)
    if data is None:
        raise HTTPException(
            status_code=404,
            detail=f"Không tìm thấy mục '{name}' trong nhóm {labels[kind]}.",
        )
    return {"status": "ok", "kind": kind, "name": name, "deep": sanitize_ky_mon_public(data)}





# ─── AI Hội Đồng (Sages Council) endpoints ──────────────────────────────────


@app.get("/api/ai/providers")
def ai_list_providers(http_request: Request) -> dict:
    """List all LLM providers + their status (configured? unhealthy?). Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.registry import get_registry

    reg = get_registry()
    providers = reg.list_providers()
    for p in providers:
        p["is_unhealthy"] = reg.is_unhealthy(p["name"])
    return {"status": "ok", "providers": providers}


@app.post("/api/ai/providers/{name}/key")
def ai_set_provider_key(name: str, req: AiProviderKeyRequest, http_request: Request) -> dict:
    """Update API key for a provider at runtime. Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.registry import get_registry

    reg = get_registry()
    try:
        status = reg.set_api_key(name, req.api_key)
        reg.reset_health()  # clear unhealthy marks since key changed
        return {"status": "ok", "provider": status}
    except KeyError:
        return {"status": "not_found", "name": name}


@app.post("/api/ai/providers/reset-health")
def ai_reset_provider_health(http_request: Request) -> dict:
    """Clear all unhealthy marks — useful after recharging account. Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.registry import get_registry

    get_registry().reset_health()
    return {"status": "ok"}


@app.get("/api/email/resend/status")
def email_resend_status(http_request: Request) -> dict:
    """Resend (dịch vụ gửi email reset mật khẩu) đã cấu hình API key chưa? Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.email.resend_client import is_configured
    return {"status": "ok", "configured": is_configured()}


def _dep_require_owner(request: Request) -> dict:
    # Import cục bộ module để monkeypatch api.auth.require_owner (vd fixture as_owner) có hiệu lực.
    import api.auth
    return api.auth.require_owner(request)


def _dep_require_user(request: Request) -> dict:
    # Import cục bộ module để monkeypatch api.auth.require_user có hiệu lực trước kiểm tra Pydantic.
    import api.auth
    return api.auth.require_user(request)


@app.post("/api/email/resend/key", dependencies=[Depends(_dep_require_owner)])
def email_resend_set_key(req: AiProviderKeyRequest, http_request: Request) -> dict:
    """Lưu Resend API key (data/service_keys.json, gitignored, chmod 600). Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.email.resend_client import set_api_key
    set_api_key(req.api_key)
    return {"status": "ok"}


@app.post("/api/email/resend/test")
def email_resend_test(http_request: Request) -> dict:
    """Gửi thử 1 email tới chính email của owner đang đăng nhập — verify key hoạt động
    thật (thay vì chỉ 'đã lưu key', không biết Resend có chấp nhận key/domain hay không)."""
    from api.auth import require_owner
    owner = require_owner(http_request)
    from engine.email.resend_client import send_email
    result = send_email(
        to=owner["email"],
        subject="✅ Test Resend — YI-CHRONOS",
        html="<p>Nếu Anh nhận được email này, Resend đã cấu hình đúng — sẵn sàng gửi link đặt lại mật khẩu.</p>",
    )
    return {"status": "ok" if result["ok"] else "error", "detail": result.get("error")}


@app.post("/api/ai/providers/{name}/notes")
def ai_set_provider_notes(name: str, req: AiProviderNotesRequest, http_request: Request) -> dict:
    """Update notes + plan_type cho provider. Owner-only.

    plan_type:
      - 'coding_plan'        — Claude Code subscription, Cursor Pro, etc.
      - 'api_pay_per_token'  — DeepSeek/OpenAI pay-per-use
      - 'free_tier'          — free credit, has quota limit
      - 'local'              — Ollama, self-hosted
    """
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.registry import get_registry
    try:
        notes = get_registry().set_notes(
            name, plan_type=req.plan_type, notes=req.notes
        )
        return {"status": "ok", "provider": name, "notes": notes}
    except KeyError:
        return {"status": "not_found", "name": name}


@app.post("/api/ai/providers/{name}/test")
def ai_test_provider(name: str, req: AiProviderTestRequest, http_request: Request) -> dict:
    """Test 1 call ngắn tới provider. Đo latency + verify key/config OK. Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.registry import get_registry
    import time as _time
    reg = get_registry()
    try:
        p = reg.get(name)
    except KeyError:
        return {"status": "not_found", "name": name}
    if not p.is_configured:
        return {
            "status": "not_configured",
            "provider": name,
            "message": "Provider chưa được cấu hình (thiếu API key hoặc server chưa chạy)",
        }
    model = req.model or p.default_model
    t0 = _time.time()
    # Reasoning models (M2/M3, R1, v4-pro, etc.) need budget for <think> block before answering.
    # (v4-pro/m3 đã đo prod 2026-06-24: reasoning ăn token → cần budget lớn mới có content.)
    is_reasoning = any(s in model.lower() for s in ("m2", "m3", "reasoner", "thinking", "o1", "v4-pro"))
    max_tok = 500 if is_reasoning else 80
    try:
        resp = p.chat(
            messages=[{"role": "user", "content": req.prompt}],
            model=model, temperature=0.1, max_tokens=max_tok,
        )
        dt = _time.time() - t0
        return {
            "status": "ok",
            "provider": name,
            "model": model,
            "latency_seconds": round(dt, 2),
            "response_preview": resp.content[:200],
            "tokens": {
                "prompt": resp.prompt_tokens,
                "completion": resp.completion_tokens,
                "total": resp.total_tokens,
            },
        }
    except Exception as e:
        return {
            "status": "error",
            "provider": name,
            "model": model,
            "error": f"{type(e).__name__}: {str(e)[:300]}",
        }


@app.get("/api/ai/agents")
def ai_list_agents(http_request: Request) -> dict:
    """List agents with metadata. Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.prompt_store import AGENT_IDS, AGENT_METADATA, is_overridden

    agents = []
    for aid in AGENT_IDS:
        meta = AGENT_METADATA[aid]
        agents.append({
            "id": aid,
            "name_vi": meta["name_vi"],
            "icon": meta["icon"],
            "specialty": meta["specialty"],
            "best_for": meta["best_for"],
            "prompt_overridden": is_overridden(aid),
        })
    return {"status": "ok", "agents": agents}


@app.get("/api/ai/prompts/{agent_id}")
def ai_get_prompt(agent_id: str, http_request: Request) -> dict:
    """Get current prompt (override if exists, else default) + default for reset. Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.prompt_store import ALL_PROMPT_IDS, get_default, get_prompt, is_overridden

    if agent_id not in ALL_PROMPT_IDS:
        return {"status": "not_found", "agent_id": agent_id}
    return {
        "status": "ok",
        "agent_id": agent_id,
        "current": get_prompt(agent_id),
        "default": get_default(agent_id),
        "is_overridden": is_overridden(agent_id),
    }


@app.put("/api/ai/prompts/{agent_id}")
def ai_set_prompt(agent_id: str, req: AiPromptUpdateRequest, http_request: Request) -> dict:
    """Save user override for a prompt. Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.prompt_store import ALL_PROMPT_IDS, set_prompt

    if agent_id not in ALL_PROMPT_IDS:
        return {"status": "not_found", "agent_id": agent_id}
    set_prompt(agent_id, req.content)
    return {"status": "ok", "agent_id": agent_id}


@app.delete("/api/ai/prompts/{agent_id}")
def ai_reset_prompt(agent_id: str, http_request: Request) -> dict:
    """Reset prompt to default (delete user override). Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.prompt_store import ALL_PROMPT_IDS, reset_prompt

    if agent_id not in ALL_PROMPT_IDS:
        return {"status": "not_found", "agent_id": agent_id}
    reset_prompt(agent_id)
    return {"status": "ok", "agent_id": agent_id}


@app.post("/api/ai/council/consult")
def ai_council_consult(req: AiCouncilRequest, http_request: Request) -> dict:
    """Run a full council consultation (3-round Socratic debate). Login required."""
    from api.auth import require_user
    require_user(http_request)
    from engine.ai.council import consult_council

    result = consult_council(
        question=req.question,
        chart_data=req.chart_data,
        chart_summary=req.chart_summary,
        explicit_agents=req.explicit_agents,
        parallel=req.parallel,
        skip_challenge=req.skip_challenge,
        persist=req.persist,
    )
    if not result.get("final_synthesis"):
        raise HTTPException(503, "Các máy viết đang không trả lời được, xin thử lại sau.")
    return {"status": "ok", "session": result}


@app.get("/api/ai/council/sessions")
def ai_council_recent_sessions(limit: int = 20) -> dict:
    from engine.ai.council import list_recent_sessions

    return {"status": "ok", "sessions": list_recent_sessions(limit=limit)}


@app.get("/api/ai/council/sessions/{session_id}")
def ai_council_session(session_id: int) -> dict:
    from engine.ai.council import get_session

    s = get_session(session_id)
    if s is None:
        return {"status": "not_found", "id": session_id}
    return {"status": "ok", "session": s}


# ─── Kanban-based Council (durable, async) ──────────────────────────────────


@app.post("/api/ai/council/kanban/consult")
def ai_kanban_council_consult(req: AiKanbanCouncilRequest, http_request: Request) -> dict:
    """Spawn a P3-quorum kanban council consultation. Login required.

    Server auto-precasts engine outputs for selected sages (if `birth` or
    `event` supplied) so sages don't waste tokens recomputing. Caller can
    also pass `precast_data` directly to skip auto-cast.

    Returns immediately with root_id; client polls /kanban/sessions/{root_id}.
    """
    from api.auth import require_user
    require_user(http_request)
    from engine.ai.kanban_council import consult, save_session, select_sages
    from engine.ai.precast import precast_for_sages

    sages = req.sages or select_sages(req.question)

    # Build precast: explicit precast_data takes precedence, then auto from birth/event
    precast: dict[str, dict] = {}
    if req.birth or req.event:
        precast.update(
            precast_for_sages(sages, birth=req.birth, event=req.event)
        )
    if req.precast_data:
        precast.update(req.precast_data)  # explicit wins

    session = consult(
        question=req.question,
        sages=sages,
        precast_data=precast,
        chart_context=req.chart_context,
        soul_key=req.soul_key,
    )
    save_session(session)
    return {
        "status": "ok",
        "session": session.to_dict(),
        "precast_sages": list(precast.keys()),
    }


@app.get("/api/ai/council/kanban/sessions/{root_id}")
def ai_kanban_council_session(root_id: str) -> dict:
    """Live snapshot of a kanban council session."""
    from engine.ai.kanban_council import load_session, session_snapshot

    session = load_session(root_id)
    if session is None:
        return {"status": "not_found", "root_id": root_id}
    return {"status": "ok", "snapshot": session_snapshot(session)}


@app.get("/api/ai/council/kanban/sessions")
def ai_kanban_council_recent(limit: int = 20) -> dict:
    from engine.ai.kanban_council import list_recent_sessions

    return {"status": "ok", "sessions": list_recent_sessions(limit=limit)}


@app.get("/api/ai/council/kanban/sessions/{root_id}/synthesis")
def ai_kanban_council_synthesis(root_id: str) -> dict:
    """Arbiter's final report if complete; otherwise null."""
    from engine.ai.kanban_council import get_synthesis, load_session

    session = load_session(root_id)
    if session is None:
        return {"status": "not_found", "root_id": root_id}
    synthesis = get_synthesis(session)
    return {
        "status": "ok" if synthesis else "pending",
        "root_id": root_id,
        "synthesis": synthesis,
    }


# ─── Critique queue (sage-suggested engine improvements) ─────────────────────


@app.get("/api/ai/council/critiques")
def ai_council_critiques_list(
    status: str | None = "open",
    priority: str | None = None,
    target_prefix: str | None = None,
    limit: int = 100,
) -> dict:
    """Browse sage-suggested engine improvements.

    Filters:
      - status: open | resolved | dismissed (default: open)
      - priority: low | medium | high
      - target_prefix: e.g. "engine.bat_tu"
    """
    from engine.ai.critique_store import list_critiques

    return {
        "status": "ok",
        "critiques": list_critiques(
            status=status, priority=priority,
            target_prefix=target_prefix, limit=limit,
        ),
    }


@app.get("/api/ai/council/critiques/stats")
def ai_council_critiques_stats() -> dict:
    """Critique queue dashboard summary."""
    from engine.ai.critique_store import stats

    return {"status": "ok", "stats": stats()}


@app.post("/api/ai/council/critiques/{critique_id}/resolve")
def ai_council_critique_resolve(
    critique_id: int, req: AiCritiqueResolveRequest, http_request: Request,
) -> dict:
    """Mark a critique as resolved (anh fixed it) or dismissed (won't fix). Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.ai.critique_store import dismiss_critique, resolve_critique

    if req.action == "dismiss":
        ok = dismiss_critique(critique_id, reason=req.resolution)
    else:
        ok = resolve_critique(critique_id, resolution=req.resolution)
    return {"status": "ok" if ok else "not_found", "id": critique_id}


# ─── YI-Hermes endpoints (separate namespace from user's Mac Hermes) ────────


@app.post("/api/yi-hermes/chat", dependencies=[Depends(_dep_require_user)])
def yi_hermes_chat(req: YiHermesChatRequest, http_request: Request) -> dict:
    """Send a message to YI-Hermes — multi-turn chat. Login required."""
    from api.auth import require_user
    require_user(http_request)
    from engine.yi_hermes import HermesChat, HermesContext
    from engine.yi_hermes.chat import HermesTurn

    ctx_dict = req.context.model_dump() if req.context else {}
    ctx = HermesContext(**ctx_dict)
    history = [
        HermesTurn(
            role=h.get("role", "user"),
            content=h.get("content", ""),
            intent=h.get("intent", ""),
            tokens_used=h.get("tokens_used", 0),
        )
        for h in req.history
    ]

    chat = HermesChat()
    result = chat.send(
        user_message=req.user_message,
        context=ctx,
        history=history,
    )
    return {"status": "ok", "response": result}


class HermesAskRequest(BaseModel):
    question: str
    person_key: str = "self"


@app.post("/api/hermes/ask", dependencies=[Depends(_dep_require_user)])
def hermes_ask(req: HermesAskRequest, http_request: Request) -> dict:
    """H6.0 — trả lời nhanh 1-sage cho USER WEB đang đăng nhập (đồng bộ, trả ngay).
    Đi qua run_quick: rào phạm vi → gate (gói/free) → ngân sách → 1 sage → post-filter →
    lưu + cache. Resolve theo user_id (không cần firebase_uid/service-key)."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine.hermes_service import run_quick
    return run_quick("", req.question, req.person_key, user_id=user["user_id"])


class HermesCouncilRequest(BaseModel):
    question: str
    person_key: str = "self"
    agents: Optional[list[str]] = None   # tag sage user CHỌN; None = Trọng tài tự định tuyến


@app.post("/api/hermes/council", dependencies=[Depends(_dep_require_user)])
def hermes_council_ask(req: HermesCouncilRequest, http_request: Request) -> dict:
    """Trang Hỏi Hermes — HỎI HỘI ĐỒNG đa-sage cho người đang xem (login).
    run_council: rào phạm vi → gate (gói/free/xu) → ngân sách → council (chọn sage tùy chọn) →
    trả tiếng nói TỪNG sage (voices) + tổng hợp arbiter (synthesis) + cờ paradigm."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine.hermes_service import run_council
    return run_council("", req.question, req.person_key,
                       user_id=user["user_id"], explicit_agents=req.agents)


_CELERY_JOB_ID_RE = re.compile(r"\A[A-Za-z0-9_-]{1,128}\Z")
_CELERY_JOB_OWNER_TTL = 25 * 3600  # >= result_expires (24h) + 1h du dia tinh tu luc enqueue


def _job_owner_ttl() -> int:
    try:
        from engine.tasks.celery_app import celery_app
        exp = int(celery_app.conf.get("result_expires") or 0)
        return max(exp, 24 * 3600) + 3600
    except Exception:
        return _CELERY_JOB_OWNER_TTL


def _decode_owner_str(raw: object) -> str | None:
    if raw is None:
        return None
    if isinstance(raw, (bytes, bytearray)):
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            return ""
    if isinstance(raw, str):
        return raw
    return ""


def _owner_matches(a: str, b: str) -> bool:
    import hmac as _hmac

    if not a or not b:
        return False
    return _hmac.compare_digest(a.encode("utf-8"), b.encode("utf-8"))


def _record_celery_job_owner(job_id: str, user_id: int | str) -> None:
    if not _CELERY_JOB_ID_RE.match(str(job_id)):
        raise ValueError("invalid celery job id")
    from engine.tasks.celery_app import celery_app
    celery_app.backend.client.setex(
        f"yi:job_owner:{job_id}", _job_owner_ttl(), str(user_id),
    )


def _enqueue_owned_celery_job(task, kwargs: dict, user_id: int | str) -> str:
    """Ghi chủ sở hữu TRƯỚC khi đẩy job at-most-once để tránh race và job mồ côi khi Redis lỗi."""
    import uuid as _uuid

    if "user_id" in kwargs and str(kwargs["user_id"]) != str(user_id):
        raise ValueError("job owner mismatch")
    job_id = str(_uuid.uuid4())
    _record_celery_job_owner(job_id, user_id)
    task.apply_async(kwargs=kwargs, task_id=job_id)
    return job_id


def _check_celery_job_owner(job_id: str, user_id: int | str) -> object:
    """Fail-closed ownership check for web async Hermes / DeepReading jobs."""
    if not _CELERY_JOB_ID_RE.match(str(job_id)):
        raise HTTPException(404, "Không tìm thấy phiên đọc.")
    from engine.tasks.celery_app import celery_app

    uid_str = str(user_id)
    try:
        raw_owner = celery_app.backend.client.get(f"yi:job_owner:{job_id}")
    except Exception as exc:
        logging.getLogger(__name__).warning("failed to read job owner for %s: %s", job_id, type(exc).__name__)
        raise HTTPException(503, "Chưa kiểm tra được quyền truy cập phiên đọc.")

    owner_str = _decode_owner_str(raw_owner)
    if owner_str is not None and not _owner_matches(owner_str, uid_str):
        raise HTTPException(404, "Không tìm thấy phiên đọc.")

    try:
        res = celery_app.AsyncResult(job_id)
        res_kwargs = getattr(res, "kwargs", None)
    except Exception as exc:
        logging.getLogger(__name__).warning("failed to read job meta for %s: %s", job_id, type(exc).__name__)
        raise HTTPException(503, "Chưa kiểm tra được quyền truy cập phiên đọc.")

    kw_uid = res_kwargs.get("user_id") if isinstance(res_kwargs, dict) else None
    if kw_uid is not None and not _owner_matches(str(kw_uid), uid_str):
        raise HTTPException(404, "Không tìm thấy phiên đọc.")
    if owner_str is None and kw_uid is None:
        raise HTTPException(404, "Không tìm thấy phiên đọc.")
    return res


@app.post("/api/hermes/council/enqueue", dependencies=[Depends(_dep_require_user)])
def hermes_council_enqueue(req: HermesCouncilRequest, http_request: Request) -> dict:
    """Hỏi Hermes ASYNC — luận SÂU chạy NGẦM (3 vòng Socratic, nhiều phút). Enqueue → job_id;
    frontend poll /job/{id} tới khi xong (KHÔNG timeout như gọi sync). Rào phạm vi chạy ngay
    (rẻ, không LLM) → ngoài miền/cần làm rõ thì trả lời luôn, không xếp hàng."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine import hermes_guard as guard
    sv = guard.classify_scope(req.question)
    if sv.verdict != "in_scope":
        return {"status": sv.verdict, "reply": sv.reply}
    try:
        from engine.hermes_service import bay_gio_vn
        from engine.tasks.jobs import hermes_council_run
        job_id = _enqueue_owned_celery_job(
            hermes_council_run,
            {"question": req.question, "person_key": req.person_key,
             "user_id": user["user_id"], "explicit_agents": req.agents, "luc_hoi": bay_gio_vn()},
            user["user_id"],
        )
        return {"status": "processing", "job_id": job_id}
    except Exception as e:
        logging.getLogger(__name__).warning("council enqueue failed (broker?) (%s)", type(e).__name__)
        raise HTTPException(503, "Máy đọc tạm chưa sẵn sàng. Bạn vui lòng thử lại sau ít phút.")


@app.get("/api/hermes/council/job/{job_id}")
def hermes_council_job(job_id: str, http_request: Request) -> dict:
    """Trạng thái job Hội Đồng (web, login, đúng chủ job). Poll tới state=SUCCESS → result."""
    from api.auth import require_user
    user = require_user(http_request)
    res = _check_celery_job_owner(job_id, user["user_id"])
    out: dict = {"job_id": job_id, "state": res.state}
    if res.successful():
        out["result"] = res.result
    elif res.failed():
        logging.getLogger(__name__).error("council job failed: %s", type(res.result).__name__)
        out["error"] = "Phiên hỏi đáp gặp sự cố tạm thời. Vui lòng thử lại sau."
    return out


class DeepReadingWebRequest(BaseModel):
    person_key: str = "self"
    force: bool = False   # True = luận LẠI (trừ xu mới); False = dùng bản đã lưu nếu có (miễn phí)


@app.post("/api/hermes/deep-reading/enqueue", dependencies=[Depends(_dep_require_user)])
def hermes_deep_reading_enqueue(req: DeepReadingWebRequest, http_request: Request) -> dict:
    """Luận Sâu Trọn Đời ASYNC (web, login) — phê mệnh DeepSeek chạy ngầm 30-90s (99 xu).
    Precheck (sync/giờ sinh/quyền) trả sớm → enqueue → job_id; frontend poll /job/{id}.
    Mirror Hội Đồng nhưng KHÔNG có câu hỏi (luận trọn lá)."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine.deep_reading import precheck
    pc = precheck(user_id=user["user_id"], person_key=req.person_key)
    if not pc.get("ok"):
        return {"status": pc.get("reason", "error"), "code": pc.get("code"),
                "need": pc.get("need"), "have": pc.get("have")}
    try:
        from engine.tasks.jobs import deepread_run
        job_id = _enqueue_owned_celery_job(
            deepread_run,
            {"user_id": user["user_id"], "person_key": req.person_key, "force": req.force},
            user["user_id"],
        )
        return {"status": "processing", "job_id": job_id}
    except Exception as e:
        logging.getLogger(__name__).warning("deep-reading enqueue failed (broker?) (%s)", type(e).__name__)
        raise HTTPException(503, "Máy viết bài tạm chưa sẵn sàng. Bạn vui lòng thử lại sau ít phút.")


@app.get("/api/hermes/deep-reading/job/{job_id}")
def hermes_deep_reading_job(job_id: str, http_request: Request) -> dict:
    """Trạng thái job Luận Sâu (web, login, đúng chủ job). Poll tới state=SUCCESS → result."""
    from api.auth import require_user
    user = require_user(http_request)
    res = _check_celery_job_owner(job_id, user["user_id"])
    out: dict = {"job_id": job_id, "state": res.state}
    if res.successful():
        out["result"] = res.result
    elif res.failed():
        logging.getLogger(__name__).error("deep-reading job failed: %s", type(res.result).__name__)
        out["error"] = "Quá trình lập bài đọc sâu gặp sự cố tạm thời. Vui lòng thử lại sau."
    return out


@app.get("/api/hermes/deep-reading/latest")
def hermes_deep_reading_latest(http_request: Request, person_key: str = "self") -> dict:
    """Bản Luận Sâu ĐÃ LƯU gần nhất (MIỄN PHÍ, không trừ xu) — frontend nạp khi mở panel
    để không phải luận lại + trả tiền lần nữa (Anh 2026-07-27)."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine.deep_reading import get_latest
    saved = get_latest(user_id=user["user_id"], person_key=person_key)
    return saved or {"status": "empty"}


@app.get("/api/chan-dung")
def chan_dung_get(http_request: Request, person_key: str = "self", tu_hoa_phai: str | None = None) -> dict:
    """Chân Dung khách hàng — tổng hợp DETERMINISTIC 'khách LÀ AI' từ 3 lá số (Bát Tự cốt cách +
    Tử Vi mệnh + Chiếu Đởm nội tâm) + sản phẩm tốt nhất. Login-gated. Nhanh, free, đọc đồng dạng
    (không predict). Bản LLM văn xuôi sâu = sản phẩm trả phí (Luận Sâu / Hội Đồng)."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine.hermes_service import _resolve_entry
    _uid, person = _resolve_entry(None, user["user_id"], person_key)
    if not person:
        return {"ok": False, "reason": "not_found"}
    from engine.chan_dung import build_chan_dung
    from engine.tu_vi.tu_hoa_phai import chuan_phai
    try:
        phai = chuan_phai(tu_hoa_phai)
    except ValueError as e:
        logger.warning("Phái Tứ Hóa không hợp lệ (chan-dung): %s", type(e).__name__)
        raise HTTPException(status_code=422, detail="Phái Tứ Hóa không hợp lệ.")
    return build_chan_dung(person, phai)


@app.get("/api/hermes/sages")
def hermes_sages(http_request: Request) -> dict:
    """Danh sách sage cho picker trang Hỏi Hermes (login). Metadata công khai, không nhạy cảm."""
    from api.auth import require_user
    require_user(http_request)
    from engine.ai.la_cho_sage import CAC_MON
    from engine.ai.prompt_store import AGENT_METADATA
    from engine.admin_hermes import is_sage_enabled
    # Các môn đọc được từ giờ sinh, và Mai Hoa: chọn môn này thì hội đồng gieo một quẻ theo lúc gửi câu hỏi (ADR-0028, ADR-0044).
    sages = [{"tag": t, **AGENT_METADATA.get(t, {})} for t in CAC_MON if is_sage_enabled(t)]
    return {"status": "ok", "sages": sages}


# ─── Ví Xu (YI-web parity — user đăng nhập) ──────────────────────────────────
@app.get("/api/wallet")
def wallet_me(http_request: Request) -> dict:
    """Số dư ví + chi phí + lượt quick free còn lại của USER WEB đang đăng nhập."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine import ratelimit, xu_wallet
    from engine.payments import topup
    uid = user["user_id"]
    daily = xu_wallet.daily_bonus_peek(uid)
    return {
        "balance": xu_wallet.get_balance(uid),
        "xu_cost": xu_wallet.XU_COST,
        "xu_packages": xu_wallet.WEB_PACKAGE_XU,
        "topup_mode": topup.get_mode(),
        "topup_enabled": topup.get_mode() != "tat",
        "free_quick_remaining": ratelimit.remaining(
            f"quick_free:{uid}", xu_wallet.FREE_QUICK_PER_DAY, 86400),
        "free_quick_per_day": xu_wallet.FREE_QUICK_PER_DAY,
        "daily_bonus_xu": xu_wallet.DAILY_BONUS_XU,
        "daily_bonus_available": daily["available"],   # hết cửa sổ welcome → False (ẩn nút)
        "daily_bonus_days_left": daily["days_left"],
        "daily_bonus_claimed_today": daily["reason"] == "already_claimed",
    }


@app.post("/api/wallet/claim-daily")
def wallet_me_claim(http_request: Request) -> dict:
    """Tặng xu đăng nhập 1 lần/ngày (welcome window) cho user web."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine import xu_wallet
    return xu_wallet.claim_daily(user["user_id"])


class PromoRedeemRequest(BaseModel):
    code: str


@app.post("/api/wallet/redeem", dependencies=[Depends(_dep_require_user)])
def wallet_redeem(req: PromoRedeemRequest, http_request: Request) -> dict:
    """User nhập MÃ QUÀ → cộng xu qua ví trung tâm (AppChat đọc số dư chung → tự đồng bộ).
    Login required. 1 lần/user theo cấu hình mã."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine import promo_codes
    r = promo_codes.redeem(user["user_id"], req.code)
    if not r.get("ok"):
        return {"status": "error", "reason": r.get("reason")}
    try:   # push real-time → AppChat refresh số dư tức thì (best-effort)
        from engine import appchat_notify
        appchat_notify.notify_wallet(user["user_id"], r["balance"], delta=r["xu"], reason="promo")
    except Exception:
        pass
    return {"status": "ok", **r}


@app.get("/api/wallet/transactions", dependencies=[Depends(_dep_require_user)])
def wallet_me_transactions(http_request: Request, limit: int = 30) -> dict:
    """Lịch sử cộng/trừ xu (sổ cái riêng) của USER WEB đang đăng nhập."""
    from api.auth import require_user
    user = require_user(http_request)
    from engine import xu_wallet
    return {"status": "ok",
            "transactions": xu_wallet.recent_ledger(user["user_id"], limit=min(int(limit), 100))}


# ─── Phòng Quản Trị Hermes (owner-only console — plan 2026-06-18) ────────────
class _SoulEditReq(BaseModel):
    content: str


class _EvolveReviewReq(BaseModel):
    approve: bool
    note: str = ""


class _CommanderReq(BaseModel):
    question: str


@app.get("/api/admin/hermes/roster")
def admin_hermes_roster(request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.admin_hermes import get_roster
    return {"status": "ok", "roster": get_roster()}


@app.post("/api/admin/hermes/sage/{tag}/toggle", dependencies=[Depends(_dep_require_owner)])
def admin_hermes_toggle(tag: str, request: Request) -> dict:
    from api.auth import require_owner
    from engine import admin_hermes as ah
    user = require_owner(request)
    new_state = not ah.is_sage_enabled(tag)
    ah.set_sage_enabled(tag, new_state)
    ah.audit("toggle_sage", actor_user_id=user["user_id"],
             details={"tag": tag, "enabled": new_state})
    return {"status": "ok", "tag": tag, "enabled": new_state}


@app.get("/api/admin/hermes/sage/{tag}/soul", dependencies=[Depends(_dep_require_owner)])
def admin_hermes_get_soul(tag: str, request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.ai import prompt_store as ps
    try:
        return {"status": "ok", "tag": tag, "soul": ps.get_prompt(tag),
                "overridden": ps.is_overridden(tag), "default": ps.get_default(tag)}
    except Exception:
        raise HTTPException(status_code=404, detail=f"unknown sage/prompt: {tag}")


@app.put("/api/admin/hermes/sage/{tag}/soul", dependencies=[Depends(_dep_require_owner)])
def admin_hermes_set_soul(tag: str, req: _SoulEditReq, request: Request) -> dict:
    from api.auth import require_owner
    from engine.ai import prompt_store as ps
    from engine import admin_hermes as ah
    user = require_owner(request)
    try:
        ps.set_prompt(tag, req.content)
    except Exception:
        raise HTTPException(status_code=404, detail=f"unknown sage/prompt: {tag}")
    ah.audit("edit_soul", actor_user_id=user["user_id"],
             details={"tag": tag, "size": len(req.content)})
    return {"status": "ok", "tag": tag, "size": len(req.content)}


@app.get("/api/admin/hermes/evolve/pending", dependencies=[Depends(_dep_require_owner)])
def admin_hermes_evolve_pending(request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine import evolve_gate
    return {"status": "ok", "pending": evolve_gate.list_pending(limit=100)}


@app.post("/api/admin/hermes/evolve/{proposal_id}/review", dependencies=[Depends(_dep_require_owner)])
def admin_hermes_evolve_review(proposal_id: int, req: _EvolveReviewReq,
                               request: Request) -> dict:
    from api.auth import require_owner
    from engine import evolve_gate, admin_hermes as ah
    user = require_owner(request)
    res = evolve_gate.review(proposal_id, approve=req.approve,
                             reviewer=f"owner:{user['user_id']}", note=req.note)
    ah.audit("evolve_review", actor_user_id=user["user_id"],
             details={"id": proposal_id, "approve": req.approve, "result": res})
    return {"status": "ok", **res}


@app.get("/api/admin/hermes/metrics")
def admin_hermes_metrics(request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.admin_hermes import get_metrics
    return {"status": "ok", "metrics": get_metrics()}


@app.get("/api/admin/hermes/audit")
def admin_hermes_audit_log(request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.admin_hermes import list_audit
    return {"status": "ok", "audit": list_audit(limit=100)}


@app.post("/api/admin/hermes/commander/ask", dependencies=[Depends(_dep_require_owner)])
def admin_hermes_commander(req: _CommanderReq, request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.admin_hermes import commander_answer
    return {"status": "ok", **commander_answer(req.question)}


class _MasterReviewReq(BaseModel):
    sample_question: str = ""
    tags: Optional[list[str]] = None


@app.post("/api/admin/hermes/master-review", dependencies=[Depends(_dep_require_owner)])
def admin_hermes_master_review(req: _MasterReviewReq, request: Request) -> dict:
    """Hermes Chúa: rà soát công việc + giao mỗi sage con TỰ ĐÁNH GIÁ sản phẩm (owner-only).

    Chạy song song self-eval từng sage → tổng hợp flagged. Tốn LLM (1 call/sage) → owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.hermes_master import master_review
    return {"status": "ok", **master_review(sample_question=req.sample_question or None,
                                             tags=req.tags, max_workers=8)}


@app.get("/api/yi-hermes/modules", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_modules() -> dict:
    """List all modules YI-Hermes knows about."""
    from engine.yi_hermes import get_librarian

    lib = get_librarian()
    return {
        "status": "ok",
        "modules": lib.list_modules(),
        "summary": lib.schools_summary(),
    }


@app.get("/api/yi-hermes/glossary")
def yi_hermes_glossary_list(
    module: str | None = None,
    limit: int | None = Query(default=None, ge=1, le=200),
) -> dict:
    """List glossary terms, optionally filtered by module."""
    from engine.yi_hermes import get_glossary_store
    from engine.yi_hermes.glossary import clean_public_glossary_dict

    store = get_glossary_store()
    terms = store.list_all(module=module)
    if limit is not None:
        terms = terms[:limit]
    return {
        "status": "ok",
        "count": len(terms),
        "modules_summary": store.modules_summary(),
        "terms": [clean_public_glossary_dict(t.to_dict()) for t in terms],
    }


@app.get("/api/yi-hermes/glossary/search")
def yi_hermes_glossary_search(q: str, limit: int = Query(default=30, ge=1, le=200)) -> dict:
    """Fuzzy search glossary."""
    from engine.yi_hermes import get_glossary_store
    from engine.yi_hermes.glossary import clean_public_glossary_dict, expand_public_glossary_queries

    if not q.strip():
        return {"status": "error", "message": "Query empty"}
    store = get_glossary_store()
    seen: set[str] = set()
    results = []
    for cand in expand_public_glossary_queries(q):
        for term in store.search(cand, limit=limit):
            if term.term_vi not in seen:
                seen.add(term.term_vi)
                results.append(term)
                if len(results) >= limit:
                    break
        if len(results) >= limit:
            break
    return {
        "status": "ok",
        "query": q,
        "count": len(results),
        "terms": [clean_public_glossary_dict(t.to_dict()) for t in results],
    }


@app.get("/api/yi-hermes/glossary/term/{term_vi}")
def yi_hermes_glossary_get(term_vi: str) -> dict:
    """Get single term by Vietnamese name (URL-encoded)."""
    from engine.yi_hermes import get_glossary_store
    from engine.yi_hermes.glossary import clean_public_glossary_dict, resolve_public_glossary_key

    store = get_glossary_store()
    t = store.get(term_vi)
    if t is None:
        raw_key = resolve_public_glossary_key(term_vi)
        if raw_key != term_vi:
            t = store.get(raw_key)
    if t is None:
        raise HTTPException(
            status_code=404,
            detail=f"Không tìm thấy thuật ngữ '{term_vi}'.",
        )
    return {"status": "ok", "term": clean_public_glossary_dict(t.to_dict())}


@app.put("/api/yi-hermes/glossary/term/{term_vi}", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_glossary_upsert(term_vi: str, req: YiHermesGlossaryUpsertRequest, http_request: Request) -> dict:
    """Add or update a glossary term. Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.yi_hermes import GlossaryTerm, get_glossary_store

    term = GlossaryTerm(
        term_vi=req.term_vi or term_vi,
        term_zh=req.term_zh,
        module=req.module,
        short_def=req.short_def,
        long_def=req.long_def,
        example=req.example,
        see_also=req.see_also,
    )
    get_glossary_store().upsert(term)
    return {"status": "ok", "term": term.to_dict()}


@app.delete("/api/yi-hermes/glossary/term/{term_vi}", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_glossary_delete(term_vi: str, http_request: Request) -> dict:
    """Delete glossary term. Owner-only."""
    from api.auth import require_owner
    require_owner(http_request)
    from engine.yi_hermes import get_glossary_store

    deleted = get_glossary_store().delete(term_vi)
    return {"status": "ok" if deleted else "not_found", "term_vi": term_vi}


# ─── YI-Hermes Soul + Memory endpoints ────────────────────────────────────


# Helper for yi-hermes per-user resources: must be the calling user OR owner.
# Previously these endpoints were fully unauthenticated — anyone could curl
# /api/yi-hermes/soul/1 and read anh's communication style + learned traits.
def _yi_hermes_require_self_or_owner(user_id: str, request: Request) -> dict:
    from api.auth import require_user
    user = require_user(request)
    if user.get("role") == "owner":
        return user
    if str(user.get("user_id")) == str(user_id):
        return user
    raise HTTPException(403, "forbidden")


@app.get("/api/yi-hermes/soul/{user_id}")
def yi_hermes_soul_get(user_id: str, request: Request) -> dict:
    """Get user's Soul profile (creates default if not seen before)."""
    from engine.yi_hermes import get_soul

    _yi_hermes_require_self_or_owner(user_id, request)
    soul = get_soul(user_id)
    return {"status": "ok", "soul": soul.to_dict()}


@app.put("/api/yi-hermes/soul/{user_id}", dependencies=[Depends(_dep_require_user)])
def yi_hermes_soul_update(user_id: str, req: YiHermesSoulUpdateRequest, request: Request) -> dict:
    """Partial update to Soul (only non-None fields are applied)."""
    from engine.yi_hermes import update_soul

    _yi_hermes_require_self_or_owner(user_id, request)
    patch = {k: v for k, v in req.model_dump().items() if v is not None}
    soul = update_soul(user_id, patch)
    return {"status": "ok", "soul": soul.to_dict()}


@app.delete("/api/yi-hermes/soul/{user_id}")
def yi_hermes_soul_reset(user_id: str, request: Request) -> dict:
    """Wipe Soul → restart with default."""
    from engine.yi_hermes import reset_soul

    _yi_hermes_require_self_or_owner(user_id, request)
    soul = reset_soul(user_id)
    return {"status": "ok", "soul": soul.to_dict()}


@app.get("/api/yi-hermes/memory/{user_id}/facts", dependencies=[Depends(_dep_require_user)])
def yi_hermes_memory_list_facts(user_id: str, request: Request, category: str | None = None, limit: int = 50) -> dict:
    """List facts about user. Self-or-owner only."""
    from engine.yi_hermes import fact_categories_summary, list_facts

    _yi_hermes_require_self_or_owner(user_id, request)
    facts = list_facts(user_id, category=category, limit=limit)
    return {
        "status": "ok",
        "count": len(facts),
        "category_summary": fact_categories_summary(user_id),
        "facts": [f.to_dict() for f in facts],
    }


@app.post("/api/yi-hermes/memory/{user_id}/facts", dependencies=[Depends(_dep_require_user)])
def yi_hermes_memory_add_fact(user_id: str, req: YiHermesFactAddRequest, request: Request) -> dict:
    """Add a fact about user. Self-or-owner only."""
    from engine.yi_hermes import add_fact

    _yi_hermes_require_self_or_owner(user_id, request)
    fact_id = add_fact(
        user_id=user_id,
        fact=req.fact,
        category=req.category,
        confidence=req.confidence,
        notes=req.notes,
    )
    return {"status": "ok", "fact_id": fact_id}


@app.delete("/api/yi-hermes/memory/facts/{fact_id}", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_memory_delete_fact(fact_id: int, request: Request) -> dict:
    """Delete a memory fact. Owner-only (we don't have fact→user mapping
    cheaply here; restrict to owner)."""
    from api.auth import require_owner
    from engine.yi_hermes import delete_fact

    require_owner(request)
    deleted = delete_fact(fact_id)
    return {"status": "ok" if deleted else "not_found", "fact_id": fact_id}


@app.get("/api/yi-hermes/memory/{user_id}/summaries", dependencies=[Depends(_dep_require_user)])
def yi_hermes_memory_list_summaries(user_id: str, request: Request, limit: int = 20) -> dict:
    from engine.yi_hermes import list_summaries

    _yi_hermes_require_self_or_owner(user_id, request)
    summaries = list_summaries(user_id, limit=limit)
    return {
        "status": "ok",
        "count": len(summaries),
        "summaries": [s.to_dict() for s in summaries],
    }


@app.post("/api/yi-hermes/memory/{user_id}/summaries", dependencies=[Depends(_dep_require_user)])
def yi_hermes_memory_add_summary(user_id: str, req: YiHermesSummaryAddRequest, request: Request) -> dict:
    from engine.yi_hermes import add_summary

    _yi_hermes_require_self_or_owner(user_id, request)
    sid = add_summary(
        user_id=user_id,
        summary=req.summary,
        key_topics=req.key_topics,
        chart_data_hash=req.chart_data_hash,
    )
    return {"status": "ok", "summary_id": sid}


@app.get("/api/yi-hermes/memory/{user_id}/search", dependencies=[Depends(_dep_require_user)])
def yi_hermes_memory_search(user_id: str, q: str, request: Request, limit: int = 5) -> dict:
    """FTS search past summaries. Self-or-owner only."""
    from engine.yi_hermes import search_summaries

    _yi_hermes_require_self_or_owner(user_id, request)
    results = search_summaries(user_id, q, limit=limit)
    return {
        "status": "ok",
        "query": q,
        "count": len(results),
        "summaries": [s.to_dict() for s in results],
    }


@app.get("/api/yi-hermes/memory/{user_id}/top-terms", dependencies=[Depends(_dep_require_user)])
def yi_hermes_memory_top_terms(user_id: str, request: Request, limit: int = 10) -> dict:
    from engine.yi_hermes import top_viewed_terms

    _yi_hermes_require_self_or_owner(user_id, request)
    rows = top_viewed_terms(user_id, limit=limit)
    return {
        "status": "ok",
        "top_terms": [{"term_vi": t, "count": c} for t, c in rows],
    }


@app.get("/api/yi-hermes/memory/{user_id}/full")
def yi_hermes_memory_full(user_id: str, request: Request) -> dict:
    """Full memory + soul snapshot for the 'Hermes nhớ về anh' UI panel.
    Self-or-owner only — previously unrestricted."""
    from engine.yi_hermes import (
        get_soul,
        list_facts,
        list_summaries,
        top_viewed_terms,
        fact_categories_summary,
    )

    _yi_hermes_require_self_or_owner(user_id, request)
    soul = get_soul(user_id)
    facts = list_facts(user_id, limit=20)
    summaries = list_summaries(user_id, limit=10)
    top_terms = top_viewed_terms(user_id, limit=10)

    return {
        "status": "ok",
        "user_id": user_id,
        "soul": soul.to_dict(),
        "facts": [f.to_dict() for f in facts],
        "fact_categories": fact_categories_summary(user_id),
        "summaries": [s.to_dict() for s in summaries],
        "top_viewed_terms": [{"term_vi": t, "count": c} for t, c in top_terms],
    }


# ─── YI-Hermes Context (Manifest + Founder + Bootstrap) ──────────────────────


@app.get("/api/yi-hermes/context/manifest")
def yi_hermes_get_manifest(request: Request) -> dict:
    """Get the YI-CHRONOS project manifest (owner-only)."""
    from api.auth import require_owner
    from engine.yi_hermes import get_manifest

    require_owner(request)
    content = get_manifest()
    return {
        "status": "ok",
        "content": content,
        "size_chars": len(content),
    }


@app.put("/api/yi-hermes/context/manifest", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_update_manifest(req: YiHermesContentUpdateRequest, request: Request) -> dict:
    """Overwrite project manifest. Hermes reloads automatically. Owner-only —
    previously anyone could PUT and wipe the project manifest file."""
    from api.auth import require_owner
    from engine.yi_hermes import update_manifest

    require_owner(request)
    update_manifest(req.content)
    return {"status": "ok", "size_chars": len(req.content)}


@app.get("/api/yi-hermes/context/founder")
def yi_hermes_get_founder(request: Request) -> dict:
    """Get the founder profile that Hermes reads when chatting with anh.

    Owner-only: this file contains anh's personal identity (email,
    Telegram ID, location, communication style, Bát Tự pillars, etc.).
    Previously unrestricted — `curl /api/yi-hermes/context/founder`
    returned the full markdown to any visitor.
    """
    from api.auth import get_current_user
    from engine.yi_hermes import get_founder_profile, get_founder_soul_keys

    user = get_current_user(request)
    if not user or user.get("role") != "owner":
        raise HTTPException(403, "owner-only")

    content = get_founder_profile()
    return {
        "status": "ok",
        "content": content,
        "size_chars": len(content),
        "founder_soul_keys": list(get_founder_soul_keys()),
    }


@app.put("/api/yi-hermes/context/founder", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_update_founder(req: YiHermesContentUpdateRequest, request: Request) -> dict:
    """Overwrite founder profile. Hermes reloads automatically.

    Owner-only: previously any caller could PUT and replace anh's
    profile file on disk — content integrity + Hermes behavior leak.
    """
    from api.auth import get_current_user
    from engine.yi_hermes import update_founder_profile

    user = get_current_user(request)
    if not user or user.get("role") != "owner":
        raise HTTPException(403, "owner-only")

    update_founder_profile(req.content)
    return {"status": "ok", "size_chars": len(req.content)}


@app.post("/api/yi-hermes/context/reload")
def yi_hermes_reload_context(http_request: Request) -> dict:
    """Force-reload manifest + founder from disk (clear cache). OWNER-ONLY — admin op
    (xoá cache + đọc đĩa hồ sơ founder); chặn guest spam I/O (review 2026-06-21)."""
    from api.auth import require_owner
    from engine.yi_hermes import reload_context_files

    require_owner(http_request)
    reload_context_files()
    return {"status": "ok"}


@app.get("/api/yi-hermes/context/summary/{soul_key}")
def yi_hermes_context_summary_for(soul_key: str, http_request: Request) -> dict:
    """Show what context is currently injected for a given soul_key.

    For UI: 'Hermes biết gì về user này?'. OWNER-ONLY — soul_key tuỳ ý (gồm _founder)
    là data nhạy cảm; end-user có namespace riêng (/api/auth/my). Vá rò 2026-06-18.
    """
    from api.auth import require_owner
    require_owner(http_request)
    from engine.yi_hermes import context_summary

    # URL-decode soul_key (might contain ':')
    return {"status": "ok", "context": context_summary(soul_key)}


# ─── Person + Relationship + Dyad endpoints ─────────────────────────────────


# ─── Note on /api/yi-hermes/persons/* gating ─────────────────────────────────
# This namespace is anh's personal social graph: founder Bát Tự + family +
# colleagues + relationship notes. Previously entirely unauthenticated —
# `curl /api/yi-hermes/persons/_founder` returned anh's full chart. Gating
# everything to owner-only since these endpoints are not exposed to public
# users (each end-user has their own `user_persons` namespace via /api/auth/my).


@app.post("/api/yi-hermes/persons", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_create_person(req: PersonCreateRequest, request: Request) -> dict:
    """Create a new Person profile (owner-only — anh's social graph)."""
    from api.auth import require_owner
    from engine.yi_hermes.persons import create_person

    require_owner(request)
    p = create_person(**req.model_dump())
    return {"status": "ok", "person": p.to_dict()}


@app.get("/api/yi-hermes/persons", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_list_persons(
    request: Request,
    relationship_to_founder: str | None = None,
    day_master: str | None = None,
    limit: int = 100,
) -> dict:
    from api.auth import require_owner
    from engine.yi_hermes.persons import list_persons

    require_owner(request)
    persons = list_persons(
        relationship_to_founder=relationship_to_founder,
        day_master=day_master, limit=limit,
    )
    return {"status": "ok", "persons": [p.to_dict() for p in persons], "count": len(persons)}


@app.get("/api/yi-hermes/persons/{person_id}")
def yi_hermes_get_person(person_id: str, request: Request) -> dict:
    from api.auth import require_owner
    from engine.yi_hermes.persons import get_person

    require_owner(request)
    p = get_person(person_id)
    if not p:
        return {"status": "not_found", "person_id": person_id}
    return {"status": "ok", "person": p.to_dict()}


@app.put("/api/yi-hermes/persons/{person_id}", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_update_person(person_id: str, req: PersonUpdateRequest, request: Request) -> dict:
    from api.auth import require_owner
    from engine.yi_hermes.persons import update_person

    require_owner(request)
    patch = {k: v for k, v in req.model_dump().items() if v is not None}
    p = update_person(person_id, patch)
    if not p:
        return {"status": "not_found", "person_id": person_id}
    return {"status": "ok", "person": p.to_dict()}


@app.post("/api/yi-hermes/persons/{person_id}/layer", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_update_layer(person_id: str, req: PersonLayerUpdateRequest, request: Request) -> dict:
    """Merge `patch` into the named layer of person (career/health/physiognomy/...). Owner-only."""
    from api.auth import require_owner
    from engine.yi_hermes.persons import update_layer

    require_owner(request)
    p = update_layer(person_id, req.layer, req.patch, confidence=req.confidence)
    if not p:
        return {"status": "not_found", "person_id": person_id}
    return {"status": "ok", "person": p.to_dict()}


@app.post("/api/yi-hermes/persons/{person_id}/notes", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_add_person_note(person_id: str, req: PersonNoteRequest, request: Request) -> dict:
    from api.auth import require_owner
    from engine.yi_hermes.persons import add_note

    require_owner(request)
    note_id = add_note(
        person_id, req.body, source=req.source,
        confidence=req.confidence, layer_hint=req.layer_hint,
    )
    return {"status": "ok", "note_id": note_id}


@app.get("/api/yi-hermes/persons/{person_id}/notes", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_list_person_notes(person_id: str, request: Request, layer_hint: str | None = None, limit: int = 50) -> dict:
    from api.auth import require_owner
    from engine.yi_hermes.persons import list_notes

    require_owner(request)
    notes = list_notes(person_id, layer_hint=layer_hint, limit=limit)
    return {"status": "ok", "notes": [n.to_dict() for n in notes]}


@app.post("/api/yi-hermes/persons/{person_id}/cast-bat-tu")
def yi_hermes_person_cast_bat_tu(person_id: str, request: Request) -> dict:
    """Lazy-cast (and cache) Bát Tự for a person who has birth_datetime_local set. Owner-only."""
    from api.auth import require_owner
    from engine.yi_hermes.persons import cast_bat_tu_for, get_person

    require_owner(request)
    p = get_person(person_id)
    if not p:
        return {"status": "not_found", "person_id": person_id}
    if not p.birth_datetime_local:
        return {"status": "no_birth_data", "person_id": person_id}
    chart = cast_bat_tu_for(person_id)
    return {"status": "ok", "chart": chart}


@app.delete("/api/yi-hermes/persons/{person_id}")
def yi_hermes_delete_person(person_id: str, request: Request) -> dict:
    from api.auth import require_owner
    from engine.yi_hermes.persons import delete_person

    require_owner(request)
    ok = delete_person(person_id)
    return {"status": "ok" if ok else "not_found", "person_id": person_id}


# ─── Relationships ────────────────────────────────────────────────────────


@app.post("/api/yi-hermes/relationships", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_add_relationship(req: RelationshipCreateRequest, request: Request) -> dict:
    """Owner-only: relationships are anh's personal social graph."""
    from api.auth import require_owner
    from engine.yi_hermes.relationships import add_relationship

    require_owner(request)
    rel = add_relationship(**req.model_dump())
    return {"status": "ok", "relationship": rel.to_dict()}


@app.get("/api/yi-hermes/relationships", dependencies=[Depends(_dep_require_owner)])
def yi_hermes_list_relationships(
    request: Request,
    person_id: str | None = None,
    rel_type: str | None = None,
    direction: str = "from",
    limit: int = 100,
) -> dict:
    from api.auth import require_owner
    from engine.yi_hermes.relationships import list_relationships

    require_owner(request)
    rels = list_relationships(
        person_id=person_id, rel_type=rel_type,
        direction=direction, limit=limit,
    )
    return {"status": "ok", "relationships": [r.to_dict() for r in rels], "count": len(rels)}


@app.get("/api/yi-hermes/network/{founder_id}")
def yi_hermes_network(founder_id: str, request: Request) -> dict:
    """Return the founder's social graph (depth 1).

    Owner-only when querying `_founder` — that returns anh's full Bát Tự,
    day master, cách cục, birth datetime, and entire relationship graph
    (spouse, children, colleagues). For non-`_founder` IDs, still require
    login since this endpoint exposes personal birth data either way.
    """
    from api.auth import get_current_user
    from engine.yi_hermes.relationships import founder_network

    user = get_current_user(request)
    if founder_id == "_founder":
        if not user or user.get("role") != "owner":
            raise HTTPException(403, "owner-only")
    elif not user:
        raise HTTPException(401, "login required")

    return {"status": "ok", "graph": founder_network(founder_id)}


# ─── Dyad analysis ─────────────────────────────────────────────────────────


# ─── YI-Lexicon endpoints ───────────────────────────────────────────────────


_PUBLIC_WORK_INTERNAL_NOTE_RE = _re.compile(
    r"(?:CHỜ\s+ANH\s+TÌM\.?|Đã\s+restored\s+\d+/\d+\s+trang\.?|"
    r"Bản\s+TQ\s*[—-][^\n]*|64\s+quẻ\s+đã\s+deep[^\n]*|"
    r"Sách\s+chính\s+cho\s+engine[^\n]*|\(\s*school\s+[^)]+\)|"
    r"\d+\s+pages?,\s*\d+\s+tranh\.?|"
    r";?\s*harvest\s+[^\n;]+;?|"
    r";?\s*CC-BY-NC[^\n;]*\.?)",
    _re.IGNORECASE,
)


def _sanitize_public_work_row(w: dict) -> dict:
    from engine.yi_wiki.store import clean_public_concept_note

    out = dict(w)
    out["corpus_id"] = None
    notes = out.get("notes")
    if isinstance(notes, str):
        cleaned = _PUBLIC_WORK_INTERNAL_NOTE_RE.sub(" ", notes)
        cleaned = _re.sub(r"\s*;\s*(?:;\s*)*", "; ", cleaned)
        cleaned = _re.sub(r"^[\s;.,]+|[\s;]+$", "", cleaned)
        cleaned = _re.sub(r"\s{2,}", " ", cleaned).strip()
        out["notes"] = clean_public_concept_note(cleaned)
    return out


@app.get("/api/yi-lexicon/stats", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_stats(response: Response) -> dict:
    from engine.yi_lexicon import stats
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = "private, no-store"
    return {"status": "ok", "stats": stats()}


@app.post("/api/yi-lexicon/concepts", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_create_concept(req: LexiconConceptCreateRequest, request: Request) -> dict:
    from engine.yi_lexicon import add_concept
    c = add_concept(**req.model_dump())
    return {"status": "ok", "concept": c.to_dict()}


@app.get("/api/yi-lexicon/concepts", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_search_concepts(q: str, schools: str | None = None, limit: int = 20) -> dict:
    """Search concepts (FTS5). `schools` is comma-separated filter."""
    from engine.yi_lexicon import search_concepts
    school_list = [s.strip() for s in schools.split(",")] if schools else None
    hits = search_concepts(q, schools=school_list, limit=limit)
    return {"status": "ok", "results": [c.to_dict() for c in hits]}


@app.get("/api/yi-lexicon/concepts/{concept_id}", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_get_concept(concept_id: int) -> dict:
    from engine.yi_lexicon import get_concept, mappings_for
    c = get_concept(concept_id=concept_id)
    if not c:
        return {"status": "not_found"}
    return {
        "status": "ok",
        "concept": c.to_dict(),
        "mappings": [m.to_dict() for m in mappings_for(concept_id)],
    }


@app.post("/api/yi-lexicon/mappings", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_add_mapping(req: LexiconMappingCreateRequest, request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon import add_mapping
    m = add_mapping(**req.model_dump())
    return {"status": "ok", "mapping": m.to_dict()}


@app.get("/api/yi-lexicon/reverse-lookup", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_reverse_lookup(dim_type: str, dim_value: str, limit: int = 50) -> dict:
    """Find concepts that map to (dim_type, dim_value). E.g. 'what concepts → mộc?'"""
    from engine.yi_lexicon import reverse_lookup_concepts
    hits = reverse_lookup_concepts(dim_type, dim_value, limit=limit)
    return {"status": "ok", "results": [c.to_dict() for c in hits]}


@app.post("/api/yi-lexicon/interpret", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_interpret(req: LexiconInterpretRequest, request: Request) -> dict:
    """Parse free-text observation → symbolic context (cho LLM prompt enrichment)."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.parser import interpret_observation
    ctx = interpret_observation(req.text, schools=req.schools)
    return {"status": "ok", "context": ctx.to_dict()}


@app.post("/api/yi-lexicon/corpora", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_register_corpus(req: LexiconCorpusRegisterRequest, request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.ingestion import register_corpus
    cid = register_corpus(**req.model_dump())
    return {"status": "ok", "corpus_id": cid}


@app.get("/api/yi-lexicon/corpora", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_list_corpora(request: Request) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon import list_corpora
    return {"status": "ok", "corpora": [c.to_dict() for c in list_corpora()]}


@app.post("/api/yi-lexicon/ingest", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_ingest(req: LexiconIngestRequest, request: Request) -> dict:
    """Read corpus + LLM extract concepts/mappings + YOLO auto-merge."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.ingestion import ingest_corpus
    result = ingest_corpus(req.corpus_id, max_chunks=req.max_chunks)
    return {"status": "ok", "result": result.__dict__}


@app.post("/api/yi-lexicon/distill", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_distill(req: LexiconDistillRequest, request: Request) -> dict:
    """Distill knowledge from a completed council session."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.distill import distill_from_council
    result = distill_from_council(req.root_id)
    return {"status": "ok", "result": result.__dict__}


@app.get("/api/yi-lexicon/distill-queue", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_distill_queue(request: Request, status: str | None = None, limit: int = 100) -> dict:
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon import get_distill_queue
    items = get_distill_queue(status=status, limit=limit)
    return {"status": "ok", "items": [i.to_dict() for i in items]}


@app.post("/api/yi-lexicon/distill-queue/{item_id}/resolve", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_resolve_distill(item_id: int, req: LexiconResolveItemRequest, request: Request) -> dict:
    """Duyệt distill item — vòng YOLO khép: approve → verify mappings,
    reject → rollback (gỡ mapping/concept đã auto-merge khỏi lexicon)."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon import review_distill_item
    result = review_distill_item(item_id, status=req.status, reviewer_note=req.reviewer_note)
    return {"status": "ok" if result["found"] else "not_found", "review": result}


# ─── Lexicon conflict resolver (anh arbiter) ─────────────────────────────────


@app.get("/api/yi-lexicon/conflicts", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_list_conflicts(request: Request, status: str = "open", limit: int = 50) -> dict:
    """List conflict groups — mappings that disagree on (concept, dim_type, school)."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon import list_conflicts
    return {"status": "ok", "conflicts": list_conflicts(status=status, limit=limit)}


@app.post("/api/yi-lexicon/conflicts/{conflict_group_id}/resolve", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_resolve_conflict(conflict_group_id: int, req: LexiconResolveConflictRequest, request: Request) -> dict:
    """Anh chốt conflict — 'resolved' (chọn primary) | 'kept_all' | 'dismissed'."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon import resolve_conflict
    ok = resolve_conflict(
        conflict_group_id,
        primary_mapping_id=req.primary_mapping_id,
        status=req.status,
        anh_note=req.anh_note,
    )
    return {"status": "ok" if ok else "not_found"}


@app.get("/api/yi-lexicon/tiers/manifest", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_tier_manifest(response: Response) -> dict:
    """Return the source tier manifest (42 PDFs + reading plan). Owner-only."""
    from engine.yi_lexicon.tiers import _load_manifest
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = "private, no-store"
    return {"status": "ok", "manifest": _load_manifest()}


@app.get("/api/yi-lexicon/tiers/current-week", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_current_week(response: Response) -> dict:
    """Next pending week in reading plan. Owner-only."""
    from engine.yi_lexicon.tiers import current_reading_week
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = "private, no-store"
    week = current_reading_week()
    return {"status": "ok", "current_week": week}


# ─── Library / Thủ thư endpoints (v3, 2026-05-12) ────────────────────────────

# ─── Restored Books Library — phục chế sách Việt qua OCR/MarkItDown ───
# Anh đọc trực tiếp trên live — content.md đã embedded vào image

@app.get("/api/library/restored-books/list")
def yi_library_restored_books_list(request: Request) -> Response:
    """List restored books (khách chỉ thấy PUBLIC-DOMAIN; chủ trang thấy toàn kho)."""
    from engine.yi_library.restored_books import get_list_books_response_bytes

    is_owner = _is_owner_safe(request)
    raw = get_list_books_response_bytes(
        public_only=not is_owner,
        sig_ttl_sec=0.0 if is_owner else 5.0,
    )
    return Response(
        content=raw,
        media_type="application/json",
        headers={
            "Vary": _PRIVATE_VARY_HEADERS["Vary"],
            "Cache-Control": (
                "private, no-store"
                if is_owner
                else "public, max-age=300, stale-while-revalidate=600"
            ),
        },
    )


_RESTORED_LEXICON_DROP_KEYS = frozenset({"sourceFile", "pinStatus", "w01SourceId"})


def _clean_public_restored_text_fields(obj: dict, fields: tuple[str, ...], cleaner) -> dict:
    out = dict(obj)
    for fk in fields:
        if isinstance(out.get(fk), str) and out[fk]:
            out[fk] = cleaner(out[fk])
    return out


def _clean_public_restored_book_content(payload: dict) -> dict:
    """Làm sạch metadata nội bộ khỏi lexicon_4cot và homonym_warnings ở biên HTTP."""
    from api.wiki_strata12 import (
        _clean_public_overview_text,
        clean_public_source_origin,
        is_internal_source_urn,
    )

    lex = payload.get("lexicon_4cot")
    warns = payload.get("homonym_warnings")
    if not isinstance(lex, list) and not isinstance(warns, list):
        return payload
    result = dict(payload)
    if isinstance(lex, list):
        cleaned_lex = []
        for entry in lex:
            if not isinstance(entry, dict):
                cleaned_lex.append(entry)
                continue
            item = {k: v for k, v in entry.items() if k not in _RESTORED_LEXICON_DROP_KEYS}
            hc = item.get("hanCo")
            if isinstance(hc, dict):
                hc_clean = {k: v for k, v in hc.items() if k != "pinStatus"}
                if is_internal_source_urn(hc_clean.get("sourceUrn")):
                    hc_clean.pop("sourceUrn", None)
                pu = hc_clean.get("primarySourceUrl")
                if isinstance(pu, str) and (
                    "github.com/ozvietnam/yi-chronos" in pu.lower() or pu.lower().endswith(".md")
                ):
                    hc_clean.pop("primarySourceUrl", None)
                so = hc_clean.get("sourceOrigin")
                if isinstance(so, str) and so:
                    hc_clean["sourceOrigin"] = clean_public_source_origin(so)
                sq = hc_clean.get("sourceQuote")
                if isinstance(sq, str) and sq:
                    hc_clean["sourceQuote"] = _clean_public_overview_text(sq)
                item["hanCo"] = hc_clean
            vg = item.get("vietGiaiNghia")
            if isinstance(vg, dict):
                item["vietGiaiNghia"] = _clean_public_restored_text_fields(
                    vg, ("domainMeaningVi", "falseFriendVi", "modernMechanismBridgeVi"), _clean_public_overview_text
                )
            hw = item.get("homonymWarning")
            if isinstance(hw, dict):
                item["homonymWarning"] = _clean_public_restored_text_fields(
                    hw, ("titleVi", "boundaryRuleVi", "otherSchoolMeaningVi", "forbiddenConfusionVi"), _clean_public_overview_text
                )
            cleaned_lex.append(item)
        result["lexicon_4cot"] = cleaned_lex
    if isinstance(warns, list):
        cleaned_warns = []
        for w in warns:
            if not isinstance(w, dict):
                cleaned_warns.append(w)
                continue
            wc = _clean_public_restored_text_fields(
                w, ("titleVi", "boundaryRuleVi", "forbiddenConfusionVi"), _clean_public_overview_text
            )
            for side in ("currentSchool", "otherSchool"):
                if isinstance(wc.get(side), dict):
                    sc = _clean_public_restored_text_fields(
                        wc[side], ("domainMeaningVi", "hanViet", "sourceQuote"), _clean_public_overview_text
                    )
                    sc.pop("pinStatus", None)
                    if is_internal_source_urn(sc.get("sourceUrn")):
                        sc.pop("sourceUrn", None)
                    wc[side] = sc
            cleaned_warns.append(wc)
        result["homonym_warnings"] = cleaned_warns
    return result


@app.get("/api/library/restored-books/{book_id}/content")
def yi_library_restored_book_content(
    book_id: str,
    request: Request,
    response: Response,
    page: int | None = None,
) -> dict:
    """Get full markdown content of a restored book (403 nếu non-PD với khách)."""
    from engine.yi_library.restored_books import get_book_content

    is_owner = _is_owner_safe(request)
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = "private, no-store" if is_owner else "public, max-age=300, stale-while-revalidate=600"
    try:
        data = get_book_content(book_id, page=page, public_only=not is_owner)
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc), headers=_PRIVATE_VARY_HEADERS) from exc
    return _clean_public_restored_book_content(data)


@app.get("/api/library/restored-books/{book_id}/export-pdf")
def yi_library_restored_book_export_pdf(book_id: str):
    """Xuất PDF A5 cho sách phục chế thuộc phạm vi công cộng (từ chối 403 sách chưa rõ bản quyền)."""
    from fastapi.responses import Response
    from engine.yi_library.restored_books import render_restored_book_pdf

    try:
        rendered = render_restored_book_pdf(book_id)
    except PermissionError as exc:
        raise HTTPException(
            status_code=403,
            detail=str(exc),
            headers=_PRIVATE_VARY_HEADERS,
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
            headers={"Cache-Control": "no-store"},
        ) from exc
    if rendered is None:
        raise HTTPException(
            status_code=404,
            detail=f"Không tìm thấy sách: {book_id}",
            headers={"Cache-Control": "no-store"},
        )
    pdf_bytes, filename = rendered
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "public, max-age=300, stale-while-revalidate=600",
        },
    )


def _set_restored_search_headers(response: Response, is_owner: bool) -> None:
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = (
        "private, no-store" if is_owner else "public, max-age=300, stale-while-revalidate=600"
    )


@app.get("/api/library/restored-books/search")
def yi_library_restored_books_search(
    q: str,
    request: Request,
    response: Response,
    max_results: int = 30,
    book_id: str | None = None,
    subject_id: str | None = None,
    school: str | None = None,
) -> dict:
    """Full-text search across restored books (khách chỉ tìm trong kho PUBLIC-DOMAIN)."""
    import time
    from engine.yi_library.restored_books import search_books

    t0 = time.perf_counter()
    is_owner = _is_owner_safe(request)
    _set_restored_search_headers(response, is_owner)
    hits = search_books(
        q,
        max_results=max_results,
        public_only=not is_owner,
        book_id=book_id,
        subject_id=subject_id,
        school=school,
    )
    return {
        "status": "ok",
        "query": q,
        "total_hits": len(hits),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "hits": hits,
    }


@app.get("/api/library/restored-books/locate")
def yi_library_restored_books_locate(
    q: str,
    request: Request,
    response: Response,
    book_id: str | None = None,
    subject_id: str | None = None,
    school: str | None = None,
    max_results: int = 10,
) -> dict:
    """Tra nhanh câu trích/đoạn văn -> `(slug sách, chương, trang)` phục vụ BookSourceModal (< 300ms)."""
    import time
    from engine.yi_library.restored_books import locate_book_quote

    t0 = time.perf_counter()
    is_owner = _is_owner_safe(request)
    _set_restored_search_headers(response, is_owner)
    hits = locate_book_quote(
        q,
        book_id=book_id,
        subject_id=subject_id,
        school=school,
        max_results=max_results,
        public_only=not is_owner,
    )
    return {
        "status": "ok",
        "query": q,
        "total_hits": len(hits),
        "elapsed_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "hits": hits,
    }


@app.get("/api/yi-lexicon/library")
def yi_lexicon_library_list(
    request: Request,
    tier: str | None = None,
    status: str | None = None,
    school: str | None = None,
) -> dict:
    """List books in library. Optional filters: tier / status / school."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.store import (
        library_stats,
        list_corpora,
        sync_restoration_metadata_from_manifest,
    )
    corpora = [
        sync_restoration_metadata_from_manifest(c)
        for c in list_corpora(tier=tier, status=status, school=school)
    ]
    books = [c.to_dict() for c in corpora]
    return {
        "status": "ok",
        "books": books,
        "stats": library_stats(tier=tier, status=status, school=school),
    }


@app.get("/api/yi-lexicon/library/stats", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_library_stats(
    response: Response,
    tier: str | None = None,
    status: str | None = None,
    school: str | None = None,
) -> dict:
    """Library dashboard counts: total, by_tier, by_status, overall progress. Owner-only."""
    from engine.yi_lexicon.store import library_stats
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = "private, no-store"
    return {"status": "ok", "stats": library_stats(tier=tier, status=status, school=school)}


@app.get("/api/yi-lexicon/library/books/{corpus_id}", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_library_book(corpus_id: int, request: Request) -> dict:
    """Single book detail."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.store import get_corpus
    c = get_corpus(corpus_id=corpus_id)
    if not c:
        return {"status": "error", "message": "book not found"}
    return {"status": "ok", "book": c.to_dict()}


class LibraryUpdateRequest(BaseModel):
    status: str | None = None
    tier: str | None = None
    tier_decided_by: str | None = None
    schools_tags: list[str] | None = None
    author: str | None = None
    notes: str | None = None
    pages_total: int | None = None
    pages_ingested: int | None = None


@app.patch("/api/yi-lexicon/library/books/{corpus_id}", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_library_update_book(corpus_id: int, req: LibraryUpdateRequest, request: Request) -> dict:
    """Anh edits book metadata (tier / status / schools / notes)."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.store import update_corpus
    payload = req.model_dump(exclude_unset=True)
    # If anh manually decides tier, mark provenance
    if "tier" in payload and "tier_decided_by" not in payload:
        payload["tier_decided_by"] = "anh"
    c = update_corpus(corpus_id, **payload)
    if not c:
        return {"status": "error", "message": "update failed"}
    return {"status": "ok", "book": c.to_dict()}


class LibrarianAnalyzeRequest(BaseModel):
    file_path: str
    ocr_pages: int = 6
    skip_llm: bool = False
    register: bool = True  # auto-add to corpora


@app.post("/api/yi-lexicon/library/analyze", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_library_analyze(req: LibrarianAnalyzeRequest, request: Request) -> dict:
    """Run Thủ thư analysis on a PDF.

    1. Page count + cover thumbnail
    2. Manifest lookup (tier-config)
    3. If not in manifest: OCR 5-6 intro pages → LLM classify
    4. If `register=True`: insert into corpora table with status='queued'
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.librarian import analyze_book, register_proposal_as_corpus
    prop = analyze_book(req.file_path, ocr_pages=req.ocr_pages, skip_llm=req.skip_llm)
    out: dict = {"status": "ok", "proposal": prop.to_dict()}
    if req.register and not prop.errors:
        try:
            corpus = register_proposal_as_corpus(prop)
            out["corpus"] = corpus.to_dict()
        except Exception as e:
            out["register_error"] = str(e)
    return out


@app.post("/api/yi-lexicon/library/scan-text-layers", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_scan_text_layers(request: Request, only_unprobed: bool = False) -> dict:
    """Probe text layer của tất cả PDFs trong thư viện. Phân loại:
    - text_layer (chars/page ≥ 200) → restore qua MarkItDown (1300x faster)
    - hybrid (50-200) → MarkItDown + OCR fallback
    - pure_scan (< 50) → qwen-vl OCR pipeline

    Lưu kết quả vào corpora.restore_method.
    `only_unprobed=true` để skip sách đã probe.
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.librarian import scan_library_text_layers
    result = scan_library_text_layers(
        update_corpora=True, only_unprobed=only_unprobed,
    )
    return {"status": "ok", **result}


@app.get("/api/yi-lexicon/library/classify/{corpus_id}", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_classify_one(corpus_id: int, request: Request) -> dict:
    """Probe + classify text layer cho 1 sách. Live (không cache)."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.librarian import classify_text_layer
    from engine.yi_lexicon.store import get_corpus, update_corpus
    c = get_corpus(corpus_id=corpus_id)
    if not c or not c.file_path:
        return {"status": "error", "message": "book not found or no file_path"}
    info = classify_text_layer(c.file_path)
    update_corpus(
        corpus_id,
        restore_method=info.get("method", "unknown"),
        text_layer_chars_per_page=info.get("chars_per_page", 0.0),
        bump_text_layer_probed_at=True,
    )
    return {"status": "ok", "corpus_id": corpus_id,
            "name": c.name, "classification": info}


@app.post("/api/yi-lexicon/library/sync", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_library_sync(request: Request, skip_llm: bool = True) -> dict:
    """Scan `thư viện sách/` and sync all PDFs into corpora table.

    `skip_llm=True` (default) uses only filename + manifest — fast bulk scan.
    Set `skip_llm=False` to run LLM classifier on every uncatalogued book (slow + costs API).
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.librarian import sync_library_to_corpora
    result = sync_library_to_corpora(skip_llm=skip_llm)
    return {"status": "ok", **result}


@app.get("/api/yi-lexicon/library/scan", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_library_scan(request: Request, skip_llm: bool = True, limit: int | None = None) -> dict:
    """Dry-run discovery: walk thư viện/ and return proposals WITHOUT persisting."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.librarian import scan_library_dir
    proposals = scan_library_dir(skip_llm=skip_llm, limit=limit)
    return {"status": "ok", "count": len(proposals), "proposals": proposals}


@app.get("/api/yi-lexicon/schools", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_schools() -> dict:
    """List all registered schools (extensible — anh có thể thêm trường phái mới)."""
    from engine.yi_lexicon.librarian import list_schools
    return {"status": "ok", "schools": list_schools()}


class AddSchoolRequest(BaseModel):
    key: str
    vi_label: str
    color: str = "#94a3b8"


@app.post("/api/yi-lexicon/schools", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_add_school(req: AddSchoolRequest, request: Request) -> dict:
    """Register a new school dynamically."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.librarian import add_school
    return {"status": "ok", "school": add_school(req.key, req.vi_label, req.color)}


# ─── Restoration endpoints (v4 phase A, 2026-05-12) ──────────────────────────

class RestoreRequest(BaseModel):
    corpus_id: int
    page_start: int | None = None
    page_end: int | None = None
    max_pages: int | None = None
    skip_llm: bool = False
    ocr_backend: str = "tesseract"
    ocr_lang: str = "vie"
    dpi: int = 240


@app.post("/api/yi-lexicon/restore", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restore(req: RestoreRequest, request: Request) -> dict:
    """Trigger restoration pipeline for a book.

    Long-running — for production use a background task queue. For pilot,
    call blocking and stream progress via SSE later. Here we run synchronously.
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.restoration import restore_book, RestorationConfig
    cfg = RestorationConfig(
        ocr_backend=req.ocr_backend,
        ocr_lang=req.ocr_lang,
        dpi=req.dpi,
        page_range=((req.page_start or 1), req.page_end) if (req.page_start or req.page_end) else None,
        max_pages=req.max_pages,
        skip_llm=req.skip_llm,
    )
    result = restore_book(req.corpus_id, config=cfg)
    return {
        "status": "ok" if not result.errors or result.pages_processed > 0 else "error",
        "result": {
            "corpus_id": result.corpus_id,
            "book_slug": result.book_slug,
            "root_dir": result.root_dir,
            "manifest_path": result.manifest_path,
            "pages_processed": result.pages_processed,
            "pages_failed": result.pages_failed,
            "figures_extracted": result.figures_extracted,
            "wikilinks_total": result.wikilinks_total,
            "duration_seconds": round(result.duration_seconds, 2),
            "errors": result.errors[:50],  # cap to avoid huge response
        },
    }


def _load_book_manifest(corpus_id: int):
    """Helper: get manifest for a corpus or return None."""
    from engine.yi_lexicon.store import get_corpus, sync_restoration_metadata_from_manifest
    from engine.yi_lexicon.restoration.manifest import load_manifest
    c = get_corpus(corpus_id=corpus_id)
    if not c or not c.restored_manifest:
        return None, None
    try:
        manifest = load_manifest(c.restored_manifest)
        return sync_restoration_metadata_from_manifest(c), manifest
    except Exception:
        return c, None


@app.get("/api/yi-lexicon/restored/{corpus_id}", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_overview(corpus_id: int) -> dict:
    """Manifest summary for a restored book: TOC, page count, wikilink count."""
    corpus, manifest = _load_book_manifest(corpus_id)
    if not corpus:
        return {"status": "error", "message": "book not found"}
    if not manifest:
        return {"status": "ok", "restored": False, "book": corpus.to_dict()}
    from engine.yi_lexicon.restoration.manifest import sections_for_reader
    pages_restored = max(manifest.pages_restored, corpus.restored_pages or 0)
    pages_total = max(manifest.pages_total, corpus.pages_total or 0)
    return {
        "status": "ok",
        "restored": True,
        "book": corpus.to_dict(),
        "manifest": {
            "book_slug": manifest.book_slug,
            "book_name": manifest.book_name,
            "author": manifest.author,
            "tier": manifest.tier,
            "copyright_status": manifest.copyright_status,
            "pages_total": pages_total,
            "pages_restored": pages_restored,
            "sections": [
                {"section_id": s.section_id, "title": s.title, "level": s.level,
                 "start_page": s.start_page, "end_page": s.end_page}
                for s in sections_for_reader(manifest.sections)
            ],
            "figures_count": len(manifest.figures),
            "wikilink_count": len(manifest.wikilink_index),
            "ocr_backend": manifest.ocr_backend,
            "llm_model": manifest.llm_model,
            "pipeline_version": manifest.pipeline_version,
        },
    }


@app.get("/api/yi-lexicon/restored/{corpus_id}/page/{page_no}", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_page(
    corpus_id: int,
    page_no: int,
    format: str = "md",
    lang: str = "zh",  # "zh" (gốc) | "vi" (dịch sang tiếng Việt)
) -> dict:
    """Get one page's restored content.

    Args:
        format: "md" (raw markdown) | "html" (rendered)
        lang: "zh" (bản gốc từ pages/) | "vi" (bản dịch từ pages_vi/, fallback về zh nếu chưa dịch)
    """
    from pathlib import Path as _P
    corpus, manifest = _load_book_manifest(corpus_id)
    if not corpus or not manifest:
        return {"status": "error", "message": "book not restored"}
    page_record = next((p for p in manifest.pages if p.page == page_no), None)
    if not page_record or not page_record.md_path:
        return {"status": "error", "message": f"page {page_no} not restored"}
    root = _P(corpus.restored_path)

    # === Lang resolution: thử pages_vi/ trước nếu lang=vi ===
    lang_served = "zh"
    md_file = root / page_record.md_path
    if lang == "vi":
        # md_path thường dạng "pages/page-XXXX.md" → đổi thành "pages_vi/page-XXXX.md"
        vi_path = root / page_record.md_path.replace("pages/", "pages_vi/", 1)
        if vi_path.exists():
            md_file = vi_path
            lang_served = "vi"
    if not md_file.exists():
        return {"status": "error", "message": "page file missing"}
    md_text = md_file.read_text(encoding="utf-8")
    out = {
        "status": "ok",
        "page": page_no,
        "lang": lang,           # lang client requested
        "lang_served": lang_served,  # lang actually served (vi nếu có, else zh)
        "section_id": page_record.section_id,
        "wikilinks": page_record.wikilinks,
        "figure_ids": page_record.figure_ids,
        "confidence": page_record.ocr_confidence,
        "needs_review": page_record.needs_review,
        # v2 metadata
        "summary_short": page_record.summary_short,
        "hashtags": page_record.hashtags,
        "persons": page_record.persons,
        "que_mentions": page_record.que_mentions,
    }
    if format == "html":
        from engine.yi_lexicon.restoration.exporters import render_page_html
        out["html"] = render_page_html(md_text)
    else:
        out["markdown"] = md_text
    return out


@app.get("/api/yi-lexicon/restored/{corpus_id}/translation-status", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_translation_status(corpus_id: int) -> dict:
    """Báo cáo tiến độ dịch sang tiếng Việt: bao nhiêu trang đã có bản dịch."""
    from pathlib import Path as _P
    corpus, manifest = _load_book_manifest(corpus_id)
    if not corpus or not manifest:
        return {"status": "error", "message": "book not restored"}
    root = _P(corpus.restored_path)
    pages_vi_dir = root / "pages_vi"
    if not pages_vi_dir.exists():
        return {
            "status": "ok",
            "corpus_id": corpus_id,
            "translated_pages": 0,
            "total_pages": manifest.pages_total,
            "has_translation": False,
        }
    vi_files = list(pages_vi_dir.glob("page-*.md"))
    return {
        "status": "ok",
        "corpus_id": corpus_id,
        "translated_pages": len(vi_files),
        "total_pages": manifest.pages_total,
        "has_translation": len(vi_files) > 0,
        "complete": len(vi_files) >= manifest.pages_total,
    }


@app.get("/api/yi-lexicon/restored/{corpus_id}/figure/{figure_id}", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_figure(corpus_id: int, figure_id: str):
    """Serve a restored figure PNG. Returns FileResponse or 404."""
    from fastapi.responses import FileResponse
    from fastapi import HTTPException
    from pathlib import Path as _P
    corpus, manifest = _load_book_manifest(corpus_id)
    if not corpus or not manifest:
        raise HTTPException(status_code=404, detail="not restored")
    fig = next((f for f in manifest.figures if f.figure_id == figure_id), None)
    if not fig:
        raise HTTPException(status_code=404, detail="figure not found")
    root = _P(corpus.restored_path)
    target = root / fig.image_path
    if not target.exists():
        raise HTTPException(status_code=404, detail="image missing")
    return FileResponse(str(target), media_type="image/png")


@app.get("/api/yi-lexicon/restored/{corpus_id}/figures", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_figures(corpus_id: int, status: str | None = None) -> dict:
    """Danh sách figures (extracted + detected) trong sách.

    Query: `?status=needs_redraw` để chỉ lấy hình cần vẽ lại.
    """
    _, manifest = _load_book_manifest(corpus_id)
    if not manifest:
        return {"status": "error", "message": "book not restored"}
    figs = manifest.figures
    if status:
        figs = [f for f in figs if (f.redraw_status == status or
                                     (status == "extracted" and f.source == "extracted"))]
    return {
        "status": "ok",
        "count": len(figs),
        "figures": [
            {
                "figure_id": f.figure_id, "page": f.page,
                "figure_type": f.figure_type, "source": f.source,
                "description": f.description, "caption": f.caption,
                "redraw_status": f.redraw_status,
                "placeholder": f.placeholder,
                "image_path": f.image_path,
                "redrawn_svg": f.redrawn_svg,
                "classified_as": f.classified_as,
            }
            for f in figs
        ],
    }


class FigureUpdateRequest(BaseModel):
    redraw_status: str | None = None  # 'needs_redraw' | 'in_progress' | 'done' | 'skip'
    redrawn_svg: str | None = None    # paste SVG content
    classified_as: str | None = None
    description: str | None = None


@app.patch("/api/yi-lexicon/restored/{corpus_id}/figures/{figure_id}", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_update_figure(corpus_id: int, figure_id: str,
                              req: FigureUpdateRequest, request: Request) -> dict:
    """Update figure status / paste SVG redraw."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.restoration.manifest import save_manifest
    from pathlib import Path as _P
    corpus, manifest = _load_book_manifest(corpus_id)
    if not manifest:
        return {"status": "error", "message": "not restored"}
    target = next((f for f in manifest.figures if f.figure_id == figure_id), None)
    if not target:
        return {"status": "error", "message": "figure not found"}
    payload = req.model_dump(exclude_unset=True)
    if "redraw_status" in payload:
        target.redraw_status = payload["redraw_status"]
    if "redrawn_svg" in payload:
        target.redrawn_svg = payload["redrawn_svg"]
    if "classified_as" in payload:
        target.classified_as = payload["classified_as"]
    if "description" in payload:
        target.description = payload["description"]
    save_manifest(manifest, _P(corpus.restored_manifest))
    return {"status": "ok", "figure": {
        "figure_id": target.figure_id, "redraw_status": target.redraw_status,
        "description": target.description,
    }}


@app.get("/api/yi-lexicon/restored/{corpus_id}/hashtags", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_hashtags(corpus_id: int) -> dict:
    """Aggregated hashtag cloud: tag → list of pages mentioning it."""
    _, manifest = _load_book_manifest(corpus_id)
    if not manifest:
        return {"status": "error", "message": "book not restored"}
    return {
        "status": "ok",
        "count": len(manifest.hashtag_index),
        "hashtags": [
            {"tag": h.tag, "count": h.count, "pages": h.pages[:50]}
            for h in sorted(manifest.hashtag_index, key=lambda x: -x.count)
        ],
    }


@app.get("/api/yi-lexicon/restored/{corpus_id}/persons", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_persons(corpus_id: int) -> dict:
    """Aggregated NER: persons mentioned → pages."""
    _, manifest = _load_book_manifest(corpus_id)
    if not manifest:
        return {"status": "error", "message": "book not restored"}
    return {
        "status": "ok",
        "count": len(manifest.person_index),
        "persons": [
            {"name": p.name, "count": p.count, "pages": p.pages[:50]}
            for p in sorted(manifest.person_index, key=lambda x: -x.count)
        ],
    }


@app.get("/api/yi-lexicon/restored/{corpus_id}/search", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_search(
    corpus_id: int,
    hashtag: str | None = None,
    person: str | None = None,
    que: str | None = None,
    q: str | None = None,            # free-text search across summaries
) -> dict:
    """Search pages by hashtag / person / quẻ / free text.

    Returns list of {page, summary_short, hashtags, section_id}.
    """
    _, manifest = _load_book_manifest(corpus_id)
    if not manifest:
        return {"status": "error", "message": "book not restored"}

    def match(page) -> bool:
        if hashtag:
            tags_lower = [t.lower() for t in page.hashtags]
            needle = hashtag.lower() if hashtag.startswith("#") else f"#{hashtag.lower()}"
            if needle not in tags_lower:
                return False
        if person:
            if not any(person.lower() in p.lower() for p in page.persons):
                return False
        if que:
            if not any(que.lower() in q2.lower() for q2 in page.que_mentions):
                return False
        if q:
            ql = q.lower()
            haystacks = [page.summary_short, " ".join(page.hashtags),
                         " ".join(page.persons), " ".join(page.que_mentions)]
            if not any(ql in h.lower() for h in haystacks if h):
                return False
        return True

    matches = [p for p in manifest.pages if match(p)]
    return {
        "status": "ok",
        "count": len(matches),
        "hits": [
            {
                "page": p.page,
                "section_id": p.section_id,
                "summary_short": p.summary_short,
                "hashtags": p.hashtags,
                "persons": p.persons,
                "que_mentions": p.que_mentions,
            }
            for p in matches[:100]
        ],
    }


@app.get("/api/yi-lexicon/restored/{corpus_id}/wikilinks", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_wikilinks(corpus_id: int) -> dict:
    """All wikilinks in this book + page anchors. Powers 'concept → trang' navigation."""
    corpus, manifest = _load_book_manifest(corpus_id)
    if not manifest:
        return {"status": "error", "message": "book not restored"}
    return {
        "status": "ok",
        "wikilinks": [
            {"concept_vi": w.concept_vi, "occurrences": w.occurrences}
            for w in manifest.wikilink_index
        ],
    }


@app.get("/api/yi-lexicon/restored/{corpus_id}/download", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_restored_download(corpus_id: int, fmt: str = "md"):
    """Download restored content.

    POLICY: anh đã chốt — `allow_download=0` mặc định cho TẤT CẢ sách (kể cả public domain),
    để tránh phân phối ngoài ý muốn. Anh muốn cho phép sách cụ thể nào thì bật flag thủ công
    qua PATCH /api/yi-lexicon/library/books/{id}.
    """
    from fastapi.responses import FileResponse, JSONResponse
    from pathlib import Path as _P
    corpus, manifest = _load_book_manifest(corpus_id)
    if not corpus or not manifest:
        return JSONResponse(
            status_code=404, content={"status": "error", "message": "book not restored"}
        )
    if not corpus.allow_download:
        return JSONResponse(
            status_code=403,
            content={
                "status": "forbidden",
                "message": (
                    "Bản phục chế nội bộ — không cho phép tải xuống. "
                    "Vui lòng mua sách gốc tại nhà xuất bản."
                ),
                "copyright_status": corpus.copyright_status,
            },
        )
    root = _P(corpus.restored_path)
    if fmt == "md":
        target = root / "content.md"
        if not target.exists():
            return JSONResponse(status_code=404, content={"status": "error", "message": "content.md missing"})
        import re as _re
        safe_slug = _re.sub(r"[^A-Za-z0-9._-]+", "_", (manifest.book_slug or "book")).strip("._-")[:64] or "book"
        return FileResponse(
            str(target),
            media_type="text/markdown",
            filename=f"{safe_slug}.md",
            headers={"X-Content-Type-Options": "nosniff"},
        )
    return JSONResponse(
        status_code=400, content={"status": "error", "message": f"unsupported fmt: {fmt}"}
    )


@app.get("/api/yi-lexicon/restore/nightly/queue", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_nightly_queue(request: Request, tier: str | None = None) -> dict:
    """Preview the queue cho nightly batch — sách nào sẽ được phục chế theo thứ tự."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.restoration.nightly import select_queue
    tiers = [tier] if tier else None
    queue = select_queue(tiers=tiers)
    return {
        "status": "ok",
        "count": len(queue),
        "queue": [
            {
                "corpus_id": c.corpus_id, "name": c.name, "tier": c.tier,
                "restored_status": c.restored_status,
                "restored_pages": c.restored_pages,
                "pages_total": c.pages_total,
                "progress_percent": (
                    round((c.restored_pages or 0) / c.pages_total * 100, 1)
                    if c.pages_total else 0
                ),
            }
            for c in queue[:50]
        ],
    }


@app.get("/api/yi-lexicon/restored/{corpus_id}/plan", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_get_plan(corpus_id: int, request: Request) -> dict:
    """Get the restoration plan for a book. Returns markdown + JSON state."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.restoration.plan import load_plan, _plan_path
    from engine.yi_lexicon.restoration.manifest import make_book_slug
    from engine.yi_lexicon.store import get_corpus
    plan = load_plan(corpus_id)
    if not plan:
        return {"status": "no_plan", "message": "Chưa có kế hoạch — gọi POST /plan để tạo."}
    c = get_corpus(corpus_id=corpus_id)
    slug = make_book_slug(c.name) if c else ""
    md_path = _plan_path(slug) if slug else None
    md_content = md_path.read_text(encoding="utf-8") if (md_path and md_path.exists()) else ""
    return {"status": "ok", "plan": plan.to_dict(), "markdown": md_content}


class CreatePlanRequest(BaseModel):
    corpus_id: int
    overwrite: bool = False
    sample_pages: list[int] | None = None


@app.post("/api/yi-lexicon/restored/plan", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_create_plan(req: CreatePlanRequest, request: Request) -> dict:
    """Lập (hoặc làm mới) kế hoạch phục chế cho 1 cuốn.

    Bao gồm: sample 5 trang qua Tesseract nhanh, chia batch Phase 1, ước tính ETA.
    KHÔNG trigger pipeline — chỉ ghi plan.md + plan.json để anh duyệt.
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.restoration.plan import create_plan
    try:
        plan = create_plan(
            req.corpus_id,
            sample_pages=req.sample_pages,
            overwrite=req.overwrite,
        )
        return {"status": "ok", "plan": plan.to_dict()}
    except ValueError as e:
        return {"status": "error", "message": str(e)}


class AdvancePhaseRequest(BaseModel):
    corpus_id: int
    to_phase: int  # 1, 2, hoặc 3


@app.post("/api/yi-lexicon/restored/plan/advance", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_advance_phase(req: AdvancePhaseRequest, request: Request) -> dict:
    """Move plan to next phase. Chỉ anh quyết định khi thực sự xong phase trước."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.restoration.plan import load_plan, advance_phase, save_plan
    plan = load_plan(req.corpus_id)
    if not plan:
        return {"status": "error", "message": "no plan"}
    if not advance_phase(plan, to_phase=req.to_phase):
        return {"status": "error", "message": "invalid phase"}
    save_plan(plan)
    return {"status": "ok", "plan": plan.to_dict()}


class MarkBatchRequest(BaseModel):
    corpus_id: int
    batch_id: str
    status: str          # pending | in_progress | done | failed
    pages_done: int | None = None
    notes: str = ""


@app.post("/api/yi-lexicon/restored/plan/batch", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_mark_batch(req: MarkBatchRequest, request: Request) -> dict:
    """Update one Phase 1 batch's status (manual or after pipeline run)."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.restoration.plan import (
        load_plan, mark_batch, save_plan, append_log
    )
    plan = load_plan(req.corpus_id)
    if not plan:
        return {"status": "error", "message": "no plan"}
    b = mark_batch(plan, req.batch_id, status=req.status,
                   pages_done=req.pages_done, notes=req.notes)
    if not b:
        return {"status": "error", "message": "batch not found"}
    append_log(plan, f"batch-{req.batch_id}: {req.status}"
               + (f" ({req.pages_done} pages)" if req.pages_done is not None else ""))
    save_plan(plan)
    return {"status": "ok", "batch": b.__dict__}


class AppendNoteRequest(BaseModel):
    corpus_id: int
    note: str
    target: str = "general"  # 'general' | 'phase2' | 'phase3'


@app.post("/api/yi-lexicon/restored/plan/note", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_append_plan_note(req: AppendNoteRequest, request: Request) -> dict:
    """Append a note to the plan (overall or per-phase)."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_lexicon.restoration.plan import load_plan, save_plan, append_log
    plan = load_plan(req.corpus_id)
    if not plan:
        return {"status": "error", "message": "no plan"}
    if req.target == "phase2":
        plan.phase2_notes = (plan.phase2_notes + "\n" + req.note).strip()
    elif req.target == "phase3":
        plan.phase3_notes = (plan.phase3_notes + "\n" + req.note).strip()
    else:
        plan.notes = (plan.notes + "\n" + req.note).strip()
    append_log(plan, f"note added to {req.target}")
    save_plan(plan)
    return {"status": "ok", "plan": plan.to_dict()}


@app.get("/api/yi-lexicon/restore/ollama-status", dependencies=[Depends(_dep_require_owner)])
def yi_lexicon_ollama_status(request: Request) -> dict:
    """Check Ollama server + list installed models. UI hiển thị anh có cài chưa."""
    from api.auth import require_owner
    require_owner(request)
    from engine.ai.registry import get_registry
    p = get_registry().get("ollama")
    return {
        "status": "ok",
        "configured": p.is_configured,
        "endpoint": getattr(p, "_endpoint", ""),
        "default_model": p.default_model,
        "installed_models": p.available_models if p.is_configured else [],
    }


# ─── YI-Research endpoints (autonomous research agent) ──────────────────────


class ResearchRunRequest(BaseModel):
    query: str
    provider: str = "ollama"
    model: str = "qwen3:32b"
    retriever: str = "duckduckgo"
    catalog_sync: bool = True
    catalog_apply: bool = False


@app.post("/api/yi-research/run", dependencies=[Depends(_dep_require_owner)])
def yi_research_run(req: ResearchRunRequest, request: Request) -> dict:
    """Trigger autonomous research job. Returns job_id; poll /jobs/{id} for progress.

    Backend dùng GPT Researcher (Apache-2.0, 27k★) + provider của anh.
    Default: Ollama qwen3:32b free + DuckDuckGo search free.
    """
    from engine.yi_research.jobs import create_job, spawn_research_subprocess
    job = create_job(
        query=req.query,
        provider=req.provider,
        model=req.model,
        retriever=req.retriever,
        catalog_sync=req.catalog_sync,
        catalog_apply=req.catalog_apply,
    )
    try:
        pid = spawn_research_subprocess(job)
        return {"status": "ok", "job_id": job.job_id, "pid": pid}
    except Exception as exc:  # noqa: BLE001
        logger.warning("yi_research_run failed for job_id=%s: %s", job.job_id, type(exc).__name__)
        return {"status": "error", "job_id": job.job_id, "error": "Failed to start research job"}


@app.get("/api/yi-research/jobs/{job_id}")
def yi_research_job_status(job_id: str, request: Request) -> dict:
    """Get current state of research job. Frontend polls this every 5s."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_research.jobs import load_job
    job = load_job(job_id)
    if not job:
        return {"status": "not_found", "job_id": job_id}
    return {"status": "ok", "job": job.to_dict()}


@app.get("/api/yi-research/jobs", dependencies=[Depends(_dep_require_owner)])
def yi_research_list_jobs(request: Request, limit: int = 30, status: str | None = None) -> dict:
    """List recent jobs. Newest first."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_research.jobs import list_jobs
    jobs = list_jobs(limit=limit, status=status)
    return {
        "status": "ok",
        "count": len(jobs),
        "jobs": [j.to_dict() for j in jobs],
    }


@app.get("/api/yi-research/reports/{job_id}")
def yi_research_get_report(job_id: str, request: Request) -> dict:
    """Get full markdown report for a finished job."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_research.jobs import load_job
    job = load_job(job_id)
    if not job:
        return {"status": "not_found"}
    if job.status != "done":
        return {"status": "not_ready", "job_status": job.status}
    if not job.report_path:
        return {"status": "no_report"}
    try:
        markdown = Path(job.report_path).read_text(encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        logger.warning("yi_research_get_report failed for job_id=%s: %s", job_id, type(exc).__name__)
        return {"status": "error", "message": "Failed to read report"}
    return {
        "status": "ok",
        "job_id": job_id,
        "query": job.query,
        "markdown": markdown,
        "sources_count": job.sources_count,
        "new_tools": job.new_tools,
        "cost_usd": job.cost_usd,
        "duration_seconds": (job.finished_at or 0) - job.started_at,
    }


@app.post("/api/yi-research/jobs/{job_id}/catalog-apply")
def yi_research_apply_catalog(job_id: str, request: Request) -> dict:
    """Apply catalog sync sau khi job done (nếu lúc đầu chỉ dry-run)."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_research.jobs import load_job
    from engine.yi_research.catalog_sync import sync_from_report
    from pathlib import Path as _P
    job = load_job(job_id)
    if not job or not job.report_path:
        return {"status": "error", "message": "job/report not found"}
    try:
        md = _P(job.report_path).read_text(encoding="utf-8")
        result = sync_from_report(md, apply=True, verbose=False)
        return {"status": "ok", **result}
    except Exception as exc:  # noqa: BLE001
        logger.warning("yi_research_apply_catalog failed for job_id=%s: %s", job_id, type(exc).__name__)
        return {"status": "error", "message": "Failed to apply catalog sync"}


from pathlib import Path  # ensure Path import (used in get_report)


@app.post("/api/yi-hermes/dyad/analyze", dependencies=[Depends(_dep_require_user)])
def yi_hermes_dyad_analyze(req: DyadAnalysisRequest, http_request: Request) -> dict:
    """Compute cosmology compatibility between 2 persons. Login required.

    Both persons must have birth_datetime_local + we'll lazy-cast Bát Tự.
    If `cache_in_relationship=True`, write back into relationships.cosmology_compat.
    """
    from api.auth import require_user
    require_user(http_request)
    from engine.ai.dyad_analysis import analyze_dyad
    from engine.yi_hermes.persons import cast_bat_tu_for, get_person
    from engine.yi_hermes.relationships import get_relationship, update_compat

    pa = get_person(req.person_a_id)
    pb = get_person(req.person_b_id)
    if not pa or not pb:
        return {"status": "not_found", "person_a_exists": bool(pa), "person_b_exists": bool(pb)}

    chart_a = cast_bat_tu_for(req.person_a_id)
    chart_b = cast_bat_tu_for(req.person_b_id)
    if not chart_a or not chart_b:
        # Founder special case — use manual chart
        if req.person_a_id == "_founder":
            from engine.ai.founder_chart import cast_founder_bat_tu
            chart_a = cast_founder_bat_tu()
        if req.person_b_id == "_founder":
            from engine.ai.founder_chart import cast_founder_bat_tu
            chart_b = cast_founder_bat_tu()
    if not chart_a or not chart_b:
        return {
            "status": "missing_birth_data",
            "a_has_chart": bool(chart_a),
            "b_has_chart": bool(chart_b),
        }

    result = analyze_dyad(chart_a, chart_b, name_a=pa.name, name_b=pb.name)
    compat_dict = result.to_dict()

    if req.cache_in_relationship:
        rel = get_relationship(req.person_a_id, req.person_b_id)
        if rel and rel.rel_id is not None:
            update_compat(rel.rel_id, compat_dict)

    return {"status": "ok", "compat": compat_dict}


# ─────────────────────────────────────────────────────────────────────────
# YI-WIKI: Master-Apprentice Digital Twin của Thiệu Khang Tiết
# Design: docs/design/wiki-master-apprentice.md
# ─────────────────────────────────────────────────────────────────────────


@app.get("/api/yi-wiki/stats")
def yi_wiki_stats() -> dict:
    """Tổng số entry trong wiki."""
    from engine.yi_wiki import get_store
    return {"status": "ok", "stats": get_store().stats()}


# ─── Tử Vi glossary (tooltip) ───────────────
@app.get("/api/yi-wiki/glossary/tu-vi-full")
def yi_wiki_glossary_tuvi_full() -> dict:
    """Bảng chú giải thuật ngữ Tử Vi đầy đủ phục vụ tra cứu nhanh trên giao diện.

    Định dạng: {"terms": {"<canonical_vi>": {"note": ..., "zh": ..., "aliases": [...]}}}
    """
    import sqlite3 as _sq
    from pathlib import Path as _P
    db = _P(__file__).resolve().parent.parent / "data/yi_wiki/wiki.sqlite3"
    conn = _sq.connect(db)
    try:
        rows = conn.execute("""
            SELECT canonical_vi, canonical_zh, short_note, aliases
            FROM concept_index
            WHERE (school LIKE '%tu_vi%' OR school IS NULL)
              AND short_note IS NOT NULL AND short_note != ''
              AND length(canonical_vi) >= 2
              -- câu "phú" do máy tự chế, ghi chú còn kèm tên người (ADR-0021)
              AND COALESCE(first_seen_corpus, '') != 'luan-giai-deepseek-v4-pro'
        """).fetchall()
        from engine.yi_wiki.store import filter_public_concepts
        raw_rows = [
            {"canonical_vi": vi, "canonical_zh": zh or "", "short_note": note, "aliases": aliases}
            for vi, zh, note, aliases in rows
        ]
        terms = {}
        for item in filter_public_concepts(raw_rows):
            vi = item["canonical_vi"]
            aliases = item["aliases"]
            note = str(item["short_note"] or "")
            if "Source:" in note or "TVDSTT" in note:
                note = note.replace("Source:", "Nguồn:").replace("TVDSTT", "Tử Vi Đẩu Số Toàn Thư")
            entry = {"note": note, "zh": item["canonical_zh"], "aliases": []}
            if aliases:
                try:
                    import json as _j
                    al = _j.loads(aliases) if isinstance(aliases, str) and aliases.startswith("[") else (aliases if isinstance(aliases, list) else [a.strip() for a in str(aliases).split(",")])
                    entry["aliases"] = [a for a in al if isinstance(a, str) and len(a) >= 2][:5]
                except Exception:
                    pass
            terms[vi] = entry
        return {"status": "ok", "count": len(terms), "terms": terms}
    finally:
        conn.close()


@app.get("/api/yi-wiki/search")
def yi_wiki_search(
    q: str,
    request: Request,
    response: Response,
    limit: int = Query(default=20, ge=1, le=100),
) -> dict:
    """Full-text search wiki concepts + passages (FTS5 bm25 — #18 Phase 1).

    Upgrades the old LIKE substring search to ranked FTS5. Raw `passages` excerpts
    from `wiki.sqlite3` include non-public-domain reference books, so they are
    restricted strictly to `role == "owner"` (fail-closed) while glossary concepts
    remain publicly searchable.
    """
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    is_owner = _is_owner_safe(request)
    response.headers["Cache-Control"] = "private, no-store" if is_owner else "no-store"

    import unicodedata

    q = unicodedata.normalize("NFC", (q or "").strip())
    if len(q) < 2:
        return {"status": "ok", "results": [], "passages": [], "count": 0,
                "message": "Từ khóa quá ngắn (tối thiểu 2 ký tự)."}
    try:
        from engine.yi_wiki.store import filter_public_concepts, get_store
        store = get_store()
        # Lấy dư trước khi lọc bản quyền để limit nhỏ (2/5) không bị rớt sạch kết quả hợp lệ.
        fetch_limit = min(max(limit * 10, 200), 1000)
        concepts = filter_public_concepts(store.search_concepts(q, limit=fetch_limit))[:limit]
        # Chỉ chủ trang mới nhận nguyên văn passages từ wiki.sqlite3 (tránh rò sách ngoài PD).
        passages = store.search_passages_hybrid(q, limit=6) if is_owner else []
    except Exception as exc:  # noqa: BLE001
        logger.warning("yi_wiki_search failed: %s", type(exc).__name__)
        return {"status": "error", "message": "Không thể tra cứu từ điển lúc này. Vui lòng thử lại sau."}
    results = [
        {
            "canonical_vi": c.get("canonical_vi"),
            "canonical_zh": c.get("canonical_zh") or "",
            "short_note": (c.get("short_note") or "")[:400],
            "category": c.get("category") or "khác",
            "school": c.get("school") or "",
            "source": c.get("first_seen_corpus") or "",
        }
        for c in concepts
    ]
    passage_results = [
        {
            "corpus_id": p.get("corpus_id"),
            "topic": p.get("topic") or "",
            "excerpt": (p.get("raw_text") or "")[:500],
            "page_start": p.get("page_start"),
            "page_end": p.get("page_end"),
        }
        for p in passages
    ]
    return {"status": "ok", "results": results, "passages": passage_results,
            "count": len(results), "query": q}


@app.get("/api/yi-wiki/authors")
def yi_wiki_list_authors(limit: int | None = Query(default=None, ge=1, le=200)) -> dict:
    """List toàn bộ Author trong lineage 5-tier."""
    from engine.yi_wiki import get_store
    from engine.yi_wiki.models import TIER_NAMES
    from engine.yi_wiki.store import (
        _clean_json_str_list,
        clean_public_author_bio,
        clean_public_author_era,
        clean_public_concept_note,
    )
    s = get_store()
    authors = s.list_authors()
    if limit is not None:
        authors = authors[:limit]
    out = []
    for a in authors:
        era = clean_public_author_era(a.era)
        out.append({
            "author_id": a.author_id,
            "name_vi": a.name_vi,
            "name_zh": a.name_zh,
            "tier": a.tier_in_lineage,
            "tier_name": TIER_NAMES.get(a.tier_in_lineage, "?"),
            "era": era,
            "birth_year": a.birth_year,
            "death_year": a.death_year,
            "worldview_school": clean_public_concept_note(a.worldview_school),
            "bio_summary": clean_public_author_bio(a.bio_summary, name_vi=a.name_vi, era=era),
            "foundational_axioms": _clean_json_str_list(a.foundational_axioms),
        })
    return {"status": "ok", "authors": out}


@app.get("/api/yi-wiki/authors/{author_id}")
def yi_wiki_get_author(author_id: int, request: Request, response: Response) -> dict:
    """Detail 1 author + works + methods + passages (chỉ chủ trang mới nhận passages)."""
    response.headers["Vary"] = "Cookie, Authorization, X-Session-Token"
    response.headers["Cache-Control"] = "private, no-store"
    is_owner = _is_owner_safe(request)
    from engine.yi_wiki import get_store
    from engine.yi_wiki.models import TIER_NAMES
    from engine.yi_wiki.store import (
        _clean_json_str_list,
        _clean_public_passage_rows,
        clean_public_author_bio,
        clean_public_author_era,
        clean_public_author_hermeneutic,
        clean_public_concept_note,
    )
    s = get_store()
    a = s.get_author(author_id)
    if not a:
        raise HTTPException(
            status_code=404,
            detail=f"Không tìm thấy tác giả #{author_id}.",
        )
    p_rows = s.list_passages(author_id=author_id) if is_owner else []
    era = clean_public_author_era(a.era)
    return {
        "status": "ok",
        "author": {
            "author_id": a.author_id,
            "name_vi": a.name_vi,
            "name_zh": a.name_zh,
            "tier": a.tier_in_lineage,
            "tier_name": TIER_NAMES.get(a.tier_in_lineage, "?"),
            "era": era,
            "birth_year": a.birth_year,
            "death_year": a.death_year,
            "worldview_school": clean_public_concept_note(a.worldview_school),
            "bio_summary": clean_public_author_bio(a.bio_summary, name_vi=a.name_vi, era=era),
            "foundational_axioms": _clean_json_str_list(a.foundational_axioms),
            "hermeneutic_style": clean_public_author_hermeneutic(a.hermeneutic_style),
        },
        "works": (
            s.list_works(author_id)
            if is_owner
            else [_sanitize_public_work_row(w) if isinstance(w, dict) else w for w in s.list_works(author_id)]
        ),
        "methods": s.list_methods(author_id) if is_owner else [],
        "passages": _clean_public_passage_rows(p_rows, limit=len(p_rows)),
    }


@app.get("/api/yi-wiki/works")
def yi_wiki_list_works(request: Request, response: Response, author_id: int | None = None) -> dict:
    from engine.yi_wiki import get_store
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    is_owner = _is_owner_safe(request)
    response.headers["Cache-Control"] = "private, no-store" if is_owner else "no-store"
    rows = get_store().list_works(author_id)
    if is_owner:
        return {"status": "ok", "works": rows}
    works = [_sanitize_public_work_row(w) if isinstance(w, dict) else w for w in rows]
    return {"status": "ok", "works": works}


@app.get("/api/yi-wiki/methods", dependencies=[Depends(_dep_require_owner)])
def yi_wiki_list_methods(response: Response, author_id: int | None = None) -> dict:
    """Ghi chú phương pháp nội bộ (chứa trích nguồn & nhật ký học tập); chỉ trả cho chủ trang."""
    from engine.yi_wiki import get_store
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    response.headers["Cache-Control"] = "private, no-store"
    return {"status": "ok", "methods": get_store().list_methods(author_id)}


@app.get("/api/yi-wiki/passages")
def yi_wiki_list_passages(request: Request, response: Response,
                          author_id: int | None = None,
                          corpus_id: str | None = None) -> dict:
    """Nguyên văn passages trong wiki.sqlite3 chứa sách ngoài PD nên chỉ trả cho chủ trang."""
    response.headers["Vary"] = "Cookie, Authorization, X-Session-Token"
    response.headers["Cache-Control"] = "private, no-store"
    is_owner = _is_owner_safe(request)
    if not is_owner:
        return {"status": "ok", "passages": []}
    from engine.yi_wiki import get_store
    from engine.yi_wiki.store import _clean_public_passage_rows
    p_rows = get_store().list_passages(author_id=author_id, corpus_id=corpus_id)
    return {"status": "ok", "passages": _clean_public_passage_rows(p_rows, limit=len(p_rows))}


@app.get("/api/yi-wiki/concepts")
def yi_wiki_list_concepts(
    response: Response,
    limit: int = Query(default=5000, ge=1, le=5000),
) -> dict:
    from engine.yi_wiki import get_store
    response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"
    concepts = get_store().list_concepts(public_only=True)[:limit]
    return {"status": "ok", "concepts": concepts}


@app.get("/api/yi-wiki/case-studies")
def yi_wiki_list_cases(request: Request, response: Response) -> dict:
    from engine.yi_wiki import get_store
    from engine.yi_wiki.store import _dec, dedupe_case_studies
    response.headers["Vary"] = _PRIVATE_VARY_HEADERS["Vary"]
    is_owner = _is_owner_safe(request)
    response.headers["Cache-Control"] = "private, no-store" if is_owner else "no-store"
    s = get_store()
    with s._conn() as conn:
        rows = conn.execute(
            "SELECT * FROM case_studies ORDER BY case_id"
        ).fetchall()
    out = []
    for d in dedupe_case_studies([dict(r) for r in rows]):
        d["inputs_recorded"] = _dec(d.get("inputs_recorded"), {})
        if not is_owner and isinstance(d.get("source_book"), str) and "thieu-khang-tiet-tq" in d["source_book"]:
            d["source_book"] = ""
        out.append(d)
    if not is_owner:
        out = dedupe_case_studies(out)
    return {"status": "ok", "case_studies": out}


@app.get("/api/yi-wiki/concepts/by-name")
def yi_wiki_concept_by_name(name: str, school: str | None = None) -> dict:
    """Lookup concept theo canonical_vi (vd 'Quẻ Càn').

    Khi cùng `canonical_vi` tồn tại ở nhiều school (vd 'Thất Sát' có cả ở Tử Vi
    với chữ 七杀 và Tử Bình với chữ 七殺), pass `school` để ưu tiên school đó.
    """
    from engine.yi_wiki import get_store
    from engine.yi_wiki.store import _dec, resolve_public_concept_name
    s = get_store()
    lookup_names: list[str] = [name]
    alias_raw = resolve_public_concept_name(name)
    if alias_raw != name and alias_raw not in lookup_names:
        lookup_names.append(alias_raw)
    if name.strip() and not name.strip().casefold().endswith(" dataset"):
        ds_name = f"{name} dataset"
        if ds_name not in lookup_names:
            lookup_names.append(ds_name)
    with s._conn() as conn:
        row = None
        for cand in lookup_names:
            if school:
                row = conn.execute(
                    "SELECT * FROM concept_index WHERE canonical_vi=? AND school=? ORDER BY concept_id LIMIT 1",
                    (cand, school),
                ).fetchone()
            if row is None:
                row = conn.execute(
                    "SELECT * FROM concept_index WHERE canonical_vi=? ORDER BY concept_id LIMIT 1",
                    (cand,),
                ).fetchone()
            if row is not None:
                break
    if not row:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy khái niệm: {name}")
    from engine.yi_wiki.store import filter_public_concepts
    cleaned = filter_public_concepts([dict(row)])
    if not cleaned:
        raise HTTPException(status_code=404, detail=f"Không tìm thấy khái niệm: {name}")
    d = cleaned[0]
    d["aliases"] = _dec(d["aliases"], []) if isinstance(d.get("aliases"), str) else (d.get("aliases") or [])
    return {"status": "ok", "concept": d}


class MaiHoaGieo(BaseModel):
    """Lúc gieo quẻ. `luc` là giờ đồng hồ (dương lịch, "YYYY-MM-DDTHH:MM"), máy chủ tự đổi sang âm lịch; bỏ trống = lúc này.
    Bốn ô còn lại là số ÂM LỊCH nhập tay, chỉ dùng khi có đủ cả bốn."""
    luc: str | None = None
    year_chi: str | None = None
    month: int | None = Field(None, ge=1, le=12)
    day: int | None = Field(None, ge=1, le=30)
    hour_chi: str | None = None


def _gieo_mai_hoa(req: MaiHoaGieo):
    from engine.yi_wiki.cast import cast_by_time, gieo_luc
    try:
        if not req.luc and req.year_chi and req.month and req.day and req.hour_chi:
            return cast_by_time(req.year_chi, req.month, req.day, req.hour_chi)
        return gieo_luc(req.luc)
    except KeyError as e:
        raise HTTPException(400, f"Chi không hợp lệ: {e}")
    except (ValueError, OverflowError):
        raise HTTPException(400, "Giờ gieo quẻ không đọc được, cần dạng YYYY-MM-DDTHH:MM")


class MaiHoaCastRequest(MaiHoaGieo):
    user_intent: str = ""
    save_prediction: bool = False


@app.post("/api/yi-wiki/cast/niennguyetnhatthoi")
def yi_wiki_cast(req: MaiHoaCastRequest, request: Request) -> dict:
    """Gieo quẻ Mai Hoa theo Niên-Nguyệt-Nhật-Thời.

    Khớp công thức trang 43-45 sách Mai Hoa Dịch Số.
    Nếu save_prediction=True → ghi vào sổ quẻ chung của chủ trang (chỉ owner; khách đăng nhập lưu ở `user_castings`).
    """
    from engine.yi_wiki import get_store
    from engine.yi_wiki.store import _enc

    if req.save_prediction:
        require_owner(request)
    result = _gieo_mai_hoa(req)

    payload = {
        "timestamp": result.timestamp,
        "inputs": result.inputs,
        "upper_num": result.upper_num,
        "lower_num": result.lower_num,
        "moving_line": result.moving_line,
        "chinh_quai": {
            "upper": result.chinh_quai.upper_que,
            "lower": result.chinh_quai.lower_que,
            "name": result.chinh_quai.name,
            "lines": list(result.chinh_quai.lines),
        },
        "bien_quai": {
            "upper": result.bien_quai.upper_que,
            "lower": result.bien_quai.lower_que,
            "name": result.bien_quai.name,
            "lines": list(result.bien_quai.lines),
        },
        "ho_quai": {
            "upper": result.ho_quai.upper_que,
            "lower": result.ho_quai.lower_que,
            "name": result.ho_quai.name,
            "lines": list(result.ho_quai.lines),
        },
        "formula_trace": result.formula_trace,
    }

    pred_id = None
    if req.save_prediction:
        s = get_store()
        ts = result.timestamp
        with s._conn() as conn:
            cur = conn.execute(
                """INSERT INTO predictions
                (timestamp, user_intent, user_context, interaction_log, tam_note,
                 method_chain, consultants_invoked, predicted_outcome, predicted_timing,
                 review_reminder_at, actual_outcome, learning_notes, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                RETURNING pred_id""",
                (
                    ts,
                    req.user_intent or "(không ghi mục đích)",
                    _enc(result.inputs),
                    _enc([{"t": ts, "event": "cast via /api/yi-wiki/cast/niennguyetnhatthoi"}]),
                    "",
                    _enc([]),
                    _enc([]),
                    f"Chính {result.chinh_quai.name} → Biến {result.bien_quai.name} (hào {result.moving_line}) | Hỗ {result.ho_quai.name}",
                    "",
                    ts + 7 * 24 * 3600,
                    None,
                    "",
                    ts,
                ),
            )
            pred_id = cur.fetchone()[0]
            conn.commit()
        payload["prediction_id"] = pred_id

    return {"status": "ok", **payload}


class MaiHoaInterpretRequest(MaiHoaGieo):
    intent: str = "general"      # loại việc, mã trong bảng của sách (engine/yi_wiki/mai_hoa_sach.py: cac_viec)
    ung: str = ""                # điều nghe thấy lúc hỏi, mã trong bảng (cac_ung)
    posture: str | None = None   # nằm, ngồi, đứng, đi, chạy


@app.get("/api/yi-wiki/intents")
def yi_wiki_intents() -> dict:
    """Các loại việc và các điều nghe thấy mà sách Mai Hoa có kê, cho màn hình gieo quẻ."""
    from engine.yi_wiki.mai_hoa_sach import cac_ung, cac_viec
    return {"status": "ok", "intents": [{"key": v["ma"], "label": v["ten"]} for v in cac_viec()],
            "ung": [{"key": u["ma"], "nhom": u["nhom"], "label": u["ten"]} for u in cac_ung()]}


@app.get("/api/yi-wiki/figures")
def yi_wiki_figures(request: Request, response: Response, corpus_id: str = "thieu-khang-tiet-tq") -> dict:
    """List figures (ảnh minh hoạ) cho 1 corpus (chặn path traversal & khóa corpus nội bộ).

    Files đặt tại: data/yi_restored/{corpus_id}/figures/
    Served qua /figures/{corpus_id}/figures/{filename}
    """
    response.headers["Vary"] = "Cookie, Authorization, X-Session-Token"
    if not _SAFE_CORPUS_RE.fullmatch(corpus_id):
        raise HTTPException(status_code=400, detail="corpus_id không hợp lệ.")
    is_owner = _is_owner_safe(request)
    if corpus_id not in _PUBLIC_FIGURE_CORPORA and not is_owner:
        raise HTTPException(
            status_code=403,
            detail="Chỉ chủ trang mới được xem hình minh hoạ tài liệu nội bộ.",
            headers=_PRIVATE_VARY_HEADERS,
        )
    if is_owner and corpus_id not in _PUBLIC_FIGURE_CORPORA:
        response.headers["Cache-Control"] = "private, no-store"
    root_resolved = _FIGURES_ROOT.resolve()
    raw_corpus_dir = root_resolved / corpus_id
    raw_figures_dir = raw_corpus_dir / "figures"
    if raw_corpus_dir.is_symlink() or raw_figures_dir.is_symlink():
        return {"status": "ok", "figures": []}
    base = raw_figures_dir.resolve()
    if base != raw_figures_dir or not base.is_relative_to(root_resolved) or not base.is_dir():
        return {"status": "ok", "figures": []}

    # Curated figures với metadata
    CURATED = {
        "bat_quai_tien_thien.png": {
            "title": "Bát Quái Tiên Thiên",
            "desc": "Phục Hy bát quái thứ tự — 8 quẻ Tiên Thiên + thái cực ở giữa",
            "source": "Đồ Giải Mai Hoa Dịch Số (TQ) — vẽ bởi AI",
        },
        "legend_quan_mai_hoa.png": {
            "title": "Truyền thuyết Quan Mai Hoa",
            "desc": "Thầy Thiệu Khang Tiết ngồi dưới cây mai, thấy 2 chim sẻ tranh cành ngã xuống đất → sáng tạo Mai Hoa Dịch Số",
            "source": "Mai Hoa Dịch Số trang 64-66 (Case study #1)",
        },
        "ha_do_phuc_hy_long_ma.png": {
            "title": "Hà Đồ — Phục Hy nhận Long Mã",
            "desc": "Vua Phục Hy bên sông Hoàng Hà, Long Mã hiện lên với 55 chấm tạo Hà Đồ",
            "source": "Mai Hoa Dịch Số trang 17",
        },
        "lac_thu_dai_vu_linh_quy.png": {
            "title": "Lạc Thư — Đại Vũ nhận Linh Quy",
            "desc": "Vua Đại Vũ bên sông Lạc, Linh Quy hiện lên với 9 ô số (Cửu Trù)",
            "source": "Mai Hoa Dịch Số trang 20",
        },
        "case_mau_don_chiem.png": {
            "title": "Case Mẫu Đơn — Ngựa giẫm hoa",
            "desc": "Thầy + Tư Mã Quang xem mẫu đơn → tiên đoán giờ Ngọ ngày sau bị ngựa giẫm. Ứng nghiệm.",
            "source": "Mai Hoa Dịch Số trang 66-68 (Case study #2)",
        },
        "bat_tien.png": {
            "title": "Bát Tiên — 8 Tiên dân gian",
            "desc": "8 Tiên Đạo giáo — mapping 1-1 với Bát Quái (Lữ Đồng Tân-Càn, Hà Tiên Cô-Khôn, etc.)",
            "source": "Đồ Giải Mai Hoa Dịch Số (TQ) trang 10",
        },
    }

    figures = []
    for f in sorted(base.iterdir()):
        resolved_f = f.resolve()
        if (
            f.name.startswith(".")
            or not resolved_f.is_relative_to(base)
            or not resolved_f.is_file()
            or f.suffix.lower() not in (".png", ".jpg", ".jpeg")
            or resolved_f.suffix.lower() not in (".png", ".jpg", ".jpeg")
        ):
            continue
        meta = CURATED.get(f.name, {})
        figures.append({
            "filename": f.name,
            "url": f"/figures/{corpus_id}/figures/{f.name}",
            "size_kb": round(f.stat().st_size / 1024, 1),
            "title": meta.get("title", f.stem.replace("_", " ").title()),
            "desc": meta.get("desc", ""),
            "source": meta.get("source", ""),
            "curated": bool(meta),
        })
    # Curated lên đầu
    figures.sort(key=lambda x: (not x["curated"], x["filename"]))
    return {"status": "ok", "corpus_id": corpus_id, "count": len(figures), "figures": figures}


class AuspiciousDayRequest(BaseModel):
    birth_iso: str           # "1988-05-02T08:00:00"
    target_year: int
    target_month: int
    timezone: str = "Asia/Ho_Chi_Minh"


_AUSPICIOUS_TR_RE = _re.compile(r"tr\.[ \t]*\d+(?:[ \t]*[–-][ \t]*\d+)?", _re.IGNORECASE)
_AUSPICIOUS_EMPTY_PAREN_RE = _re.compile(r"\([ \t]*\)")
_AUSPICIOUS_PUNCT_SPACE_RE = _re.compile(r"(?<=\S)[ \t]+([.,;:])")
_AUSPICIOUS_TRAILING_COMMA_RE = _re.compile(r",[ \t]*([.,;:]|$)")
_AUSPICIOUS_MULTI_SPACE_RE = _re.compile(r"[ \t]{2,}")
_AUSPICIOUS_DROP_KEYS = frozenset({"trang", "trang_cau"})


def _clean_auspicious_public(obj: object) -> object:
    """Làm sạch phản hồi công khai lịch ngày: bỏ tên sách/tác giả hiện đại, số trang và trích nguyên văn."""
    if isinstance(obj, str):
        s = obj
        for old, new in (
            ("«Chọn việc theo lịch âm» (hiệu đính Nguyễn Văn Chính)", "Lịch pháp cổ truyền (vòng 12 thần Thanh Long)"),
            ("Hoàng Tuấn, «Nguyên lý chọn ngày theo lịch can chi»", "Đối chiếu lịch pháp can chi cổ truyền"),
            ("Nguyễn Văn Chính", "lịch pháp cổ truyền"),
            ("Hoàng Tuấn", "đối chiếu cổ truyền"),
            ("Ví dụ ở tr. 8 (", "Một ví dụ cổ ("),
        ):
            if old in s:
                s = s.replace(old, new)
        if "tr." in s.lower():
            s = _AUSPICIOUS_TR_RE.sub("", s)
        s = _AUSPICIOUS_EMPTY_PAREN_RE.sub("", s)
        s = _AUSPICIOUS_PUNCT_SPACE_RE.sub(r"\1", s)
        s = _AUSPICIOUS_TRAILING_COMMA_RE.sub(r"\1", s)
        return _AUSPICIOUS_MULTI_SPACE_RE.sub(" ", s).strip()
    if isinstance(obj, list):
        return [_clean_auspicious_public(x) for x in obj]
    if isinstance(obj, dict):
        out: dict[str, object] = {}
        for k, v in obj.items():
            if k in _AUSPICIOUS_DROP_KEYS:
                continue
            if k == "cau" and isinstance(v, str):
                out[k] = "Quy tắc tra cứu lịch pháp cổ truyền theo can chi và vòng 12 thần."
            else:
                out[k] = _clean_auspicious_public(v)
        return out
    return obj


@app.post("/api/yi-wiki/auspicious-day")
def yi_wiki_auspicious_day(req: AuspiciousDayRequest) -> dict:
    """Lịch ngày của một tháng theo sách: hoàng đạo, hắc đạo, giờ hoàng đạo, ngày sách dặn tuổi ấy tránh.
    Không chấm điểm, không xếp hạng (ADR-0037, bổ sung 20)."""
    from engine.yi_wiki.auspicious_day import analyze_full
    try:
        r = analyze_full(birth_iso=req.birth_iso, target_year=req.target_year, target_month=req.target_month,
                         timezone=req.timezone)
    except (ValueError, KeyError, TypeError) as exc:
        logging.getLogger("yi.auspicious_day").warning("dữ liệu không hợp lệ khi lập lịch tháng: %s", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Chưa lập được lịch tháng. Bạn kiểm tra lại ngày giờ sinh và tháng cần xem.",
        ) from exc
    return {"status": "ok", **_clean_auspicious_public(r)}


class LifeOverviewRequest(BaseModel):
    birth_iso: str
    gender: str = "nam"
    name: str = "Bạn"
    spouse_birth_iso: str | None = None
    spouse_name: str = "Người kia"
    timezone: str = "Asia/Ho_Chi_Minh"
    spouse_timezone: str | None = None

    @field_validator("gender", mode="before")
    @classmethod
    def _validate_gender(cls, v: object) -> str:
        g = normalize_gender_nfc(v)
        if g == "nam":
            return "nam"
        if g in ("nữ", "nu"):
            return "nữ"
        raise ValueError("Giới tính chỉ nhận 'nam' hoặc 'nữ'.")


@app.post("/api/yi-wiki/life-overview")
def yi_wiki_life_overview(req: LifeOverviewRequest) -> dict:
    """Báo cáo Bát Tự và Hà Lạc của một người (mở cho khách, không gọi máy viết)."""
    from engine.bat_tu.public_sanitize import sanitize_bat_tu_public
    from engine.yi_wiki.life_overview import generate_life_overview
    try:
        r = generate_life_overview(
            birth_iso=req.birth_iso, gender=req.gender, name=req.name,
            spouse_birth_iso=req.spouse_birth_iso, spouse_name=req.spouse_name,
            timezone=req.timezone, spouse_timezone=req.spouse_timezone,
        )
        return {"status": "ok", **sanitize_bat_tu_public(r)}
    except (ValueError, OverflowError, ZoneInfoNotFoundError, KeyError, TypeError) as exc:
        logging.getLogger("yi.life_overview").warning("đầu vào life-overview không hợp lệ: %s", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Chưa lập được báo cáo. Bạn kiểm tra lại ngày giờ sinh rồi thử lại.",
        ) from exc
    except Exception as exc:
        logging.getLogger("yi.life_overview").error("không lập được báo cáo Bát Tự: %s", type(exc).__name__)
        raise HTTPException(
            status_code=500,
            detail="Chưa lập được báo cáo lúc này. Bạn vui lòng thử lại sau.",
        ) from exc


class MarriageCompatRequest(BaseModel):
    birth_a_iso: str
    birth_b_iso: str
    name_a: str = "Người A"
    name_b: str = "Người B"
    timezone_a: str | None = None
    timezone_b: str | None = None


@app.post("/api/yi-wiki/marriage-compat")
def yi_wiki_marriage_compat(req: MarriageCompatRequest, caller: dict = Depends(require_caller)) -> dict:
    from engine.yi_wiki.marriage_compat import analyze_compatibility
    try:
        r = analyze_compatibility(req.birth_a_iso, req.birth_b_iso, req.name_a, req.name_b, req.timezone_a, req.timezone_b)
        return {
            "status": "ok",
            "person_a": {"name": r.person_a.name,
                         "year": f"{r.person_a.year_stem} {r.person_a.year_branch}",
                         "nap_am": r.person_a.nap_am_name,
                         "nap_am_hanh": r.person_a.nap_am_hanh,
                         "day": f"{r.person_a.day_stem} {r.person_a.day_branch}"},
            "person_b": {"name": r.person_b.name,
                         "year": f"{r.person_b.year_stem} {r.person_b.year_branch}",
                         "nap_am": r.person_b.nap_am_name,
                         "nap_am_hanh": r.person_b.nap_am_hanh,
                         "day": f"{r.person_b.day_stem} {r.person_b.day_branch}"},
            "nap_am_relation": r.nap_am_relation,
            "chi_relation": r.chi_relation,
            "nhat_chu_relation": r.nhat_chu_relation,
            "total_score": r.total_score,
            "grade": r.grade,
            "summary": r.summary,
            "blessings": r.blessings,
            "warnings": r.warnings,
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/api/yi-wiki/cau-chu")
def yi_wiki_cau_chu() -> dict:
    """3 câu tâm pháp tĩnh tâm theo Chu Dịch & Mai Hoa Dịch Số cho UI."""
    return {
        "status": "ok",
        "cau_chu": [
            {
                "id": 1,
                "trigger": "khi bị ép",
                "icon": "🌀",
                "text": "Gió không gãy. Gió bao quanh.",
                "source": "Chu Dịch — quẻ Tốn ☴",
                "principle": "Tốn ☴ thuận — mềm thắng cứng",
            },
            {
                "id": 2,
                "trigger": "khi muốn phản ứng ngay",
                "icon": "🌊",
                "text": "Tâm bản tĩnh. Niệm khởi từ tĩnh. Tĩnh ba nhịp trước khi đáp.",
                "source": "Mai Hoa Dịch Số",
                "principle": "Tâm pháp gieo quẻ — tĩnh là gốc",
            },
            {
                "id": 3,
                "trigger": "khi không biết quyết gì",
                "icon": "🪷",
                "text": "Vạn vật bị ư ngã. Quẻ là gương, tâm là gốc.",
                "source": "Ngoạn Pháp Mai Hoa",
                "principle": "Tiên Thiên Tâm Pháp — vạn vật trong ta",
            },
        ],
        "principles": [
            "Sóng không hại người biết LÀM sóng.",
            "Càn Khôn xoay bằng VỊ, không bằng SỨC.",
            "Mộc thắng Kim bằng KIÊN NHẪN, không bằng đối đầu.",
        ],
        "keys": [
            {
                "id": 1, "name": "Đảo Vị Thể Dụng",
                "when": "Khi cảm thấy bị áp ở vị thế yếu",
                "action": "Đừng nói trước - hỏi trước. Người HỎI là Thể.",
            },
            {
                "id": 2, "name": "Dùng Mềm Đánh Cứng",
                "when": "Khi đối tác công kích bằng lời sắc bén",
                "action": "Im 3 nhịp → gật → nhắc lại ý họ → hỏi sâu hơn.",
            },
            {
                "id": 3, "name": "Thực Hư Luận",
                "when": "Khi bị áp lực thời gian/uy hiếp/doạ",
                "action": "Hít 3 nhịp + hỏi 'thực hay hư?' 80% là HƯ.",
            },
            {
                "id": 4, "name": "Xoay Chuyển Càn Khôn",
                "when": "Khi tình huống bế tắc (Bĩ)",
                "action": "Cao → hạ xuống. Thấp → vươn cốt cách. Chuyển Bĩ → Thái.",
            },
        ],
    }


@app.post("/api/yi-wiki/interpret")
def yi_wiki_interpret(req: MaiHoaInterpretRequest) -> dict:
    """Gieo quẻ rồi đọc theo thứ tự của sách: lời Kinh, Thể và Dụng, điều nghe thấy, dáng người. Câu nào cũng có số trang (ADR-0044)."""
    from engine.yi_wiki.mai_hoa_sach import doc_que, tuong_loai

    cast = _gieo_mai_hoa(req)
    bai = doc_que(cast, viec=req.intent, tu_the=req.posture or "", ung=req.ung)
    q = {"chinh_quai": cast.chinh_quai, "bien_quai": cast.bien_quai, "ho_quai": cast.ho_quai}
    don = dict.fromkeys(x for v in q.values() for x in (v.upper_que, v.lower_que))
    return {
        "status": "ok",
        "cast": {**{k: {"upper": v.upper_que, "lower": v.lower_que, "name": v.name} for k, v in q.items()},
                 "moving_line": cast.moving_line, "formula_trace": cast.formula_trace, "inputs": cast.inputs, "ho_warning": cast.ho_warning},
        "bai_doc": bai,
        "tuong_loai_van_vat": {"source": "Tượng loại vạn vật — nguyên bản Chu Dịch phạm vi công cộng", "que": {x: tuong_loai(x) for x in don}},
    }


# ============================================================================
# Hexagram Browser API (2026-05-27)
# Tra cứu 64 quẻ Kinh Dịch trực tiếp (không cần gieo).
# ============================================================================

@app.get("/api/yi-wiki/kinh-dich/list")
def yi_wiki_kinhdich_list() -> dict:
    """Liệt kê 64 quẻ Kinh Dịch với metadata cơ bản.

    Dùng cho UI Hexagram Browser (8×8 grid, tra cứu, learning).
    Returns nhẹ — chỉ metadata + description, KHÔNG body markdown.
    """
    from engine.yi_wiki.luan_sau_kinhdich import list_hexagrams
    items = list_hexagrams()
    return {
        "status": "ok",
        "total": len(items),
        "deep_count": sum(1 for h in items if h["has_deep"]),
        "hexagrams": items,
    }


@app.get("/api/yi-wiki/kinh-dich/cards")
def yi_wiki_kinhdich_cards() -> dict:
    """Spaced repetition cards — ~343 hào card (64 quẻ × 6 hào, 1 số thiếu).

    Mỗi card = 1 hào với front (tên) + back (Lời + tâm pháp).
    Client side dùng localStorage SM-2 algorithm để track progress.
    """
    from engine.yi_wiki.luan_sau_kinhdich import extract_hao_cards
    cards = extract_hao_cards()
    return {
        "status": "ok",
        "total": len(cards),
        "ideal": 384,
        "cards": cards,
    }


@app.get("/api/yi-wiki/kinh-dich/graph")
def yi_wiki_kinhdich_graph() -> dict:
    """Cross-ref graph 64 quẻ — nodes + edges cho UI visualization.

    Edge types:
    - sequential: 1→2→...→64→1 (chu kỳ)
    - pair: cặp Tự quái (Bác-Phục, Thái-Bĩ, Tổn-Ích...)
    - thuan: 8 quẻ thuần liên kết
    - crossref: từ frontmatter của từng quẻ
    """
    from engine.yi_wiki.luan_sau_kinhdich import build_hexagram_graph
    return {"status": "ok", **build_hexagram_graph()}


@app.get("/api/yi-wiki/kinh-dich/daily")
def yi_wiki_kinhdich_daily(date: str | None = None) -> dict:
    """⚠️ DEPRECATED 2026-05-27 đêm: paradigm SAI (horoscope-style).

    Tổ sư Khang Tiết Q3: 'Bất nghi bất bốc' — không nghi không bói.
    KHÔNG đọc 'hôm nay tốt/xấu'. Dùng `/api/yi-wiki/luu-van/*` để xem 7 vòng đúng paradigm.

    Endpoint giữ tạm để không phá UI cũ — sẽ xóa sau khi LuuVanDashboard ổn.
    """
    from engine.yi_wiki.luan_sau_kinhdich import get_daily_hexagram
    import datetime as _dt
    if date is None:
        date = _dt.date.today().isoformat()
    try:
        _dt.date.fromisoformat(date)
    except ValueError:
        raise HTTPException(400, f"Date phải YYYY-MM-DD, không phải: {date}")
    data = get_daily_hexagram(date)
    return {
        "status": "ok",
        "deprecation_warning": (
            "Tuyến này chỉ trả quẻ tham chiếu tĩnh theo ngày, không còn khuyến nghị dùng cho luận giải động. "
            "Vui lòng dùng /api/yi-wiki/luu-van/* thay thế."
        ),
        **data,
    }


# ============================================================================
# Mai Hoa Lưu Vận — 7 vòng quẻ paradigm Khang Tiết (2026-05-27)
# Reference: docs/design/MAI-HOA-LUU-VAN-GOAL.md — CẤM QUÊN
# ============================================================================

class LuuVanSnapshotRequest(BaseModel):
    """Input cho snapshot 7 vòng quẻ.

    3 cách cấp birth (theo ưu tiên):
    1. `auto_load_user=True` + đã login → tự load từ profile DB
    2. `birth_solar="YYYY-MM-DD HH:MM"` → convert sang lunar
    3. Cấp trực tiếp lunar (cho backward compat)
    """
    # Cách 1: auto-load (nếu logged in)
    auto_load_user: bool = False

    # Cách 2: solar string
    birth_solar: str | None = None     # vd "1988-06-05 23:30"
    timezone: str | None = None        # đồng hồ nơi sinh (ADR-0040)

    # Cách 3: lunar trực tiếp (deprecated soft — giữ cho UI cũ)
    birth_year_chi: str | None = None
    birth_lunar_month: int | None = None
    birth_lunar_day: int | None = None
    birth_hour_chi: str | None = None

    # Thời điểm hiện tại (default = server time → lunar)
    now_solar: str | None = None       # override server time nếu có


def _solar_to_birthinfo(solar_str: str):
    """'1988-06-05 23:30' → BirthInfo + raw lunar dict."""
    from engine.yi_wiki.lich_conversion import parse_solar_string, solar_to_lunar
    from engine.yi_wiki.luu_van import BirthInfo
    s = parse_solar_string(solar_str)
    l = solar_to_lunar(s)
    return BirthInfo(
        year_chi=l.year_chi,
        lunar_month=l.lunar_month,
        lunar_day=l.lunar_day,
        hour_chi=l.hour_chi,
    ), l


def _now_solar_to_nowinfo(solar_str: str | None):
    """None → datetime.now(). Convert → NowInfo + raw lunar dict."""
    from engine.yi_wiki.lich_conversion import (
        SolarDateTime, parse_solar_string, solar_to_lunar
    )
    from engine.yi_wiki.luu_van import NowInfo
    if solar_str:
        s = parse_solar_string(solar_str)
    else:
        import datetime as _dt
        nowdt = _dt.datetime.now()
        s = SolarDateTime(
            year=nowdt.year, month=nowdt.month, day=nowdt.day,
            hour=nowdt.hour, minute=nowdt.minute,
        )
    l = solar_to_lunar(s)
    return NowInfo(
        year_chi=l.year_chi,
        lunar_month=l.lunar_month,
        lunar_day=l.lunar_day,
        hour_chi=l.hour_chi,
    ), l


@app.post("/api/yi-wiki/luu-van/snapshot")
def yi_wiki_luu_van_snapshot(req: LuuVanSnapshotRequest, request: Request) -> dict:
    """Snapshot 7 vòng quẻ Mai Hoa cho user tại thời điểm hiện tại.

    ⚠️ Iron Rule #4: KHÔNG predict cát/hung tĩnh. Đây là CẤU TRÚC paradigm.

    Authentication-aware: nếu `auto_load_user=True` + user đăng nhập → tự load
    birth từ profile DB. Guest user phải cấp `birth_solar`.
    """
    from engine.yi_wiki.luu_van import BirthInfo, chuan_hoa_birth_now, quan_sat_luu_van

    # Cấp 1: auto-load birth từ user profile (nếu logged in)
    birth: BirthInfo | None = None
    birth_lunar_info = None
    birth_source = "Chưa xác định"

    if req.auto_load_user:
        # Try get user from session — reuse existing auth logic
        try:
            user_data = _get_current_user_optional(request)  # helper dưới
            if user_data and user_data.get("birth_iso"):
                # Birth ISO format: "1988-06-05T23:30:00"
                birth, birth_lunar_info = _solar_to_birthinfo(user_data["birth_iso"])
                birth_source = "Hồ sơ tài khoản"
        except Exception:
            pass

    # Cấp 2: từ solar string
    if birth is None and req.birth_solar:
        birth, birth_lunar_info = _solar_to_birthinfo(doi_gio.gio_chuan(req.birth_solar, req.timezone))
        birth_source = "Ngày giờ dương lịch bạn nhập"

    # Cấp 3: lunar trực tiếp (backward compat)
    if birth is None and req.birth_year_chi:
        birth = BirthInfo(
            year_chi=req.birth_year_chi,
            lunar_month=req.birth_lunar_month or 1,
            lunar_day=req.birth_lunar_day or 1,
            hour_chi=req.birth_hour_chi or "Tý",
        )
        birth_source = "Ngày giờ âm lịch bạn nhập"

    if birth is None:
        raise HTTPException(400, (
            "Phải cung cấp 1 trong 3: (a) auto_load_user=true + đăng nhập, "
            "(b) birth_solar='YYYY-MM-DD HH:MM', (c) birth_year_chi + lunar_month/day + hour_chi"
        ))

    # Now: từ solar string (override) hoặc server time
    now, now_lunar_info = _now_solar_to_nowinfo(req.now_solar)

    try:
        birth, now = chuan_hoa_birth_now(birth, now)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail="Địa chi hoặc thông tin ngày giờ không hợp lệ.",
        ) from exc
    snapshot = quan_sat_luu_van(birth, now)

    # Thêm thông tin lịch song song (âm + dương)
    snapshot["calendars"] = {
        "birth": {
            "solar": f"{birth_lunar_info.solar_year}-{birth_lunar_info.solar_month:02d}-{birth_lunar_info.solar_day:02d} {birth_lunar_info.solar_hour:02d}:{birth_lunar_info.solar_minute:02d}" if birth_lunar_info else None,
            "lunar": f"{birth_lunar_info.lunar_year}/{birth_lunar_info.lunar_month}/{birth_lunar_info.lunar_day}" if birth_lunar_info else None,
            "year_can_chi": birth_lunar_info.year_can_chi if birth_lunar_info else None,
            "hour_chi": birth_lunar_info.hour_chi if birth_lunar_info else None,
            "is_leap": birth_lunar_info.is_leap_month if birth_lunar_info else False,
        },
        "now": {
            "solar": f"{now_lunar_info.solar_year}-{now_lunar_info.solar_month:02d}-{now_lunar_info.solar_day:02d} {now_lunar_info.solar_hour:02d}:{now_lunar_info.solar_minute:02d}",
            "lunar": f"{now_lunar_info.lunar_year}/{now_lunar_info.lunar_month}/{now_lunar_info.lunar_day}",
            "year_can_chi": now_lunar_info.year_can_chi,
            "hour_chi": now_lunar_info.hour_chi,
            "is_leap": now_lunar_info.is_leap_month,
        },
    }
    snapshot["birth_source"] = birth_source

    return {"status": "ok", **snapshot}


def _get_current_user_optional(request: Request) -> dict | None:
    """Try resolve user from session. Return None if not logged in.

    Includes birth_iso fetched from user's default person (if any).
    """
    try:
        from api.auth import get_current_user
        user = get_current_user(request)
        if not user:
            return None
        # User dict from auth: user_id, email, role, default_person_id, ...
        # Need to also fetch person.birth_iso
        person_id = user.get("default_person_id") or user.get("person_id")
        if person_id:
            birth_iso = _fetch_person_birth_iso(person_id, user.get("user_id"))
            if birth_iso:
                user["birth_iso"] = birth_iso
        return user
    except Exception:
        return None


def _fetch_person_birth_iso(person_id: str, user_id: str | None) -> str | None:
    """Fetch person.birth_datetime_local from yi_hermes persons store."""
    try:
        from engine.yi_hermes.persons import get_person
        p = get_person(person_id)
        if p:
            return doi_gio.gio_chuan(p.birth_datetime_local, p.timezone)
    except Exception:
        pass
    return None


# ============================================================================
# Nhật ký vận — Phase 2A (2026-05-28)
# Reference: docs/design/MAI-HOA-LUU-VAN-GOAL.md — Phase 2
# ============================================================================

class NhatKyCreateRequest(BaseModel):
    happened_at_iso: str         # "YYYY-MM-DD HH:MM" solar
    title: str
    body: str = ""
    tags: list[str] = []
    importance: int = 3
    sentiment: str = "chua_ro"
    birth_solar: str | None = None   # nếu không cấp, load từ profile DB
    timezone: str | None = None        # đồng hồ nơi sinh (ADR-0040)


class NhatKyUpdateOutcomeRequest(BaseModel):
    outcome: str
    sentiment: str | None = None


def _resolve_birth_solar(request: Request, supplied: str | None, timezone: str | None = None) -> str | None:
    """Giờ sinh đã lùi (ADR-0040): lấy từ yêu cầu, không có thì từ hồ sơ."""
    if supplied:
        return doi_gio.gio_chuan(supplied, timezone)
    user = _get_current_user_optional(request)
    if user and user.get("birth_iso"):
        return user["birth_iso"]
    return None


def _resolve_user_id(request: Request, default: str = "founder") -> str:
    user = _get_current_user_optional(request)
    if user and user.get("user_id"):
        return user["user_id"]
    return default


@app.post("/api/yi-wiki/nhat-ky/create", dependencies=[Depends(_dep_require_user)])
def yi_wiki_nhat_ky_create(req: NhatKyCreateRequest, request: Request) -> dict:
    """Tạo entry nhật ký + auto-snapshot 7 vòng quẻ tại happened_at. Login required."""
    from api.auth import require_user
    require_user(request)
    from engine.yi_wiki.nhat_ky_van import create_entry, entry_to_dict
    user_id = _resolve_user_id(request)
    birth = _resolve_birth_solar(request, req.birth_solar, req.timezone)
    if not birth:
        raise HTTPException(400, "Không có birth_solar — không thể snapshot 7 vòng. Đăng nhập hoặc cấp birth_solar.")
    entry = create_entry(
        user_id=user_id,
        happened_at_iso=req.happened_at_iso,
        title=req.title,
        body=req.body,
        tags=req.tags,
        importance=req.importance,
        sentiment=req.sentiment,
        birth_solar=birth,
    )
    return {"status": "ok", "entry": entry_to_dict(entry)}


@app.get("/api/yi-wiki/nhat-ky/list", dependencies=[Depends(_dep_require_user)])
def yi_wiki_nhat_ky_list(request: Request, limit: int = 100) -> dict:
    """Liệt kê nhật ký user (latest first). Login required."""
    from api.auth import require_user
    require_user(request)
    from engine.yi_wiki.nhat_ky_van import list_entries, entry_to_dict, get_stats
    user_id = _resolve_user_id(request)
    entries = list_entries(user_id=user_id, limit=limit)
    return {
        "status": "ok",
        "total": len(entries),
        "stats": get_stats(user_id),
        "entries": [entry_to_dict(e) for e in entries],
    }


@app.get("/api/yi-wiki/nhat-ky/get/{entry_id}", dependencies=[Depends(_dep_require_user)])
def yi_wiki_nhat_ky_get(entry_id: int, request: Request) -> dict:
    """Get single diary entry. Login required."""
    from api.auth import require_user
    require_user(request)
    from engine.yi_wiki.nhat_ky_van import get_entry, entry_to_dict
    user_id = _resolve_user_id(request)
    e = get_entry(entry_id)
    if not e:
        raise HTTPException(404, "Entry không tồn tại")
    if e.user_id != user_id:
        raise HTTPException(403, "Entry không thuộc về user này")
    return {"status": "ok", "entry": entry_to_dict(e)}


@app.post("/api/yi-wiki/nhat-ky/update-outcome/{entry_id}", dependencies=[Depends(_dep_require_user)])
def yi_wiki_nhat_ky_update_outcome(entry_id: int, req: NhatKyUpdateOutcomeRequest, request: Request) -> dict:
    """Update diary entry outcome. Login required."""
    from api.auth import require_user
    require_user(request)
    from engine.yi_wiki.nhat_ky_van import get_entry, update_outcome, entry_to_dict
    user_id = _resolve_user_id(request)
    e = get_entry(entry_id)
    if not e:
        raise HTTPException(404, "Entry không tồn tại")
    if e.user_id != user_id:
        raise HTTPException(403, "Entry không thuộc về user này")
    updated = update_outcome(entry_id, outcome=req.outcome, sentiment=req.sentiment)
    return {"status": "ok", "entry": entry_to_dict(updated)}


@app.delete("/api/yi-wiki/nhat-ky/delete/{entry_id}", dependencies=[Depends(_dep_require_user)])
def yi_wiki_nhat_ky_delete(entry_id: int, request: Request) -> dict:
    """Delete diary entry. Login required."""
    from api.auth import require_user
    require_user(request)
    from engine.yi_wiki.nhat_ky_van import delete_entry
    user_id = _resolve_user_id(request)
    ok = delete_entry(entry_id, user_id=user_id)
    if not ok:
        raise HTTPException(404, "Entry không tồn tại hoặc không thuộc về user")
    return {"status": "ok", "deleted": entry_id}


class TimelineRequest(BaseModel):
    birth_solar: str | None = None
    timezone: str | None = None        # đồng hồ nơi sinh (ADR-0040)
    year_chi_list: list[str]    # vd ["Ất Tỵ", "Bính Ngọ", "Đinh Mùi"] (3 năm)
    months: list[int] | None = None


@app.post("/api/yi-wiki/luu-van/timeline")
def yi_wiki_luu_van_timeline(req: TimelineRequest, request: Request) -> dict:
    """Timeline 12 Lưu Nguyệt qua N năm — so sánh."""
    from engine.yi_wiki.luu_van import BirthInfo, timeline_luu_nguyet_nam
    from engine.yi_wiki.lich_conversion import parse_solar_string, solar_to_lunar
    birth_solar = _resolve_birth_solar(request, req.birth_solar, req.timezone)
    if not birth_solar:
        raise HTTPException(400, "Không có birth_solar")
    from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
    _valid_chi = frozenset(
        {"Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"}
    )
    if req.timezone is not None and req.timezone.strip():
        try:
            ZoneInfo(doi_gio.mui_hien_tai(req.timezone))
        except (ValueError, KeyError, ZoneInfoNotFoundError) as exc:
            raise HTTPException(status_code=422, detail="Múi giờ không hợp lệ.") from exc
    cleaned_years: list[str] = []
    for raw_yc in req.year_chi_list:
        yc = (raw_yc or "").strip()
        parts = yc.split()
        if not parts or parts[-1] not in _valid_chi:
            raise HTTPException(
                status_code=422,
                detail="Danh sách năm (year_chi_list) phải chứa Địa Chi hợp lệ (Tý..Hợi).",
            )
        cleaned_years.append(yc)
    if not cleaned_years:
        raise HTTPException(status_code=422, detail="Danh sách năm (year_chi_list) không được để trống.")
    if req.months is not None and any(not isinstance(m, int) or isinstance(m, bool) or not (1 <= m <= 12) for m in req.months):
        raise HTTPException(status_code=422, detail="Danh sách tháng (months) chỉ nhận số nguyên 1–12.")
    try:
        bs = parse_solar_string(birth_solar)
        bl = solar_to_lunar(bs)
        birth = BirthInfo(
            year_chi=bl.year_chi, lunar_month=bl.lunar_month,
            lunar_day=bl.lunar_day, hour_chi=bl.hour_chi,
        )
        data = timeline_luu_nguyet_nam(
            birth, year_chi_list=cleaned_years, months=req.months,
        )
    except (ValueError, KeyError, TypeError, IndexError, ZoneInfoNotFoundError) as exc:
        raise HTTPException(status_code=422, detail="Ngày sinh hoặc danh sách năm không hợp lệ.") from exc
    return {"status": "ok", **data}


class LuuVanLLMRequest(BaseModel):
    """Tổng đọc 7 vòng dùng LLM."""
    birth_solar: str | None = None
    timezone: str | None = None        # đồng hồ nơi sinh (ADR-0040)
    now_solar: str | None = None
    user_question: str | None = None  # câu hỏi cụ thể (tùy chọn)


@app.post("/api/yi-wiki/luu-van/llm-tong-doc")
def yi_wiki_luu_van_llm_tong_doc(req: LuuVanLLMRequest, request: Request, caller: dict = Depends(require_caller)) -> dict:
    """V1 — LLM Tổng đọc CÁ NHÂN HÓA cho 7 vòng (DeepSeek/MiniMax).

    Context: 7 quẻ + Lời Kinh + hào động + patterns + lịch song song.
    Output: narrative ~1500 chars, paradigm Iron Rule #4 (đọc đồng dạng).
    """
    from engine.yi_wiki.luu_van import (
        BirthInfo, NowInfo, chuan_hoa_birth_now, quan_sat_luu_van,
    )
    from engine.yi_wiki.lich_conversion import parse_solar_string, solar_to_lunar
    from engine.yi_wiki.luan_sau_kinhdich import call_llm_luan_sau

    rate_limit_caller(caller, bucket="maihoa_llm", limit=10, window_sec=3600)
    birth_solar = _resolve_birth_solar(request, req.birth_solar, req.timezone)
    if not birth_solar:
        raise HTTPException(400, "Không có birth_solar")

    bs = parse_solar_string(birth_solar)
    bl = solar_to_lunar(bs)
    birth = BirthInfo(year_chi=bl.year_chi, lunar_month=bl.lunar_month,
                     lunar_day=bl.lunar_day, hour_chi=bl.hour_chi)

    if req.now_solar:
        ns = parse_solar_string(req.now_solar)
    else:
        import datetime as _dt
        from engine.yi_wiki.lich_conversion import SolarDateTime
        nowdt = _dt.datetime.now()
        ns = SolarDateTime(year=nowdt.year, month=nowdt.month, day=nowdt.day,
                          hour=nowdt.hour, minute=nowdt.minute)
    nl = solar_to_lunar(ns)
    now = NowInfo(year_chi=nl.year_chi, lunar_month=nl.lunar_month,
                 lunar_day=nl.lunar_day, hour_chi=nl.hour_chi)

    try:
        birth, now = chuan_hoa_birth_now(birth, now)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail="Địa chi hoặc thông tin ngày giờ không hợp lệ.",
        ) from exc
    snapshot = quan_sat_luu_van(birth, now)

    # Build prompt — đầy đủ paradigm + cá nhân hóa
    vong_summary = []
    for i in range(1, 8):
        k = [x for x in snapshot.keys() if x.startswith(f"vong_{i}_")][0]
        v = snapshot[k]
        lg = v.get("luan_giai", {})
        vong_summary.append(
            f"**{v['paradigm_meta']['ten']}** = quẻ #{v['chinh'].get('number','?')} "
            f"{v['chinh'].get('name_vi','?')} {v['chinh'].get('name_zh','')} "
            f"({v['chinh']['name']}, hào động {v['moving_line']})\n"
            f"  - Lời Kinh: {lg.get('loi_kinh','(không có)')}\n"
            f"  - Dịch: {lg.get('loi_kinh_dich','(không có)')}\n"
            f"  - Hào: {lg.get('hao_brief','(không có)')[:200]}"
        )

    patterns_summary = "\n".join(
        f"- [{p['severity']}] {p['label']}: {p['detail']}"
        for p in snapshot.get("patterns", [])
    ) or "(không phát hiện pattern đặc biệt)"

    cal_b = snapshot["calendars"]["birth"]
    cal_n = snapshot["calendars"]["now"]

    prompt = f"""Bạn là **bậc trí giả Mai Hoa Dịch Số** kế thừa Thiệu Khang Tiết.

## ⚠️ Paradigm BẮT BUỘC (Iron Rule #4)

Mai Hoa = **ĐỌC ĐỒNG DẠNG**, KHÔNG predict cát/hung tĩnh.

❌ TRÁNH: "anh sẽ thành công/thất bại", "ngày tốt/xấu"
✅ DÙNG: "khoảnh khắc anh phản chiếu cái gì", "vũ trụ đang nói qua khoảnh khắc này"

## Dữ liệu

**Sinh thần Anh**: {cal_b.get('solar')} (âm {cal_b.get('lunar')}, {cal_b.get('year_can_chi')} giờ {cal_b.get('hour_chi')})
**Hiện tại**: {cal_n.get('solar')} (âm {cal_n.get('lunar')}, {cal_n.get('year_can_chi')} giờ {cal_n.get('hour_chi')})

## 7 vòng quẻ

{chr(10).join(vong_summary)}

## Patterns phát hiện

{patterns_summary}

{f'## Câu hỏi cụ thể của Anh: {req.user_question}' if req.user_question else ''}

## Yêu cầu luận sâu

Viết **phê quẻ tổng** ~1200-1800 chữ theo cấu trúc:

1. **Quan vật khoảnh khắc** (~200 chữ): khoảnh khắc Anh đang đứng, vũ trụ phản chiếu gì qua 7 vòng. Đặc biệt nhấn pattern dominant (nếu có).

2. **Khởi Sinh × Lưu Niên** (~250 chữ): cấu trúc gốc gặp năm này → paradigm gì. Dẫn nguyên văn Lời Kinh + hào động cụ thể.

3. **Lưu Nguyệt + Lưu Nhật** (~250 chữ): paradigm ngắn hạn. Trích dẫn hào.

4. **Vũ trụ + Cộng hưởng Tam Tài** (~250 chữ): giờ này vũ trụ rung gì, Anh phản chiếu qua Cộng hưởng thành quẻ gì.

5. **Tâm pháp cho Anh** (~250 chữ): KHÔNG kê hành động cụ thể. Chỉ ra cảnh giới + phận, dùng 1-2 câu Thầy Tổ.

LƯU Ý CRITICAL:
- Viết tiếng Việt, xưng "Anh"
- Trích nguyên văn từ Lời Kinh / Trình Di / Chu Hy có trong context
- KHÔNG bịa quẻ / hào không có
- KHÔNG dùng tone fortune-telling
"""

    try:
        llm_result = call_llm_luan_sau(prompt)
    except Exception as exc:
        raise HTTPException(503, f"LLM failed: {exc}")

    return {
        "status": "ok",
        "narrative": llm_result["narrative"],
        "provider": llm_result["provider"],
        "model": llm_result.get("model", ""),
        "tokens_used": llm_result.get("tokens_used", 0),
        "patterns_count": len(snapshot.get("patterns", [])),
        "context_summary": {
            "birth": cal_b,
            "now": cal_n,
            "vong_count": 7,
        },
    }


class NhatKyReadbackRequest(BaseModel):
    entry_id: int
    user_question: str | None = None


@app.post("/api/yi-wiki/nhat-ky/llm-doc-lai", dependencies=[Depends(_dep_require_user)])
def yi_wiki_nhat_ky_llm_doc_lai(req: NhatKyReadbackRequest, request: Request) -> dict:
    """V5 — LLM ĐỌC LẠI 1 entry nhật ký với 7 quẻ snapshot. Login required.

    Paradigm: phản chiếu việc thực vs paradigm quẻ. KHÔNG predict.
    Đây là tiền đề Phase 3 pattern mining manual.
    """
    from api.auth import require_user
    require_user(request)
    from engine.yi_wiki.nhat_ky_van import get_entry
    from engine.yi_wiki.luan_sau_kinhdich import call_llm_luan_sau
    user_id = _resolve_user_id(request)
    e = get_entry(req.entry_id)
    if not e:
        raise HTTPException(404, "Entry không tồn tại")
    if e.user_id != user_id:
        raise HTTPException(403, "Entry không thuộc user này")

    snap = e.luu_van_snapshot or {}
    vong_lines = []
    for i in range(1, 8):
        ks = [k for k in snap.keys() if k.startswith(f"vong_{i}_")]
        if not ks:
            continue
        v = snap[ks[0]]
        lg = v.get("luan_giai", {})
        vong_lines.append(
            f"- **{v['paradigm_meta']['ten']}** = #{v['chinh'].get('number','?')} "
            f"{v['chinh'].get('name_vi','?')} hào {v['moving_line']}: "
            f"{lg.get('hao_brief','')[:200]}"
        )

    patterns = snap.get("patterns", [])
    pattern_text = ""
    if patterns:
        pattern_text = "\n\n## Patterns:\n" + "\n".join(
            f"- {p.get('label','')}: {p.get('detail','')[:150]}" for p in patterns[:3]
        )

    prompt = f"""Bạn là **bậc trí giả Mai Hoa Dịch Số** kế thừa Thiệu Khang Tiết.

⚠️ Iron Rule #4: ĐỌC ĐỒNG DẠNG, KHÔNG predict cát/hung.

## Việc thực user ghi vào nhật ký

**Title**: {e.title}
**Thời điểm**: {e.happened_at_iso}
**Importance**: {e.importance}/5
**Tags**: {', '.join(e.tags or [])}

**Nội dung**:
{e.body or '(không có nội dung chi tiết)'}

**Outcome** (đã ghi sau khi việc xong):
{e.outcome or '(chưa có outcome)'}

**Sentiment user gán**: {e.sentiment}

## 7 vòng quẻ tại thời điểm việc xảy ra

{chr(10).join(vong_lines)}
{pattern_text}

{f'## Câu hỏi cụ thể: {req.user_question}' if req.user_question else ''}

## Yêu cầu

Viết **phản chiếu** ngắn (~600-1000 chữ):

1. **Đối chiếu việc thực × 7 quẻ** (~300 chữ): Việc Anh ghi xảy ra trong cấu trúc paradigm gì? Dẫn 1-2 quẻ + hào cụ thể.

2. **Outcome ↔ paradigm** (~250 chữ): Nếu có outcome — outcome có khớp/lệch paradigm quẻ không? KHÔNG nói "đúng/sai" — nói "khớp/lệch + giải thích".

3. **Bài học rút ra cho lần sau** (~200 chữ): trong paradigm này, lần sau gặp việc tương tự nên đọc/quan sát thế nào? KHÔNG kê hành động — chỉ paradigm.

KHÔNG bịa, KHÔNG fortune-telling. Viết tiếng Việt, xưng "Anh".
"""
    try:
        llm_result = call_llm_luan_sau(prompt)
    except Exception as exc:
        raise HTTPException(503, f"LLM failed: {exc}")
    return {
        "status": "ok",
        "narrative": llm_result["narrative"],
        "provider": llm_result["provider"],
        "tokens_used": llm_result.get("tokens_used", 0),
    }


@app.get("/api/yi-wiki/luu-van/vu-tru-now")
def yi_wiki_luu_van_vu_tru_now() -> dict:
    """Quẻ Vũ trụ tại giờ hiện tại — KHÔNG cá nhân hóa.

    Cùng cho mọi người gieo cùng giờ. Đổi mỗi 2 tiếng.
    """
    from engine.yi_wiki.luu_van import cast_que_vu_tru
    now, now_lunar = _now_solar_to_nowinfo(None)
    cast = cast_que_vu_tru(now)
    return {
        "status": "ok",
        "calendars": {
            "solar": f"{now_lunar.solar_year}-{now_lunar.solar_month:02d}-{now_lunar.solar_day:02d} {now_lunar.solar_hour:02d}:{now_lunar.solar_minute:02d}",
            "lunar": f"{now_lunar.lunar_year}/{now_lunar.lunar_month}/{now_lunar.lunar_day}",
            "year_can_chi": now_lunar.year_can_chi,
            "hour_chi": now_lunar.hour_chi,
        },
        "que": {
            "chinh": cast.chinh_quai.name,
            "bien": cast.bien_quai.name,
            "ho": cast.ho_quai.name,
            "moving_line": cast.moving_line,
            "upper_que": cast.chinh_quai.upper_que,
            "lower_que": cast.chinh_quai.lower_que,
        },
        "formula_trace": cast.formula_trace,
        "paradigm_note": (
            "Quẻ Vũ trụ THUẦN — không cá nhân. Mọi người gieo cùng giờ sẽ ra "
            "cùng quẻ. KHÔNG predict cát/hung. Đọc đồng dạng vũ trụ đang ở đâu."
        ),
    }


@app.get("/api/yi-wiki/kinh-dich/que/{slug}")
def yi_wiki_kinhdich_get(slug: str) -> dict:
    """Đọc 1 quẻ Kinh Dịch trực tiếp.

    slug có thể là:
    - Slug (vd: 'kien', 'thai', 'vi-te')
    - Số (vd: '1', '63')

    Returns full body markdown (Lời Kinh + 6 hào + Trình Di + Chu Hy + cross-ref).
    """
    from engine.yi_wiki.luan_sau_kinhdich import get_hexagram
    data = get_hexagram(slug)
    if data is None:
        raise HTTPException(404, f"Không tìm thấy quẻ: {slug}")
    public_data = {k: v for k, v in data.items() if k not in ("file", "routing_keys")}
    return {
        "status": "ok",
        **public_data,
    }


class MaiHoaLuanSauRequest(MaiHoaInterpretRequest):
    user_question: str | None = Field(None, max_length=500)


@app.post("/api/yi-wiki/maihoa/luan-sau-kinhdich")
def yi_wiki_maihoa_luan_sau(req: MaiHoaLuanSauRequest, caller: dict = Depends(require_caller)) -> dict:
    """Nối bài đọc của `/interpret` thành một bài liền mạch theo câu hỏi. Máy viết chỉ nhận đúng những câu trang đã bày ra."""
    from engine.yi_wiki.luan_sau_kinhdich import bo_cau_sai_the, bo_ngoac_cau_la, call_llm_luan_sau, loi_nhac_mai_hoa
    from engine.yi_wiki.mai_hoa_sach import doc_que

    rate_limit_caller(caller, bucket="maihoa_llm", limit=10, window_sec=3600)
    bai = doc_que(_gieo_mai_hoa(req), viec=req.intent, tu_the=req.posture or "", ung=req.ung)
    loi_nhac = loi_nhac_mai_hoa(bai, req.user_question or "")
    try:
        r = call_llm_luan_sau(loi_nhac)
    except Exception as exc:
        raise HTTPException(503, "Máy viết bài đang bận, bạn thử lại sau ít phút.") from exc
    import re as _re

    narrative = bo_cau_sai_the(bo_ngoac_cau_la(r["narrative"], loi_nhac), bai)
    narrative = _re.sub(r"\*\*([^*]+)\*\*", r"\1", narrative).replace("**", "").strip()
    return {"status": "ok", "narrative": narrative}


class CorrelateCastInput(MaiHoaGieo):
    label: str = Field(max_length=120)
    intent: str = "general"


class CorrelateRequest(BaseModel):
    entries: list[CorrelateCastInput] = Field(min_length=1, max_length=12)


@app.post("/api/yi-wiki/correlate")
def yi_wiki_correlate(req: CorrelateRequest) -> dict:
    """Đặt vài quẻ gieo cùng dịp cạnh nhau (engine/yi_wiki/correlate.py)."""
    from engine.yi_wiki.correlate import dat_canh_nhau
    return {"status": "ok", **dat_canh_nhau([(e.label, e.intent, _gieo_mai_hoa(e)) for e in req.entries])}


@app.get("/api/yi-wiki/predictions")
def yi_wiki_list_predictions(limit: int = 20, _chu: dict = Depends(require_owner)) -> dict:
    """Sổ quẻ chung: có câu hỏi và ghi chú riêng nên chỉ chủ trang đọc được."""
    from engine.yi_wiki import get_store
    from engine.yi_wiki.store import _dec
    s = get_store()
    with s._conn() as conn:
        rows = conn.execute(
            "SELECT * FROM predictions ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
    out = []
    for r in rows:
        d = dict(r)
        d["user_context"] = _dec(d["user_context"], {})
        d["interaction_log"] = _dec(d["interaction_log"], [])
        out.append(d)
    return {"status": "ok", "predictions": out}


@app.patch("/api/yi-wiki/predictions/{pred_id}")
def yi_wiki_update_prediction(pred_id: int, patch: dict, _chu: dict = Depends(require_owner)) -> dict:
    """Update tam_note, actual_outcome, learning_notes của 1 prediction."""
    allowed = {"tam_note", "actual_outcome", "learning_notes"}
    set_clauses = []
    params: list = []
    for k, v in patch.items():
        if k in allowed:
            set_clauses.append(f"{k}=?")
            params.append(v)
    if not set_clauses:
        return {"status": "error", "message": "Không có field hợp lệ"}
    params.append(pred_id)
    from engine.yi_wiki import get_store
    s = get_store()
    with s._conn() as conn:
        conn.execute(
            f"UPDATE predictions SET {', '.join(set_clauses)} WHERE pred_id=?",
            tuple(params),
        )
        conn.commit()
    return {"status": "ok"}


@app.get("/api/yi-wiki/lineage")
def yi_wiki_lineage() -> dict:
    """Group authors theo tier để render lineage tree."""
    from engine.yi_wiki import get_store
    from engine.yi_wiki.models import TIER_NAMES
    from engine.yi_wiki.store import clean_public_concept_note
    s = get_store()
    authors = s.list_authors()
    groups: dict[int, list[dict]] = {i: [] for i in range(6)}
    for a in authors:
        groups[a.tier_in_lineage].append({
            "author_id": a.author_id,
            "name_vi": a.name_vi,
            "name_zh": a.name_zh,
            "era": a.era,
            "birth_year": a.birth_year,
            "death_year": a.death_year,
            "worldview_school": clean_public_concept_note(a.worldview_school),
            "bio_summary": clean_public_concept_note(a.bio_summary),
        })
    return {
        "status": "ok",
        "tiers": [
            {"tier": i, "name": TIER_NAMES[i], "authors": groups[i]}
            for i in range(6) if groups[i]
        ],
    }


# ═══════════════════════════════════════════════════════════════════════════
# YI Publishing — Layout-aware book translation workspace
# Paradigm Shift #5 (2026-05-18): Layout-first OCR → MinerU
# ═══════════════════════════════════════════════════════════════════════════

from fastapi import UploadFile, File
from fastapi.responses import FileResponse

# Project root — overrideable via env for tests (YI_PROJECT_ROOT)
PUBLISHING_PROJECT_ROOT = Path(
    os.environ.get("YI_PROJECT_ROOT", str(Path(__file__).resolve().parents[1]))
)

MINERU_OUTPUT_ROOT = PUBLISHING_PROJECT_ROOT / "data" / "yi_publishing_mineru"
TRANSLATIONS_ROOT = PUBLISHING_PROJECT_ROOT / "data" / "yi_publishing" / "translations"
COVERS_ROOT = PUBLISHING_PROJECT_ROOT / "data" / "yi_publishing" / "covers"
RAW_PDFS_ROOT = PUBLISHING_PROJECT_ROOT / "data" / "raw_pdfs"
UPLOAD_TEMP_ROOT = PUBLISHING_PROJECT_ROOT / "tmp_uploads"


@app.get("/api/yi-publishing/books", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_books(request: Request, hide_test: bool = False) -> dict:
    """List all books from books_store, merged with MinerU output detection. Owner-only.

    Returns enhanced fields: cover_url, progress, stage, active_job_id, is_test_fragment.
    Set `hide_test=true` to omit obvious smoke-test slices (e.g. `q3-first5`, `q3-pages6-15`).
    For books found in MinerU output but not in books_store, auto-register
    a stub entry (migration backward-compat).
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store
    from engine.yi_publishing.five_layer_page import dich_lai_stats
    from engine.yi_publishing.jobs import get_default_store as get_jobs_store
    from engine.yi_publishing.semantic_reflow import is_test_fragment_book

    store = get_store()
    jobs_store = get_jobs_store()

    # Auto-register MinerU-detected books not yet in store (migration)
    if MINERU_OUTPUT_ROOT.exists():
        for book_dir in MINERU_OUTPUT_ROOT.iterdir():
            if not book_dir.is_dir():
                continue
            v2_files = list(book_dir.rglob("*_content_list_v2.json"))
            if not v2_files:
                continue
            book_id = book_dir.name
            if not store.get_book(book_id):
                try:
                    store.add_book(
                        book_id=book_id,
                        title_vi=book_id,  # placeholder, anh sửa sau
                        language="zh",
                        notes="Auto-registered from MinerU output (migration)",
                    )
                    store.recompute_progress(book_id)
                except Exception as e:
                    logger.warning("Auto-register %s failed: %s", book_id, type(e).__name__)

    books = []
    for b in store.load_books():
        is_test = is_test_fragment_book(b["book_id"])
        if hide_test and is_test:
            continue
        # Build cover URL if cover exists
        cover_url = None
        cp = b.get("cover_path")
        if cp and (Path(cp).is_absolute() and Path(cp).exists()):
            cover_url = f"/api/yi-publishing/books/{b['book_id']}/cover"
        elif cp:
            full = PUBLISHING_PROJECT_ROOT / cp
            if full.exists():
                cover_url = f"/api/yi-publishing/books/{b['book_id']}/cover"

        # Find active job
        active_jobs = jobs_store.list_jobs(active=True, book_id=b["book_id"])
        active_job = active_jobs[0] if active_jobs else None
        has_dich_lai, dich_lai_pages_count = dich_lai_stats(b["book_id"])

        books.append({
            **b,
            "is_test_fragment": is_test,
            "has_dich_lai": has_dich_lai,
            "dich_lai_pages_count": dich_lai_pages_count,
            "cover_url": cover_url,
            "active_job_id": active_job["job_id"] if active_job else None,
            "active_job_progress": active_job["progress"] if active_job else None,
        })

    return {"status": "ok", "books": books}


def _safe_path_segment(value: str) -> bool:
    """Validate a single URL/path segment (no separators, null bytes, dot segments, control, glob, or drive chars)."""
    if not value or value in (".", ".."):
        return False
    return not any(ch in value for ch in ("\x00", "/", "\\", "\r", "\n", ":", "*", "?", "[", "]"))


def _safe_child_path(base: Path, *parts: str) -> Optional[Path]:
    """Resolve child path strictly inside base directory; return None on traversal or symlink escape."""
    if not parts or any(not _safe_path_segment(p) for p in parts):
        return None
    try:
        base_resolved = base.resolve()
        candidate = (base_resolved / Path(*parts)).resolve()
        candidate.relative_to(base_resolved)
    except (OSError, ValueError):
        return None
    if candidate == base_resolved:
        return None
    return candidate


def _is_within(path: Path, base: Path) -> Optional[Path]:
    """Resolve path and return it if strictly inside base, else None."""
    try:
        base_resolved = base.resolve()
        resolved = path.resolve()
        resolved.relative_to(base_resolved)
    except (OSError, ValueError):
        return None
    if resolved == base_resolved:
        return None
    return resolved


def _resolve_book_content(book_id: str) -> Optional[dict]:
    """Load MinerU content_list_v2.json for a book."""
    book_dir = _safe_child_path(MINERU_OUTPUT_ROOT, book_id)
    if book_dir is None or not book_dir.is_dir():
        return None
    for v2_file in book_dir.rglob("*_content_list_v2.json"):
        v2_resolved = _is_within(v2_file, book_dir)
        if v2_resolved is not None and v2_resolved.is_file():
            return {
                "v2_path": v2_resolved,
                "book_dir": book_dir,
                "ocr_dir": v2_resolved.parent,
            }
    return None


@app.get("/api/yi-publishing/books/{book_id}/pages", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_pages(book_id: str, request: Request) -> dict:
    """List pages with region count + types for a book. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    info = _resolve_book_content(book_id)
    if not info:
        return {"status": "error", "message": f"Book not found: {book_id}"}
    try:
        data = json.loads(info["v2_path"].read_text())
    except Exception as exc:  # noqa: BLE001
        logger.error("yi_publishing_pages failed for book_id=%s: %s", book_id, type(exc).__name__)
        return {"status": "error", "message": "Failed to load book pages"}
    pages = []
    for page_idx, page in enumerate(data, 1):
        from collections import Counter as _Counter
        types = _Counter(item.get("type", "unknown") for item in page)
        pages.append({
            "page_num": page_idx,
            "region_count": len(page),
            "types": dict(types),
        })
    return {"status": "ok", "book_id": book_id, "pages": pages}


def _find_middle_json(book_id: str) -> Optional[Path]:
    """Find middle.json (has line-level structure)."""
    book_dir = _safe_child_path(MINERU_OUTPUT_ROOT, book_id)
    if book_dir is None or not book_dir.is_dir():
        return None
    for candidate in book_dir.rglob("*_middle.json"):
        resolved = _is_within(candidate, book_dir)
        if resolved is not None and resolved.is_file():
            return resolved
    return None


def _pages_meta_for_book(book_id: str) -> list:
    """Return list of page metadata (just count placeholder for now)."""
    middle_path = _find_middle_json(book_id)
    if not middle_path:
        return []
    try:
        data = json.loads(middle_path.read_text())
        return data.get("pdf_info", [])
    except Exception:
        return []


def _extract_block_text(block: dict) -> str:
    """Extract text from a MinerU block (legacy fallback for non-line types)."""
    lines = block.get("lines", [])
    texts = []
    for line in lines:
        spans = line.get("spans", [])
        line_text = "".join(s.get("content", "") for s in spans)
        if line_text:
            texts.append(line_text)
    return "\n".join(texts)


def _build_lines_for_block(block: dict, region_id: str) -> list[dict]:
    """Convert MinerU block.lines → list of line dicts với stable IDs.

    Each line:
        line_id, bbox, source_text
    """
    out = []
    for idx, line in enumerate(block.get("lines", []), start=1):
        spans = line.get("spans", [])
        text = "".join(s.get("content", "") for s in spans).strip()
        if not text and block.get("type") not in ("image", "table"):
            continue  # skip empty text lines
        out.append({
            "line_id": f"{region_id}-l{idx:03d}",
            "bbox": line.get("bbox", [0, 0, 0, 0]),
            "source_text": text,
        })
    return out


@app.get("/api/yi-publishing/pages/{book_id}/{page_num}", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_page_layout(book_id: str, page_num: int, request: Request) -> dict:
    """Get layout JSON for a specific page (1-indexed). Owner-only.

    Reads MinerU middle.json (line-level structure preserved).
    Merges with stored translations per region/line.
    """
    from api.auth import require_owner
    require_owner(request)
    middle_path = _find_middle_json(book_id)
    if not middle_path:
        return {"status": "error", "message": f"Book middle.json not found: {book_id}"}

    try:
        middle = json.loads(middle_path.read_text())
    except Exception as exc:  # noqa: BLE001
        logger.error("yi_publishing_page_layout failed for book_id=%s: %s", book_id, type(exc).__name__)
        return {"status": "error", "message": "Failed to load page metadata"}

    pdf_info = middle.get("pdf_info", [])
    if page_num < 1 or page_num > len(pdf_info):
        return {"status": "error", "message": f"Page {page_num} out of range (1-{len(pdf_info)})"}

    page = pdf_info[page_num - 1]
    page_size = page.get("page_size", [595, 842])  # [width, height]
    blocks = page.get("para_blocks", page.get("preproc_blocks", []))

    # Some block types (e.g. 'index' / TOC) get their lines dropped during
    # paragraph reconstruction (`lines_deleted: True`). Recover by patching
    # in the lines from the matching preproc_block (same bbox).
    preproc = page.get("preproc_blocks") or []
    for b in blocks:
        if not b.get("lines") and b.get("lines_deleted"):
            # Find preproc block with same bbox
            for pb in preproc:
                if pb.get("bbox") == b.get("bbox") or pb.get("index") == b.get("index"):
                    if pb.get("lines"):
                        b["lines"] = pb["lines"]
                        break

    # Translations dir
    trans_dir = _safe_child_path(TRANSLATIONS_ROOT, book_id, f"p{page_num:04d}")
    if trans_dir is None:
        return {"status": "error", "message": "Invalid book or page identifier"}

    enriched_regions = []
    for idx, block in enumerate(blocks, start=1):
        region_id = f"r{idx:03d}"
        block_type = block.get("type", "unknown")
        bbox = block.get("bbox", [0, 0, 0, 0])

        # Build lines (text-like + index/TOC types)
        lines = []
        if block_type in ("text", "title", "list", "index", "table_caption", "figure_caption"):
            lines = _build_lines_for_block(block, region_id)

        # Image / table — extract original content path
        image_path = None
        if block_type == "image":
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    if span.get("type") == "image":
                        image_path = span.get("image_path")
                        break
                if image_path:
                    break

        # Load translations for this region (per-line)
        translations = {}
        trans_path = trans_dir / f"{region_id}.json"
        if trans_path.exists():
            try:
                trans_data = json.loads(trans_path.read_text())
                # New schema: per-line translations
                translations = trans_data.get("lines", {})
                # Legacy: whole region translation
                if "text_vi" in trans_data:
                    translations["_region"] = {
                        "text_vi": trans_data["text_vi"],
                        "status": trans_data.get("status", "draft"),
                        "version": trans_data.get("version", 1),
                    }
            except Exception:
                pass

        # Attach translation to each line
        for line in lines:
            line["translation"] = translations.get(line["line_id"])

        region_obj = {
            "region_id": region_id,
            "type": block_type,
            "bbox": bbox,
            "lines": lines,
            "image_path": image_path,
            "region_translation": translations.get("_region"),
        }
        enriched_regions.append(region_obj)

    from engine.yi_publishing.five_layer_page import build_five_layer_page

    return {
        "status": "ok",
        "book_id": book_id,
        "page_num": page_num,
        "page_width": page_size[0] if len(page_size) >= 2 else 595,
        "page_height": page_size[1] if len(page_size) >= 2 else 842,
        "regions": enriched_regions,
        "five_layer": build_five_layer_page(book_id, page_num, enriched_regions),
    }


@app.get("/api/yi-publishing/pages/{book_id}/{page_num}/image", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_page_image(book_id: str, page_num: int, request: Request):
    """Return page image (PNG rendered from origin PDF). Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    info = _resolve_book_content(book_id)
    if not info:
        return {"status": "error", "message": "Book not found"}
    if page_num < 1:
        return {"status": "error", "message": "Page out of range"}

    # Cache: render PNG once on demand
    cache_dir = _safe_child_path(info["ocr_dir"], "page_images")
    if cache_dir is None or _is_within(cache_dir, info["book_dir"]) is None:
        return {"status": "error", "message": "Invalid cache path"}
    cache_dir.mkdir(exist_ok=True)
    cached_png = _safe_child_path(cache_dir, f"p{page_num:04d}.png")
    if cached_png is None or _is_within(cached_png, info["book_dir"]) is None:
        return {"status": "error", "message": "Invalid page image path"}
    if not cached_png.is_file():
        # Render from origin PDF (containment-checked)
        origin_pdf = None
        for cand in info["ocr_dir"].glob("*_origin.pdf"):
            resolved = _is_within(cand, info["book_dir"])
            if resolved is not None and resolved.is_file():
                origin_pdf = resolved
                break
        if origin_pdf is None:
            return {"status": "error", "message": "Origin PDF not found"}
        tmp_png = cache_dir / f".p{page_num:04d}.tmp.png"
        try:
            import fitz
            doc = fitz.open(str(origin_pdf))
            try:
                if page_num > doc.page_count:
                    return {"status": "error", "message": f"Page {page_num} out of range"}
                page = doc[page_num - 1]
                pix = page.get_pixmap(matrix=fitz.Matrix(150/72, 150/72))
                pix.save(str(tmp_png))
            finally:
                doc.close()
            tmp_png.replace(cached_png)
        except Exception as exc:  # noqa: BLE001
            tmp_png.unlink(missing_ok=True)
            logger.error("yi_publishing_page_image render failed for book_id=%s page=%s: %s", book_id, page_num, type(exc).__name__)
            return {"status": "error", "message": "Failed to render page image"}

    return FileResponse(cached_png, media_type="image/png", headers={"X-Content-Type-Options": "nosniff"})


@app.get("/api/yi-publishing/images/{book_id}/{filename}")
def yi_publishing_extracted_image(book_id: str, filename: str, request: Request):
    """Return extracted image (from MinerU images/ folder). Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    info = _resolve_book_content(book_id)
    if not info:
        return {"status": "error", "message": "Book not found"}
    img_path = _safe_child_path(info["ocr_dir"] / "images", filename)
    if img_path is None or _is_within(img_path, info["book_dir"]) is None or not img_path.is_file():
        return {"status": "error", "message": "Image not found"}
    return FileResponse(img_path, media_type="image/jpeg", headers={"X-Content-Type-Options": "nosniff"})


class TranslationSaveRequest(BaseModel):
    """Save translation for a single region (legacy: whole region)."""
    text_vi: str
    status: str = "draft"  # pending|auto|draft|reviewed|approved
    translator: str = "human"
    notes: list[str] = []


class LineTranslationSaveRequest(BaseModel):
    """Save translation for a single line within a region."""
    text_vi: str
    status: str = "draft"
    translator: str = "human"
    notes: list[str] = []


@app.put("/api/yi-publishing/regions/{book_id}/{page_num}/{region_id}/translation", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_save_translation(
    book_id: str, page_num: int, region_id: str,
    req: TranslationSaveRequest, request: Request,
) -> dict:
    """Save translation for whole region (legacy). Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    if page_num < 1 or not _safe_path_segment(region_id):
        raise HTTPException(status_code=400, detail="Invalid page or region identifier")
    trans_dir = _safe_child_path(TRANSLATIONS_ROOT, book_id, f"p{page_num:04d}")
    if trans_dir is None:
        raise HTTPException(status_code=400, detail="Invalid book or page identifier")
    trans_dir.mkdir(parents=True, exist_ok=True)
    trans_path = _safe_child_path(trans_dir, f"{region_id}.json")
    if trans_path is None:
        raise HTTPException(status_code=400, detail="Invalid region identifier")

    # Load existing (preserve lines if present)
    existing = {}
    if trans_path.exists():
        try:
            existing = json.loads(trans_path.read_text())
        except Exception:
            pass

    version = int(existing.get("version", 0)) + 1
    existing.update({
        "text_vi": req.text_vi,
        "status": req.status,
        "translator": req.translator,
        "notes": req.notes,
        "version": version,
        "updated_at": int(time.time()),
    })
    trans_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2))
    return {"status": "ok", "region_id": region_id, "version": version}


REDRAWN_ROOT = PUBLISHING_PROJECT_ROOT / "data" / "yi_publishing" / "redrawn"


class RedrawRequest(BaseModel):
    """Request redraw for an image region."""
    context_text: str = ""  # surrounding paragraphs for prompt building
    caption: str = ""
    style: str = "traditional Chinese ink painting, clean line art"
    width: int = 768
    height: int = 1024
    seed: int | None = None


@app.post("/api/yi-publishing/regions/{book_id}/{page_num}/{region_id}/redraw", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_redraw_region(
    book_id: str, page_num: int, region_id: str, req: RedrawRequest, request: Request,
) -> dict:
    """Generate AI redraw for an image region via ComfyUI FLUX.1 schnell. Owner-only.

    Output: data/yi_publishing/redrawn/{book}/{page}-{region}-{seq}.png
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.image_redraw import build_redraw_prompt, generate_redraw

    # Build output path with sequence number
    if page_num < 1 or not _safe_path_segment(region_id):
        raise HTTPException(status_code=400, detail="Invalid page or region identifier")
    book_dir = _safe_child_path(REDRAWN_ROOT, book_id)
    if book_dir is None:
        raise HTTPException(status_code=400, detail="Invalid book identifier")
    book_dir.mkdir(parents=True, exist_ok=True)
    prefix = f"p{page_num:04d}-{region_id}"
    existing = list(book_dir.glob(f"{prefix}-*.png"))
    seq = len(existing) + 1
    out_path = _safe_child_path(book_dir, f"{prefix}-v{seq:02d}.png")
    if out_path is None:
        raise HTTPException(status_code=400, detail="Invalid output identifier")

    # Build prompt
    prompt = build_redraw_prompt(
        source_text_context=req.context_text,
        image_caption=req.caption,
        style=req.style,
    )

    try:
        result = generate_redraw(
            prompt,
            output_path=out_path,
            width=req.width,
            height=req.height,
            seed=req.seed,
            timeout=600,
        )
        # Save metadata
        meta_path = _safe_child_path(book_dir, f"{prefix}-v{seq:02d}.json")
        if meta_path is None:
            raise HTTPException(status_code=400, detail="Invalid metadata identifier")
        meta_path.write_text(json.dumps({
            **result,
            "book_id": book_id, "page_num": page_num, "region_id": region_id,
            "request": req.dict(),
            "seq": seq,
        }, ensure_ascii=False, indent=2))
        return {
            "status": "ok",
            "output_file": out_path.name,
            "seq": seq,
            "elapsed_seconds": result["elapsed_seconds"],
            "prompt_used": prompt,
        }
    except Exception as exc:  # noqa: BLE001
        logger.error("yi_publishing_redraw_region failed for book_id=%s page=%s: %s", book_id, page_num, type(exc).__name__)
        return {"status": "error", "message": "Failed to redraw region"}


@app.get("/api/yi-publishing/redrawn/{book_id}/{filename}")
def yi_publishing_redrawn_image(book_id: str, filename: str, request: Request):
    """Serve redrawn PNG. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    img_path = _safe_child_path(REDRAWN_ROOT, book_id, filename)
    if img_path is None or not img_path.is_file():
        return {"status": "error", "message": "Not found"}
    return FileResponse(img_path, media_type="image/png", headers={"X-Content-Type-Options": "nosniff"})


@app.get("/api/yi-publishing/regions/{book_id}/{page_num}/{region_id}/redrawn", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_list_redrawn(book_id: str, page_num: int, region_id: str, request: Request) -> dict:
    """List all redrawn versions for a region. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    if page_num < 1 or not _safe_path_segment(region_id):
        return {"status": "ok", "versions": []}
    book_dir = _safe_child_path(REDRAWN_ROOT, book_id)
    if book_dir is None or not book_dir.is_dir():
        return {"status": "ok", "versions": []}
    prefix = f"p{page_num:04d}-{region_id}"
    versions = []
    for png in sorted(book_dir.glob(f"{prefix}-*.png")):
        if _is_within(png, book_dir) is None:
            continue
        meta_path = _is_within(png.with_suffix(".json"), book_dir)
        meta = {}
        if meta_path is not None and meta_path.is_file():
            try:
                meta = json.loads(meta_path.read_text())
            except Exception:
                pass
        versions.append({
            "filename": png.name,
            "seq": meta.get("seq"),
            "prompt": meta.get("prompt"),
            "elapsed_seconds": meta.get("elapsed_seconds"),
        })
    return {"status": "ok", "versions": versions}


# ═══════════════════════════════════════════════════════════════════════════
# YI Publishing — Wiki term-catch (add concepts while translating)
# ═══════════════════════════════════════════════════════════════════════════

YI_WIKI_DB = str(PUBLISHING_PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3")


@app.get("/api/yi-publishing/wiki/lookup")
def yi_publishing_wiki_lookup(zh: str = "", vi: str = "") -> dict:
    """Quick lookup: search concept by exact Chinese OR Vietnamese.

    Used when user selects text → check if already in wiki.
    """
    import sqlite3
    import unicodedata

    zh_q = unicodedata.normalize("NFC", zh.strip()) if zh else ""
    vi_q = unicodedata.normalize("NFC", vi.strip()) if vi else ""
    con = sqlite3.connect(YI_WIKI_DB)
    cur = con.cursor()
    matches = []
    if zh_q:
        cur.execute("""
            SELECT concept_id, canonical_vi, canonical_zh, aliases, short_note
            FROM concept_index
            WHERE canonical_zh = ? OR canonical_zh LIKE ?
            LIMIT 10
        """, (zh_q, f"%{zh_q}%"))
        matches.extend(cur.fetchall())
    if vi_q and not matches:
        cur.execute("""
            SELECT concept_id, canonical_vi, canonical_zh, aliases, short_note
            FROM concept_index
            WHERE canonical_vi LIKE ?
            LIMIT 10
        """, (f"%{vi_q}%",))
        matches.extend(cur.fetchall())
    con.close()
    from engine.yi_wiki.store import filter_public_concepts

    cleaned_matches = filter_public_concepts(
        [
            {
                "concept_id": m[0],
                "canonical_vi": m[1],
                "canonical_zh": m[2],
                "aliases": m[3],
                "short_note": m[4],
            }
            for m in matches
        ]
    )
    return {
        "status": "ok",
        "query": {"zh": zh, "vi": vi},
        "matches": cleaned_matches,
    }


@app.get("/api/yi-publishing/wiki/all-tuvi")
def yi_publishing_wiki_all_tuvi(response: Response) -> dict:
    """Trả về danh sách thuật ngữ Tử Vi phục vụ tô sáng và tra cứu chú giải nhanh trên trang."""
    import sqlite3
    con = sqlite3.connect(YI_WIKI_DB)
    cur = con.cursor()
    cur.execute("""
        SELECT concept_id, canonical_vi, canonical_zh, aliases, short_note
        FROM concept_index
        WHERE school IN ('tu_vi', 'tu-vi', 'mai_hoa+tu_vi')
        ORDER BY length(canonical_vi) DESC
    """)
    rows = cur.fetchall()
    con.close()
    from engine.yi_wiki.store import filter_public_concepts

    concepts = filter_public_concepts(
        [
            {"id": r[0], "vi": r[1], "zh": r[2], "aliases": r[3], "note": r[4]}
            for r in rows
        ]
    )
    response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"
    return {
        "status": "ok",
        "count": len(concepts),
        "concepts": concepts,
    }


@app.get("/api/yi-publishing/wiki/search")
def yi_publishing_wiki_search(
    response: Response,
    q: str = "",
    limit: int = Query(default=20, ge=1, le=200),
) -> dict:
    """Full-text search wiki concepts (autocomplete)."""
    import sqlite3
    import unicodedata

    response.headers["Cache-Control"] = "public, max-age=300, stale-while-revalidate=600"
    q_norm = unicodedata.normalize("NFC", q.strip()) if q else ""
    if not q_norm:
        return {"status": "ok", "matches": []}
    con = sqlite3.connect(YI_WIKI_DB)
    cur = con.cursor()
    like = f"%{q_norm}%"
    cur.execute("""
        SELECT concept_id, canonical_vi, canonical_zh, aliases, short_note, category, school
        FROM concept_index
        WHERE canonical_vi LIKE ? OR canonical_zh LIKE ? OR aliases LIKE ?
        ORDER BY
            CASE WHEN canonical_vi = ? THEN 1
                 WHEN canonical_zh = ? THEN 2
                 WHEN canonical_vi LIKE ? THEN 3
                 ELSE 9 END,
            length(canonical_vi)
        LIMIT ?
    """, (like, like, like, q_norm, q_norm, f"{q_norm}%", limit))
    rows = cur.fetchall()
    con.close()
    from engine.yi_wiki.store import filter_public_concepts

    cleaned_matches = filter_public_concepts(
        [
            {
                "concept_id": r[0],
                "canonical_vi": r[1],
                "canonical_zh": r[2],
                "aliases": r[3],
                "short_note": r[4],
                "category": r[5],
                "school": r[6],
            }
            for r in rows
        ]
    )
    return {
        "status": "ok",
        "matches": cleaned_matches,
    }


class WikiAddConceptRequest(BaseModel):
    """Add a new concept while translating (term-catch)."""
    canonical_zh: str
    canonical_vi: str
    short_note: str = ""
    aliases: str = ""  # comma-separated
    # Where it was caught
    book_id: Optional[str] = None
    page_num: Optional[int] = None


@app.post("/api/yi-publishing/wiki/concepts", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_wiki_add(req: WikiAddConceptRequest, request: Request) -> dict:
    """Add new concept caught during translation. Owner-only.

    If canonical_zh already exists, returns existing (no duplicate).
    """
    from api.auth import require_owner
    require_owner(request)
    import sqlite3
    con = sqlite3.connect(YI_WIKI_DB)
    cur = con.cursor()

    # Check duplicate
    cur.execute(
        "SELECT concept_id, canonical_vi FROM concept_index WHERE canonical_zh = ? LIMIT 1",
        (req.canonical_zh,),
    )
    existing = cur.fetchone()
    if existing:
        con.close()
        return {
            "status": "ok",
            "action": "exists",
            "concept_id": existing[0],
            "canonical_vi": existing[1],
            "message": f"Concept đã có (id={existing[0]}, {existing[1]})",
        }

    # Insert new
    first_seen_corpus = req.book_id or "yi_publishing_workspace"
    cur.execute("""
        INSERT INTO concept_index
            (canonical_vi, canonical_zh, aliases, short_note,
             first_seen_corpus, first_seen_page, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        req.canonical_vi,
        req.canonical_zh,
        req.aliases,
        req.short_note,
        first_seen_corpus,
        req.page_num or 0,
        int(time.time()),
    ))
    new_id = cur.lastrowid
    con.commit()
    con.close()
    return {
        "status": "ok",
        "action": "created",
        "concept_id": new_id,
        "canonical_vi": req.canonical_vi,
        "canonical_zh": req.canonical_zh,
    }


class AutoTranslatePageRequest(BaseModel):
    """Auto-translate all untranslated lines on a page."""
    overwrite: bool = False  # if True, re-translate even existing translations
    model: Optional[str] = None  # specific model, else free fallback
    allow_paid_fallback: bool = False  # if True, escalate to DeepSeek native when free chain fails
    luangiai_mode: bool = False  # if True, produce 2-layer translation (hanviet + luangiai)


@app.post("/api/yi-publishing/pages/{book_id}/{page_num}/auto-translate", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_auto_translate_page(
    book_id: str, page_num: int, req: AutoTranslatePageRequest, request: Request,
) -> dict:
    """Auto-translate all text lines on a page in ONE API call. Owner-only.

    Uses page-level batching to avoid OpenRouter rate limits (20 req/min free).
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.translator import translate_page_lines

    layout_resp = yi_publishing_page_layout(book_id, page_num, request)
    if layout_resp.get("status") != "ok":
        return layout_resp

    regions = layout_resp["regions"]
    if page_num < 1:
        return {"status": "error", "message": "Page out of range"}
    trans_dir = _safe_child_path(TRANSLATIONS_ROOT, book_id, f"p{page_num:04d}")
    if trans_dir is None:
        return {"status": "error", "message": "Invalid book or page identifier"}
    trans_dir.mkdir(parents=True, exist_ok=True)

    # Collect ALL lines from text-like regions into one batch
    all_lines_with_region = []  # (region_id, line_dict)
    for region in regions:
        if region["type"] not in ("text", "title", "list", "table", "index"):
            continue
        for line in region.get("lines", []):
            if not line.get("source_text", "").strip():
                continue
            existing = line.get("translation") or {}
            if not req.overwrite and existing:
                # In luangiai_mode, also skip only if luangiai field is present.
                # This lets us "upgrade" single-layer translations to 2-layer
                # WITHOUT re-translating pages that already have 2-layer.
                if req.luangiai_mode:
                    if existing.get("text_vi_luangiai"):
                        continue
                else:
                    continue
            # Tag line with region_type so translator can pick the right prompt
            line_with_type = dict(line)
            line_with_type["region_type"] = region["type"]
            all_lines_with_region.append((region["region_id"], line_with_type))

    if not all_lines_with_region:
        return {
            "status": "ok",
            "book_id": book_id,
            "page_num": page_num,
            "total_lines_attempted": 0,
            "total_lines_translated": 0,
            "message": "No lines to translate (all already translated or overwrite=false)",
        }

    # Build CONTEXT for the translator — sách + chương + trang.
    # DeepSeek dùng context này để giữ thuật ngữ + giọng văn nhất quán.
    book_label = {
        "tuvidauso-zh": "Tử Vi Đẩu Số Toàn Thư (紫微斗数全书) — Trần Đoàn, Phan Hy Doãn bổ tập, Dương Nhất Vũ tham duyệt",
        "q3-first5":    "Mai Hoa Dịch Số (梅花易数) — Thiệu Khang Tiết",
        "q3-pages6-15": "Mai Hoa Dịch Số (梅花易数) — Thiệu Khang Tiết",
    }.get(book_id, book_id)

    # Collect all title-region text on this page (chapter heading + sub heading)
    chapter_titles = []
    for region in regions:
        if region["type"] == "title":
            for line in (region.get("lines") or []):
                t = (line.get("source_text") or "").strip()
                if t and len(t) <= 80 and t not in chapter_titles:
                    chapter_titles.append(t)
    chapter_ctx = " · ".join(chapter_titles[:3]) if chapter_titles else ""

    page_context = (
        f"Sách đang dịch: {book_label}.\n"
        f"Trang {page_num}/{len(_pages_meta_for_book(book_id))}.\n"
        + (f"Chương/mục trang này: {chapter_ctx}\n" if chapter_ctx else "")
        + "Đối tượng đọc: người Việt yêu Đông phương học. Giữ NGUYÊN thuật ngữ Hán-Việt theo glossary."
    )

    # Single batch call
    flat_lines = [line for _, line in all_lines_with_region]
    try:
        result = translate_page_lines(
            flat_lines,
            context=page_context,
            model=req.model,
            allow_paid_fallback=req.allow_paid_fallback,
            two_layer=req.luangiai_mode,
        )
    except Exception as e:  # noqa: BLE001
        logger.error("yi_publishing_auto_translate failed for book_id=%s page=%s: %s", book_id, page_num, type(e).__name__)
        err_low = str(e).lower()
        is_rate_limit = any(k in err_low for k in ("429", "rate limit", "rate_limit", "too many requests"))
        return {
            "status": "error",
            "book_id": book_id,
            "page_num": page_num,
            "rate_limited": is_rate_limit,
            "message": "Translation rate limited (429)" if is_rate_limit else "Translation failed",
        }

    translations_by_id = result["translations_by_line_id"]

    # Group translations by region_id and save
    by_region = {}
    for region_id, line in all_lines_with_region:
        line_id = line["line_id"]
        if line_id in translations_by_id:
            by_region.setdefault(region_id, {})[line_id] = translations_by_id[line_id]

    total_translated = 0
    region_stats = []
    for region_id, lines_map in by_region.items():
        trans_path = trans_dir / f"{region_id}.json"
        existing = {}
        if trans_path.exists():
            try:
                existing = json.loads(trans_path.read_text())
            except Exception:
                pass
        if "lines" not in existing or not isinstance(existing.get("lines"), dict):
            existing["lines"] = {}

        for line_id, vi_val in lines_map.items():
            line_data = existing["lines"].get(line_id, {})
            version = int(line_data.get("version", 0)) + 1
            # 2-layer: vi_val is {"hanviet": ..., "luangiai": ...}
            # Single-layer: vi_val is a string.
            if isinstance(vi_val, dict):
                text_vi = vi_val.get("hanviet", "") or ""
                text_vi_luangiai = vi_val.get("luangiai", "") or ""
            else:
                text_vi = vi_val
                text_vi_luangiai = line_data.get("text_vi_luangiai", "")  # preserve old
            entry = {
                "text_vi": text_vi,
                "status": "auto",
                "translator": result["stats"]["model_used"],
                "version": version,
                "updated_at": int(time.time()),
            }
            if text_vi_luangiai:
                entry["text_vi_luangiai"] = text_vi_luangiai
            existing["lines"][line_id] = entry
            total_translated += 1

        trans_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2))
        region_stats.append({
            "region_id": region_id,
            "lines_translated": len(lines_map),
        })

    # Quality check — extract just the hanviet text for QC (luangiai is freeform)
    def _qc_text(v):
        if isinstance(v, dict):
            return v.get("hanviet", "") or ""
        return v or ""

    from engine.yi_publishing.translator import check_page_quality
    qc_lines = []
    for region_id, line in all_lines_with_region:
        line_id = line["line_id"]
        qc_lines.append({
            "line_id": line_id,
            "source_text": line.get("source_text", ""),
            "text_vi": _qc_text(translations_by_id.get(line_id, "")),
        })
    quality = check_page_quality(qc_lines)

    # Line-count mismatch warning
    expected = len(all_lines_with_region)
    returned = len([v for v in translations_by_id.values() if _qc_text(v)])
    if returned != expected:
        quality.setdefault("issues", []).insert(0, {
            "line_id": None,
            "source_preview": "(page-level)",
            "target_preview": "",
            "warnings": [{
                "level": "error",
                "code": "line_count_mismatch",
                "msg": f"Mong đợi {expected} dòng, model trả {returned}",
            }],
        })
        quality["error_count"] = quality.get("error_count", 0) + 1

    return {
        "status": "ok",
        "book_id": book_id,
        "page_num": page_num,
        "total_lines_attempted": len(all_lines_with_region),
        "total_lines_translated": total_translated,
        "model_used": result["stats"]["model_used"],
        "provider": result["stats"].get("provider"),
        "cost_usd": result["stats"].get("cost_usd", 0),
        "tokens": result["stats"].get("tokens"),
        "elapsed_seconds": result["stats"]["elapsed_seconds"],
        "regions": region_stats,
        "quality": quality,
    }


@app.get("/api/yi-publishing/translator/status")
def yi_publishing_translator_status(request: Request) -> dict:
    """Report which providers are configured for the translator. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.translator import has_paid_fallback, PAID_TRANSLATION_MODELS, FREE_TRANSLATION_MODELS
    return {
        "status": "ok",
        "free_chain": FREE_TRANSLATION_MODELS,
        "paid_chain": PAID_TRANSLATION_MODELS,
        "paid_fallback_available": has_paid_fallback(),
    }


class AutoBatchRequest(BaseModel):
    """Auto-translate a RANGE of pages with quality checks."""
    start_page: int
    end_page: int
    overwrite: bool = False
    model: Optional[str] = None
    delay_seconds: float = 2.0      # delay between pages to ease rate limit
    retry_on_429: int = 2           # retries when rate-limited
    allow_paid_fallback: bool = False  # escalate to DeepSeek paid when free chain fails
    luangiai_mode: bool = False    # 2-layer: produce hanviet + luangiai per line


@app.post("/api/yi-publishing/books/{book_id}/auto-batch", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_auto_batch(book_id: str, req: AutoBatchRequest, request: Request) -> dict:
    """Auto-translate pages [start_page..end_page] sequentially. Owner-only.

    Returns per-page status + warnings + aggregate fit score.
    """
    from api.auth import require_owner
    require_owner(request)
    if req.end_page < req.start_page:
        return {"status": "error", "message": "end_page < start_page"}
    if req.end_page - req.start_page > 50:
        return {"status": "error", "message": "Max 50 pages per batch"}

    page_reports = []
    total_pages = 0
    total_lines = 0
    total_translated = 0
    total_errors = 0
    total_warns = 0
    t0_batch = time.time()

    sub_req = AutoTranslatePageRequest(
        overwrite=req.overwrite,
        model=req.model,
        allow_paid_fallback=req.allow_paid_fallback,
        luangiai_mode=req.luangiai_mode,
    )

    for idx, page_num in enumerate(range(req.start_page, req.end_page + 1)):
        # Sleep between pages (except the very first)
        if idx > 0 and req.delay_seconds > 0:
            time.sleep(req.delay_seconds)

        t0 = time.time()
        result = None
        last_err = None
        for attempt in range(req.retry_on_429 + 1):
            try:
                result = yi_publishing_auto_translate_page(book_id, page_num, sub_req, request)
                msg = result.get("message", "") if result.get("status") == "error" else ""
                if result.get("rate_limited") or "429" in (msg or "") or "rate" in (msg or "").lower():
                    last_err = msg or "Translation rate limited (429)"
                    time.sleep(5 + attempt * 5)  # backoff
                    continue
                break
            except Exception as e:  # noqa: BLE001
                err_low = str(e).lower()
                is_rate_limit = any(k in err_low for k in ("429", "rate limit", "rate_limit", "too many requests"))
                logger.error("yi_publishing_auto_batch failed for book_id=%s page=%s: %s", book_id, page_num, type(e).__name__)
                last_err = "Translation rate limited (429)" if is_rate_limit else "Translation batch failed"
                if attempt < req.retry_on_429 and is_rate_limit:
                    time.sleep(5 + attempt * 5)
                    continue
                result = {"status": "error", "rate_limited": is_rate_limit, "message": last_err}
                break

        if result is None:
            result = {"status": "error", "message": last_err or "unknown error"}

        if result.get("status") == "error":
            page_reports.append({
                "page_num": page_num,
                "status": "error",
                "message": result.get("message", "unknown"),
                "elapsed_seconds": round(time.time() - t0, 2),
            })
            total_errors += 1
            continue

        total_pages += 1
        status = result.get("status", "error")
        qc = result.get("quality", {}) or {}
        attempted = result.get("total_lines_attempted", 0)
        translated = result.get("total_lines_translated", 0)

        # Determine initial verdict
        err_count = qc.get("error_count", 0)
        fit_score = qc.get("fit_score", 100.0 if attempted == 0 else None)

        # SMART RETRY: if mismatch + allow_paid_fallback → rerun with paid DeepSeek
        retried_paid = False
        if (
            err_count > 0
            and req.allow_paid_fallback
            and attempted > 0
            and result.get("provider") != "deepseek-native"
        ):
            paid_req = AutoTranslatePageRequest(
                overwrite=True,
                model="deepseek-chat",
                allow_paid_fallback=True,
                luangiai_mode=req.luangiai_mode,
            )
            try:
                paid_result = yi_publishing_auto_translate_page(book_id, page_num, paid_req, request)
                if paid_result.get("status") == "ok":
                    paid_qc = paid_result.get("quality", {}) or {}
                    paid_err = paid_qc.get("error_count", 0)
                    paid_fit = paid_qc.get("fit_score", 0)
                    # Accept paid only if it improves quality
                    if paid_err <= err_count:
                        result = paid_result
                        qc = paid_qc
                        attempted = result.get("total_lines_attempted", 0)
                        translated = result.get("total_lines_translated", 0)
                        err_count = paid_err
                        fit_score = paid_fit
                        retried_paid = True
            except Exception as _:
                pass

        total_lines += attempted
        total_translated += translated
        total_errors += err_count
        total_warns += qc.get("warn_count", 0)

        if attempted == 0:
            verdict = "skip"
        elif err_count == 0 and qc.get("warn_count", 0) == 0:
            verdict = "fit"
        elif err_count == 0:
            verdict = "review"
        else:
            verdict = "mismatch"

        page_reports.append({
            "page_num": page_num,
            "status": status,
            "verdict": verdict,
            "lines_attempted": attempted,
            "lines_translated": translated,
            "fit_score": fit_score,
            "error_count": err_count,
            "warn_count": qc.get("warn_count", 0),
            "issues": qc.get("issues", [])[:5],
            "model_used": result.get("model_used"),
            "provider": result.get("provider"),
            "retried_paid": retried_paid,
            "cost_usd": result.get("cost_usd", 0),
            "tokens": result.get("tokens"),
            "elapsed_seconds": round(time.time() - t0, 2),
            "message": result.get("message"),
        })

    batch_elapsed = time.time() - t0_batch
    avg_fit = round(
        sum(p.get("fit_score") or 100 for p in page_reports if p["status"] == "ok")
        / max(total_pages, 1),
        1,
    )
    total_cost = round(sum(p.get("cost_usd", 0) or 0 for p in page_reports), 6)
    paid_pages = sum(1 for p in page_reports if (p.get("provider") == "deepseek-native"))

    return {
        "status": "ok",
        "book_id": book_id,
        "start_page": req.start_page,
        "end_page": req.end_page,
        "summary": {
            "pages_processed": total_pages,
            "total_lines_attempted": total_lines,
            "total_lines_translated": total_translated,
            "total_errors": total_errors,
            "total_warnings": total_warns,
            "avg_fit_score": avg_fit,
            "batch_elapsed_seconds": round(batch_elapsed, 1),
            "total_cost_usd": total_cost,
            "paid_pages_count": paid_pages,
        },
        "pages": page_reports,
    }


@app.put("/api/yi-publishing/regions/{book_id}/{page_num}/{region_id}/lines/{line_id}/translation", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_save_line_translation(
    book_id: str, page_num: int, region_id: str, line_id: str,
    req: LineTranslationSaveRequest, request: Request,
) -> dict:
    """Save translation for a single line within a region. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    if page_num < 1 or not _safe_path_segment(region_id):
        raise HTTPException(status_code=400, detail="Invalid page or region identifier")
    trans_dir = _safe_child_path(TRANSLATIONS_ROOT, book_id, f"p{page_num:04d}")
    if trans_dir is None:
        raise HTTPException(status_code=400, detail="Invalid book or page identifier")
    trans_dir.mkdir(parents=True, exist_ok=True)
    trans_path = _safe_child_path(trans_dir, f"{region_id}.json")
    if trans_path is None:
        raise HTTPException(status_code=400, detail="Invalid region identifier")

    # Load existing
    existing = {}
    if trans_path.exists():
        try:
            existing = json.loads(trans_path.read_text())
        except Exception:
            pass

    # Ensure lines dict exists
    if "lines" not in existing or not isinstance(existing.get("lines"), dict):
        existing["lines"] = {}

    line_data = existing["lines"].get(line_id, {})
    line_version = int(line_data.get("version", 0)) + 1

    existing["lines"][line_id] = {
        "text_vi": req.text_vi,
        "status": req.status,
        "translator": req.translator,
        "notes": req.notes,
        "version": line_version,
        "updated_at": int(time.time()),
    }
    trans_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2))
    return {"status": "ok", "region_id": region_id, "line_id": line_id, "version": line_version}


@app.get("/api/yi-publishing/phu/phu-thai-vi")
def yi_publishing_phu_thai_vi(response: Response) -> dict:
    """Return Phú Thái Vi 3-layer (hanviet + luangiai + giaithichdande).
    
    Source: Q4 Tử Vi Đẩu Số Toàn Thư, Trần Đoàn (p16-17).
    Layer 3 is plain Vietnamese explanation (no jargon) for first-time readers.
    """
    layer3_path = PUBLISHING_PROJECT_ROOT / "data" / "yi_publishing" / "translations" / "tuvidauso-zh" / "_phu_thai_vi_layer3.json"
    if not layer3_path.exists():
        response.headers["Cache-Control"] = "no-store"
        return {"status": "error", "message": "Layer 3 not generated yet"}
    try:
        data = json.loads(layer3_path.read_text())
        if not isinstance(data, dict):
            raise ValueError("Layer 3 JSON must be an object")
        payload = {
            "status": "ok",
            "source": data.get("source"),
            "model": data.get("model"),
            "passages": data.get("passages", []),
            "count": len(data.get("passages", [])),
        }
        response.headers["Cache-Control"] = "public, max-age=3600, stale-while-revalidate=86400"
        return payload
    except Exception as exc:  # noqa: BLE001
        logger.error("yi_publishing_phu_thai_vi failed: %s", type(exc).__name__)
        response.headers["Cache-Control"] = "no-store"
        return {"status": "error", "message": "Failed to load passage data"}


# ─── Serve built Vue webapp (production: SPA fallback) ─────────────────
# In prod, the Vue dist is built into client/webapp/dist and served by
# this FastAPI app. /api/* and /figures/* keep their existing handlers.
from fastapi.responses import FileResponse as _FileResponse


# ═══════════════════════════════════════════════════════════════════════════
# YI Publishing — Library Gallery v2.0 (book CRUD + OCR job queue)
# Spec: docs/superpowers/specs/2026-05-22-dich-sach-ui-v2-design.md
# ═══════════════════════════════════════════════════════════════════════════

class FinalizeBookRequest(BaseModel):
    """Step 3 of upload wizard: confirm metadata + finalize book."""
    temp_id: str
    book_id: str
    title_vi: str
    hanzi_title: str = ""
    author: str = ""
    year: Optional[int] = None
    language: str = "zh"
    school: str = ""
    notes: str = ""


class UpdateBookRequest(BaseModel):
    """PATCH /books/{id} — partial update."""
    title_vi: Optional[str] = None
    hanzi_title: Optional[str] = None
    author: Optional[str] = None
    year: Optional[int] = None
    language: Optional[str] = None
    school: Optional[str] = None
    notes: Optional[str] = None


class SubmitOcrRequest(BaseModel):
    """POST /books/{id}/jobs/ocr — trigger OCR (single or swarm mode)."""
    start_page: int = 1
    end_page: int
    backend: str = "pipeline"   # "pipeline" or "vlm"
    language: str = "ch"        # "ch" or "en"
    workers: int = 1            # 1 = sequential, >1 = parallel swarm (capped at 4)
    formula_enable: bool = True  # False for Hán cổ multi-col (avoid false LaTeX)


@app.post("/api/yi-publishing/books/upload", dependencies=[Depends(_dep_require_owner)])
async def yi_publishing_upload_pdf(request: Request, file: UploadFile = File(...)) -> dict:
    """Step 1: save uploaded PDF to temp folder, extract trang-1 cover + metadata. Owner-only.

    Returns temp_id (used in finalize step) + auto-extracted metadata.
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import slugify
    from engine.yi_publishing.cover_extractor import extract_cover, extract_pdf_metadata
    import uuid

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    UPLOAD_TEMP_ROOT.mkdir(parents=True, exist_ok=True)
    temp_id = uuid.uuid4().hex[:12]
    temp_pdf = UPLOAD_TEMP_ROOT / f"{temp_id}.pdf"
    temp_cover = UPLOAD_TEMP_ROOT / f"{temp_id}-cover.jpg"

    # Stream save (avoid loading entire file in memory)
    MAX_SIZE = 200 * 1024 * 1024  # 200 MB
    written = 0
    with open(temp_pdf, "wb") as f:
        while chunk := await file.read(1024 * 1024):
            written += len(chunk)
            if written > MAX_SIZE:
                temp_pdf.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail="File exceeds 200 MB")
            f.write(chunk)

    # Extract metadata + cover
    try:
        meta = extract_pdf_metadata(temp_pdf)
        extract_cover(temp_pdf, temp_cover)
    except Exception as exc:  # noqa: BLE001
        temp_pdf.unlink(missing_ok=True)
        temp_cover.unlink(missing_ok=True)
        logger.error("yi_publishing_upload_book failed to parse PDF: %s", type(exc).__name__)
        raise HTTPException(status_code=422, detail="Cannot parse PDF file")

    # Suggest book_id slug from original filename
    base_name = Path(file.filename).stem
    suggested_book_id = slugify(base_name) or temp_id

    return {
        "status": "ok",
        "temp_id": temp_id,
        "cover_url": f"/api/yi-publishing/uploads/{temp_id}/cover",
        "suggested_metadata": {
            "book_id": suggested_book_id,
            "title_vi": meta.get("title") or base_name,
            "hanzi_title": "",
            "author": meta.get("author") or "",
            "year": meta.get("year"),
            "page_count": meta.get("page_count", 0),
            "language": "zh",
        },
    }


@app.get("/api/yi-publishing/uploads/{temp_id}/cover")
def yi_publishing_upload_cover(temp_id: str, request: Request):
    """Serve temp cover during upload wizard. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    if not _safe_path_segment(temp_id):
        raise HTTPException(status_code=404, detail="Cover not found")
    p = _safe_child_path(UPLOAD_TEMP_ROOT, f"{temp_id}-cover.jpg")
    if p is None or not p.is_file():
        raise HTTPException(status_code=404, detail="Cover not found")
    return FileResponse(p, media_type="image/jpeg", headers={"X-Content-Type-Options": "nosniff"})


@app.post("/api/yi-publishing/books/finalize", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_finalize_book(req: FinalizeBookRequest, request: Request) -> dict:
    """Step 3: move temp PDF + cover to permanent location, add to books_store. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store
    from engine.yi_publishing.cover_extractor import extract_pdf_metadata

    if not _safe_path_segment(req.temp_id) or not _safe_path_segment(req.book_id):
        raise HTTPException(status_code=400, detail="Invalid upload or book identifier")
    temp_pdf = _safe_child_path(UPLOAD_TEMP_ROOT, f"{req.temp_id}.pdf")
    temp_cover = _safe_child_path(UPLOAD_TEMP_ROOT, f"{req.temp_id}-cover.jpg")
    if temp_pdf is None or temp_cover is None or not temp_pdf.is_file():
        raise HTTPException(status_code=404, detail="Temp upload not found or expired")

    store = get_store()
    if store.book_exists(req.book_id):
        raise HTTPException(status_code=409, detail=f"book_id {req.book_id!r} already exists")

    # Move files to permanent location
    RAW_PDFS_ROOT.mkdir(parents=True, exist_ok=True)
    COVERS_ROOT.mkdir(parents=True, exist_ok=True)
    final_pdf = _safe_child_path(RAW_PDFS_ROOT, f"{req.book_id}.pdf")
    final_cover = _safe_child_path(COVERS_ROOT, f"{req.book_id}.jpg")
    if final_pdf is None or final_cover is None:
        raise HTTPException(status_code=400, detail="Invalid book identifier")
    temp_pdf.replace(final_pdf)
    if temp_cover.is_file():
        temp_cover.replace(final_cover)

    # Extract page_count from final PDF
    try:
        meta = extract_pdf_metadata(final_pdf)
        page_count = meta.get("page_count", 0)
    except Exception:
        page_count = 0

    pub_root = PUBLISHING_PROJECT_ROOT.resolve()
    try:
        book = store.add_book(
            book_id=req.book_id,
            title_vi=req.title_vi,
            hanzi_title=req.hanzi_title,
            author=req.author,
            year=req.year,
            language=req.language,
            school=req.school,
            notes=req.notes,
            pdf_path=str(final_pdf.relative_to(pub_root)),
            cover_path=str(final_cover.relative_to(pub_root)) if final_cover.is_file() else "",
            cover_custom=False,
            page_count=page_count,
        )
    except ValueError:
        logger.warning("yi_publishing_finalize_book rejected invalid book metadata for book_id=%s", req.book_id)
        raise HTTPException(status_code=400, detail="Invalid book metadata")

    return {"status": "ok", "book": book}


@app.get("/api/yi-publishing/books/{book_id}/cover", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_book_cover(book_id: str, request: Request):
    """Serve cover JPEG. Falls back to placeholder if missing. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store

    if not _safe_path_segment(book_id):
        raise HTTPException(status_code=404, detail="Cover not found")
    store = get_store()
    book = store.get_book(book_id)
    if book and book.get("cover_path"):
        cp = Path(book["cover_path"])
        if not cp.is_absolute():
            cp = PUBLISHING_PROJECT_ROOT / cp
        cp_resolved = _is_within(cp, COVERS_ROOT)
        if cp_resolved is not None and cp_resolved.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"} and cp_resolved.is_file():
            return FileResponse(cp_resolved, media_type="image/jpeg", headers={"X-Content-Type-Options": "nosniff"})
    # Default location guess
    default_cover = _safe_child_path(COVERS_ROOT, f"{book_id}.jpg")
    if default_cover is not None and default_cover.is_file():
        return FileResponse(default_cover, media_type="image/jpeg", headers={"X-Content-Type-Options": "nosniff"})
    raise HTTPException(status_code=404, detail="Cover not found")


@app.put("/api/yi-publishing/books/{book_id}/cover", dependencies=[Depends(_dep_require_owner)])
async def yi_publishing_upload_custom_cover(book_id: str, request: Request, file: UploadFile = File(...)) -> dict:
    """Override book cover with user upload (image/* accepted, normalized to JPEG). Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store
    from engine.yi_publishing.cover_extractor import save_uploaded_cover

    store = get_store()
    book = store.get_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    image_bytes = await file.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Image > 10 MB")

    if not _safe_path_segment(book_id):
        raise HTTPException(status_code=400, detail="Invalid book identifier")
    COVERS_ROOT.mkdir(parents=True, exist_ok=True)
    final_cover = _safe_child_path(COVERS_ROOT, f"{book_id}.jpg")
    if final_cover is None:
        raise HTTPException(status_code=400, detail="Invalid book identifier")
    try:
        save_uploaded_cover(image_bytes, final_cover)
    except Exception as exc:  # noqa: BLE001
        logger.error("yi_publishing_upload_custom_cover failed for book_id=%s: %s", book_id, type(exc).__name__)
        raise HTTPException(status_code=422, detail="Cannot process image file")

    updated = store.update_book(
        book_id,
        cover_path=str(final_cover.relative_to(PUBLISHING_PROJECT_ROOT.resolve())),
        cover_custom=True,
    )
    return {"status": "ok", "book": updated}


@app.patch("/api/yi-publishing/books/{book_id}", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_update_book_metadata(book_id: str, req: UpdateBookRequest, request: Request) -> dict:
    """Update book metadata. Only non-null fields are applied. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store

    store = get_store()
    if not store.book_exists(book_id):
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")

    fields = {k: v for k, v in req.model_dump().items() if v is not None}
    if not fields:
        raise HTTPException(status_code=400, detail="No fields to update")

    try:
        updated = store.update_book(book_id, **fields)
    except ValueError:
        logger.warning("yi_publishing_update_book_metadata rejected invalid fields")
        raise HTTPException(status_code=400, detail="Invalid book update fields")
    return {"status": "ok", "book": updated}


@app.delete("/api/yi-publishing/books/{book_id}", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_delete_book(book_id: str, request: Request) -> dict:
    """Soft delete: sets deleted=true. PDF + cover remain on disk. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store

    store = get_store()
    if not store.delete_book(book_id, soft=True):
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    return {"status": "ok", "book_id": book_id, "deleted": True}


@app.post("/api/yi-publishing/books/{book_id}/recompute-progress", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_recompute_progress(book_id: str, request: Request) -> dict:
    """Force progress recompute by scanning MinerU + translations folder. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store

    store = get_store()
    if not store.book_exists(book_id):
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")
    try:
        updated = store.recompute_progress(book_id)
    except Exception as exc:
        logger.error("Lỗi tính lại tiến độ sách book_id=%s: %s", book_id, type(exc).__name__)
        raise HTTPException(status_code=500, detail="Không thể cập nhật tiến độ sách lúc này.")
    return {"status": "ok", "book": updated}


# ─── Smart Onboarding ────────────────────────────────────────────────────────


class SubmitOnboardRequest(BaseModel):
    """POST /books/{id}/onboard — run Smart Onboarding Pipeline."""
    n_sample_pages: int = 3
    skip_thumbnails: bool = False


@app.post("/api/yi-publishing/books/{book_id}/onboard", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_submit_onboard_job(book_id: str, req: SubmitOnboardRequest, request: Request) -> dict:
    """Trigger Smart Onboarding Pipeline (page split → profile → TOC → plan). Owner-only.

    Runs ~3-5 phút (real MinerU spike). Returns job_id for polling.
    Rejects if another job is already active.
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store
    from engine.yi_publishing.jobs import get_default_store

    store = get_store()
    book = store.get_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")

    pdf_rel = book.get("pdf_path") or ""
    if not pdf_rel:
        raise HTTPException(status_code=400, detail="Book has no pdf_path")
    pdf_abs = Path(pdf_rel)
    if not pdf_abs.is_absolute():
        pdf_abs = PUBLISHING_PROJECT_ROOT / pdf_rel
    if not pdf_abs.is_file():
        raise HTTPException(status_code=404, detail="PDF file missing")

    output_dir = _safe_child_path(PUBLISHING_PROJECT_ROOT / "data" / "yi_publishing" / "onboarding", book_id)
    if output_dir is None:
        raise HTTPException(status_code=400, detail="Invalid book identifier")

    jobs_store = get_default_store()
    try:
        job = jobs_store.submit_onboard_job(
            book_id=book_id,
            pdf_path=pdf_abs,
            output_dir=output_dir,
            n_sample_pages=req.n_sample_pages,
            skip_thumbnails=req.skip_thumbnails,
        )
    except ValueError:
        logger.warning("yi_publishing_onboard conflict")
        raise HTTPException(status_code=409, detail="Onboarding job conflict")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="PDF file missing")
    return {"status": "ok", "job": job}


@app.get("/api/yi-publishing/books/{book_id}/plan", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_get_plan(book_id: str, request: Request) -> dict:
    """Get onboarding plan artifacts (profile + TOC + OCR config) for a book. Owner-only.

    Returns 404 if book hasn't been onboarded yet.
    """
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store

    store = get_store()
    if not store.book_exists(book_id):
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")

    onboard_dir = PUBLISHING_PROJECT_ROOT / "data" / "yi_publishing" / "onboarding" / book_id
    if not onboard_dir.exists():
        raise HTTPException(
            status_code=404,
            detail="Book not onboarded yet — run POST /onboard first",
        )

    result: dict = {"status": "ok", "book_id": book_id}

    # Plan summary
    plan_summary_path = onboard_dir / "_PLAN-SUMMARY.json"
    if plan_summary_path.exists():
        result["plan_summary"] = json.loads(plan_summary_path.read_text(encoding="utf-8"))

    # Profile
    profile_path = onboard_dir / "book_profile.json"
    if profile_path.exists():
        result["profile"] = json.loads(profile_path.read_text(encoding="utf-8"))

    # OCR config (the one Anh-duyệt-able)
    ocr_cfg_path = onboard_dir / "_OCR-CONFIG.json"
    if ocr_cfg_path.exists():
        result["ocr_config"] = json.loads(ocr_cfg_path.read_text(encoding="utf-8"))

    # TOC markdown (human-readable)
    toc_path = onboard_dir / "_TOC.md"
    if toc_path.exists():
        result["toc_markdown"] = toc_path.read_text(encoding="utf-8")

    # Reading + translation plans
    reading_path = onboard_dir / "_READING-PLAN.md"
    if reading_path.exists():
        result["reading_plan_markdown"] = reading_path.read_text(encoding="utf-8")

    translation_path = onboard_dir / "_TRANSLATION-PLAN.md"
    if translation_path.exists():
        result["translation_plan_markdown"] = translation_path.read_text(encoding="utf-8")

    return result


# ─── Jobs (OCR queue) ────────────────────────────────────────────────────────


@app.post("/api/yi-publishing/books/{book_id}/jobs/ocr", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_submit_ocr_job(book_id: str, req: SubmitOcrRequest, request: Request) -> dict:
    """Trigger MinerU OCR job. Rejects if another OCR job is already active. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.books_store import get_store
    from engine.yi_publishing.jobs import get_default_store

    store = get_store()
    book = store.get_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail=f"Book {book_id} not found")

    pdf_rel = book.get("pdf_path") or ""
    if not pdf_rel:
        raise HTTPException(status_code=400, detail="Book has no pdf_path; please re-upload")
    pdf_abs = Path(pdf_rel)
    if not pdf_abs.is_absolute():
        pdf_abs = PUBLISHING_PROJECT_ROOT / pdf_rel
    if not pdf_abs.is_file():
        raise HTTPException(status_code=404, detail="PDF file missing")

    jobs_store = get_default_store()
    try:
        job = jobs_store.submit_ocr_job(
            book_id=book_id,
            pdf_path=pdf_abs,
            start_page=req.start_page,
            end_page=req.end_page,
            backend=req.backend,
            language=req.language,
            workers=req.workers,
            formula_enable=req.formula_enable,
        )
    except ValueError:
        logger.warning("yi_publishing_submit_ocr conflict")
        raise HTTPException(status_code=409, detail="OCR job conflict")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="PDF file missing")
    return {"status": "ok", "job": job}


@app.get("/api/yi-publishing/jobs", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_list_jobs(
    request: Request,
    active: bool = False,
    book_id: Optional[str] = None,
    limit: int = 50,
) -> dict:
    """List jobs (newest first). Optional filters. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.jobs import get_default_store

    jobs_store = get_default_store()
    jobs = jobs_store.list_jobs(active=active, book_id=book_id, limit=limit)
    return {"status": "ok", "jobs": jobs, "count": len(jobs)}


@app.get("/api/yi-publishing/jobs/{job_id}")
def yi_publishing_get_job(job_id: str, request: Request) -> dict:
    """Single job status. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.jobs import get_default_store

    jobs_store = get_default_store()
    job = jobs_store.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    return {"status": "ok", "job": job}


@app.delete("/api/yi-publishing/jobs/{job_id}", dependencies=[Depends(_dep_require_owner)])
def yi_publishing_cancel_job(job_id: str, request: Request) -> dict:
    """Cancel job. Cooperative — current chunk finishes first. Owner-only."""
    from api.auth import require_owner
    require_owner(request)
    from engine.yi_publishing.jobs import get_default_store

    jobs_store = get_default_store()
    if not jobs_store.cancel_job(job_id):
        raise HTTPException(
            status_code=404,
            detail=f"Job {job_id} not found or not in cancellable state",
        )
    return {"status": "ok", "job_id": job_id, "cancelled": True}




# ─── VIP — Luận giải sâu (DeepSeek Pro) ────────────────────────────────

@app.get("/api/user/my-vip-features")
def yi_user_my_vip(request: Request) -> dict:
    """Get all VIP subscriptions for current user (UI uses to show/hide buttons)."""
    from api.auth import get_current_user
    from engine.subscriptions import list_user_subscriptions, list_features, list_features_public
    user = get_current_user(request)
    is_admin = bool(user and user.get("role") in ("owner", "admin"))
    catalog = list_features() if is_admin else list_features_public()
    if not user:
        return {"status": "ok", "subscriptions": [], "catalog": catalog, "user_role": None}
    subs = list_user_subscriptions(user["user_id"])
    return {
        "status": "ok",
        "subscriptions": subs,
        "catalog": catalog,
        "user_role": user.get("role"),
        "user_id": user.get("user_id"),
    }


# ═════════════════════════════════════════════════════════════════════════════
# 📚 USER PUBLICATIONS — Hồ sơ kết quả per-user
# ═════════════════════════════════════════════════════════════════════════════

@app.get("/api/user/publications")
def yi_user_publications_list(request: Request, person_key: str = "") -> dict:
    """List all publications của current user (optionally filter person)."""
    from api.auth import get_current_user
    from engine.publications import list_publications, user_stats, PUB_TYPES
    user = get_current_user(request)
    if not user:
        raise HTTPException(401, "Login required")
    pubs = list_publications(user["user_id"], person_key=person_key or None)
    stats = user_stats(user["user_id"])
    return {
        "status": "ok",
        "publications": pubs,
        "stats": stats,
        "catalog": [{"pub_type": k, **v} for k, v in PUB_TYPES.items()],
    }


@app.get("/api/user/publications/{pub_id}", dependencies=[Depends(_dep_require_user)])
def yi_user_publication_detail(pub_id: int, request: Request) -> dict:
    """Detail single publication (must be owner)."""
    from api.auth import get_current_user
    from engine.publications import get_publication
    user = get_current_user(request)
    if not user:
        raise HTTPException(401, "Login required")
    pub = get_publication(pub_id)
    if not pub:
        raise HTTPException(404, "Publication not found")
    if pub["user_id"] != user["user_id"] and user.get("role") != "owner":
        raise HTTPException(403, "Permission denied")
    return {"status": "ok", "publication": pub}


@app.get("/api/user/publications/{pub_id}/file/{fmt}", dependencies=[Depends(_dep_require_user)])
def yi_user_publication_file(pub_id: int, fmt: str, request: Request):
    """Download/serve a publication file (pdf/docx/md/json). Auth-gated."""
    from api.auth import get_current_user
    from engine.publications import get_publication, PROJECT_ROOT
    from fastapi.responses import FileResponse
    user = get_current_user(request)
    if not user:
        raise HTTPException(401, "Login required")
    pub = get_publication(pub_id)
    if not pub:
        raise HTTPException(404, "Publication not found")
    if pub["user_id"] != user["user_id"] and user.get("role") != "owner":
        raise HTTPException(403, "Permission denied")
    formats = pub.get("formats", {})
    if fmt not in formats:
        raise HTTPException(404, f"Format '{fmt}' not available. Available: {list(formats.keys())}")
    mime_map = {
        "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "md": "text/markdown; charset=utf-8",
        "json": "application/json",
    }
    if fmt not in mime_map:
        raise HTTPException(400, f"Unsupported format: {fmt}")
    root_resolved = PROJECT_ROOT.resolve()
    file_path = (root_resolved / pub["file_dir"] / formats[fmt]).resolve()
    if not file_path.is_relative_to(root_resolved):
        raise HTTPException(403, "Invalid file path")
    if not file_path.exists():
        raise HTTPException(404, "File missing on disk")
    import re as _re
    safe_title = _re.sub(r"[^A-Za-z0-9._-]+", "_", (pub.get("title") or "publication").replace("—", "-")).strip("._-")[:64] or "publication"
    return FileResponse(
        str(file_path),
        media_type=mime_map[fmt],
        filename=f"{safe_title}.{fmt}",
        headers={"X-Content-Type-Options": "nosniff"},
    )


@app.post("/api/user/publications/{pub_id}/archive", dependencies=[Depends(_dep_require_user)])
def yi_user_publication_archive(pub_id: int, request: Request) -> dict:
    """Archive a publication (soft-delete from listing, files preserved)."""
    from api.auth import get_current_user
    from engine.publications import archive_publication
    user = get_current_user(request)
    if not user:
        raise HTTPException(401, "Login required")
    return archive_publication(pub_id, user["user_id"])


class _ShareCreateRequest(BaseModel):
    publication_id: int
    expires_in_days: Optional[int] = 7        # default 7 ngày
    max_accesses: Optional[int] = None
    note: Optional[str] = None


@app.post("/api/user/publications/share", dependencies=[Depends(_dep_require_user)])
def yi_user_publication_share(req: _ShareCreateRequest, request: Request) -> dict:
    """Tạo share token cho publication."""
    from api.auth import get_current_user
    from engine.publications import create_share_token
    import time as _t
    user = get_current_user(request)
    if not user:
        raise HTTPException(401, "Login required")
    expires_at = None
    if req.expires_in_days:
        expires_at = int(_t.time()) + req.expires_in_days * 86400
    return create_share_token(
        req.publication_id, user["user_id"],
        expires_at=expires_at,
        max_accesses=req.max_accesses,
        note=req.note,
    )


@app.get("/api/user/publications/shares/mine")
def yi_user_my_shares(request: Request) -> dict:
    """List share tokens current user đã tạo."""
    from api.auth import get_current_user
    from engine.publications import list_user_shares
    user = get_current_user(request)
    if not user:
        raise HTTPException(401, "Login required")
    return {"status": "ok", "shares": list_user_shares(user["user_id"])}


@app.delete("/api/user/publications/shares/{share_id}", dependencies=[Depends(_dep_require_user)])
def yi_user_share_revoke(share_id: int, request: Request) -> dict:
    """Revoke a share token."""
    from api.auth import get_current_user
    from engine.publications import revoke_share
    user = get_current_user(request)
    if not user:
        raise HTTPException(401, "Login required")
    return revoke_share(share_id, user["user_id"])


@app.get("/api/share/{token}")
def yi_share_resolve(token: str):
    """Public endpoint — resolve share token → serve file (no auth needed)."""
    from engine.publications import resolve_share_token, PROJECT_ROOT
    from fastapi.responses import FileResponse, JSONResponse
    info = resolve_share_token(token)
    if not info:
        return JSONResponse({"status": "error", "message": "Token không hợp lệ"}, status_code=404)
    if info.get("_expired"):
        return JSONResponse({"status": "error", "message": "Link đã hết hạn"}, status_code=410)
    if info.get("_quota_exceeded"):
        return JSONResponse({"status": "error", "message": "Đã vượt số lượt truy cập"}, status_code=429)
    # Prefer PDF, fallback DOCX
    formats = info.get("formats", {})
    fmt = "pdf" if "pdf" in formats else ("docx" if "docx" in formats else None)
    if not fmt:
        return JSONResponse({"status": "error", "message": "Publication không có file"}, status_code=404)
    root_resolved = PROJECT_ROOT.resolve()
    file_path = (root_resolved / info["file_dir"] / formats[fmt]).resolve()
    if not file_path.is_relative_to(root_resolved):
        return JSONResponse({"status": "error", "message": "Đường dẫn tệp không hợp lệ"}, status_code=403)
    if not file_path.exists():
        return JSONResponse({"status": "error", "message": "File không tồn tại"}, status_code=404)
    mime_map = {"pdf": "application/pdf", "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
    import re as _re
    safe_title = _re.sub(r"[^A-Za-z0-9._-]+", "_", (info.get("title") or "shared").replace("—", "-")).strip("._-")[:64] or "shared"
    return FileResponse(
        str(file_path),
        media_type=mime_map[fmt],
        filename=f"{safe_title}.{fmt}",
        headers={"X-Content-Type-Options": "nosniff"},
    )




# ─── Admin — Subscription management ───────────────────────────────────

@app.get("/api/admin/subscriptions")
def yi_admin_list_subscriptions(request: Request, feature_id: str = "") -> dict:
    """Admin: list all subscriptions (optionally filter by feature)."""
    from api.auth import get_current_user
    from engine.subscriptions import list_all_subscriptions, list_features
    user = get_current_user(request)
    if not user or user.get("role") != "owner":
        raise HTTPException(403, "Owner required")
    subs = list_all_subscriptions(feature_id or None)
    return {"status": "ok", "subscriptions": subs, "catalog": list_features()}


class _GrantSubRequest(BaseModel):
    user_id: int
    feature_id: str
    tier: str = "vip1"
    enabled: bool = True
    expires_at: Optional[int] = None
    remaining_uses: Optional[int] = None
    notes: Optional[str] = None


@app.post("/api/admin/subscriptions/grant", dependencies=[Depends(_dep_require_owner)])
def yi_admin_grant_subscription(req: _GrantSubRequest, request: Request) -> dict:
    """Admin: grant or update a subscription."""
    from api.auth import get_current_user
    from engine.subscriptions import grant_subscription
    user = get_current_user(request)
    if not user or user.get("role") != "owner":
        raise HTTPException(403, "Owner required")
    result = grant_subscription(
        user_id=req.user_id,
        feature_id=req.feature_id,
        tier=req.tier,
        enabled=req.enabled,
        expires_at=req.expires_at,
        remaining_uses=req.remaining_uses,
        granted_by=user["user_id"],
        notes=req.notes,
    )
    return {"status": "ok" if result["ok"] else "error", **result}


@app.post("/api/admin/subscriptions/revoke", dependencies=[Depends(_dep_require_owner)])
def yi_admin_revoke_subscription(req: dict, request: Request) -> dict:
    """Admin: revoke (disable) a subscription."""
    from api.auth import get_current_user
    from engine.subscriptions import revoke_subscription
    user = get_current_user(request)
    if not user or user.get("role") != "owner":
        raise HTTPException(403, "Owner required")
    user_id = req.get("user_id")
    feature_id = req.get("feature_id")
    if not user_id or not feature_id:
        raise HTTPException(400, "user_id + feature_id required")
    result = revoke_subscription(user_id, feature_id)
    return {"status": "ok", **result}


@app.get("/api/admin/users-list-for-vip", dependencies=[Depends(_dep_require_owner)])
def yi_admin_users_list_for_vip(request: Request) -> dict:
    """Admin: list all users (for picking who to grant VIP)."""
    from api.auth import get_current_user, AUTH_DB
    import sqlite3
    user = get_current_user(request)
    if not user or user.get("role") != "owner":
        raise HTTPException(403, "Owner required")
    db = sqlite3.connect(AUTH_DB)
    rows = db.execute("SELECT user_id, email, display_name, role FROM users ORDER BY created_at DESC").fetchall()
    db.close()
    return {"status": "ok", "users": [{"user_id": r[0], "email": r[1], "display_name": r[2], "role": r[3]} for r in rows]}






def _safe_dist_file(dist_root: _Path, full_path: str):
    """File thật NẰM TRONG `dist_root` ứng với `full_path`, hoặc None.

    Chặn path traversal ở SPA fallback (phát hiện 2026-12-04): đường dẫn có `..`
    (kể cả dạng `..%2F` — uvicorn đã giải mã trước khi tới đây) hoặc một đoạn
    tuyệt đối (`//etc/hosts` — pathlib bỏ luôn dist_root khi nối) từng đọc được
    file NGOÀI thư mục web, gồm cả data/ai_keys.json. Luôn resolve rồi kiểm
    `is_relative_to` trước khi trả file.
    """
    if not full_path:
        return None
    try:
        root = dist_root.resolve()
        candidate = (root / full_path).resolve()
    except (OSError, ValueError):   # ValueError: byte NUL trong đường dẫn
        return None
    if candidate.is_relative_to(root) and candidate.is_file():
        return candidate
    return None


class _CachedStatic(StaticFiles):
    """StaticFiles kèm `Cache-Control` để trình duyệt khỏi tải lại tệp tĩnh mỗi lần mở trang.

    Tệp `.json`/`.html` luôn `no-cache` (trình duyệt hỏi lại, nhận 304 nếu chưa đổi) vì
    nội dung đổi mà tên không đổi — vd `cards.json` của bộ bài. (Tệp lẻ ở gốc web đi qua
    `_serve_spa` bên dưới thì KHÔNG có 304: `FileResponse` không xét `If-None-Match`.)
    """

    def __init__(self, *args, cache_control: str, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self._cache_control = cache_control

    def file_response(self, full_path, *args, **kwargs):
        resp = super().file_response(full_path, *args, **kwargs)
        if resp.status_code in (200, 206, 304):
            is_mutable = str(full_path).lower().endswith((".json", ".html"))
            resp.headers["Cache-Control"] = "no-cache" if is_mutable else self._cache_control
        return resp


# `/assets`: Vite đặt mã băm nội dung vào TÊN file → đổi nội dung là đổi tên → giữ 1 năm.
_CACHE_IMMUTABLE = "public, max-age=31536000, immutable"
# Ảnh quẻ / ảnh bài: tên cố định, hiếm khi đổi → giữ 1 ngày.
_CACHE_DAY = "public, max-age=86400"
# Tệp lẻ ở gốc web (PDF, video...): giữ 1 giờ.
_CACHE_HOUR = {"Cache-Control": "public, max-age=3600"}

# `/models`: WASM + mô hình MediaPipe tự host (decisions/0065) — đăng ký MIME `.wasm`/`.task`/`.mjs` trước khi mount.
mimetypes.add_type("application/wasm", ".wasm")
mimetypes.add_type("application/octet-stream", ".task")
mimetypes.add_type("text/javascript", ".mjs")

_DIST_ROOT = _Path(__file__).resolve().parent.parent / "client" / "webapp" / "dist"
if _DIST_ROOT.exists() and (_DIST_ROOT / "index.html").exists():
    _ASSETS_DIR = _DIST_ROOT / "assets"
    if _ASSETS_DIR.exists():
        app.mount(
            "/assets",
            _CachedStatic(directory=str(_ASSETS_DIR), cache_control=_CACHE_IMMUTABLE),
            name="assets",
        )
    _QUE_IMAGES_DIR = _DIST_ROOT / "que-images"
    if _QUE_IMAGES_DIR.exists():
        app.mount(
            "/que-images",
            _CachedStatic(directory=str(_QUE_IMAGES_DIR), cache_control=_CACHE_DAY),
            name="que-images",
        )
    # Bộ bài (ảnh webp/png + cards.json): trước đây đi qua SPA fallback bên dưới — không có
    # Cache-Control, và ảnh thiếu thì lại nhận về trang chủ HTML thay vì 404.
    _ORACLE_DIR = _DIST_ROOT / "oracle-cards"
    if _ORACLE_DIR.exists():
        app.mount(
            "/oracle-cards",
            _CachedStatic(directory=str(_ORACLE_DIR), cache_control=_CACHE_DAY),
            name="oracle-cards",
        )
    # Mô hình & WASM tự host (decisions/0065): không gọi CDN ngoài, giữ bộ nhớ đệm dài hạn.
    _MODELS_DIR = _DIST_ROOT / "models"
    if _MODELS_DIR.exists():
        app.mount(
            "/models",
            _CachedStatic(directory=str(_MODELS_DIR), cache_control=_CACHE_IMMUTABLE),
            name="webapp-models",
        )

    # index.html PHẢI no-cache: tên file asset đã băm (immutable), nhưng index.html
    # trỏ tới chúng — nếu browser cache index.html cũ thì user kẹt bundle cũ (stale).
    # Bug 2026-06-16: Anh thấy lá số khác thiếu 'đào sâu/soi mình' do index.html cached.
    _NO_CACHE = {"Cache-Control": "no-cache, must-revalidate"}

    @app.api_route("/{full_path:path}", methods=["GET", "HEAD"], include_in_schema=False)
    async def _serve_spa(full_path: str):
        # Don't intercept api/figures/assets/que-images/oracle-cards/models
        if full_path == "models" or full_path.startswith(
            ("api/", "figures/", "assets/", "que-images/", "oracle-cards/", "models/")
        ):
            from fastapi import HTTPException
            raise HTTPException(status_code=404)
        candidate = _safe_dist_file(_DIST_ROOT, full_path)
        if candidate is not None:
            is_mutable = candidate.suffix.lower() in (".html", ".json")
            return _FileResponse(candidate, headers=_NO_CACHE if is_mutable else _CACHE_HOUR)
        # SPA fallback (mọi route ảo) → index.html, KHÔNG cache
        return _FileResponse(_DIST_ROOT / "index.html", headers=_NO_CACHE)
