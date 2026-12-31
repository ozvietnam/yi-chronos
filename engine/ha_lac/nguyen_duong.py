"""Hào nguyên đường của quẻ Tiên thiên, theo Xuân Cang, «Tám chữ Hà Lạc», tr. 33–36.

Phép của sách (tr. 33–34):
- Giờ khí Dương là Tý, Sửu, Dần, Mão, Thìn, Tỵ: đếm hào Dương, từ dưới lên, bắt đầu từ Tý.
  Giờ khí Âm là Ngọ, Mùi, Thân, Dậu, Tuất, Hợi: đếm hào Âm, từ dưới lên, bắt đầu từ Ngọ.
- Quẻ có 1, 2 hay 3 hào cùng tính với giờ: đếm HAI lần trên các hào ấy; chưa tới giờ sinh thì «đếm tiếp sang»
  các hào khác tính, từ hào dưới cùng đếm lên.
- Quẻ có 4 hay 5 hào cùng tính: đếm MỘT lần, rồi đếm tiếp sang các hào khác tính.
- Quẻ Thuần Càn, Thuần Khôn: tra bảng 13 (tr. 35–36), tuỳ nam nữ và sinh sau Đông chí hay sau Hạ chí.
  Bảng chép từ ảnh trang sách (bản máy đọc bị lộn cột).
"""

from __future__ import annotations

import unicodedata

from .constants import YANG_BRANCHES, YIN_BRANCHES

TRANG_NGUYEN_DUONG = "33–36"
_BRANCH_NORM = {
    unicodedata.normalize("NFC", b).casefold(): b
    for b in (*YANG_BRANCHES, *YIN_BRANCHES)
}
_BRANCH_NORM["tị"] = "Tỵ"


def hour_branch_rank(hour_branch: str) -> tuple[int, bool]:
    """Return (rank 1..6, is_yang_hour) for a given hour branch."""
    hb = _BRANCH_NORM.get(unicodedata.normalize("NFC", hour_branch or "").strip().casefold(), hour_branch)
    if hb in YANG_BRANCHES:
        return YANG_BRANCHES.index(hb) + 1, True
    if hb in YIN_BRANCHES:
        return YIN_BRANCHES.index(hb) + 1, False
    raise ValueError(f"Unknown hour branch: {hour_branch!r}")


def _que_thuan(la_can: bool, rank: int, is_yang_hour: bool, gender: str | None, sau_dong_chi: bool | None) -> tuple[int, str]:
    """Bảng 13 a, b, c (tr. 35–36).

    Xếp thuận: giờ khí Dương ở hào 1, 2, 3 (Tý Mão hào 1, Sửu Thìn hào 2, Dần Tỵ hào 3); giờ khí Âm ở hào 4, 5, 6
    (Ngọ Dậu hào 4, Mùi Tuất hào 5, Thân Hợi hào 6). Xếp nghịch: giờ khí Dương ở hào 6, 5, 4; giờ khí Âm ở hào 3, 2, 1.
    - Càn của nam, Khôn của nữ (bảng 13 a): xếp thuận.
    - Càn của nữ (bảng 13 b): sau Đông chí, trước Hạ chí thì xếp nghịch; sau Hạ chí, trước Đông chí thì xếp thuận.
    - Khôn của nam (bảng 13 c): sau Hạ chí, trước Đông chí thì xếp nghịch; sau Đông chí, trước Hạ chí thì xếp thuận.
    """
    gender = unicodedata.normalize("NFC", gender or "").strip().casefold() if gender is not None else None
    if gender not in ("nam", "nữ"):
        raise ValueError("Quẻ Thuần Càn, Thuần Khôn cần biết nam hay nữ để tìm nguyên đường (bảng 13, tr. 35–36)")
    ten = "Thuần Càn" if la_can else "Thuần Khôn"
    if la_can == (gender == "nam"):
        thuan, bang = True, "13 a"
    else:
        if sau_dong_chi is None:
            raise ValueError(f"Quẻ {ten} của {gender} cần biết sinh sau Đông chí hay sau Hạ chí (bảng 13, tr. 35–36)")
        bang = "13 b" if la_can else "13 c"
        thuan = (not sau_dong_chi) if la_can else sau_dong_chi
    buoc = (rank - 1) % 3
    if thuan:
        hao = (1 + buoc) if is_yang_hour else (4 + buoc)
    else:
        hao = (6 - buoc) if is_yang_hour else (3 - buoc)
    mua = "" if bang == "13 a" else (", sinh sau Đông chí và trước Hạ chí" if sau_dong_chi else ", sinh sau Hạ chí và trước Đông chí")
    return hao, f"quẻ {ten} của {gender}{mua}: tra bảng {bang}"


def nguyen_duong_line(
    binary_top_down: str,
    hour_branch: str,
    *,
    gender: str | None = None,
    sau_dong_chi: bool | None = None,
) -> tuple[int, list[str]]:
    """Hào nguyên đường (1..6, đếm từ dưới lên) của quẻ Tiên thiên.

    `gender` và `sau_dong_chi` (True: sinh sau Đông chí, trước Hạ chí) chỉ cần cho quẻ Thuần Càn, Thuần Khôn.
    """
    rank, is_yang_hour = hour_branch_rank(hour_branch)
    khi = "Dương" if is_yang_hour else "Âm"
    nhom = "Tý, Sửu, Dần, Mão, Thìn, Tỵ" if is_yang_hour else "Ngọ, Mùi, Thân, Dậu, Tuất, Hợi"

    if binary_top_down in ("111111", "000000"):
        hao, cach = _que_thuan(binary_top_down == "111111", rank, is_yang_hour, gender, sau_dong_chi)
        return hao, [
            f"rationale: Giờ {hour_branch} là giờ khí {khi}; {cach}, nguyên đường là hào {hao} "
            f"(Xuân Cang, «Tám chữ Hà Lạc», tr. 35–36)."
        ]

    bit = "1" if is_yang_hour else "0"
    cung = [6 - i for i in range(5, -1, -1) if binary_top_down[i] == bit]     # hào cùng tính với giờ, từ dưới lên
    khac = [6 - i for i in range(5, -1, -1) if binary_top_down[i] != bit]     # hào khác tính, từ dưới lên
    so_lan = 2 if len(cung) <= 3 else 1
    day = cung * so_lan + khac
    hao = day[rank - 1]
    sang = rank > len(cung) * so_lan
    return hao, [
        f"rationale: Giờ {hour_branch} là giờ khí {khi}, thứ {rank} trong {nhom}. Quẻ có {len(cung)} hào {khi} "
        f"(hào {', '.join(map(str, cung))}), nên đếm {'hai lần' if so_lan == 2 else 'một lần'} trên các hào ấy"
        + (", chưa tới giờ sinh thì đếm tiếp sang các hào khác tính từ dưới lên" if sang else "")
        + f": nguyên đường là hào {hao} (Xuân Cang, «Tám chữ Hà Lạc», tr. 33–34)."
    ]
