"""Bát Trạch Minh Cảnh (PUBLIC-DOMAIN) — Cấu trúc nhóm XOR 3-bit & ma trận 8×8 Du Niên.

Tái sử dụng `engine.bat_tu.gieo_duyen.cung_phi` (không nhân đôi công thức).
Mỗi quái Hậu Thiên tương ứng đúng 1 vector 3-bit `(Thượng, Trung, Sơ)`:
  - Khảm `010`, Cấn `100`, Chấn `001`, Tốn `110`, Ly `101`, Khôn `000`, Đoài `011`, Càn `111`.
8 sao Du Niên (Bát Biến) là phép XOR cố định trên 3 bit — tạo thành nhóm Abel $\\mathbb{Z}_2^3$!
"""
from __future__ import annotations

import unicodedata
from typing import Any

from engine.bat_tu.gieo_duyen import cung_phi

from .la_ban_24_son import DIRECTION_VI_BY_QUAI, quai_from_azimuth

# Vector 3-bit (Thượng, Trung, Sơ) của 8 quái: dương=1, âm=0.
QUAI_BITS: dict[str, int] = {
    "Càn": 0b111,
    "Khôn": 0b000,
    "Khảm": 0b010,
    "Ly": 0b101,
    "Chấn": 0b001,
    "Tốn": 0b110,
    "Cấn": 0b100,
    "Đoài": 0b011,
}
BITS_TO_QUAI: dict[int, str] = {v: k for k, v in QUAI_BITS.items()}

# Ánh xạ 3-bit XOR mask → sao Du Niên (kiểm chứng đủ 64/64 cặp Bát Trạch Minh Cảnh):
#   Càn(111): Phục Vị=Càn(111,000), Sinh Khí=Đoài(011,100), Thiên Y=Cấn(100,011), Diên Niên=Khôn(000,111),
#             Lục Sát=Khảm(010,101), Ngũ Quỷ=Chấn(001,110), Họa Hại=Tốn(110,001), Tuyệt Mệnh=Ly(101,010).
DU_NIEN_BY_XOR: dict[int, dict[str, str]] = {
    0b000: {"ten": "Phục Vị", "nhom": "cat", "goi_y": "Ổn định nền tảng, phù hợp phòng đọc/nghỉ yên tĩnh"},
    0b100: {"ten": "Sinh Khí", "nhom": "cat", "goi_y": "Đón ánh sáng & sinh hoạt chung sôi nổi (phòng khách/cửa)"},
    0b011: {"ten": "Thiên Y", "nhom": "cat", "goi_y": "Hài hòa nghỉ ngơi, phòng ngủ/bồi dưỡng sức khỏe"},
    0b111: {"ten": "Diên Niên", "nhom": "cat", "goi_y": "Bền vững, kết nối gia đình/bàn làm việc chính"},
    0b001: {"ten": "Họa Hại", "nhom": "hung", "goi_y": "Dễ nhiễu âm/nắng, bố trí khu phụ/kho gọn gàng"},
    0b101: {"ten": "Lục Sát", "nhom": "hung", "goi_y": "Dễ hao tán sự tập trung, cân nhắc rèm/cách âm"},
    0b110: {"ten": "Ngũ Quỷ", "nhom": "hung", "goi_y": "Thường nóng/biến thiên, ưu tiên thông thoáng/chống ẩm"},
    0b010: {"ten": "Tuyệt Mệnh", "nhom": "hung", "goi_y": "Góc xung chiếu theo Bát Trạch, truyền thống tránh đặt cửa chính"},
}


_QUAI_NORM = {unicodedata.normalize("NFC", q).casefold(): q for q in QUAI_BITS}


def du_nien_star(menh_quai: str, direction_quai: str) -> dict[str, str]:
    """Tính sao Du Niên bằng phép XOR 3-bit $\\mathbb{Z}_2^3$ (giao hoán & tự nghịch đảo)."""
    m_key = _QUAI_NORM.get(unicodedata.normalize("NFC", menh_quai or "").strip().casefold(), menh_quai)
    d_key = _QUAI_NORM.get(unicodedata.normalize("NFC", direction_quai or "").strip().casefold(), direction_quai)
    if m_key not in QUAI_BITS or d_key not in QUAI_BITS:
        raise ValueError(f"Quái không hợp lệ: {menh_quai!r}, {direction_quai!r}")
    mask = QUAI_BITS[m_key] ^ QUAI_BITS[d_key]
    info = DU_NIEN_BY_XOR[mask]
    return {
        "menh_quai": m_key,
        "direction_quai": d_key,
        "phuong_vi": DIRECTION_VI_BY_QUAI[d_key],
        "xor_mask": f"{mask:03b}",
        **info,
    }


def verify_z2_cubed_group() -> dict[str, Any]:
    """Chứng minh toán học: 8×8 Du Niên lập thành nhóm đối xứng XOR trên 3 bit."""
    total = 0
    sym_errors = 0
    cat_per_quai: dict[str, int] = {}
    for q1 in QUAI_BITS:
        cats = 0
        for q2 in QUAI_BITS:
            total += 1
            s1 = du_nien_star(q1, q2)
            s2 = du_nien_star(q2, q1)
            if s1["ten"] != s2["ten"]:
                sym_errors += 1
            if s1["nhom"] == "cat":
                cats += 1
        cat_per_quai[q1] = cats
    return {
        "pairs_checked": total,
        "symmetry_errors": sym_errors,
        "all_quai_have_4_cat_4_hung": all(v == 4 for v in cat_per_quai.values()),
        "cat_counts_by_quai": cat_per_quai,
        "base_rate_cat": 0.5,
    }


_VALID_GENDERS: frozenset[str] = frozenset({"nam", "nữ", "nu", "male", "female", "m", "f"})


def evaluate_bat_trach(
    year_or_birth: int | str,
    gender: str,
    facing_deg: float,
    *,
    trung_cung_mode: str = "classical",
) -> dict[str, Any]:
    """Đánh giá tương hợp hướng nhà (`facing_deg`) theo Cung Phi Bát Trạch của gia chủ."""
    if isinstance(year_or_birth, bool):
        raise ValueError(f"year_or_birth không được là bool: {year_or_birth!r}")
    gender_norm = unicodedata.normalize("NFC", str(gender or "")).strip().casefold()
    if gender_norm not in _VALID_GENDERS:
        raise ValueError(f"Giới tính không hợp lệ: {gender!r}")
    cung = cung_phi(year_or_birth, gender_norm, trung_cung_mode=trung_cung_mode)
    facing_quai = quai_from_azimuth(facing_deg)
    star = du_nien_star(cung["quai"], facing_quai)
    all_8 = [du_nien_star(cung["quai"], q) for q in ("Khảm", "Cấn", "Chấn", "Tốn", "Ly", "Khôn", "Đoài", "Càn")]
    return {
        "cung_phi": cung,
        "facing_deg": round(float(facing_deg) % 360.0, 2),
        "facing_quai": facing_quai,
        "facing_phuong_vi": DIRECTION_VI_BY_QUAI[facing_quai],
        "du_nien": star,
        "all_8_directions": all_8,
        "cat_directions": [d["phuong_vi"] for d in all_8 if d["nhom"] == "cat"],
        "hung_directions": [d["phuong_vi"] for d in all_8 if d["nhom"] == "hung"],
        "base_rate_note": (
            "Xác suất ngẫu nhiên trúng hướng Cát Bát Trạch luôn là 4/8 = 50,00%. "
            "Đây là hệ đối xứng truyền thống, cần đối chiếu cùng nắng/gió/nhiệt thực tế."
        ),
    }
