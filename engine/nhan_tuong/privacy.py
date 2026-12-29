# -*- coding: utf-8 -*-
"""Khóa bảo mật Zero-Storage cho Viện Nhân Tướng Thực Chứng.

Nguyên tắc bất biến:
- Chỉ đọc ảnh trong vùng nhớ RAM tạm (`bytearray`), ghi đè `0x00` ngay khi rời khối `with`.
- Không ghi đĩa, không ghi DB, không ghi log, không lưu vector hay mã băm sinh trắc định danh (0 PII).
- Kiểm tra kích thước tối đa (`5 MB`), magic bytes (JPEG/PNG/WebP) và chặn bom giải nén.
"""
from __future__ import annotations

import io
import warnings
from contextlib import contextmanager
from typing import Any, Iterator

from PIL import Image

MAX_IMAGE_BYTES = 5 * 1024 * 1024  # 5 MB mỗi ảnh
MAX_IMAGE_PIXELS = 16_000_000      # 16 MP chống decompression bomb
MIN_IMAGE_DIM = 32
MAX_WORKING_SIDE = 512

_FORBIDDEN_BIOMETRIC_KEYS = frozenset({
    "image", "image_base64", "image_data", "data_uri", "raw_image", "photo",
    "landmarks", "face_landmarks", "hand_landmarks", "mesh", "points_478", "points_21",
    "embedding", "face_embedding", "descriptor", "faceprint", "voiceprint", "biometric_vector",
})


_MAX_DICT_KEYS = 32


def audit_ephemeral_biometric_payload(payload: Any, *, _depth: int = 0) -> None:
    """Chặn tuyệt đối ảnh base64, data URI hoặc mảng tọa độ/vector sinh trắc (478/21 điểm) trong JSON."""
    if _depth > 8:
        raise PrivacyValidationError("Payload lồng nhau vượt độ sâu an toàn.")
    if isinstance(payload, dict):
        if len(payload) > _MAX_DICT_KEYS:
            raise PrivacyValidationError(f"Từ chối đối tượng quá nhiều khóa (tối đa {_MAX_DICT_KEYS}).")
        for k, v in payload.items():
            kl = str(k).strip().lower()
            if kl in _FORBIDDEN_BIOMETRIC_KEYS:
                raise PrivacyValidationError(f"Từ chối trường sinh trắc/ảnh thô không được phép: {kl}.")
            audit_ephemeral_biometric_payload(v, _depth=_depth + 1)
    elif isinstance(payload, list):
        if len(payload) > 40:
            raise PrivacyValidationError("Từ chối mảng dữ liệu lớn bất thường (nghi tọa độ sinh trắc thô).")
        for item in payload:
            audit_ephemeral_biometric_payload(item, _depth=_depth + 1)
    elif isinstance(payload, str):
        low = payload.lstrip().lower()
        if low.startswith("data:image/") or low.startswith("data:audio/"):
            raise PrivacyValidationError("Từ chối data URI ảnh/âm thanh thô trong payload JSON.")
        if len(payload) > 2000:
            raise PrivacyValidationError("Chuỗi vượt giới hạn trường đặc trưng rời rạc (chặn ảnh base64).")


class PrivacyValidationError(ValueError):
    """Lỗi kiểm định tệp ảnh đầu vào (quá dung lượng, sai định dạng, hỏng)."""


def detect_image_mime(raw: bytes | bytearray | memoryview) -> str:
    """Kiểm tra magic bytes thực thay vì tin header Content-Type từ client."""
    head = bytes(raw[:16])
    if len(head) >= 3 and head[0:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if len(head) >= 8 and head[0:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if len(head) >= 12 and head[0:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "image/webp"
    raise PrivacyValidationError("Chỉ hỗ trợ ảnh JPEG, PNG hoặc WebP hợp lệ.")


def zeroize_buffer(buf: bytearray) -> int:
    """Ghi đè toàn bộ byte bằng 0x00 trong RAM."""
    n = len(buf)
    if n:
        buf[:] = b"\x00" * n
    return n


@contextmanager
def ephemeral_image_buffer(raw_bytes: bytes | bytearray) -> Iterator[tuple[Image.Image, dict]]:
    """Mở ảnh hoàn toàn trong RAM tạm, trích biên nhận không định danh và hủy byte ngay khi thoát."""
    size = len(raw_bytes)
    if size == 0:
        raise PrivacyValidationError("Dữ liệu ảnh rỗng.")
    if size > MAX_IMAGE_BYTES:
        raise PrivacyValidationError(f"Ảnh vượt giới hạn {MAX_IMAGE_BYTES // (1024 * 1024)} MB.")

    buf = raw_bytes if isinstance(raw_bytes, bytearray) else bytearray(raw_bytes)
    receipt = {
        "bytes_received": size,
        "bytes_zeroized": False,
        "mime_detected": "",
        "storage_persisted": False,
        "biometric_vector_persisted": False,
        "ephemeral_mode": "RAM_ONLY_DISCARDED",
    }
    img: Image.Image | None = None
    opened: Image.Image | None = None
    stream: io.BytesIO | None = None
    try:
        mime = detect_image_mime(buf)
        receipt["mime_detected"] = mime
        stream = io.BytesIO(buf)
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            try:
                opened = Image.open(stream)
            except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
                raise PrivacyValidationError("Ảnh có độ phân giải vượt ngưỡng an toàn (chống bom giải nén).") from exc
            except Exception as exc:
                raise PrivacyValidationError("Không thể giải mã tệp ảnh hợp lệ.") from exc

            # BẮT BUỘC kiểm kích thước từ header TRƯỚC khi gọi opened.load() để không cấp phát RAM bom giải nén.
            w, h = opened.size
            if w < MIN_IMAGE_DIM or h < MIN_IMAGE_DIM:
                raise PrivacyValidationError(f"Ảnh quá nhỏ (tối thiểu {MIN_IMAGE_DIM}x{MIN_IMAGE_DIM} px).")
            if w * h > MAX_IMAGE_PIXELS:
                raise PrivacyValidationError("Độ phân giải ảnh vượt ngưỡng an toàn (tối đa 16 MP).")

            try:
                opened.load()
            except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
                raise PrivacyValidationError("Ảnh có độ phân giải vượt ngưỡng an toàn (chống bom giải nén).") from exc
            except Exception as exc:
                raise PrivacyValidationError("Không thể giải mã tệp ảnh hợp lệ.") from exc

        img = opened.convert("RGB")
        opened.close()
        opened = None
        if max(img.size) > MAX_WORKING_SIDE:
            img.thumbnail((MAX_WORKING_SIDE, MAX_WORKING_SIDE), Image.Resampling.BILINEAR)
        yield img, receipt
    finally:
        if img is not None:
            try:
                img.close()
            except Exception:
                pass
        if opened is not None:
            try:
                opened.close()
            except Exception:
                pass
        if stream is not None:
            try:
                stream.close()
            except Exception:
                pass
        zeroize_buffer(buf)
        receipt["bytes_zeroized"] = True


def empty_zero_storage_receipt() -> dict:
    """Biên nhận mặc định khi chạy chế độ chọn SVG / đặc trưng trình duyệt (0 byte ảnh lên máy chủ)."""
    return {
        "bytes_received": 0,
        "bytes_zeroized": True,
        "mime_detected": "none",
        "storage_persisted": False,
        "biometric_vector_persisted": False,
        "ephemeral_mode": "NO_IMAGE_SENT_CLIENT_ONLY",
        "channels_processed_in_ram": [],
    }
