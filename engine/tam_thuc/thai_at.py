# -*- coding: utf-8 -*-
"""Thái Ất Thần Số (太乙神數) — Chu kỳ Niên Gia 72 Cục & 360 Năm (Tứ Khố Toàn Thư · PUBLIC-DOMAIN).

Cài đặt đại số chu kỳ theo 《太乙金鏡式經》 (Vương Hi Minh thời Đường, Tứ Khố Toàn Thư):
- Thượng Nguyên Tích Niên (`上元積年`): chuẩn `10.153.917 + year_ce`.
- Chu kỳ 72 Cục Dương Độn (Niên Gia dùng Dương Độn toàn bộ 72 cục; Dương/Âm Độn 2 nửa năm
  thuộc Nhật Gia / Thời Gia — ghi rõ ranh giới).
- Chu kỳ 24 năm Thái Ất (`8` cung ngoại vi bỏ Trung cung `5`, mỗi cung `3` năm: `8 × 3 = 24`).
- Chu kỳ 360 năm Kỷ Nguyên (`5 × 72 = 360` năm đồng bộ với `6 × 60` Hoa Giáp).
- Văn Xương (vòng 18 năm / 16 thần ngoại vi), Kế Thần, Thủy Kích, Chủ Toán & Khách Toán.

Ranh giới khoa học (ADR-0002): chỉ tính đại số lịch pháp chu kỳ `mod 24 / 72 / 360`
của cổ thư để khảo cứu Tam Thức; KHÔNG phán đoán vận mệnh quốc gia hay cá nhân.
"""
from __future__ import annotations

from collections import Counter
from typing import Any

THAI_AT_EPOCH_OFFSET = 10_153_917  # Thượng Nguyên Giáp Tý chuẩn Đường–Tống (Kim Kính Thức Kinh)

THAI_AT_SOURCE = {
    "title_vi": "Thái Ất Kim Kính Thức Kinh (太乙金鏡式經 — Tứ Khố Toàn Thư)",
    "license_spdx": "PUBLIC-DOMAIN",
    "epistemic_note": (
        "Phép đếm chu kỳ đồng hồ lịch pháp (mod 24, 72, 360) của cổ nhân dùng khảo cứu Tam Thức; "
        "tuyệt đối không phán định cát hung quốc gia hay cá nhân."
    ),
}

# 8 cung ngoại vi bỏ Trung Cung 5 theo vòng thuận Thái Ất
THAI_AT_PALACE_ORDER = (1, 2, 3, 4, 6, 7, 8, 9)
PALACE_INFO = {
    1: {"ten": "Càn (乾)", "huong": "Tây Bắc", "hanh": "Kim"},
    2: {"ten": "Ly (離)", "huong": "Chính Nam", "hanh": "Hỏa"},
    3: {"ten": "Cấn (艮)", "huong": "Đông Bắc", "hanh": "Thổ"},
    4: {"ten": "Chấn (震)", "huong": "Chính Đông", "hanh": "Mộc"},
    5: {"ten": "Trung Cung (中)", "huong": "Trung ương", "hanh": "Thổ"},
    6: {"ten": "Đoài (兌)", "huong": "Chính Tây", "hanh": "Kim"},
    7: {"ten": "Khôn (坤)", "huong": "Tây Nam", "hanh": "Thổ"},
    8: {"ten": "Khảm (坎)", "huong": "Chính Bắc", "hanh": "Thủy"},
    9: {"ten": "Tốn (巽)", "huong": "Đông Nam", "hanh": "Mộc"},
}

# 16 thần vòng ngoài Thái Ất (12 Địa Chi + 4 Tứ Duy Càn/Cấn/Tốn/Khôn)
RING_16 = (
    "Tý", "Sửu", "Cấn", "Dần", "Mão", "Thìn", "Tốn", "Tỵ",
    "Ngọ", "Mùi", "Khôn", "Thân", "Dậu", "Tuất", "Càn", "Hợi",
)
# Ánh xạ 16 thần -> cung số 1..9 (Cửu Cung)
RING_16_TO_PALACE = {
    "Càn": 1, "Hợi": 1, "Tuất": 1,
    "Ngọ": 2,
    "Cấn": 3, "Dần": 3, "Sửu": 3,
    "Mão": 4,
    "Dậu": 6,
    "Khôn": 7, "Mùi": 7, "Thân": 7,
    "Tý": 8,
    "Tốn": 9, "Thìn": 9, "Tỵ": 9,
}
STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
# 5 Nguyên × 72 Cục = 360 năm
NGUYEN_5_NAMES = ("Giáp Tý Nguyên", "Bính Tý Nguyên", "Mậu Tý Nguyên", "Canh Tý Nguyên", "Nhâm Tý Nguyên")
# Trọng số vòng 16 thần từ Cung Thái Ất theo chiều thuận (đếm bước sang Văn Xương / Thủy Kích)
_PALACE_TO_RING_IDX = {1: 14, 2: 8, 3: 2, 4: 4, 6: 12, 7: 10, 8: 0, 9: 6}


def _tinh_toan_so(tai_yi_palace: int, target_ring_idx: int) -> tuple[int, str]:
    """Đếm vòng 16 thần từ vị trí Thái Ất tới Văn Xương (Chủ) hoặc Thủy Kích (Khách).

    Lưu ý: đây là **chỉ số đại số rút gọn** (`dist + tai_yi_palace`), chưa cài bộ
    trọng số cổ điển `無天 / 無地 / 無人` và phép tính Thủy Kích đầy đủ của *Kim Kính Thức Kinh*.
    """
    start = _PALACE_TO_RING_IDX[tai_yi_palace]
    dist = (target_ring_idx - start) % 16
    so = dist + tai_yi_palace if dist > 0 else 10 + tai_yi_palace
    if so < 10:
        loai = "Đơn toán (trạng thái gọn / tĩnh)"
    elif so <= 16:
        loai = "Đoản toán (nhịp trung bình)"
    else:
        loai = "Trường toán (nhịp kéo dài / biến động rộng)"
    return so, loai


def tinh_thai_at_nien_gia(year_ce: int) -> dict[str, Any]:
    """Tính Thái Ất Niên Gia tất định cho 1 năm Công lịch (`year_ce`, chuẩn Thượng Nguyên Tích Niên)."""
    if not (-5000 <= int(year_ce) <= 5000):
        raise ValueError(f"year_ce ngoài phạm vi hợp lý: {year_ce}")
    y = int(year_ce)
    tich_nien = THAI_AT_EPOCH_OFFSET + y
    cuc_72 = ((tich_nien - 1) % 72) + 1
    ky_nguyen_360 = ((tich_nien - 1) % 360) + 1
    nguyen_idx = (ky_nguyen_360 - 1) // 72

    # Thái Ất đi qua 8 cung ngoại vi (bỏ Trung Cung 5), mỗi cung ở 3 năm -> chu kỳ 24 năm
    pos_24 = (cuc_72 - 1) % 24
    thai_at_palace = THAI_AT_PALACE_ORDER[pos_24 // 3]
    nam_trong_cung = (pos_24 % 3) + 1

    # Văn Xương (Thiên Mục): đi qua 16 thần vòng ngoài, mỗi vòng 18 năm (khởi Thân theo Dương Độn)
    pos_18 = (cuc_72 - 1) % 18
    # Dừng 2 năm ở Khôn & Cấn (tổng 16 + 2 = 18)
    _wx_seq = (
        "Thân", "Dậu", "Tuất", "Càn", "Hợi", "Tý", "Sửu", "Cấn", "Cấn",
        "Dần", "Mão", "Thìn", "Tốn", "Tỵ", "Ngọ", "Mùi", "Khôn", "Khôn",
    )
    van_xuong_than = _wx_seq[pos_18]
    ke_than = BRANCHES[(BRANCHES.index("Dần") - ((cuc_72 - 1) % 12)) % 12]
    # Thủy Kích: tính từ khoảng cách Kế Thần tới Thái Ất quy chiếu vòng 16
    ke_ring_idx = RING_16.index(ke_than)
    wx_ring_idx = RING_16.index(van_xuong_than)
    thuy_kich_idx = (ke_ring_idx + (_PALACE_TO_RING_IDX[thai_at_palace] - RING_16.index("Dần"))) % 16
    thuy_kich_than = RING_16[thuy_kich_idx]

    chu_toan, chu_loai = _tinh_toan_so(thai_at_palace, wx_ring_idx)
    khach_toan, khach_loai = _tinh_toan_so(thai_at_palace, thuy_kich_idx)
    dinh_toan = (chu_toan + khach_toan) % 40 or 40

    # Can Chi năm theo quy ước chuẩn (year - 4)
    can_nam = STEMS[(y - 4) % 10]
    chi_nam = BRANCHES[(y - 4) % 12]

    return {
        "year_ce": y,
        "can_chi_nam": f"{can_nam} {chi_nam}",
        "tich_nien": tich_nien,
        "don_loai": "Dương Độn (Niên Gia dùng toàn 72 cục Dương Độn; Dương/Âm 2 nửa năm dành cho Nhật/Thời Gia)",
        "ky_nguyen_360_pos": ky_nguyen_360,
        "nguyen_5": NGUYEN_5_NAMES[nguyen_idx],
        "cuc_72": cuc_72,
        "cycle_24_pos": pos_24 + 1,
        "thai_at": {
            "cung": thai_at_palace,
            "nam_trong_cung": nam_trong_cung,
            **PALACE_INFO[thai_at_palace],
        },
        "van_xuong": {"than": van_xuong_than, "cung": RING_16_TO_PALACE[van_xuong_than]},
        "ke_than": {"than": ke_than, "cung": RING_16_TO_PALACE[ke_than]},
        "thuy_kich": {"than": thuy_kich_than, "cung": RING_16_TO_PALACE[thuy_kich_than]},
        "toan_so": {
            "chu_toan": chu_toan,
            "chu_loai": chu_loai,
            "khach_toan": khach_toan,
            "khach_loai": khach_loai,
            "dinh_toan": dinh_toan,
            "tuong_quan": "Chủ > Khách" if chu_toan > khach_toan else ("Khách > Chủ" if khach_toan > chu_toan else "Chủ = Khách (hòa)"),
            "ghi_chu_phap": "chỉ số đại số rút gọn (chưa phải trọng số cổ điển Vô Thiên / Vô Địa / Vô Nhân — 無天/無地/無人)",
        },
        "source": THAI_AT_SOURCE,
    }


def audit_thai_at_360_cycle(start_year: int = 1864) -> dict[str, Any]:
    """Kiểm chứng đại số trọn 1 Kỷ Nguyên 360 năm (`5 × 72 = 360`, đồng bộ `6 × 60` Hoa Giáp).

    Lưu ý mốc khởi: năm `1864` (Giáp Tý) thuộc `cuc_72 = 37` (`Mậu Tý Nguyên`); mốc khởi
    `cuc_72 = 1` (`Giáp Tý Nguyên`) gần nhất là năm `2044` (Giáp Tý).
    """
    cucs = set()
    palaces: Counter[int] = Counter()
    nguyens: Counter[str] = Counter()
    hoa_giaps = set()
    chu_vals = []
    khach_vals = []
    period_72_ok = True
    period_24_ok = True
    period_360_ok = True

    for off in range(360):
        y = start_year + off
        r = tinh_thai_at_nien_gia(y)
        cucs.add(r["cuc_72"])
        palaces[r["thai_at"]["cung"]] += 1
        nguyens[r["nguyen_5"]] += 1
        hoa_giaps.add(r["can_chi_nam"])
        chu_vals.append(r["toan_so"]["chu_toan"])
        khach_vals.append(r["toan_so"]["khach_toan"])
        if off < 288 and tinh_thai_at_nien_gia(y + 72)["cuc_72"] != r["cuc_72"]:
            period_72_ok = False
        if off < 336 and tinh_thai_at_nien_gia(y + 24)["thai_at"]["cung"] != r["thai_at"]["cung"]:
            period_24_ok = False
        r_next = tinh_thai_at_nien_gia(y + 360)
        if r_next["cuc_72"] != r["cuc_72"] or r_next["can_chi_nam"] != r["can_chi_nam"]:
            period_360_ok = False

    return {
        "start_year": start_year,
        "end_year": start_year + 359,
        "total_years": 360,
        "distinct_cuc_72": len(cucs),
        "distinct_hoa_giap_60": len(hoa_giaps),
        "palace_counts_excluding_5": {str(p): palaces[p] for p in THAI_AT_PALACE_ORDER},
        "center_palace_5_never_visited": palaces[5] == 0,
        "balanced_45_years_per_palace": all(palaces[p] == 45 for p in THAI_AT_PALACE_ORDER),
        "nguyen_5_counts": dict(nguyens),
        "period_72_exact": period_72_ok,
        "period_24_exact": period_24_ok,
        "period_360_sync_with_60_hoa_giap": period_360_ok,
        "chu_toan_min_max": [min(chu_vals), max(chu_vals)],
        "khach_toan_min_max": [min(khach_vals), max(khach_vals)],
    }
