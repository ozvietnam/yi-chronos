"""La bàn 24 Sơn (360° / 24 = 15°/sơn) — Hình học góc, Tam Nguyên Long & ranh Không Vong.

Nguồn cổ văn PUBLIC-DOMAIN: Dương Công / La Kinh 24 Sơn (Hậu Thiên Bát Quái × 12 Địa Chi
+ 8 Thiên Can trừ Mậu/Kỷ + 4 Quái Duy Càn/Khôn/Cấn/Tốn = 24 sơn).
Ghi chú thực nghiệm: phân biệt Bắc Địa Từ (kim la bàn) và Bắc Thiên Văn (lệch từ tại Việt Nam ~0,5°–2,0°).
"""
from __future__ import annotations

import math
from typing import Any

# Thứ tự 24 sơn thuận chiều kim đồng hồ, sơn đầu tiên "Tý" đặt tâm tại 0.0° (Bắc).
# Mỗi tuple: (tên_sơn, chữ_hán, cung_bát_quái, hành, tam_nguyên_long, loại_ký_hiệu)
SON_24: tuple[tuple[str, str, str, str, str, str], ...] = (
    ("Tý", "子", "Khảm", "thủy", "Thiên", "chi"),
    ("Quý", "癸", "Khảm", "thủy", "Nhân", "can"),
    ("Sửu", "丑", "Cấn", "thổ", "Địa", "chi"),
    ("Cấn", "艮", "Cấn", "thổ", "Thiên", "quái"),
    ("Dần", "寅", "Cấn", "mộc", "Nhân", "chi"),
    ("Giáp", "甲", "Chấn", "mộc", "Địa", "can"),
    ("Mão", "卯", "Chấn", "mộc", "Thiên", "chi"),
    ("Ất", "乙", "Chấn", "mộc", "Nhân", "can"),
    ("Thìn", "辰", "Tốn", "thổ", "Địa", "chi"),
    ("Tốn", "巽", "Tốn", "mộc", "Thiên", "quái"),
    ("Tỵ", "巳", "Tốn", "hỏa", "Nhân", "chi"),
    ("Bính", "丙", "Ly", "hỏa", "Địa", "can"),
    ("Ngọ", "午", "Ly", "hỏa", "Thiên", "chi"),
    ("Đinh", "丁", "Ly", "hỏa", "Nhân", "can"),
    ("Mùi", "未", "Khôn", "thổ", "Địa", "chi"),
    ("Khôn", "坤", "Khôn", "thổ", "Thiên", "quái"),
    ("Thân", "申", "Khôn", "kim", "Nhân", "chi"),
    ("Canh", "庚", "Đoài", "kim", "Địa", "can"),
    ("Dậu", "酉", "Đoài", "kim", "Thiên", "chi"),
    ("Tân", "辛", "Đoài", "kim", "Nhân", "can"),
    ("Tuất", "戌", "Càn", "thổ", "Địa", "chi"),
    ("Càn", "乾", "Càn", "kim", "Thiên", "quái"),
    ("Hợi", "亥", "Càn", "thủy", "Nhân", "chi"),
    ("Nhâm", "壬", "Khảm", "thủy", "Địa", "can"),
)

# 8 ranh Không Vong chính (ranh giới giữa 8 cung 45°: 22.5°, 67.5°, ..., 337.5°).
DAI_KHONG_VONG_BOUNDARIES: tuple[float, ...] = tuple(22.5 + 45.0 * k for k in range(8))
KIEM_HUONG_HALF_DEG = 3.0
KHONG_VONG_HALF_DEG = 1.5

QUAI_ORDER_8: tuple[tuple[str, float], ...] = (
    ("Khảm", 0.0),
    ("Cấn", 45.0),
    ("Chấn", 90.0),
    ("Tốn", 135.0),
    ("Ly", 180.0),
    ("Khôn", 225.0),
    ("Đoài", 270.0),
    ("Càn", 315.0),
)

DIRECTION_VI_BY_QUAI: dict[str, str] = {
    "Khảm": "Bắc",
    "Cấn": "Đông Bắc",
    "Chấn": "Đông",
    "Tốn": "Đông Nam",
    "Ly": "Nam",
    "Khôn": "Tây Nam",
    "Đoài": "Tây",
    "Càn": "Tây Bắc",
}


def _require_finite_deg(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}")
    try:
        num = float(value)
    except OverflowError as exc:
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}") from exc
    if not math.isfinite(num):
        raise ValueError(f"{name} phải là số hữu hạn hợp lệ: {value!r}")
    return num


def normalize_deg(deg: float) -> float:
    return _require_finite_deg(deg, "deg") % 360.0


def _round_deg(deg: float) -> float:
    """Làm tròn 2 chữ số thập phân và gói 360.0 về 0.0 để luôn nằm trong [0.0, 360.0)."""
    r = round(normalize_deg(deg), 2)
    return 0.0 if r >= 360.0 else r


def _angular_dist(a: float, b: float) -> float:
    d = abs(normalize_deg(a) - normalize_deg(b))
    return min(d, 360.0 - d)


def quai_from_azimuth(deg: float) -> str:
    """Chuyển góc phương vị [0, 360) sang cung Hậu Thiên Bát Quái (45°/cung)."""
    a = normalize_deg(deg)
    idx = int(((a + 22.5) % 360.0) // 45.0)
    return QUAI_ORDER_8[idx][0]


def la_ban_lookup(deg: float, *, magnetic_declination_deg: float = 0.0) -> dict[str, Any]:
    """Tra cứu chi tiết 24 sơn từ góc phương vị (độ, Bắc=0°, thuận kim đồng hồ).

    Nếu đo bằng kim la bàn từ thực địa tại Việt Nam, truyền `magnetic_declination_deg`
    (Hà Nội ~ -1.5°, TP.HCM ~ -0.5°) để quy đổi về Bắc Thiên Văn (True North).
    """
    raw_deg = normalize_deg(deg)
    decl = _require_finite_deg(magnetic_declination_deg, "magnetic_declination_deg")
    true_deg = normalize_deg(raw_deg + decl)
    shifted = (true_deg + 7.5) % 360.0
    idx = int(shifted // 15.0) % 24
    offset_in_son = (shifted % 15.0) - 7.5  # [-7.5, +7.5) so với tâm sơn

    ten, han, quai, hanh, nguyen_long, loai = SON_24[idx]
    center = normalize_deg(idx * 15.0)
    start = normalize_deg(center - 7.5)
    end = normalize_deg(center + 7.5)

    # Đối sơn (Tọa = Hướng + 180°)
    toa_idx = (idx + 12) % 24
    toa_ten, toa_han, toa_quai, toa_hanh, toa_nl, _ = SON_24[toa_idx]

    # Ranh giới Không Vong (giữa 8 quái 45°) & Tiểu Không Vong (giữa 2 sơn 15°)
    dist_dai_kv = min(_angular_dist(true_deg, b) for b in DAI_KHONG_VONG_BOUNDARIES)
    dist_boundary_15 = 7.5 - abs(offset_in_son)
    is_dai_khong_vong = dist_dai_kv <= KHONG_VONG_HALF_DEG
    is_kiem_huong = abs(offset_in_son) >= (7.5 - KIEM_HUONG_HALF_DEG)

    if is_dai_khong_vong:
        boundary_status = "dai_khong_vong"
        boundary_note = (
            f"Cách ranh Bát Quái {dist_dai_kv:.2f}° (≤ {KHONG_VONG_HALF_DEG}°) — dễ lệch cung khi đo la bàn thật, "
            "nên đo lại bằng bản đồ địa chính / định vị góc thực."
        )
    elif is_kiem_huong:
        boundary_status = "kiem_huong"
        boundary_note = (
            f"Nằm cách tâm sơn {abs(offset_in_son):.2f}° (vùng kiêm hướng ±{KIEM_HUONG_HALF_DEG}° quanh ranh 15°)."
        )
    else:
        boundary_status = "chinh_huong"
        boundary_note = f"Nằm gọn trong chính hướng {ten} (lệch tâm {offset_in_son:+.2f}°)."

    return {
        "input_deg": _round_deg(raw_deg),
        "magnetic_declination_deg": round(magnetic_declination_deg, 2),
        "true_north_deg": _round_deg(true_deg),
        "index": idx,
        "son": ten,
        "han": han,
        "quai": quai,
        "phuong_vi": DIRECTION_VI_BY_QUAI[quai],
        "hanh": hanh,
        "tam_nguyen_long": nguyen_long,
        "loai": loai,
        "center_deg": _round_deg(center),
        "range_deg": [_round_deg(start), _round_deg(end)],
        "offset_from_center_deg": round(offset_in_son, 2),
        "toa": {
            "deg": _round_deg(true_deg + 180.0),
            "son": toa_ten,
            "han": toa_han,
            "quai": toa_quai,
            "phuong_vi": DIRECTION_VI_BY_QUAI[toa_quai],
            "hanh": toa_hanh,
            "tam_nguyen_long": toa_nl,
        },
        "boundary_status": boundary_status,
        "dist_to_nearest_boundary_deg": round(dist_boundary_15, 2),
        "dist_to_dai_khong_vong_deg": round(dist_dai_kv, 2),
        "boundary_note": boundary_note,
        "compass_physics_note": (
            "Kim la bàn chịu ảnh hưởng kết cấu thép/bê tông và độ lệch từ thiên văn "
            "(Việt Nam thường khoảng -0,5° đến -1,5°); sai số 2°–3° dễ nhảy sơn cạnh ranh."
        ),
    }


def list_24_son() -> list[dict[str, Any]]:
    """Trả toàn bộ 24 sơn kèm tâm góc và dải 15° để vẽ đồ hình SVG trên web."""
    out: list[dict[str, Any]] = []
    for idx, (ten, han, quai, hanh, nl, loai) in enumerate(SON_24):
        center = float(idx * 15)
        out.append({
            "index": idx,
            "son": ten,
            "han": han,
            "quai": quai,
            "phuong_vi": DIRECTION_VI_BY_QUAI[quai],
            "hanh": hanh,
            "tam_nguyen_long": nl,
            "loai": loai,
            "center_deg": center,
            "range_deg": [normalize_deg(center - 7.5), normalize_deg(center + 7.5)],
        })
    return out
