"""Hóa Công + Thiên/Địa Nguyên Khí — Xuân Cang p.37-38.

Paradigm Xuân Cang:
> "Hóa Công, Thiên Nguyên khí, và Địa Nguyên khí là sự gặp gỡ giữa Năm sinh,
>  Mùa sinh và Môi trường — những điều của Trời Đất dành cho Con Người."

3 dạng ưu tiên:

1. **HÓA CÔNG** (化功) — năng lượng theo MÙA SINH
   - Sinh sau Đông Chí, trước Xuân Phân → có **Khảm** (thủy đông tàng)
   - Sinh sau Xuân Phân, trước Hạ Chí → có **Chấn** (mộc sinh phát)
   - Sinh sau Hạ Chí, trước Thu Phân → có **Ly** (hỏa hè nóng)
   - Sinh sau Thu Phân, trước Đông Chí → có **Đoài** (kim thu thâu)

2. **THIÊN NGUYÊN KHÍ** (天元氣) — khí gốc TRỜI từ CAN NĂM SINH
   - Nếu cấu trúc Hà Lạc có quẻ trùng với Can Năm sinh → có TNK
   - TNK chủ về SANG TRỌNG (hiển đạt, vinh dự, danh giá)

3. **ĐỊA NGUYÊN KHÍ** (地元氣) — khí gốc ĐẤT từ CHI NĂM SINH
   - Nếu cấu trúc Hà Lạc có quẻ trùng với Chi Năm sinh → có ĐNK
   - ĐNK chủ về GIÀU CÓ (tài lộc, ổn định)

Có cả TNK + ĐNK = **Phú Quý song toàn**.

⚠️ Iron Rule #4+6: Đây là tín hiệu cấu trúc, KHÔNG predict tĩnh.
Hóa Công + Nguyên Khí = ưu tiên — vẫn cần hành động tự thân.
"""

from __future__ import annotations


# Mùa sinh → quẻ Hóa Công (theo Tiết khí, Xuân Cang p.37)
# Convention: 4 mùa chính chia theo 4 tiết "Chí" + 4 tiết "Phân"
HOA_CONG_BY_SEASON: dict[str, dict] = {
    "dong": {
        "trigram": "Khảm",
        "tuong": "Thủy",
        "tiet_khi": "sinh sau Đông chí, trước Xuân phân",
        "narrative": "Sinh sau Đông chí, trước Xuân phân: quẻ có Hóa công là Khảm (bảng 14, tr. 37).",
    },
    "xuan": {
        "trigram": "Chấn",
        "tuong": "Lôi (Sấm Mộc)",
        "tiet_khi": "sinh sau Xuân phân, trước Hạ chí",
        "narrative": "Sinh sau Xuân phân, trước Hạ chí: quẻ có Hóa công là Chấn (bảng 14, tr. 37).",
    },
    "ha": {
        "trigram": "Ly",
        "tuong": "Hỏa",
        "tiet_khi": "sinh sau Hạ chí, trước Thu phân",
        "narrative": "Sinh sau Hạ chí, trước Thu phân: quẻ có Hóa công là Ly (bảng 14, tr. 37).",
    },
    "thu": {
        "trigram": "Đoài",
        "tuong": "Trạch (Kim)",
        "tiet_khi": "sinh sau Thu phân, trước Đông chí",
        "narrative": "Sinh sau Thu phân, trước Đông chí: quẻ có Hóa công là Đoài (bảng 14, tr. 37).",
    },
}


# Câu nguyên văn của sách (Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người»), chỉ hiện khi lá có tín hiệu ấy.
LOI_SACH = {
    "hoa_cong": ("Người nào có Hóa công là có tín hiệu cho thấy có tiềm năng về trí, đức, về sức mạnh nhiều mặt, do đó cũng là "
                 "tín hiệu về Danh giá bao gồm những ân thưởng, vinh dự, đỗ đạt, thăng tiến trong cuộc đời.", 37),
    "thien_nguyen_khi": ("Thiên Nguyên khí là nguyên khí của Trời, chủ về sang trọng.", 38),
    "dia_nguyen_khi": ("Địa Nguyên khí là nguyên khí của Đất, chủ về giàu có.", 38),
    "ca_hai": ("Có cả Thiên Nguyên khí, Địa Nguyên khí là có Giàu Sang, Phú Quý.", 38),
}
# Đo trên 3.000 ngày giờ sinh ngẫu nhiên 1930–2025 (24/12/2026): bao nhiêu phần trăm lá cũng có tín hiệu ấy.
TY_LE_PHAN_TRAM = {"hoa_cong": 63, "thien_nguyen_khi": 59, "dia_nguyen_khi": 63, "ca_hai": 40, "khong_co_gi": 8}


def _loi(khoa: str, co: bool) -> dict:
    """Câu sách kèm trang và tỉ lệ; lá không có tín hiệu thì không kèm câu nào."""
    if not co:
        return {}
    cau, trang = LOI_SACH[khoa]
    return {"loi_sach": cau, "trang": trang, "ty_le": TY_LE_PHAN_TRAM[khoa]}


# Can → quẻ TNK (Thiên Nguyên Khí)
# Convention: Can ↔ trigram theo Lạc Thư (Học Năng)
CAN_TO_TRIGRAM: dict[str, str] = {
    "Giáp": "Càn",   # Mộc dương — Càn (trời)
    "Ất":   "Khôn",  # Mộc âm — Khôn (đất)
    "Bính": "Cấn",   # Hỏa dương — Cấn (núi)
    "Đinh": "Đoài",  # Hỏa âm — Đoài (đầm)
    "Mậu":  "Khảm",  # Thổ dương — Khảm (nước)
    "Kỷ":   "Ly",    # Thổ âm — Ly (lửa)
    "Canh": "Chấn",  # Kim dương — Chấn (sấm)
    "Tân":  "Tốn",   # Kim âm — Tốn (gió)
    "Nhâm": "Càn",   # Thủy dương — Càn (bổ sung)
    "Quý":  "Khôn",  # Thủy âm — Khôn (bổ sung)
}


# Chi → quẻ ĐNK (Địa Nguyên Khí)
# Convention: Chi ↔ trigram theo Hà Đồ
CHI_TO_TRIGRAM: dict[str, str] = {
    "Tý":   "Khảm",   # Thủy
    "Sửu":  "Cấn",    # Thổ
    "Dần":  "Cấn",    # Mộc-Thổ
    "Mão":  "Chấn",   # Mộc
    "Thìn": "Tốn",    # Thổ-Mộc
    "Tỵ":   "Tốn",    # Hỏa
    "Ngọ":  "Ly",     # Hỏa
    "Mùi":  "Khôn",   # Thổ-Hỏa
    "Thân": "Khôn",   # bảng 14 b, tr. 38: Mùi, Thân cùng quẻ Khôn
    "Dậu":  "Đoài",   # Kim
    "Tuất": "Càn",    # Kim-Thổ
    "Hợi":  "Càn",    # Thủy
}


def determine_season_from_month(month: int) -> str:
    """Mùa theo THÁNG dương lịch: chỉ là ước lượng, lệch ở chừng 80 ngày mỗi năm. Dùng `mua_theo_tiet_khi` khi có ngày giờ sinh."""
    if month in (12, 1, 2):
        return "dong"
    if month in (3, 4, 5):
        return "xuan"
    if month in (6, 7, 8):
        return "ha"
    return "thu"


def mua_theo_tiet_khi(so_tiet_khi: int) -> str:
    """Mùa của bảng Hóa công (tr. 37, bảng 14) theo tiết khí đang chạy lúc sinh.

    `so_tiet_khi`: 0 = Đông chí … 6 = Xuân phân … 12 = Hạ chí … 18 = Thu phân (thứ tự của `core.tiet_khi.TEN_TIET_KHI`).
    «Sinh sau Đông Chí, trước Xuân Phân: Khảm. Sau Xuân Phân, trước Hạ Chí: Chấn. Sau Hạ Chí, trước Thu Phân: Li.
    Sau Thu Phân, trước Đông Chí: Đoài.»
    """
    return ("dong", "xuan", "ha", "thu")[(so_tiet_khi % 24) // 6]


def analyze_hoa_cong_nguyen_khi(
    *,
    birth_month: int | None = None,
    year_stem: str,
    year_branch: str,
    structural_trigrams: list[str],
    season: str | None = None,
) -> dict:
    """Phân tích Hóa Công + TNK + ĐNK.

    Args:
        birth_month: tháng sinh dương lịch (1-12)
        year_stem: Can năm sinh (vd "Mậu")
        year_branch: Chi năm sinh (vd "Thìn")
        structural_trigrams: list 4 trigrams trong cấu trúc Hà Lạc
            (Tiên Thiên upper, Tiên Thiên lower, Hậu Thiên upper, Hậu Thiên lower,
             optionally Hỗ Tiên upper/lower, Hỗ Hậu upper/lower)

    Returns: dict result.
    """
    if season is None:
        if birth_month is None:
            raise ValueError("cần `season` (theo tiết khí) hoặc `birth_month`")
        season = determine_season_from_month(birth_month)
    hoa_cong_meta = HOA_CONG_BY_SEASON[season]
    hoa_cong_trigram = hoa_cong_meta["trigram"]
    has_hoa_cong = hoa_cong_trigram in structural_trigrams

    # TNK
    tnk_trigram = CAN_TO_TRIGRAM.get(year_stem)
    has_tnk = bool(tnk_trigram and tnk_trigram in structural_trigrams)

    # ĐNK
    dnk_trigram = CHI_TO_TRIGRAM.get(year_branch)
    has_dnk = bool(dnk_trigram and dnk_trigram in structural_trigrams)

    has_both = has_tnk and has_dnk
    co = [ten for ten, x in (("Hóa công", has_hoa_cong), ("Thiên nguyên khí", has_tnk), ("Địa nguyên khí", has_dnk)) if x]
    verdict = ("Có " + ", ".join(co)) if co else "Không có Hóa công, Thiên nguyên khí, Địa nguyên khí"

    return {
        "hoa_cong": {
            "season": season,
            "trigram": hoa_cong_trigram,
            "tuong": hoa_cong_meta["tuong"],
            "tiet_khi": hoa_cong_meta["tiet_khi"],
            "present": has_hoa_cong,
            "narrative": hoa_cong_meta["narrative"] + (
                f" Cấu trúc có quẻ {hoa_cong_trigram}: có Hóa công." if has_hoa_cong
                else f" Cấu trúc không có quẻ {hoa_cong_trigram}: không có Hóa công."),
            **_loi("hoa_cong", has_hoa_cong),
        },
        "thien_nguyen_khi": {
            "year_stem": year_stem,
            "trigram": tnk_trigram,
            "present": has_tnk,
            "narrative": (
                f"Can năm {year_stem} ứng quẻ {tnk_trigram} (bảng 14 b, tr. 38). "
                + (f"Cấu trúc có quẻ {tnk_trigram}: có Thiên nguyên khí." if has_tnk
                   else f"Cấu trúc không có quẻ {tnk_trigram}: không có Thiên nguyên khí.")
            ),
            **_loi("thien_nguyen_khi", has_tnk),
        },
        "dia_nguyen_khi": {
            "year_branch": year_branch,
            "trigram": dnk_trigram,
            "present": has_dnk,
            "narrative": (
                f"Chi năm {year_branch} ứng quẻ {dnk_trigram} (bảng 14 b, tr. 38). "
                + (f"Cấu trúc có quẻ {dnk_trigram}: có Địa nguyên khí." if has_dnk
                   else f"Cấu trúc không có quẻ {dnk_trigram}: không có Địa nguyên khí.")
            ),
            **_loi("dia_nguyen_khi", has_dnk),
        },
        "verdict": verdict,
        "has_phu_quy_song_toan": has_both,
        "ca_hai": _loi("ca_hai", has_both),
        "paradigm_guard": (
            "Đây là lời sách về tín hiệu của cấu trúc, không phải lời đoán giàu nghèo. Tỉ lệ ghi bên cạnh cho thấy "
            "rất nhiều lá cùng có tín hiệu ấy; chỉ chừng 8% số lá không có tín hiệu nào."
        ),
        "source": "Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người», tr. 37–38",
    }
