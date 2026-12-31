# -*- coding: utf-8 -*-
"""Bảng Hạc Thần (鶴神) 60 Hoa Giáp chuẩn *Hiệp Kỷ Biện Phương Thư* / *Ngọc Hạp Ký* (`PUBLIC-DOMAIN`, `0-LLM`).

Tách bạch hoàn toàn khỏi bảng 10 Thiên Can (`hy_than` / `tai_than`) vì *Hạc Thần*
an theo chu kỳ **60 Lục Thập Hoa Giáp** (`44` ngày hạ giới tuần du 8 phương + `16` ngày tại thiên):

> 鶴神占位知何地，己酉原來東北方；
> 乙卯正東住五日，庚申卻向巽中藏；
> 丙寅南方為本位，辛未西南是故鄉；
> 丁丑西方騎白馬，壬午乘龍到乾方；
> 戊子正北面南坐，癸巳依舊上天堂；
> 上方一十單六日，四十四日在下方。

*(Phát hiện kèm: hàm `crane_god()` trong bản vendored `kinqimen.py:315-320` bị lỗi
chưa làm phẳng danh sách và dùng `range(0, 8)` nên chỉ sinh `8/60` khoá sai kiểu list.)*
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date, datetime
import unicodedata
from typing import Any

from core import doi_gio
from engine.phong_thuy.trach_nhat import _parse_iso_date, analyze_trach_nhat_day

STEMS_VI: tuple[str, ...] = (
    "Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý",
)
BRANCHES_VI: tuple[str, ...] = (
    "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
)
STEMS_ZH: tuple[str, ...] = ("甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸")
BRANCHES_ZH: tuple[str, ...] = ("子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥")

# 60 Lục Thập Hoa Giáp (0 = Giáp Tý .. 59 = Quý Hợi)
JIAZI_60_ZH: tuple[str, ...] = tuple(
    f"{STEMS_ZH[i % 10]}{BRANCHES_ZH[i % 12]}" for i in range(60)
)
JIAZI_60_VI: tuple[str, ...] = tuple(
    f"{STEMS_VI[i % 10]} {BRANCHES_VI[i % 12]}" for i in range(60)
)

# 9 đoạn liên tiếp bắt đầu từ 庚申 (index 56), tổng đúng 6+5+6+5+6+5+16+6+5 = 60 ngày
HAC_THAN_SEGMENTS: tuple[tuple[str, str, str, int], ...] = (
    ("巽", "Tốn", "Đông Nam", 6),     # 庚申..乙丑
    ("離", "Ly", "Chính Nam", 5),     # 丙寅..庚午
    ("坤", "Khôn", "Tây Nam", 6),     # 辛未..丙子
    ("兌", "Đoài", "Chính Tây", 5),   # 丁丑..辛巳
    ("乾", "Càn", "Tây Bắc", 6),      # 壬午..丁亥
    ("坎", "Khảm", "Chính Bắc", 5),   # 戊子..壬辰
    ("天", "Thiên", "Tại thiên", 16), # 癸巳..戊申 (không đóng phương hạ giới)
    ("艮", "Cấn", "Đông Bắc", 6),     # 己酉..甲寅
    ("震", "Chấn", "Chính Đông", 5),  # 乙卯..己未
)


@dataclass(frozen=True)
class HacThanEntry:
    pillar_zh: str
    pillar_vi: str
    gua_zh: str
    gua_vi: str
    direction_vi: str
    in_heaven: bool
    segment_days: int
    segment_start_vi: str
    segment_end_vi: str
    epistemic_tier: str = "TIER_C_HERITAGE_CONSENSUS"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _build_table() -> tuple[dict[str, HacThanEntry], dict[str, HacThanEntry]]:
    start_idx = JIAZI_60_ZH.index("庚申")  # 56
    by_zh: dict[str, HacThanEntry] = {}
    by_vi: dict[str, HacThanEntry] = {}
    offset = 0
    for gua_zh, gua_vi, dir_vi, length in HAC_THAN_SEGMENTS:
        seg_start = JIAZI_60_VI[(start_idx + offset) % 60]
        seg_end = JIAZI_60_VI[(start_idx + offset + length - 1) % 60]
        for k in range(length):
            idx = (start_idx + offset + k) % 60
            entry = HacThanEntry(
                pillar_zh=JIAZI_60_ZH[idx],
                pillar_vi=JIAZI_60_VI[idx],
                gua_zh=gua_zh,
                gua_vi=gua_vi,
                direction_vi=dir_vi,
                in_heaven=(gua_zh == "天"),
                segment_days=length,
                segment_start_vi=seg_start,
                segment_end_vi=seg_end,
            )
            by_zh[entry.pillar_zh] = entry
            by_vi[entry.pillar_vi] = entry
        offset += length
    assert offset == 60 and len(by_zh) == 60 and len(by_vi) == 60
    return by_zh, by_vi


def _normalize_pillar_vi(raw: str) -> str:
    """Chuẩn hóa trụ ngày tiếng Việt (NFC, gộp khoảng trắng, chữ thường, 'Tị' -> 'Tỵ')."""
    parts = unicodedata.normalize("NFC", raw or "").split()
    if len(parts) == 2 and parts[1].casefold() == "tị":
        parts[1] = "tỵ"
    return " ".join(parts).casefold()


HAC_THAN_BY_ZH, HAC_THAN_BY_VI = _build_table()
_HAC_THAN_BY_VI_NORM: dict[str, HacThanEntry] = {
    _normalize_pillar_vi(k): v for k, v in HAC_THAN_BY_VI.items()
}


def lookup_hac_than(day_pillar: str) -> HacThanEntry:
    """Tra *Hạc Thần* theo trụ ngày Hoa Giáp (nhận `'Bính Thìn'`, NFD, `'Ất Tị'` hoặc `'丙辰'`)."""
    key_zh = unicodedata.normalize("NFC", day_pillar or "").strip()
    if key_zh in HAC_THAN_BY_ZH:
        return HAC_THAN_BY_ZH[key_zh]
    key_vi = _normalize_pillar_vi(day_pillar)
    if key_vi in _HAC_THAN_BY_VI_NORM:
        return _HAC_THAN_BY_VI_NORM[key_vi]
    raise ValueError(f"Trụ ngày không thuộc 60 Hoa Giáp: '{day_pillar}'")


def hac_than_for_date(iso_date: str | date, timezone: str = "Asia/Ho_Chi_Minh") -> dict[str, Any]:
    """Tra *Hạc Thần* cho ngày dương lịch cụ thể (dùng `core.doi_gio` chuẩn `ADR-0040`).

    Từ chối `datetime` (tránh cắt giờ âm thầm quanh ranh giới 23:xx); truyền `date` hoặc chuỗi `YYYY-MM-DD`.
    """
    if isinstance(iso_date, datetime):
        raise ValueError("hac_than_for_date chỉ nhận date hoặc chuỗi YYYY-MM-DD, không nhận datetime")
    d = _parse_iso_date(iso_date) if isinstance(iso_date, str) else iso_date
    tz_norm = doi_gio.mui_dung(datetime(d.year, d.month, d.day, 12, 0), timezone)
    day_info = analyze_trach_nhat_day(d, timezone=tz_norm)
    day_pillar = day_info["can_chi"]["day"]
    entry = lookup_hac_than(day_pillar)
    return {
        "date": d.isoformat(),
        "timezone": tz_norm,
        "day_pillar_vi": entry.pillar_vi,
        "day_pillar_zh": entry.pillar_zh,
        "hac_than": entry.to_dict(),
        "note_vi": (
            "Hạc Thần tại thiên (16 ngày 癸巳→戊申): theo cổ tịch không đóng phương kỵ dưới đất."
            if entry.in_heaven
            else f"Hạc Thần đóng phương {entry.direction_vi} ({entry.gua_vi}/{entry.gua_zh}, quy ước văn hóa truyền thống — tham khảo khi xuất hành/tu tạo)."
        ),
        "license_scope": "PUBLIC-DOMAIN",
    }
