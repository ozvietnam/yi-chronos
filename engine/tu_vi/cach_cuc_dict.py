"""Cách cục dictionary — load 545 cách kinh điển từ thâm nhuần Q1.

Nguồn: `data/yi_publishing/q1_tuvi/master/cach_cuc_index.json`
Build từ Phú Thái Vi (Quyển 1 — Tử Vi Đẩu Số Toàn Thư của Trần Đoàn).

⚠️ ĐỌC THỜI-THẾ-AWARE (Đằng Sơn, Tử Vi Hoàn Toàn Khoa Học Tập 1 Ch.7, đọc 2026-06-23):
   Nhiều cách cục MANG THỜI-THẾ PHONG KIẾN trong lời phán → KHÔNG còn đúng literal.
   VD kinh điển: "Tử Phá mộ cung (Sửu/Mùi) bất trung bất hiếu" = phán thời quân chủ
   chuyên chế (tam cương ngũ thường ép cứng → ai nghịch truyền thống = phản loạn). NAY
   Tử Phá = khuynh hướng đi-ngược-xã-hội: xã hội ổn định→khó đắc ý, hỗn loạn→dễ đắc ý.
   → Cách phán ĐẠO ĐỨC phong kiến (bất trung/bất hiếu/dâm/yểu…) phải đọc theo BỐI CẢNH
   + cá-nhân-hóa (đại-thể→tiểu-thể, Iron #4/#6), KHÔNG áp thẳng làm bản án. Caller hiển
   thị cách cục NÊN kèm cờ cảnh báo này cho cách mang phán-đạo-đức.

⚠️ Từ điển này dựng từ bản PHIÊN ÂM của Quyển 1, có chỗ hiểu ngược nghĩa (ví dụ «七杀破军专依羊铃之虐»). Chỉ dùng để tra tên.
   Muốn biết một lá số có cách nào thì dùng `cach_cuc_sach.ghep` (điều kiện chép từ chữ Hán). Hàm `match_cach_in_chart`
   từng ở đây đã bỏ ngày 2026-12-23: nó gom sao cả 12 cung rồi đếm tên trùng, nên lá nào cũng ra cùng 30 cách (ADR-0015).

    from engine.tu_vi.cach_cuc_dict import load_dictionary, lookup_by_name
"""
from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

DICT_PATH = Path(
    "/Users/ozvietnamdesktop/Desktop/yi/data/yi_publishing/q1_tuvi/master/cach_cuc_index.json"
)


@lru_cache(maxsize=1)
def load_dictionary() -> dict[str, dict]:
    """Load 545 cách cục. Lazy + cached. Returns dict[name → entry]."""
    if not DICT_PATH.exists():
        logger.warning(f"cach_cuc_dict not found at {DICT_PATH}")
        return {}
    try:
        return json.loads(DICT_PATH.read_text())
    except Exception as e:
        logger.error(f"failed to load cach_cuc_dict: {e}")
        return {}


def all_entries() -> list[dict]:
    """All entries as list, sorted by occurrences desc (most important first)."""
    d = load_dictionary()
    return sorted(d.values(), key=lambda x: x.get("occurrences", 0), reverse=True)


def lookup_by_name(name: str) -> Optional[dict]:
    """Exact or fuzzy lookup by name."""
    d = load_dictionary()
    if name in d:
        return d[name]
    # Fuzzy: case-insensitive contains
    nlow = name.lower().strip()
    for k, v in d.items():
        if nlow in k.lower() or k.lower() in nlow:
            return v
    return None


def by_level(cap_do: str) -> list[dict]:
    """Filter by cấp độ: 'thượng' | 'trung' | 'hạ' | 'phá cách' | 'tạp'."""
    d = load_dictionary()
    return [v for v in d.values() if v.get("cap_do") == cap_do]


def top_n(n: int = 20) -> list[dict]:
    """Top N cách cục theo occurrences (xuất hiện nhiều = quan trọng)."""
    return all_entries()[:n]


# ─── Tên sao ─────────────────────────────────────────────────────────────────

# 14 chính tinh (canonical names)
CHINH_TINH = (
    "Tử Vi", "Thiên Phủ", "Thái Dương", "Thái Âm",
    "Thiên Cơ", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh",
    "Tham Lang", "Cự Môn", "Thiên Tướng", "Thiên Lương",
    "Thất Sát", "Phá Quân",
)

# Sao phụ + sát quan trọng được Phú Thái Vi đề cập nhiều
PHU_SAT_TINH = (
    "Tả Phụ", "Hữu Bật", "Văn Xương", "Văn Khúc",
    "Thiên Khôi", "Thiên Việt",
    "Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh",
    "Địa Không", "Địa Kiếp", "Lộc Tồn", "Thiên Mã",
)

HOA = ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ")

ALL_STARS = CHINH_TINH + PHU_SAT_TINH + HOA


def stats() -> dict:
    """Quick stats về dictionary."""
    d = load_dictionary()
    if not d:
        return {"total": 0}
    from collections import Counter
    levels = Counter(v.get("cap_do", "?") for v in d.values())
    return {
        "total": len(d),
        "by_level": dict(levels),
        "top_5_occurrences": [
            {"ten": v["ten"], "cap_do": v.get("cap_do"), "occurrences": v.get("occurrences", 0)}
            for v in all_entries()[:5]
        ],
    }
