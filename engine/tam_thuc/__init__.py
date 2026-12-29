"""Gói Tam Thức (大六壬 · 太乙神數 — kết nối đọc chỉ-đọc với engine/ky_mon/).

Nguồn gốc cổ tịch PUBLIC-DOMAIN (Tứ Khố Toàn Thư):
- Đại Lục Nhâm: 《六壬大全》 (Lục Nhâm Đại Toàn)
- Thái Ất Thần Số: 《太乙金鏡式經》 (Thái Ất Kim Kính Thức Kinh — Vương Hi Minh)

Ranh giới nhận thức (ADR-0002): các mô-đun này cài đặt cấu trúc đại số vòng quay
lịch pháp (mod 12, mod 60, mod 72, mod 360) của cổ nhân để nghiên cứu và đối chiếu,
KHÔNG phán đoán cát hung, vận mệnh cá nhân hay quốc gia.
"""
from engine.tam_thuc.dai_luc_nham import (
    CAN_KY_CUNG,
    DAI_LUC_NHAM_SOURCE,
    THIEN_TUONG_12,
    audit_720_khoa,
    audit_8640_toan_khong_gian,
    cast_dai_luc_nham,
    cast_dai_luc_nham_from_datetime,
)
from engine.tam_thuc.thai_at import (
    THAI_AT_EPOCH_OFFSET,
    THAI_AT_SOURCE,
    audit_thai_at_360_cycle,
    tinh_thai_at_nien_gia,
)

__all__ = [
    "CAN_KY_CUNG",
    "DAI_LUC_NHAM_SOURCE",
    "THIEN_TUONG_12",
    "THAI_AT_EPOCH_OFFSET",
    "THAI_AT_SOURCE",
    "audit_720_khoa",
    "audit_8640_toan_khong_gian",
    "audit_thai_at_360_cycle",
    "cast_dai_luc_nham",
    "cast_dai_luc_nham_from_datetime",
    "tinh_thai_at_nien_gia",
]
