# -*- coding: utf-8 -*-
"""Router độc lập `/api/nhan-tuong/*` cho Viện Nhân Tướng Thực Chứng.

Nguyên tắc vận hành & bảo mật:
- Thiết kế thành `APIRouter` độc lập để `yi-chronos` gắn vào `api/main.py` chỉ bằng 2 dòng
  (`from api.nhan_tuong_routes import router as nhan_tuong_router` + `app.include_router(nhan_tuong_router)`).
- Mở cho khách (stateless, 0-LLM, không ghi DB, không ghi đĩa, không log dữ liệu ảnh/sinh trắc).
- Mọi endpoint phân tích đều gắn `Cache-Control: no-store`.
- `/phan-tich-anh` tự tách `multipart/form-data` hoàn toàn trong `bytearray` RAM (KHÔNG dùng
  `UploadFile` / `SpooledTemporaryFile` của Starlette vì Starlette tự tràn xuống `/tmp` ở > 1 MB!).
"""
from __future__ import annotations

from functools import lru_cache
import json
import re
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import Response as RawResponse
from pydantic import BaseModel, Field, ValidationError

from api.service_auth import optional_caller, rate_limit_caller
from engine.nhan_tuong.adapters import ADAPTER_REGISTRY_META
from engine.nhan_tuong.cross_ref import ETHICS_AND_LIMITS, build_cross_ref_t0_tnow
from engine.nhan_tuong.demeanor_channel import analyze_demeanor
from engine.nhan_tuong.face_channel import FACS_CATALOG, analyze_face
from engine.nhan_tuong.fingerprint_channel import GALTON_BASELINE_PCT
from engine.nhan_tuong.palm_channel import CHEIRO_HAND_TYPES
from engine.nhan_tuong.privacy import (
    MAX_IMAGE_BYTES,
    PrivacyValidationError,
    audit_ephemeral_biometric_payload,
    zeroize_buffer,
)
from engine.nhan_tuong.schemas import DemeanorInput, FaceInput, NhanTuongRequest, T0ProfileRef
from engine.nhan_tuong.service import phan_tich_nhan_tuong
from engine.nhan_tuong.tiet_khi_khi_sac import get_active_tiet_khi_khi_sac, list_all_tiet_khi_khi_sac

router = APIRouter(prefix="/api/nhan-tuong", tags=["nhan-tuong"])

_REPO_ROOT = Path(__file__).resolve().parents[1]
_PACK_PATH = _REPO_ROOT / "engine" / "yi_wiki" / "packs" / "pack_nhan_tuong_hoc.json"
_DIAMOND_PATH = _REPO_ROOT / "engine" / "yi_wiki" / "packs" / "diamond_tnow_nhan_tuong_hoc.json"
_HIEN_TRUONG_PATH = _REPO_ROOT / "engine" / "yi_wiki" / "packs" / "pack_hien_truong_tnow.json"
_PUBLIC_MONO_FIELDS = ("slug", "title_vi", "title_zh", "source_quote_zh", "summary_vi", "primary_source_url")
_SVG_DIR = _REPO_ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"


def _resolve_svg_dir() -> Path:
    embedded = _REPO_ROOT / "embedded_data" / "nhan_tuong_svg"
    if embedded.is_dir() and any(embedded.glob("*.svg")):
        return embedded
    return _SVG_DIR

_MAX_MULTIPART_BYTES = 3 * MAX_IMAGE_BYTES + 256 * 1024  # 3 ảnh × 5 MB + overhead header/JSON
_MAX_PAYLOAD_JSON_BYTES = 64 * 1024
_BOUNDARY_RE = re.compile(r'boundary=(?:"([^"]+)"|([^;\s]+))', re.IGNORECASE)
_NAME_RE = re.compile(rb'(?:^|[;\s])name="([^"]+)"', re.IGNORECASE)
_ALLOWED_FILE_FIELDS = frozenset({"face_image", "palm_image", "fingerprint_image"})

_SVG_ALLOWLIST: dict[str, str] = {
    "tam-dinh": "tam-dinh-ngu-quan.svg",
    "ban-tay": "long-ban-tay-cheiro.svg",
    "van-tay": "ba-ho-van-tay-galton.svg",
    "thap-hinh-khi-than-tam": "thap-hinh-khi-than-tam.svg",
}


class DoiChieuT0Request(BaseModel):
    t0_profile: T0ProfileRef
    demeanor: DemeanorInput = Field(default_factory=DemeanorInput)
    face: FaceInput = Field(default_factory=FaceInput)


def _han_muc(caller: dict = Depends(optional_caller)) -> None:
    rate_limit_caller(caller, bucket="nhan_tuong", limit=90, window_sec=3600)


def _han_muc_anh(caller: dict = Depends(optional_caller)) -> None:
    rate_limit_caller(caller, bucket="nhan_tuong_anh", limit=30, window_sec=3600)


def _set_no_store(response: Response) -> None:
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["X-Content-Type-Options"] = "nosniff"


def _parse_multipart_ram(raw: bytearray, content_type: str) -> tuple[str, dict[str, bytearray]]:
    """Tách `multipart/form-data` bằng con trỏ `raw.find()` + `memoryview` (0 bản sao segment thừa!)."""
    m = _BOUNDARY_RE.search(content_type or "")
    if not m:
        raise PrivacyValidationError("Thiếu boundary trong header multipart/form-data.")
    boundary_str = m.group(1) or m.group(2)
    try:
        boundary = b"--" + boundary_str.encode("latin-1")
    except UnicodeEncodeError as exc:
        raise PrivacyValidationError("Header boundary không hợp lệ.") from exc

    payload_json = "{}"
    files: dict[str, bytearray] = {}
    b_len = len(boundary)
    n = len(raw)
    pos = raw.find(boundary, 0)
    if pos < 0:
        return payload_json, files

    mv = memoryview(raw)
    try:
        while pos >= 0:
            part_start = pos + b_len
            if part_start + 2 <= n and mv[part_start : part_start + 2].tobytes() == b"--":
                break
            if part_start + 2 <= n and mv[part_start : part_start + 2].tobytes() == b"\r\n":
                part_start += 2
            elif part_start < n and raw[part_start] == 10:
                part_start += 1

            next_pos = raw.find(boundary, part_start)
            if next_pos < 0:
                break
            part_end = next_pos
            if part_end >= 2 and raw[part_end - 2] == 13 and raw[part_end - 1] == 10:
                part_end -= 2
            elif part_end >= 1 and raw[part_end - 1] == 10:
                part_end -= 1

            sep_idx = raw.find(b"\r\n\r\n", part_start, part_end)
            sep_len = 4
            if sep_idx < 0:
                sep_idx = raw.find(b"\n\n", part_start, part_end)
                sep_len = 2
            if sep_idx >= 0:
                header_bytes = bytes(mv[part_start:sep_idx])
                body_start = sep_idx + sep_len
                body_len = part_end - body_start
                nm = _NAME_RE.search(header_bytes)
                if nm:
                    field_name = nm.group(1).decode("utf-8", errors="ignore")
                    if field_name == "payload_json":
                        if body_len > _MAX_PAYLOAD_JSON_BYTES:
                            raise PrivacyValidationError("payload_json vượt giới hạn kích thước cho phép.")
                        payload_json = mv[body_start:part_end].tobytes().decode("utf-8", errors="strict")
                    elif field_name in _ALLOWED_FILE_FIELDS:
                        if body_len > MAX_IMAGE_BYTES:
                            raise PrivacyValidationError(
                                f"Ảnh {field_name} vượt giới hạn {MAX_IMAGE_BYTES // (1024 * 1024)} MB."
                            )
                        if body_len > 0:
                            if field_name in files:
                                zeroize_buffer(files[field_name])
                            files[field_name] = bytearray(mv[body_start:part_end])
            pos = next_pos
    finally:
        mv.release()
    return payload_json, files


@lru_cache(maxsize=4)
def _load_pack_cached(path_str: str, mtime_ns: int) -> dict[str, Any]:
    del mtime_ns  # dùng để tự vô hiệu cache khi tệp đổi trên đĩa
    return json.loads(Path(path_str).read_text(encoding="utf-8"))


@router.get("/meta", dependencies=[Depends(_han_muc)])
def nhan_tuong_meta() -> dict[str, Any]:
    """Trả thông tin khung 4 kênh, cảnh báo đạo đức, khóa Zero-Storage và danh mục SVG."""
    return {
        "module": "vien-nhan-tuong-thuc-chung",
        "hierarchy_order": "Hình < Khí < Thần < Tâm",
        "zero_storage_policy": {
            "disk_persisted": False,
            "db_persisted": False,
            "biometric_vector_persisted": False,
            "max_image_bytes": MAX_IMAGE_BYTES,
            "supported_mimes": ["image/jpeg", "image/png", "image/webp"],
            "default_mode": "svg_no_photo",
            "multipart_parser": "in_memory_bytearray_zero_spill",
        },
        "channels": ["face", "palm", "fingerprint", "demeanor"],
        "svg_guides": list(_SVG_ALLOWLIST.keys()),
        "facs_catalog": FACS_CATALOG,
        "cheiro_hand_types": CHEIRO_HAND_TYPES,
        "galton_1892_baseline_pct": GALTON_BASELINE_PCT,
        "tiet_khi_24": list_all_tiet_khi_khi_sac(),
        "active_tiet_khi": get_active_tiet_khi_khi_sac(),
        "adapters": ADAPTER_REGISTRY_META,
        "ethics_and_limits": list(ETHICS_AND_LIMITS),
    }


@router.get("/svg/{kind}", dependencies=[Depends(_han_muc)])
def nhan_tuong_svg(kind: str) -> RawResponse:
    """Trả sơ đồ giải phẫu SVG chuẩn Giấy Dó / Sơn Mài (allowlist chống path traversal)."""
    fname = _SVG_ALLOWLIST.get(kind)
    if fname is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy sơ đồ giải phẫu yêu cầu.")
    path = _resolve_svg_dir() / fname
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Tệp sơ đồ chưa sẵn sàng trên máy chủ.")
    return RawResponse(
        content=path.read_text(encoding="utf-8"),
        media_type="image/svg+xml; charset=utf-8",
        headers={
            "Cache-Control": "public, max-age=3600",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'",
        },
    )


@router.get("/sach-12-tang", dependencies=[Depends(_han_muc)])
def nhan_tuong_sach_12_tang(
    keyword: str | None = Query(None, max_length=80),
    offset: int = Query(0, ge=0),
    limit: int = Query(12, ge=1, le=40),
    scope: str = Query("core", pattern="^(core|all)$"),
) -> dict[str, Any]:
    """Đọc các chuyên khảo 12 tầng Nhân Tướng (`core` = 19, `all` = đủ 36 chuyên khảo đã lọc trường công khai)."""
    if not _PACK_PATH.is_file():
        raise HTTPException(status_code=404, detail="Chưa tìm thấy gói sách 12 tầng Nhân Tướng.")
    if scope == "all":
        seen_slugs: set[str] = set()
        monos: list[dict[str, Any]] = []
        for path in (_PACK_PATH, _DIAMOND_PATH, _HIEN_TRUONG_PATH):
            if not path.is_file():
                continue
            pack = _load_pack_cached(str(path), path.stat().st_mtime_ns)
            for m in pack.get("monographs") or ():
                if m.get("school") != "nhan_tuong_hoc":
                    continue
                slug = str(m.get("slug") or "")
                if not slug or slug in seen_slugs:
                    continue
                seen_slugs.add(slug)
                projected = {k: m.get(k, "") for k in _PUBLIC_MONO_FIELDS}
                projected["primary_source_url"] = _clean_public_source_url(projected.get("primary_source_url"))
                for text_key in ("title_vi", "summary_vi", "source_quote_zh"):
                    if isinstance(projected.get(text_key), str):
                        if text_key == "source_quote_zh":
                            projected[text_key] = _clean_reader_quote(projected[text_key], max_len=2000)
                        else:
                            projected[text_key] = _clean_reader_vi(projected[text_key])
                monos.append(projected)
        cards: list[dict[str, Any]] = []
        pack_id = "nhan-tuong-36-all"
    else:
        data = _load_pack_cached(str(_PACK_PATH), _PACK_PATH.stat().st_mtime_ns)
        monos = _sanitize_reader_obj(list(data.get("monographs") or ()))
        for m in monos:
            if isinstance(m, dict) and "primary_source_url" in m:
                m["primary_source_url"] = _clean_public_source_url(m.get("primary_source_url"))
        raw_cards = _sanitize_reader_obj(list(data.get("rule_cards") or ()))
        cards = [
            {k: v for k, v in c.items() if k != "replaces_legacy_atom_ids"}
            if isinstance(c, dict) else c
            for c in raw_cards
        ]
        pack_id = data.get("pack_id")

    if keyword and keyword.strip():
        kw = keyword.strip().lower()
        monos = [
            m
            for m in monos
            if kw in json.dumps(
                {
                    "title_vi": m.get("title_vi"),
                    "title_zh": m.get("title_zh"),
                    "summary_vi": m.get("summary_vi"),
                    "source_quote_zh": m.get("source_quote_zh"),
                },
                ensure_ascii=False,
            ).lower()
        ]
        keep_slugs = {m["slug"] for m in monos}
        cards = [c for c in cards if c.get("monograph_slug") in keep_slugs]

    page = monos[offset : offset + limit]
    page_slugs = {m["slug"] for m in page}
    page_cards = [c for c in cards if c.get("monograph_slug") in page_slugs]
    return {
        "pack_id": pack_id,
        "scope": scope,
        "total_monographs": len(monos),
        "total_rule_cards": len(cards),
        "offset": offset,
        "limit": limit,
        "monographs": page,
        "rule_cards": page_cards,
    }


@router.post("/phan-tich", dependencies=[Depends(_han_muc)])
async def nhan_tuong_phan_tich(request: Request, response: Response) -> dict[str, Any]:
    """Phân tích 4 kênh từ dấu hiệu SVG / đặc trưng rời rạc (chặn ảnh base64 & vector sinh trắc)."""
    _set_no_store(response)
    try:
        raw_json = await request.json()
        audit_ephemeral_biometric_payload(raw_json)
        req = NhanTuongRequest(**raw_json)
    except PrivacyValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    except (ValueError, ValidationError, TypeError):
        raise HTTPException(status_code=422, detail="Dữ liệu phân tích chưa đúng lược đồ cho phép.") from None
    try:
        report = phan_tich_nhan_tuong(req)
        return report.model_dump()
    except PrivacyValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None


@router.post("/phan-tich-anh", dependencies=[Depends(_han_muc_anh)])
async def nhan_tuong_phan_tich_anh(request: Request, response: Response) -> dict[str, Any]:
    """Phân tích ảnh RAM tạm (opt-in): tách multipart thuần RAM, hủy byte tức thì (0 tràn `/tmp`)."""
    _set_no_store(response)
    content_type = request.headers.get("content-type", "")
    if "multipart/form-data" not in content_type.lower():
        raise HTTPException(status_code=400, detail="Yêu cầu multipart/form-data khi gửi ảnh bộ nhớ tạm.")

    raw_buf = bytearray()
    files: dict[str, bytearray] = {}
    try:
        cl_header = request.headers.get("content-length")
        if cl_header:
            try:
                if int(cl_header) > _MAX_MULTIPART_BYTES:
                    raise PrivacyValidationError("Tổng dung lượng tải lên vượt giới hạn an toàn.")
            except ValueError:
                pass

        async for chunk in request.stream():
            if len(raw_buf) + len(chunk) > _MAX_MULTIPART_BYTES:
                raise PrivacyValidationError("Tổng dung lượng tải lên vượt giới hạn an toàn.")
            raw_buf.extend(chunk)

        payload_json, files = _parse_multipart_ram(raw_buf, content_type)
        zeroize_buffer(raw_buf)

        try:
            raw_payload = json.loads(payload_json or "{}")
            if not isinstance(raw_payload, dict):
                raise ValueError("payload_json phải là đối tượng JSON.")
            audit_ephemeral_biometric_payload(raw_payload)
            req = NhanTuongRequest(**raw_payload)
        except PrivacyValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from None
        except (json.JSONDecodeError, ValidationError, ValueError, UnicodeDecodeError):
            raise HTTPException(status_code=422, detail="Dữ liệu payload_json chưa đúng lược đồ cho phép.") from None

        report = phan_tich_nhan_tuong(
            req,
            face_image_bytes=files.get("face_image"),
            palm_image_bytes=files.get("palm_image"),
            fingerprint_image_bytes=files.get("fingerprint_image"),
        )
        return report.model_dump()
    except PrivacyValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from None
    finally:
        zeroize_buffer(raw_buf)
        for fb in files.values():
            zeroize_buffer(fb)
        files.clear()


@router.post("/doi-chieu-t0", dependencies=[Depends(_han_muc)])
def nhan_tuong_doi_chieu_t0(req: DoiChieuT0Request, response: Response) -> dict[str, Any]:
    """Đối chiếu nhẹ trục t_0 (Tử Vi / Bát Tự) với trạng thái hiện trường t_now."""
    _set_no_store(response)
    dm_res = analyze_demeanor(req.demeanor)
    face_res = analyze_face(req.face, image=None)
    return {
        "hierarchy_order": "Hình < Khí < Thần < Tâm",
        "cross_ref_t0_tnow": build_cross_ref_t0_tnow(req.t0_profile, dm_res, face_res),
    }


_CURATED_240_BOOKS: tuple[tuple[str, str, str], ...] = (
    ("nhan-tuong-linh-khu-ngu-sac-pd", "dong", "Linh Khu · Ngũ Quan & Khí Sắc"),
    ("nhan-tuong-bang-giam-tam-tuong-tuan-tu", "dong", "Băng Giám · Tâm Tướng · Tuân Tử"),
    ("nhan-tuong-ma-y-toan-bien-thai-thanh", "dong", "Ma Y · Thần Tướng · Thái Thanh"),
    ("nhan-tuong-ngoc-quan-chieu-than-cuc-pd", "dong", "Ngọc Quản Chiếu Thần Cục"),
    ("nhan-tuong-nguyet-ba-dong-trung-ky-pd", "dong", "Nguyệt Ba Đỗng Trung Ký"),
    ("nhan-tuong-nhan-luan-dai-thong-phu-pd", "dong", "Nhân Luân Đại Thống Phú"),
    ("nhan-tuong-than-tuong-thiet-quan-dao-hua-phu", "dong", "Thiết Quan Đao · Hứa Phụ"),
    ("nhan-tuong-nhan-vat-chi-pd", "dong", "Nhân Vật Chí (~240 CN)"),
    ("nhan-tuong-le-ky-nhac-ky-pd", "dong", "Lễ Ký · Nhạc Ký (~TK I TCN)"),
    ("nhan-tuong-van-vuong-quan-nhan-pd", "dong", "Văn Vương Quan Nhân (Đại Đái)"),
    ("nhan-tuong-trang-tu-duc-sung-phu-pd", "dong", "Trang Tử · Đức Sung Phù"),
    ("nhan-tuong-manh-tu-ly-lau-thuong-pd", "dong", "Mạnh Tử · Ly Lâu Thượng"),
    ("nhan-tuong-luan-ngu-thai-ba-pd", "dong", "Luận Ngữ · Thái Bá Đệ Bát"),
    ("nhan-tuong-le-ky-ngoc-tao-pd", "dong", "Lễ Ký · Ngọc Tảo (Cửu Dung)"),
    ("nhan-tuong-quan-tu-noi-nghiep-pd", "dong", "Quản Tử · Nội Nghiệp"),
    ("nhan-tuong-tuan-tu-tu-than-pd", "dong", "Tuân Tử · Tu Thân"),
    ("nhan-tuong-hoai-nam-tu-tinh-than-pd", "dong", "Hoài Nam Tử · Tinh Thần"),
    ("nhan-tuong-le-ky-trung-dung-pd", "dong", "Lễ Ký · Trung Dung"),
    ("nhan-tuong-le-ky-dai-hoc-pd", "dong", "Lễ Ký · Đại Học"),
    ("nhan-tuong-mengzi-duong-khi-pd", "dong", "Mạnh Tử · Dưỡng Khí & Bất Động Tâm"),
    ("nhan-tuong-le-ky-khuc-le-pd", "dong", "Lễ Ký · Khúc Lễ Thượng"),
    ("nhan-tuong-luan-ngu-huong-dang-pd", "dong", "Luận Ngữ · Hương Đảng Đệ Thập"),
    ("nhan-tuong-mengzi-tan-tam-pd", "dong", "Mạnh Tử · Tận Tâm Thượng"),
    ("nhan-tuong-le-ky-thieu-nghi-pd", "dong", "Lễ Ký · Thiếu Nghi"),
    ("nhan-tuong-le-ky-tri-y-pd", "dong", "Lễ Ký · Tri Y"),
    ("nhan-tuong-le-ky-nho-hanh-pd", "dong", "Lễ Ký · Nho Hạnh"),
    ("nhan-tuong-le-ky-hoc-ky-pd", "dong", "Lễ Ký · Học Ký"),
    ("nhan-tuong-luan-ngu-vi-chinh-pd", "dong", "Luận Ngữ · Vi Chính Đệ Nhị"),
    ("nhan-tuong-mengzi-cao-tu-pd", "dong", "Mạnh Tử · Cáo Tử Thượng"),
    ("nhan-tuong-luan-ngu-hoc-nhi-pd", "dong", "Luận Ngữ · Học Nhi Đệ Nhất"),
    ("nhan-tuong-luan-ngu-quy-thi-pd", "dong", "Luận Ngữ · Quý Thị Đệ Thập Lục"),
    ("nhan-tuong-luan-ngu-nhan-uyen-pd", "dong", "Luận Ngữ · Nhan Uyên Đệ Thập Nhị"),
    ("nhan-tuong-luan-ngu-ve-linh-cong-pd", "dong", "Luận Ngữ · Vệ Linh Công Đệ Thập Ngũ"),
    ("nhan-tuong-trang-tu-dat-sinh-pd", "dong", "Trang Tử · Đạt Sinh"),
    ("nhan-tuong-dao-duc-kinh-pd", "dong", "Đạo Đức Kinh · Bản Vương Bật"),
    ("nhan-tuong-hieu-kinh-pd", "dong", "Cổ Văn Hiếu Kinh"),
    ("nhan-tuong-trang-tu-duong-sinh-chu-pd", "dong", "Trang Tử · Dưỡng Sinh Chủ"),
    ("nhan-tuong-tuan-tu-khuyen-hoc-pd", "dong", "Tuân Tử · Khuyến Học"),
    ("nhan-tuong-le-ky-bieu-ky-pd", "dong", "Lễ Ký · Biểu Ký"),
    ("nhan-tuong-luan-ngu-hien-van-pd", "dong", "Luận Ngữ · Hiến Vấn"),
    ("nhan-tuong-luan-ngu-duong-hoa-pd", "dong", "Luận Ngữ · Dương Hóa"),
    ("nhan-tuong-trang-tu-nhan-gian-the-pd", "dong", "Trang Tử · Nhân Gian Thế"),
    ("nhan-tuong-luan-ngu-shuer-pd", "dong", "Luận Ngữ · Thuật Nhi"),
    ("nhan-tuong-luan-ngu-cong-da-trang-pd", "dong", "Luận Ngữ · Công Dã Tràng"),
    ("nhan-tuong-luan-ngu-ly-nhan-pd", "dong", "Luận Ngữ · Lý Nhân"),
    ("nhan-tuong-luan-ngu-bat-dat-pd", "dong", "Luận Ngữ · Bát Dật"),
    ("nhan-tuong-manh-tu-tan-tam-ha-pd", "dong", "Mạnh Tử · Tận Tâm Hạ"),
    ("nhan-tuong-luan-ngu-ung-da-pd", "dong", "Luận Ngữ · Ung Dã"),
    ("nhan-tuong-luan-ngu-tu-han-pd", "dong", "Luận Ngữ · Tử Hãn"),
    ("nhan-tuong-luan-ngu-tu-lo-pd", "dong", "Luận Ngữ · Tử Lộ"),
    ("nhan-tuong-luan-ngu-tu-truong-pd", "dong", "Luận Ngữ · Tử Trương"),
    ("nhan-tuong-luan-ngu-tien-tien-pd", "dong", "Luận Ngữ · Tiên Tiến"),
    ("nhan-tuong-luan-ngu-vi-tu-pd", "dong", "Luận Ngữ · Vi Tử"),
    ("nhan-tuong-luan-ngu-nghieu-viet-pd", "dong", "Luận Ngữ · Nghiêu Viết (20/20)"),
    ("nhan-tuong-manh-tu-ly-lau-ha-pd", "dong", "Mạnh Tử · Ly Lâu Hạ"),
    ("nhan-tuong-manh-tu-cao-tu-ha-pd", "dong", "Mạnh Tử · Cáo Tử Hạ"),
    ("nhan-tuong-trang-tu-tieu-dao-du-pd", "dong", "Trang Tử · Tiêu Dao Du"),
    ("nhan-tuong-manh-tu-cong-ton-suu-ha-pd", "dong", "Mạnh Tử · Công Tôn Sửu Hạ"),
    ("nhan-tuong-trang-tu-te-vat-luan-pd", "dong", "Trang Tử · Tề Vật Luận"),
    ("nhan-tuong-manh-tu-dang-van-cong-thuong-pd", "dong", "Mạnh Tử · Đằng Văn Công Thượng"),
    ("nhan-tuong-le-ky-le-van-pd", "dong", "Lễ Ký · Lễ Vận"),
    ("nhan-tuong-tuan-tu-giai-te-pd", "dong", "Tuân Tử · Giải Tế"),
    ("nhan-tuong-tuan-tu-chinh-danh-pd", "dong", "Tuân Tử · Chính Danh"),
    ("nhan-tuong-tuan-tu-thien-luan-pd", "dong", "Tuân Tử · Thiên Luận"),
    ("nhan-tuong-trang-tu-dai-tong-su-pd", "dong", "Trang Tử · Đại Tông Sư"),
    ("nhan-tuong-trang-tu-ung-de-vuong-pd", "dong", "Trang Tử · Ứng Đế Vương (7/7)"),
    ("nhan-tuong-trang-tu-khac-y-pd", "dong", "Trang Tử · Khắc Ý"),
    ("nhan-tuong-trang-tu-thien-tinh-pd", "dong", "Trang Tử · Thiện Tính"),
    ("nhan-tuong-trang-tu-thien-dao-pd", "dong", "Trang Tử · Thiên Đạo"),
    ("nhan-tuong-trang-tu-thien-dia-pd", "dong", "Trang Tử · Thiên Địa"),
    ("nhan-tuong-trang-tu-tri-bac-du-pd", "dong", "Trang Tử · Tri Bắc Du"),
    ("nhan-tuong-trang-tu-thien-van-pd", "dong", "Trang Tử · Thiên Vận"),
    ("nhan-tuong-trang-tu-son-moc-pd", "dong", "Trang Tử · Sơn Mộc"),
    ("nhan-tuong-trang-tu-dien-tu-phuong-pd", "dong", "Trang Tử · Điền Tử Phương"),
    ("nhan-tuong-trang-tu-ngoai-vat-pd", "dong", "Trang Tử · Ngoại Vật"),
    ("nhan-tuong-liet-tu-trong-ni-pd", "dong", "Liệt Tử · Trọng Ni Thiên"),
    ("nhan-tuong-liet-tu-thang-van-pd", "dong", "Liệt Tử · Thang Vấn Thiên"),
    ("nhan-tuong-liet-tu-thuyet-phu-pd", "dong", "Liệt Tử · Thuyết Phụ Thiên"),
    ("nhan-tuong-liet-tu-hoang-de-pd", "dong", "Liệt Tử · Hoàng Đế Thiên"),
    ("nhan-tuong-liet-tu-thien-thuy-pd", "dong", "Liệt Tử · Thiên Thụy Thiên"),
    ("nhan-tuong-liet-tu-chu-muc-vuong-pd", "dong", "Liệt Tử · Chu Mục Vương Thiên"),
    ("nhan-tuong-liet-tu-luc-menh-pd", "dong", "Liệt Tử · Lực Mệnh Thiên"),
    ("nhan-tuong-liet-tu-duong-chu-pd", "dong", "Liệt Tử · Dương Chu Thiên"),
    ("nhan-tuong-manh-tu-luong-hue-vuong-thuong-pd", "dong", "Mạnh Tử · Lương Huệ Vương Thượng"),
    ("nhan-tuong-manh-tu-luong-hue-vuong-ha-pd", "dong", "Mạnh Tử · Lương Huệ Vương Hạ"),
    ("nhan-tuong-manh-tu-dang-van-cong-ha-pd", "dong", "Mạnh Tử · Đằng Văn Công Hạ"),
    ("nhan-tuong-manh-tu-van-chuong-ha-pd", "dong", "Mạnh Tử · Vạn Chương Hạ"),
    ("nhan-tuong-manh-tu-van-chuong-thuong-pd", "dong", "Mạnh Tử · Vạn Chương Thượng"),
    ("nhan-tuong-trang-tu-tu-vo-quy-pd", "dong", "Trang Tử · Từ Vô Quỷ"),
    ("nhan-tuong-trang-tu-canh-tang-so-pd", "dong", "Trang Tử · Canh Tang Sở"),
    ("nhan-tuong-trang-tu-chi-lac-pd", "dong", "Trang Tử · Chí Lạc"),
    ("nhan-tuong-trang-tu-tac-duong-pd", "dong", "Trang Tử · Tắc Dương"),
    ("nhan-tuong-trang-tu-ngu-ngon-pd", "dong", "Trang Tử · Ngụ Ngôn"),
    ("nhan-tuong-trang-tu-ngu-phu-pd", "dong", "Trang Tử · Ngư Phủ"),
    ("nhan-tuong-trang-tu-liet-ngu-khau-pd", "dong", "Trang Tử · Liệt Ngự Khấu"),
    ("nhan-tuong-trang-tu-thien-ha-pd", "dong", "Trang Tử · Thiên Hạ"),
    ("nhan-tuong-trang-tu-tai-huu-pd", "dong", "Trang Tử · Tại Hựu"),
    ("nhan-tuong-trang-tu-nhuong-vuong-pd", "dong", "Trang Tử · Nhượng Vương"),
    ("nhan-tuong-tuan-tu-bat-cau-pd", "dong", "Tuân Tử · Bất Cẩu Thiên"),
    ("nhan-tuong-tuan-tu-vinh-nhuc-pd", "dong", "Tuân Tử · Vinh Nhục Thiên"),
    ("nhan-tuong-tuan-tu-le-luan-pd", "dong", "Tuân Tử · Lễ Luận Thiên"),
    ("nhan-tuong-tuan-tu-nhac-luan-pd", "dong", "Tuân Tử · Nhạc Luận Thiên"),
    ("nhan-tuong-tuan-tu-nho-hieu-pd", "dong", "Tuân Tử · Nho Hiệu Thiên"),
    ("nhan-tuong-tuan-tu-vuong-che-pd", "dong", "Tuân Tử · Vương Chế Thiên"),
    ("nhan-tuong-tuan-tu-dai-luoc-pd", "dong", "Tuân Tử · Đại Lược Thiên"),
    ("nhan-tuong-tuan-tu-zheng-lun-pd", "dong", "Tuân Tử · Chính Luận Thiên"),
    ("nhan-tuong-trang-tu-thuyet-kiem-pd", "dong", "Trang Tử · Thuyết Kiếm Thiên"),
    ("nhan-tuong-tuan-tu-huu-toa-pd", "dong", "Tuân Tử · Hựu Tọa Thiên"),
    ("nhan-tuong-tuan-tu-phap-hanh-pd", "dong", "Tuân Tử · Pháp Hành Thiên"),
    ("nhan-tuong-tuan-tu-tu-dao-pd", "dong", "Tuân Tử · Tử Đạo Thiên"),
    ("nhan-tuong-tuan-tu-ai-cong-pd", "dong", "Tuân Tử · Ai Công Thiên"),
    ("nhan-tuong-tuan-tu-nghieu-van-pd", "dong", "Tuân Tử · Nghiêu Vấn Thiên"),
    ("nhan-tuong-hoai-nam-tu-tu-vu-pd", "dong", "Hoài Nam Tử · Tu Vụ Huấn"),
    ("nhan-tuong-quan-tu-tam-thuat-thuong-pd", "dong", "Quản Tử · Tâm Thuật Thượng"),
    ("nhan-tuong-quan-tu-tam-thuat-ha-pd", "dong", "Quản Tử · Tâm Thuật Hạ"),
    ("nhan-tuong-hoai-nam-tu-nguyen-dao-pd", "dong", "Hoài Nam Tử · Nguyên Đạo Huấn"),
    ("nhan-tuong-le-ky-kinh-giai-pd", "dong", "Lễ Ký · Kinh Giải"),
    ("nhan-tuong-hoai-nam-tu-thuyen-ngon-pd", "dong", "Hoài Nam Tử · Thuyên Ngôn Huấn"),
    ("nhan-tuong-hoai-nam-tu-thai-toc-pd", "dong", "Hoài Nam Tử · Thái Tộc Huấn"),
    ("nhan-tuong-trang-tu-thu-thuy-pd", "dong", "Trang Tử · Thu Thủy"),
    ("nhan-tuong-tay-phuong-cheiro-galton", "tay", "Galton (1892) · Cheiro (1900)"),
    ("nhan-tuong-darwin-bieu-cam-1872-pd", "tay", "Charles Darwin (1872)"),
    ("nhan-tuong-charles-bell-giai-phau-1844-pd", "tay", "Charles Bell (1844)"),
    ("nhan-tuong-lavater-pocket-1817-pd", "tay", "The Pocket Lavater (1817)"),
    ("nhan-tuong-mantegazza-1890-pd", "tay", "Paolo Mantegazza (1890)"),
    ("nhan-tuong-william-james-1890-pd", "tay", "William James (1890)"),
    ("nhan-tuong-duchenne-1862-pd", "tay", "G.-B. Duchenne (1862)"),
    ("nhan-tuong-francis-warner-1885-pd", "tay", "Francis Warner (1885)"),
    ("nhan-tuong-helmholtz-1895-pd", "tay", "Helmholtz (1895)"),
    ("nhan-tuong-alexander-bain-1859-pd", "tay", "Alexander Bain (1859)"),
    ("nhan-tuong-ribot-1897-pd", "tay", "Théodule Ribot (1897)"),
    ("nhan-tuong-james-sully-1902-pd", "tay", "James Sully (1902)"),
    ("nhan-tuong-scripture-1902-pd", "tay", "Edward Scripture (1902)"),
    ("nhan-tuong-mosso-1896-pd", "tay", "Angelo Mosso (1896)"),
    ("nhan-tuong-titchener-1896-pd", "tay", "Edward Titchener (1896)"),
    ("nhan-tuong-carpenter-1881-pd", "tay", "William B. Carpenter (1881)"),
    ("nhan-tuong-sherrington-1906-pd", "tay", "Charles S. Sherrington (1906)"),
    ("nhan-tuong-wundt-1902-pd", "tay", "Wilhelm Wundt (1902)"),
    ("nhan-tuong-jastrow-1900-pd", "tay", "Joseph Jastrow (1900)"),
    ("nhan-tuong-hippocrates-1849-pd", "tay", "Hippocrates · Khí Sắc (1849)"),
    ("nhan-tuong-montaigne-1877-pd", "tay", "Montaigne · Diện Mạo (1877)"),
    ("nhan-tuong-bacon-1909-pd", "tay", "Francis Bacon · Essays (1909)"),
    ("nhan-tuong-marcus-aurelius-1876-pd", "tay", "Marcus Aurelius · Suy Tưởng (1876)"),
    ("nhan-tuong-epictetus-1877-pd", "tay", "Epictetus · Tự Chủ (1877)"),
    ("nhan-tuong-seneca-1889-pd", "tay", "Seneca · Tâm An (1889)"),
    ("nhan-tuong-cicero-1892-pd", "tay", "Cicero · Phong Thái (1892)"),
    ("nhan-tuong-quintilian-1903-pd", "tay", "Quintilian · Cử Chỉ (1903)"),
    ("nhan-tuong-aristotle-1898-pd", "tay", "Aristotle · Thói Quen (1898)"),
    ("nhan-tuong-william-james-1900-pd", "tay", "William James · Thư Giãn (1900)"),
    ("nhan-tuong-emerson-1908-pd", "tay", "Emerson · Phong Thái (1908)"),
    ("nhan-tuong-plutarch-1874-pd", "tay", "Plutarch · Bình Thản & Dịu Nộ (1874)"),
    ("nhan-tuong-john-locke-1889-pd", "tay", "John Locke · Nếp Sống & Phong Thái (1889)"),
    ("nhan-tuong-blaise-pascal-1888-pd", "tay", "Blaise Pascal · Suy Tưởng & Giải Ảo (1888)"),
    ("nhan-tuong-samuel-smiles-1872-pd", "tay", "Samuel Smiles · Bản Lĩnh & Phong Thái (1872)"),
    ("nhan-tuong-thoreau-walden-1882-pd", "tay", "Thoreau · Walden (1882)"),
    ("nhan-tuong-lubbock-pleasures-1896-pd", "tay", "John Lubbock · Niềm Vui Sống (1895–1896)"),
    ("nhan-tuong-osler-aequanimitas-1906-pd", "tay", "William Osler · Aequanimitas (1906)"),
    ("nhan-tuong-franklin-tu-truyen-1859-pd", "tay", "Benjamin Franklin · 13 Đức Tính (1859)"),
    ("nhan-tuong-adam-smith-1853-pd", "tay", "Adam Smith · Tình Cảm Đạo Đức (1853)"),
    ("nhan-tuong-gracian-1892-pd", "tay", "Baltasar Gracián · Chừng Mực (1892)"),
    ("nhan-tuong-aristotle-rhetoric-1857-pd", "tay", "Aristotle · Tu Từ & Thanh Âm (1857)"),
    ("nhan-tuong-spinoza-ethics-1901-pd", "tay", "Baruch Spinoza · Hiểu Cảm Xúc & An Vui (1901)"),
    ("nhan-tuong-la-rochefoucauld-1896-pd", "tay", "La Rochefoucauld · Cách Ngôn Nhân Tâm (1896)"),
    ("nhan-tuong-la-bruyere-1885-pd", "tay", "La Bruyère · Quan Sát Nhân Tâm (1885)"),
    ("nhan-tuong-hazlitt-1910-pd", "tay", "William Hazlitt · Quan Sát Nhân Tâm (1910)"),
    ("nhan-tuong-samuel-johnson-1903-pd", "tay", "Samuel Johnson · Chân Thành & Đồng Cảm (1903)"),
    ("nhan-tuong-charles-lamb-1869-pd", "tay", "Charles Lamb · Nét Dịu Dàng Đời Thường (1869)"),
    ("nhan-tuong-spectator-1894-pd", "tay", "The Spectator · Niềm Vui & Chân Thành (1894)"),
    ("nhan-tuong-john-stuart-mill-1867-pd", "tay", "John Stuart Mill · Tôn Trọng Khác Biệt (1867)"),
    ("nhan-tuong-stevenson-1881-pd", "tay", "Robert Louis Stevenson · Chân Thật & Hành Trình (1881)"),
    ("nhan-tuong-chesterton-1909-pd", "tay", "G. K. Chesterton · Đôi Mắt Tươi Mới (1909)"),
    ("nhan-tuong-david-hume-1889-pd", "tay", "David Hume · Bình Thản & Đa Chiều (1889)"),
    ("nhan-tuong-chesterfield-1901-pd", "tay", "Lord Chesterfield · Thanh Âm & Chống Định Kiến (1901)"),
    ("nhan-tuong-john-ruskin-1909-pd", "tay", "John Ruskin · Nghe Kỹ & Đồng Cảm (1909)"),
    ("nhan-tuong-john-dewey-1910-pd", "tay", "John Dewey · Tư Duy Phản Biện (1910)"),
    ("nhan-tuong-holmes-1889-pd", "tay", "Holmes · Góc Nhìn & Lắng Nghe (1889)"),
    ("nhan-tuong-xenophon-1899-pd", "tay", "Xenophon · Ánh Mắt & Tự Soi (1899)"),
    ("nhan-tuong-kempis-1884-pd", "tay", "Thomas à Kempis · Noi Gương (1884)"),
    ("nhan-tuong-kropotkin-1902-pd", "tay", "Peter Kropotkin · Tương Trợ (1902)"),
    ("nhan-tuong-boethius-1897-pd", "tay", "Boethius · Triết Học An Ủi (1897)"),
    ("nhan-tuong-wagner-1901-pd", "tay", "Charles Wagner · Giản Dị (1901)"),
    ("nhan-tuong-palmer-1897-pd", "tay", "George H. Palmer · Ngôn Từ (1897)"),
    ("nhan-tuong-descartes-1903-pd", "tay", "René Descartes · Phương Pháp (1903)"),
    ("nhan-tuong-bacon-novum-organum-1901-pd", "tay", "Francis Bacon · Novum Organum (1901)"),
    ("nhan-tuong-plato-1900-pd", "tay", "Plato · Tự Vấn & Sống Tử Tế (1900)"),
    ("nhan-tuong-lucretius-1880-pd", "tay", "Lucretius · Bản Chất Tự Nhiên (1880)"),
    ("nhan-tuong-faraday-1908-pd", "tay", "Michael Faraday · Ngọn Nến (1908)"),
    ("nhan-tuong-tyndall-1871-pd", "tay", "John Tyndall · Những Mảnh Khoa Học (1871)"),
    ("nhan-tuong-berkeley-1878-pd", "tay", "George Berkeley · Nguyên Lý Tri Thức (1878)"),
    ("nhan-tuong-huxley-1898-pd", "tay", "Thomas H. Huxley · Phương Pháp & Kết Quả (1898)"),
    ("nhan-tuong-aristotle-poetics-1895-pd", "tay", "Aristotle · Thi Pháp (1895)"),
    ("nhan-tuong-newman-1873-pd", "tay", "John Henry Newman · Ý Niệm Đại Học (1873)"),
    ("nhan-tuong-goethe-1883-pd", "tay", "Goethe & Eckermann · Đối Thoại (1883)"),
    ("nhan-tuong-bergson-1911-pd", "tay", "Henri Bergson · Tiếng Cười (1911)"),
    ("nhan-tuong-pater-1888-pd", "tay", "Walter Pater · Thời Phục Hưng (1888)"),
    ("nhan-tuong-arnold-1875-pd", "tay", "Matthew Arnold · Tiểu Luận Phê Bình (1875)"),
    ("nhan-tuong-mach-1897-pd", "tay", "Ernst Mach · Phân Tích Cảm Giác (1897)"),
    ("nhan-tuong-coleridge-1907-pd", "tay", "Coleridge · Biographia Literaria (1907)"),
    ("nhan-tuong-kant-1890-pd", "tay", "Immanuel Kant · Lý Tính Thuần Túy (1890)"),
    ("nhan-tuong-santayana-1896-pd", "tay", "George Santayana · Cái Đẹp (1896)"),
    ("nhan-tuong-white-1890-pd", "tay", "Gilbert White · Selborne (1890)"),
    ("nhan-tuong-reid-1823-pd", "tay", "Thomas Reid · Tâm Trí (1823)"),
    ("nhan-tuong-royce-1908-pd", "tay", "Josiah Royce · Gắn Bó (1908)"),
    ("nhan-tuong-schiller-1884-pd", "tay", "Schiller · Duyên & Phẩm Giá (1884)"),
    ("nhan-tuong-burke-1823-pd", "tay", "Edmund Burke · Cao Cả & Êm Đẹp (1823)"),
    ("nhan-tuong-lessing-1887-pd", "tay", "Lessing · Laocoon (1887)"),
    ("nhan-tuong-spencer-1898-pd", "tay", "Herbert Spencer · Giáo Dục (1898)"),
    ("nhan-tuong-walton-1897-pd", "tay", "Izaak Walton · An Lạc (1897)"),
    ("nhan-tuong-helps-1888-pd", "tay", "Arthur Helps · Ứng Xử (1888)"),
    ("nhan-tuong-morley-1901-pd", "tay", "John Morley · Chân Thật (1901)"),
    ("nhan-tuong-maeterlinck-1898-pd", "tay", "Maeterlinck · Trí Tuệ (1898)"),
    ("nhan-tuong-hoffding-1904-pd", "tay", "Höffding · Tâm Lý Học (1904)"),
    ("nhan-tuong-bosanquet-1897-pd", "tay", "Bosanquet · Tự Thân Đạo Đức (1897)"),
    ("nhan-tuong-clifford-1901-pd", "tay", "Clifford · Khoa Học Nhận Thức (1901)"),
    ("nhan-tuong-green-1883-pd", "tay", "Green · Đạo Đức Học (1883)"),
    ("nhan-tuong-sidgwick-1907-pd", "tay", "Sidgwick · Đạo Đức Học (1907)"),
    ("nhan-tuong-stout-1899-pd", "tay", "Stout · Tâm Lý Học (1899)"),
    ("nhan-tuong-butler-1910-pd", "tay", "Butler · Đời Sống & Thói Quen (1910)"),
    ("nhan-tuong-bagehot-1873-pd", "tay", "Bagehot · Vật Lý & Chính Trị (1873)"),
    ("nhan-tuong-morgan-1903-pd", "tay", "Morgan · Tâm Lý Học So Sánh (1903)"),
    ("nhan-tuong-cooley-1902-pd", "tay", "Cooley · Chiếc Gương Xã Hội (1902)"),
    ("nhan-tuong-tarde-1903-pd", "tay", "Tarde · Quy Luật Bắt Chước (1903)"),
    ("nhan-tuong-baldwin-1906-pd", "tay", "Baldwin · Cái Tôi Thói Quen (1906)"),
    ("nhan-tuong-mcdougall-1912-pd", "tay", "McDougall · Tâm Lý Học Xã Hội (1912)"),
    ("nhan-tuong-lotze-1885-pd", "tay", "Lotze · Tiểu Vũ Trụ (1885)"),
    ("nhan-tuong-lewes-1879-pd", "tay", "Lewes · Nghiên Cứu Tâm Lý Học (1879)"),
    ("nhan-tuong-amiel-1885-pd", "tay", "Amiel · Nhật Ký Nội Tâm (1885)"),
    ("nhan-tuong-william-james-talks-1899-pd", "tay", "William James · Tâm Lý Học Thực Hành (1899)"),
    ("nhan-tuong-carlyle-1906-pd", "tay", "Carlyle · Chân Thành & Khiêm Cung (1906)"),
    ("nhan-tuong-herbart-1908-pd", "tay", "Herbart · Khoa Học Giáo Dục (1908)"),
    ("nhan-tuong-comenius-1907-pd", "tay", "Comenius · Đại Giáo Huấn (1907)"),
    ("nhan-tuong-pestalozzi-1894-pd", "tay", "Pestalozzi · Dẫn Lối Dịu Dàng (1894)"),
    ("nhan-tuong-poincare-1905-pd", "tay", "Poincaré · Khoa Học & Giả Thuyết (1905)"),
    ("nhan-tuong-ellen-key-1909-pd", "tay", "Ellen Key · Thế Kỷ Của Trẻ Thơ (1909)"),
    ("nhan-tuong-john-muir-1909-pd", "tay", "John Muir · Vườn Quốc Gia (1909)"),
    ("nhan-tuong-rousseau-1892-pd", "tay", "Rousseau · Émile (1892/1918)"),
    ("nhan-tuong-montessori-1912-pd", "tay", "Montessori · Phương Pháp (1912)"),
    ("nhan-tuong-froebel-1887-pd", "tay", "Froebel · Giáo Dục Con Người (1887)"),
    ("nhan-tuong-washington-1904-pd", "tay", "Washington · Đôi Tay Làm Việc (1904)"),
    ("nhan-tuong-dewey-1909-pd", "tay", "Dewey · Nguyên Lý Đạo Đức (1909)"),
)


_ARCHAIC_SLUR_RE = re.compile(
    r"\b(negro|kafir|kaffir|hindoo|savage|barbarians?|primitive|lunatic|idiot|hottentot)\b",
    re.IGNORECASE,
)


_SKIP_SANITIZE_KEYS: frozenset[str] = frozenset({
    "slug",
    "monograph_slug",
    "card_id",
    "cts_urn",
    "source_urn",
    "primary_source_url",
    "source_url",
    "id",
    "au",
    "pack_id",
    "school",
    "source_license_spdx",
    "license",
})


def _clean_reader_vi(val: Any) -> str:
    text = str(val or "")
    for pat, repl in (
        (r"Arch\s*\(6,5%\),\s*Loop\s*\(67,5%\),\s*Whorl\s*\(26,0%\)", "Núi (6,5%), Móc (67,5%), Xoáy (26,0%)"),
        (r"\bA/L/W\b", "Núi / Móc / Xoáy"),
        (r"\s*\(FACS trung tính\)", " (ít biến đổi cơ mặt)"),
        (r"\bFACS trung tính\b", "ít biến đổi cơ mặt"),
        (r"\s*\(FACS\)", ""),
        (r"\bFACS/ảnh tĩnh\b", "biểu cảm cơ mặt hoặc ảnh tĩnh"),
        (r"Hệ mã chuyển động cơ mặt\s+FACS", "Hệ mã chuyển động cơ mặt"),
        (r"\bFACS\b", "mã hóa cơ mặt"),
        (r"Cheirognomy\s*\(dáng tay\)", "Dáng bàn tay"),
        (r"Cheiromancy\s*\(chỉ tay\)", "Đường chỉ tay"),
        (r"^Cheirognomy$", "Dáng bàn tay"),
        (r"^Cheiromancy$", "Đường chỉ tay"),
        (r"\s*\(Cheirognomy\)", ""),
        (r"\bCheirognomy\b", "Dáng bàn tay"),
        (r"\bcheirognomy\b", "dáng bàn tay"),
        (r"\s*\(Cheiromancy:\s*Tâm/Trí/Sinh đạo\)", " (Tâm/Trí/Sinh đạo)"),
        (r"\s*\(Cheiromancy\)", ""),
        (r"\bCheiromancy\b", "Chỉ tay"),
        (r"\bcheiromancy\b", "chỉ tay"),
        (r"(?i)^HTTP\s*200\s+tư liệu công cộng\b", "Tư liệu công cộng"),
        (r"(?i)\bđã kiểm\s+HTTP\s*200\b", "đã xác minh nguồn công khai"),
        (r"(?i)[ \t]*\([ \t]*HTTP\s*200[ \t]*\)", ""),
        (r"(?i)[ \t]*,[ \t]*HTTP\s*200(?=[ \t]*[.,;:]|[ \t]*$)", ""),
        (r"(?i)[ \t]+\bHTTP\s*200\b[ \t]*,[ \t]*", " "),
        (r"(?i)[ \t]+\bHTTP\s*200\b(?=[ \t]*[.,;:]|[ \t]*$)", ""),
        (r"(?i)\bHTTP\s*200\b[ \t]*", ""),
        (r"\*\*", ""),
    ):
        text = re.sub(pat, repl, text)
    return text


def _sanitize_reader_obj(val: Any) -> Any:
    if isinstance(val, str):
        return _clean_reader_vi(val)
    if isinstance(val, list):
        return [_sanitize_reader_obj(item) for item in val]
    if isinstance(val, dict):
        return {
            k: (
                v
                if k in _SKIP_SANITIZE_KEYS
                else (
                    _clean_reader_quote(v, max_len=2000)
                    if k == "source_quote_zh" and isinstance(v, str)
                    else _sanitize_reader_obj(v)
                )
            )
            for k, v in val.items()
            if not (k == "source_urn" and v is None)
        }
    return val


def _clean_reader_quote(val: Any, max_len: int = 420) -> str:
    raw = str(val or "").strip()
    if not raw:
        return ""
    if _ARCHAIC_SLUR_RE.search(raw):
        return "[Trích đoạn gốc thế kỷ XIX chứa thuật ngữ phân loại cũ — xem phản biện khoa học trong phần tóm tắt và liên kết nguồn.]"
    if re.search(r"the twin sciences of cheirognomy and cheiromancy", raw, flags=re.IGNORECASE):
        return (
            "Hai nhánh song song: xem dáng bàn tay và xem đường chỉ tay. "
            "Nhánh thứ nhất bàn về hình dạng bàn tay, ngón tay và ảnh hưởng di truyền; "
            "nhánh thứ hai bàn về các đường nét trong lòng bàn tay."
        )
    text = re.sub(r"_([^_\n]+)_", r"\1", raw)
    text = _clean_reader_vi(text)
    if len(text) > max_len:
        cut = text[:max_len].rsplit(" ", 1)[0].rstrip(" ,;:-")
        text = f"{cut}…"
    return text


def _resolve_book_index_path(book_id: str) -> Path | None:
    for base in (_REPO_ROOT / "data" / "restored_books", _REPO_ROOT / "embedded_data" / "restored_books"):
        cand = base / book_id / "index_12_tang.json"
        if cand.is_file():
            return cand
    return None


def _clean_public_source_url(val: Any) -> str:
    url = str(val or "").strip()
    low = url.lower()
    if "github.com/youngzs/xuanxue" in low or "github.com/ozvietnam/yi-chronos" in low:
        return ""
    return url


@lru_cache(maxsize=256)
def _load_book_index_cached(path_str: str, mtime_ns: int) -> dict[str, Any]:
    del mtime_ns  # dùng để tự vô hiệu cache khi tệp mục lục đổi trên đĩa
    return json.loads(Path(path_str).read_text(encoding="utf-8"))


@router.get("/muc-luc-14-sach", dependencies=[Depends(_han_muc)])
def nhan_tuong_muc_luc_14_sach(
    response: Response,
    tradition: str = Query("all", pattern="^(all|dong|tay)$"),
    book_id: str | None = Query(None, max_length=80),
    keyword: str | None = Query(None, max_length=80),
) -> dict[str, Any]:
    """Trả mục lục các chương song ngữ từ danh sách tường minh 240 bộ sách cổ (120 Đông · 120 Tây; giữ URL cũ tương thích ngược)."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cache-Control"] = "public, max-age=300"
    books_meta: list[dict[str, Any]] = []
    chapters: list[dict[str, Any]] = []
    kw = (keyword or "").strip().lower()
    target_book = (book_id or "").strip()

    for bid, trad, label_vi in _CURATED_240_BOOKS:
        path = _resolve_book_index_path(bid)
        if path is None:
            continue
        data = _load_book_index_cached(str(path), path.stat().st_mtime_ns)
        monos = data.get("monographs") or []
        books_meta.append(
            {
                "book_id": bid,
                "tradition": trad,
                "label_vi": label_vi,
                "chapter_count": len(monos),
                "pdf_url": f"/api/library/restored-books/{bid}/export-pdf",
            }
        )
        if tradition != "all" and trad != tradition:
            continue
        if target_book and bid != target_book:
            continue
        for m in monos:
            item = {
                "book_id": bid,
                "tradition": trad,
                "book_label_vi": label_vi,
                "slug": str(m.get("slug") or ""),
                "title_vi": _clean_reader_vi(m.get("title_vi")),
                "title_zh": _clean_reader_vi(m.get("title_zh")),
                "source_quote_zh": _clean_reader_quote(m.get("source_quote_zh")),
                "summary_vi": _clean_reader_vi(m.get("summary_vi")),
                "primary_source_url": _clean_public_source_url(m.get("primary_source_url")),
                "pdf_url": f"/api/library/restored-books/{bid}/export-pdf",
            }
            if kw:
                hay = f"{item['book_label_vi']} {item['title_vi']} {item['title_zh']} {item['source_quote_zh']} {item['summary_vi']}".lower()
                if kw not in hay:
                    continue
            chapters.append(item)

    return {
        "total_books": len(books_meta),
        "dong_books": sum(1 for b in books_meta if b["tradition"] == "dong"),
        "tay_books": sum(1 for b in books_meta if b["tradition"] == "tay"),
        "total_chapters_all": sum(b["chapter_count"] for b in books_meta),
        "filtered_chapters": len(chapters),
        "books": books_meta,
        "chapters": chapters,
    }
