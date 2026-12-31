"""Assemble Tiên thiên hexagram from reduced Thiên/Địa numbers.

Rules (Xuân Cang, «Tám chữ Hà Lạc», tr. 31–32):
- Number → trigram via bảng mã số quẻ (1=Khảm, 2=Khôn, ..., 9=Ly); số 5 theo Luật Tam nguyên.
- Upper/lower assignment by gender × year-stem polarity:
    * Dương nam / Âm nữ: Thiên → upper, Địa → lower
    * Âm nam / Dương nữ: Địa → upper, Thiên → lower
"""

from __future__ import annotations

import unicodedata
from dataclasses import asdict, dataclass

from core.hexagram import get_hexagram_by_binary

from .constants import (
    NAM_DAU_THUONG_NGUYEN,
    NUMBER_TO_TRIGRAM,
    TEN_NGUYEN,
    TRANG_TAM_NGUYEN,
    YANG_STEMS,
)


# Top-down 3-bit binary per trigram (matches core.hexagram convention)
TRIGRAM_BINARY: dict[str, str] = {
    "Càn":  "111",
    "Đoài": "011",
    "Ly":   "101",
    "Chấn": "001",
    "Tốn":  "110",
    "Khảm": "010",
    "Cấn":  "100",
    "Khôn": "000",
}


@dataclass(frozen=True)
class HexagramRef:
    """A hexagram with full provenance for Hà Lạc."""

    king_wen_index: int
    name_vi: str
    binary_top_down: str
    upper_trigram: str
    lower_trigram: str
    tien_number_reduced: int   # 1..9
    dia_number_reduced: int
    upper_source: str          # 'thien' or 'dia'
    notes: list[str]           # ghi chú (ví dụ mã số 5 theo Luật Tam nguyên)

    def to_dict(self) -> dict:
        return asdict(self)


def nguyen_cua_nam(nam_can_chi: int) -> int:
    """0 = Thượng nguyên, 1 = Trung nguyên, 2 = Hạ nguyên (tr. 29). `nam_can_chi`: năm dương lịch mà năm can chi ấy bắt đầu."""
    return ((nam_can_chi - NAM_DAU_THUONG_NGUYEN) % 180) // 60


def _norm_gender(gender: str) -> str:
    return unicodedata.normalize("NFC", gender).strip().casefold() if isinstance(gender, str) else ""


def que_cua_so_5(nguyen: int, gender: str, year_is_yang: bool) -> str:
    """Luật Tam nguyên cho mã số 5 (tr. 32).

    «Nếu chủ thể sinh vào Thượng nguyên thì không kể tuổi Âm hay Dương, cứ Nam là quẻ Cấn, nữ là Khôn.
    Sinh vào Hạ nguyên, không kể tuổi Âm Dương, Nam là Ly. Nữ là Đoài.
    Sinh vào Trung nguyên: Dương Nam, Âm nữ là Cấn; Dương Nữ, Âm Nam là Khôn.»
    """
    nam = _norm_gender(gender) == "nam"
    if nguyen == 0:
        return "Cấn" if nam else "Khôn"
    if nguyen == 2:
        return "Ly" if nam else "Đoài"
    return "Cấn" if nam == year_is_yang else "Khôn"


def number_to_trigram(n: int, *, nguyen: int | None, gender: str, year_is_yang: bool, notes: list[str]) -> str:
    """Đổi mã số 1..9 thành quẻ đơn; số 5 theo Luật Tam nguyên."""
    if n == 5:
        if nguyen is None:
            raise ValueError("Mã số 5 cần biết năm sinh thuộc nguyên nào (Luật Tam nguyên, tr. 32)")
        g = _norm_gender(gender)
        que = que_cua_so_5(nguyen, g, year_is_yang)
        tuoi = ("dương " if year_is_yang else "âm ") + g
        notes.append(
            f"Mã số 5 không ứng với quẻ nào trong bảng, nên lấy quẻ theo Luật Tam nguyên: sinh vào {TEN_NGUYEN[nguyen]}, "
            f"{tuoi}, lấy quẻ {que} (Xuân Cang, «Tám chữ Hà Lạc», tr. {TRANG_TAM_NGUYEN})."
        )
        return que
    if n not in NUMBER_TO_TRIGRAM:
        raise ValueError(f"Cannot map number {n} to trigram")
    return NUMBER_TO_TRIGRAM[n]


def assemble_tien_thien(
    pools_tien_reduced: int,
    pools_dia_reduced: int,
    year_stem: str,
    gender: str,
    nguyen: int | None = None,
) -> HexagramRef:
    """Build the Tiên thiên (先天) hexagram from number pools and birth metadata.

    `nguyen` (0, 1, 2 = Thượng, Trung, Hạ nguyên) chỉ cần khi có mã số 5.
    """
    notes: list[str] = []
    g = _norm_gender(gender)
    year_is_yang = year_stem in YANG_STEMS
    doi = dict(nguyen=nguyen, gender=g, year_is_yang=year_is_yang, notes=notes)

    # Dương nam, âm nữ: trị số Dương ở hàng trên (quẻ thượng); âm nam, dương nữ: trị số Âm ở hàng trên (tr. 31).
    if (year_is_yang and g == "nam") or (not year_is_yang and g == "nữ"):
        upper_source = "thien"
        upper_trigram = number_to_trigram(pools_tien_reduced, **doi)
        lower_trigram = number_to_trigram(pools_dia_reduced, **doi)
    else:
        upper_source = "dia"
        upper_trigram = number_to_trigram(pools_dia_reduced, **doi)
        lower_trigram = number_to_trigram(pools_tien_reduced, **doi)

    upper_bin = TRIGRAM_BINARY[upper_trigram]
    lower_bin = TRIGRAM_BINARY[lower_trigram]
    binary = upper_bin + lower_bin
    hex_obj = get_hexagram_by_binary(binary)

    return HexagramRef(
        king_wen_index=hex_obj.king_wen_index,
        name_vi=hex_obj.name_vi,
        binary_top_down=binary,
        upper_trigram=upper_trigram,
        lower_trigram=lower_trigram,
        tien_number_reduced=pools_tien_reduced,
        dia_number_reduced=pools_dia_reduced,
        upper_source=upper_source,
        notes=notes,
    )
