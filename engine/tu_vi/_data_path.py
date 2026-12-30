"""Bộ giải đường dẫn dữ liệu `tu_vi/` ưu tiên `embedded_data/tu_vi/` trước `data/tu_vi/`.

Trên máy chủ triển khai, ổ gắn ngoài `/opt/yi-chronos/data/` có thể che thư mục `data/` trong ảnh
chứa mã mới nhất. Mọi bộ nạp chỉ-đọc nên đi qua hàm này để đọc đúng bản đóng gói trong ảnh; ở máy
phát triển và môi trường kiểm thử (không có `embedded_data/`), hàm tự rơi về `data/tu_vi/`.
"""
from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def tu_vi_data_candidates(filename: str) -> tuple[Path, Path]:
    return (
        PROJECT_ROOT / "embedded_data" / "tu_vi" / filename,
        PROJECT_ROOT / "data" / "tu_vi" / filename,
    )


def resolve_tu_vi_data(filename: str) -> Path:
    candidates = tu_vi_data_candidates(filename)
    return next((p for p in candidates if p.exists()), candidates[-1])
