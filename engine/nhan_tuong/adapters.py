# -*- coding: utf-8 -*-
"""Đầu nối rút-cắm (Pluggable Adapters) cho xử lý hình học Nhân Tướng (chuẩn oz-tech-radar).

Tách lõi nghiệp vụ khỏi thư viện thị giác máy tính:
- Mặc định: `NumpyPillowFaceAdapter`, `NumpyPillowPalmAdapter`, `NumpyPillowFingerprintAdapter`
  (0 phụ thuộc ngoài `requirements.lock`, chạy 100% offline trên RAM tạm).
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


ADAPTER_REGISTRY_META: dict[str, dict[str, str]] = {
    "face": {
        "default": "numpy-pillow-face-v1",
        "optional_future": "mediapipe-tasks-vision-face-landmarker-478",
        "note": "Chưa gắn mediapipe/opencv vào requirements.lock để giữ CI xanh sạch.",
    },
    "palm": {
        "default": "numpy-pillow-palm-crease-v1",
        "optional_future": "mediapipe-tasks-vision-hand-landmarker-21",
        "note": "Khung định hướng nếp gấp cơ học + tỷ lệ 2D:4D (cảnh báo Hönekopp & Watson 2010).",
    },
    "fingerprint": {
        "default": "numpy-pillow-poincare-v1",
        "optional_future": "gabor-poincare-ridge-classifier",
        "note": "Phân loại A/L/W bằng tensor cấu trúc Sobel + chỉ số Poincaré modulo pi.",
    },
}
