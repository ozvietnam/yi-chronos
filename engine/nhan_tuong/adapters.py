# -*- coding: utf-8 -*-
"""Đầu nối rút-cắm (Pluggable Adapters) cho xử lý hình học Nhân Tướng (chuẩn oz-tech-radar).

Tách lõi nghiệp vụ khỏi thư viện thị giác máy tính:
- Mặc định: `NumpyPillowFaceAdapter`, `NumpyPillowPalmAdapter`, `NumpyPillowFingerprintAdapter`
  (0 phụ thuộc ngoài `requirements.lock`, chạy 100% offline trên RAM tạm, tự xóa buffer numpy).
- Mở rộng sau này: cắm `@mediapipe/tasks-vision` (trình duyệt) hoặc backend OpenCV/ONNX
  mà không sửa tầng dịch vụ hay định tuyến API.
"""
from __future__ import annotations

from typing import Any, Protocol

from PIL import Image


class FaceGeometryAdapter(Protocol):
    name: str

    def extract(self, image: Image.Image) -> dict[str, Any]: ...


class PalmGeometryAdapter(Protocol):
    name: str

    def extract(self, image: Image.Image) -> dict[str, Any]: ...


class FingerprintAdapter(Protocol):
    name: str

    def extract(self, image: Image.Image) -> dict[str, Any]: ...


class NumpyPillowFaceAdapter:
    name = "numpy-pillow-face-v2"

    def extract(self, image: Image.Image) -> dict[str, Any]:
        from engine.nhan_tuong.face_channel import _extract_image_metrics

        return _extract_image_metrics(image)


class NumpyPillowPalmAdapter:
    name = "numpy-pillow-palm-crease-v2"

    def extract(self, image: Image.Image) -> dict[str, Any]:
        from engine.nhan_tuong.palm_channel import _extract_palm_creases_ram

        return _extract_palm_creases_ram(image)


class NumpyPillowFingerprintAdapter:
    name = "numpy-pillow-poincare-v1"

    def extract(self, image: Image.Image) -> dict[str, Any]:
        from engine.nhan_tuong.fingerprint_channel import classify_fingerprint_image_ram

        return classify_fingerprint_image_ram(image)


def get_default_adapters() -> dict[str, Any]:
    """Trả bộ 3 adapter mặc định chạy hoàn toàn trên RAM tạm (0 phụ thuộc ngoài)."""
    return {
        "face": NumpyPillowFaceAdapter(),
        "palm": NumpyPillowPalmAdapter(),
        "fingerprint": NumpyPillowFingerprintAdapter(),
    }


ADAPTER_REGISTRY_META: dict[str, dict[str, str]] = {
    "face": {
        "default": "numpy-pillow-face-v2",
        "optional_future": "mediapipe-tasks-vision-face-landmarker-478",
        "note": "Tự định vị hộp da mặt YCbCr & dải sáng ngang trên bộ nhớ tạm; chưa gắn mediapipe/opencv vào requirements.lock.",
    },
    "palm": {
        "default": "numpy-pillow-palm-crease-v2",
        "optional_future": "mediapipe-tasks-vision-hand-landmarker-21",
        "note": "Đo mật độ nếp gấp cơ học + tóm tắt tiếng Việt + tỷ lệ 2D:4D (cảnh báo Hönekopp & Watson 2010).",
    },
    "fingerprint": {
        "default": "numpy-pillow-poincare-v1",
        "optional_future": "gabor-poincare-ridge-classifier",
        "note": "Phân loại Núi / Móc / Xoáy bằng tensor cấu trúc Sobel + chỉ số Poincaré modulo pi.",
    },
}
