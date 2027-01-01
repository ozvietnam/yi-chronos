"""Ma phương Lạc Thư 3×3 & Cửu Cung Phi Tinh (Huyền Không Phi Tinh, PUBLIC-DOMAIN).

Chứng minh toán học: trong toàn bộ 9! = 362.880 hoán vị các số 1..9 trên lưới 3×3,
chỉ có đúng 8 ma phương bình thường (đều là phép quay/lật thuộc nhóm nhị diện D4 của Lạc Thư),
mọi hàng/cột/đường chéo đều cộng bằng 15, định thức det = 360.
"""
from __future__ import annotations

from itertools import permutations
from typing import Any

# Lưới 3×3 chuẩn nhìn theo bản đồ phong thủy cổ: Nam (Ly 9) ở TRÊN, Bắc (Khảm 1) ở DƯỚI.
LO_THU_GRID: tuple[tuple[int, int, int], ...] = (
    (4, 9, 2),
    (3, 5, 7),
    (8, 1, 6),
)

# Bản đồ cung số → (tên quái, phương vị, hành bản cung)
PALACE_META: dict[int, dict[str, str]] = {
    1: {"quai": "Khảm", "phuong_vi": "Bắc", "hanh": "thủy"},
    2: {"quai": "Khôn", "phuong_vi": "Tây Nam", "hanh": "thổ"},
    3: {"quai": "Chấn", "phuong_vi": "Đông", "hanh": "mộc"},
    4: {"quai": "Tốn", "phuong_vi": "Đông Nam", "hanh": "mộc"},
    5: {"quai": "Trung", "phuong_vi": "Trung Cung", "hanh": "thổ"},
    6: {"quai": "Càn", "phuong_vi": "Tây Bắc", "hanh": "kim"},
    7: {"quai": "Đoài", "phuong_vi": "Tây", "hanh": "kim"},
    8: {"quai": "Cấn", "phuong_vi": "Đông Bắc", "hanh": "thổ"},
    9: {"quai": "Ly", "phuong_vi": "Nam", "hanh": "hỏa"},
}

# Cửu Tinh Huyền Không
STAR_INFO: dict[int, dict[str, str]] = {
    1: {"ten": "Nhất Bạch Tham Lang", "hanh": "thủy", "nhom": "cát", "y_nghia": "Tri thức, giao tiếp, thanh thông"},
    2: {"ten": "Nhị Hắc Cự Môn", "hanh": "thổ", "nhom": "trung_than", "y_nghia": "Trì trệ ẩm bí, nhắc giữ vệ sinh & thông thoáng"},
    3: {"ten": "Tam Bích Lộc Tồn", "hanh": "mộc", "nhom": "trung_than", "y_nghia": "Dễ tranh cãi, cần bố trí êm và ánh sáng dịu"},
    4: {"ten": "Tứ Lục Văn Khúc", "hanh": "mộc", "nhom": "cát", "y_nghia": "Học tập, sáng tạo, gọn gàng bàn đọc"},
    5: {"ten": "Ngũ Hoàng Liêm Trinh", "hanh": "thổ", "nhom": "trong_diem", "y_nghia": "Điểm trung tâm áp lực, truyền thống khuyên giữ yên tĩnh, sạch thoáng"},
    6: {"ten": "Lục Bạch Vũ Khúc", "hanh": "kim", "nhom": "cát", "y_nghia": "Kỷ luật, tổ chức, không gian ngăn nắp"},
    7: {"ten": "Thất Xích Phá Quân", "hanh": "kim", "nhom": "trung_than", "y_nghia": "Sắc bén, giao tiếp cạnh tranh, kiểm tra an ninh điện/kim khí"},
    8: {"ten": "Bát Bạch Tả Phụ", "hanh": "thổ", "nhom": "cát", "y_nghia": "Tích lũy ổn định, bền vững"},
    9: {"ten": "Cửu Tử Hữu Bật", "hanh": "hỏa", "nhom": "cát", "y_nghia": "Đương vận (2024–2043), sáng sủa, gắn kết"},
}

# Đường bay chuẩn Lạc Thư (Lượng Thiên Xích): 5 → 6 → 7 → 8 → 9 → 1 → 2 → 3 → 4
FLIGHT_PALACES: tuple[int, ...] = (5, 6, 7, 8, 9, 1, 2, 3, 4)

# Địa chi 12 năm: 0=Tý ... 11=Hợi
_BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
# Nguyệt tinh nhập trung tháng Dần (tháng 1 tiết khí):
# Tý/Ngọ/Mão/Dậu → 8; Thìn/Tuất/Sửu/Mùi → 5; Dần/Thân/Tỵ/Hợi → 2
_MONTH_YIN_CENTER_BY_BRANCH_IDX: dict[int, int] = {
    0: 8, 6: 8, 3: 8, 9: 8,    # Tý, Ngọ, Mão, Dậu
    4: 5, 10: 5, 1: 5, 7: 5,   # Thìn, Tuất, Sửu, Mùi
    2: 2, 8: 2, 5: 2, 11: 2,   # Dần, Thân, Tỵ, Hợi
}

# Thái Tuế / Tuế Phá / Tam Sát theo chi năm
_QUAI_BY_BRANCH_IDX: dict[int, int] = {
    0: 1,   # Tý → Khảm
    1: 8, 2: 8,  # Sửu, Dần → Cấn
    3: 3,   # Mão → Chấn
    4: 4, 5: 4,  # Thìn, Tỵ → Tốn
    6: 9,   # Ngọ → Ly
    7: 2, 8: 2,  # Mùi, Thân → Khôn
    9: 7,   # Dậu → Đoài
    10: 6, 11: 6,  # Tuất, Hợi → Càn
}
# Tam Sát phương đối lập tam hợp: Thân-Tý-Thìn(Nam/9), Dần-Ngọ-Tuất(Bắc/1), Tỵ-Dậu-Sửu(Đông/3), Hợi-Mão-Mùi(Tây/7)
_TAM_SAT_PALACE_BY_BRANCH_IDX: dict[int, int] = {
    8: 9, 0: 9, 4: 9,
    2: 1, 6: 1, 10: 1,
    5: 3, 9: 3, 1: 3,
    11: 7, 3: 7, 7: 7,
}


def verify_lo_shu_properties() -> dict[str, Any]:
    """Kiểm chứng định thức và bất biến ma phương tổng 15 của Lạc Thư."""
    g = LO_THU_GRID
    rows = [sum(r) for r in g]
    cols = [sum(g[r][c] for r in range(3)) for c in range(3)]
    diag1 = g[0][0] + g[1][1] + g[2][2]
    diag2 = g[0][2] + g[1][1] + g[2][0]
    det = (
        g[0][0] * (g[1][1] * g[2][2] - g[1][2] * g[2][1])
        - g[0][1] * (g[1][0] * g[2][2] - g[1][2] * g[2][0])
        + g[0][2] * (g[1][0] * g[2][1] - g[1][1] * g[2][0])
    )
    return {
        "row_sums": rows,
        "col_sums": cols,
        "diag_sums": [diag1, diag2],
        "magic_constant": 15,
        "all_equal_15": set(rows + cols + [diag1, diag2]) == {15},
        "determinant": det,
    }


def count_all_3x3_magic_squares() -> int:
    """Duyệt cạn 9! = 362.880 hoán vị chứng minh chỉ có đúng 8 ma phương (nhóm D4 của Lạc Thư)."""
    count = 0
    for p in permutations(range(1, 10)):
        if p[4] != 5:
            continue
        if (
            p[0] + p[1] + p[2] == 15
            and p[3] + p[4] + p[5] == 15
            and p[6] + p[7] + p[8] == 15
            and p[0] + p[3] + p[6] == 15
            and p[1] + p[4] + p[7] == 15
            and p[2] + p[5] + p[8] == 15
            and p[0] + p[4] + p[8] == 15
            and p[2] + p[4] + p[6] == 15
        ):
            count += 1
    return count


def _require_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} phải là số nguyên (không phải bool/chuỗi): {value!r}")
    return value


def van_of_year(year: int) -> int:
    """Tam Nguyên Cửu Vận (chu kỳ 180 năm, mốc Thượng Nguyên Vận 1 = 1864; Vận 9 = 2024–2043)."""
    y = _require_int(year, "year")
    offset = (y - 1864) % 180
    return (offset // 20) + 1


def nien_tinh_center(year: int) -> int:
    """Niên tinh nhập Trung Cung theo năm tiết khí (2024=3, 2025=2, 2026=1, 2027=9)."""
    y = _require_int(year, "year")
    return ((2027 - y) % 9) or 9


def nguyet_tinh_center(year: int, solar_month_index: int) -> int:
    """Nguyệt tinh nhập Trung Cung. `solar_month_index`: 1=Dần (Lập Xuân) .. 12=Sửu."""
    y = _require_int(year, "year")
    m = _require_int(solar_month_index, "solar_month_index")
    if not (1 <= m <= 12):
        raise ValueError(f"solar_month_index phải nằm trong 1..12: {solar_month_index!r}")
    bi = (y - 4) % 12
    yin_star = _MONTH_YIN_CENTER_BY_BRANCH_IDX[bi]
    return ((yin_star - (m - 1) - 1) % 9) + 1


def fly_stars(center_star: int, *, reverse: bool = False) -> dict[int, int]:
    """Phi tinh từ Trung Cung theo đường Lượng Thiên Xích (thuận hoặc nghịch)."""
    step = -1 if reverse else 1
    out: dict[int, int] = {}
    for i, palace in enumerate(FLIGHT_PALACES):
        out[palace] = ((center_star - 1 + i * step) % 9) + 1
    return out


def phi_tinh_chart(year: int, solar_month_index: int = 1) -> dict[str, Any]:
    """Dựng bàn Cửu Cung Phi Tinh (Vận · Niên · Nguyệt) kèm cờ phương vị tham chiếu."""
    y = _require_int(year, "year")
    m = _require_int(solar_month_index, "solar_month_index")
    van = van_of_year(y)
    yr_center = nien_tinh_center(y)
    mo_center = nguyet_tinh_center(y, m)

    van_grid = fly_stars(van)
    yr_grid = fly_stars(yr_center)
    mo_grid = fly_stars(mo_center)

    bi = (year - 4) % 12
    opp_bi = (bi + 6) % 12
    thai_tue_palace = _QUAI_BY_BRANCH_IDX[bi]
    tue_pha_palace = _QUAI_BY_BRANCH_IDX[opp_bi]
    tam_sat_palace = _TAM_SAT_PALACE_BY_BRANCH_IDX[bi]

    cells: list[dict[str, Any]] = []
    for row in LO_THU_GRID:
        for palace in row:
            meta = PALACE_META[palace]
            ystar = yr_grid[palace]
            mstar = mo_grid[palace]
            vstar = van_grid[palace]
            flags: list[str] = []
            if palace == thai_tue_palace:
                flags.append("Thái Tuế")
            if palace == tue_pha_palace:
                flags.append("Tuế Phá")
            if palace == tam_sat_palace:
                flags.append("Tam Sát")
            if ystar == 5:
                flags.append("Ngũ Hoàng năm")
            if ystar == 2:
                flags.append("Nhị Hắc năm")
            if (ystar, mstar) in ((2, 5), (5, 2)):
                flags.append("Nhị Ngũ giao gia")
            if ystar == van:
                flags.append("Sao đương vận")
            cells.append({
                "palace": palace,
                "quai": meta["quai"],
                "phuong_vi": meta["phuong_vi"],
                "hanh_cung": meta["hanh"],
                "van_star": vstar,
                "year_star": ystar,
                "year_star_info": STAR_INFO[ystar],
                "month_star": mstar,
                "month_star_info": STAR_INFO[mstar],
                "flags": flags,
            })

    return {
        "year": year,
        "year_branch": _BRANCHES[bi],
        "solar_month_index": solar_month_index,
        "van": van,
        "year_center_star": yr_center,
        "month_center_star": mo_center,
        "lo_shu_grid": [list(r) for r in LO_THU_GRID],
        "cells": cells,
        "thai_tue_palace": thai_tue_palace,
        "tue_pha_palace": tue_pha_palace,
        "tam_sat_palace": tam_sat_palace,
        "epistemic_note": (
            "Ma phương Lạc Thư tổng 15 là bất biến toán học; "
            "phép phối Cửu Tinh lưu niên/lưu nguyệt là quy ước truyền thống Huyền Không "
            "dùng để gợi ý sắp xếp gọn gàng/ánh sáng/yên tĩnh — không mang nghĩa dự báo tai họa."
        ),
    }
