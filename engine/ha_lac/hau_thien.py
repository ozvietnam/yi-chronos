"""Quẻ Hậu thiên, theo Xuân Cang, «Tám chữ Hà Lạc», tr. 36.

«a - Đảo quẻ Nội Tiên Thiên thành quẻ Ngoại Hậu Thiên, quẻ Ngoại Tiên Thiên thành quẻ Nội Hậu Thiên.
b - Hào Nguyên Đường đi theo sang quẻ Hậu Thiên, Âm biến thành Dương, hoặc Dương thành Âm.»

Nên hào nguyên đường của quẻ Hậu thiên là chính hào ấy sau khi đổi chỗ: hào 1, 2, 3 thành hào 4, 5, 6 và ngược lại.
Sách không nêu ngoại lệ nào cho các quẻ Khảm, Truân, Kiển. Mười một cấu trúc làm sẵn trong sách (tr. 40, 451–583)
đều ra đúng theo hai câu trên.
"""

from __future__ import annotations

from core.hexagram import get_hexagram_by_binary

from .quai_assembly import TRIGRAM_BINARY, HexagramRef


# Inverse map: 3-bit binary → trigram name
BINARY_TO_TRIGRAM: dict[str, str] = {v: k for k, v in TRIGRAM_BINARY.items()}


def _flip_line(binary_top_down: str, line_position_1based: int) -> str:
    """Flip the polarity of one yao (1-indexed bottom-up) in a top-down binary string."""
    idx = 6 - line_position_1based   # bottom = string index 5, top = index 0
    chars = list(binary_top_down)
    chars[idx] = "1" if chars[idx] == "0" else "0"
    return "".join(chars)


def derive_hau_thien(
    tien_thien: HexagramRef,
    nguyen_duong_tien: int,
    hour_branch: str,
) -> tuple[HexagramRef, int, list[str]]:
    """Derive Hậu thiên from Tiên thiên + nguyên đường.

    Returns (HexagramRef, nguyen_duong_hau_thien, notes).
    """
    notes: list[str] = []
    tien_bin = tien_thien.binary_top_down

    # Step 1: flip nguyên đường line.
    flipped = _flip_line(tien_bin, nguyen_duong_tien)

    # Step 2: swap upper and lower trigrams.
    new_upper = flipped[3:6]   # old lower becomes new upper
    new_lower = flipped[0:3]   # old upper becomes new lower
    new_binary = new_upper + new_lower

    new_upper_name = BINARY_TO_TRIGRAM[new_upper]
    new_lower_name = BINARY_TO_TRIGRAM[new_lower]
    hex_obj = get_hexagram_by_binary(new_binary)

    hau_thien = HexagramRef(
        king_wen_index=hex_obj.king_wen_index,
        name_vi=hex_obj.name_vi,
        binary_top_down=new_binary,
        upper_trigram=new_upper_name,
        lower_trigram=new_lower_name,
        tien_number_reduced=tien_thien.tien_number_reduced,
        dia_number_reduced=tien_thien.dia_number_reduced,
        upper_source="derived_from_tien_thien",
        notes=notes,
    )

    # Hào nguyên đường đi theo quẻ đơn của nó sang chỗ mới (tr. 36, câu b).
    nguyen_duong_hau = nguyen_duong_tien + 3 if nguyen_duong_tien <= 3 else nguyen_duong_tien - 3
    notes.append(
        f"rationale: Hào nguyên đường Tiên thiên (hào {nguyen_duong_tien}) đổi âm dương rồi đi theo quẻ đơn của nó sang "
        f"quẻ Hậu thiên, thành hào {nguyen_duong_hau} (Xuân Cang, «Tám chữ Hà Lạc», tr. 36)."
    )

    return hau_thien, nguyen_duong_hau, notes
