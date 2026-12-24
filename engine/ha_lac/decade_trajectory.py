"""Decade trajectory — life-stage walk through 12 lines (6 Tiên thiên + 6 Hậu thiên).

Convention:
- Each yang line = 9 years, each yin line = 6 years.
- Walk starts at the NGUYÊN ĐƯỜNG line of Tiên thiên at age 1, goes up; after line 6 it wraps to line 1
  until all six lines are used, then does the same on Hậu thiên from ITS nguyên đường.
  Nguồn: Xuân Cang «Bát Tự Hà Lạc và Quỹ Đạo Đời Người» tr.39 (mục b, c) và tr.41; Hoàng Tuấn
  «Kinh Dịch và Hệ Nhị Phân» tr.531 (mục 13), tr.583–584 (ví dụ trọn mười hai chặng: quẻ Hoán sang
  quẻ Tốn). Số trang là trang tệp quét.
  Trước 2026-12-23 máy khởi từ hào 1: tuổi của mọi chặng sai, trừ khi nguyên đường đúng là hào 1.
- Total span depends on hexagram parity composition (72 to 108 years).
- The nguyên đường line of each hexagram is the dominant/key decade.
"""

from __future__ import annotations

from .constants import YEARS_PER_YANG_YAO, YEARS_PER_YIN_YAO


def build_trajectory(
    tien_binary: str,
    hau_binary: str,
    nguyen_duong_tien: int,
    nguyen_duong_hau: int,
    start_age: int = 1,
) -> list[dict]:
    """Build the 12-line decade trajectory.

    Returns a list of 12 dicts, each:
        {
          "stage_index": 1..12,
          "hexagram": "tien" / "hau",
          "line_position": 1..6,
          "polarity": "yang" / "yin",
          "years_span": 9 or 6,
          "age_start": int,
          "age_end": int,
          "is_nguyen_duong": bool,
          "label": str  # Vietnamese description
        }
    """
    out: list[dict] = []
    current_age = start_age

    def _add(stage_idx: int, hex_label: str, binary_top_down: str, line_pos: int,
             nguyen_duong_pos: int) -> None:
        nonlocal current_age
        # Convert top-down binary index for this line position.
        # Line pos 1 = bottom = string index 5; line pos 6 = top = index 0.
        idx = 6 - line_pos
        bit = binary_top_down[idx]
        polarity = "yang" if bit == "1" else "yin"
        years = YEARS_PER_YANG_YAO if bit == "1" else YEARS_PER_YIN_YAO
        is_nd = line_pos == nguyen_duong_pos
        out.append({
            "stage_index": stage_idx,
            "hexagram": hex_label,
            "line_position": line_pos,
            "polarity": polarity,
            "years_span": years,
            "age_start": current_age,
            "age_end": current_age + years - 1,
            "is_nguyen_duong": is_nd,
            "label": (
                f"{'Tiên thiên' if hex_label == 'tien' else 'Hậu thiên'} hào {line_pos} "
                f"({'hào dương' if polarity == 'yang' else 'hào âm'}, {years} năm)"
                + (" — Nguyên đường" if is_nd else "")
            ),
        })
        current_age += years

    stage = 1
    for ten, nhi_phan, nd in (("tien", tien_binary, nguyen_duong_tien), ("hau", hau_binary, nguyen_duong_hau)):
        for buoc in range(6):
            _add(stage, ten, nhi_phan, (nd - 1 + buoc) % 6 + 1, nd)
            stage += 1

    return out
