"""Hồi quy Đợt 137 (P0 an toàn tâm lý): gỡ ngôn từ tự sát/tử vong/định mệnh cứng & lỗi chính tả ở phu_the_partner_traits.py."""

from __future__ import annotations

import re
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.phu_the_partner_traits import build_partner_traits

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "engine/tu_vi/phu_the_partner_traits.py"
FORBIDDEN = re.compile(
    r"tự sát|tự tử|chết ở xứ người|BẠO NGƯỢC|dễ LY DỊ|NGƯỜI THỨ BA xen vào|dễ sinh ngoại tình|dễ ngoại tình|không chế chồng|li dị / góa",
    re.I,
)


def test_dot137_partner_traits_no_self_harm_or_fatalism() -> None:
    text = SRC.read_text(encoding="utf-8")
    hits = FORBIDDEN.findall(text)
    assert not hits, f"Vẫn còn ngôn từ nguy hại/định mệnh/lỗi gõ: {hits}"
    assert "'khống chế chồng'" in text
    assert "hỗ trợ chuyên môn khi cần" in text
    assert "giữ cân bằng sức khỏe tinh thần" in text


def test_dot137_build_partner_traits_live_safe() -> None:
    # Quét 144 tổ hợp (m=1..12, h=0..11) kiểm tra output trực tiếp sạch cụm cấm
    branches = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
    for m in range(1, 13):
        for hb in branches:
            ls = cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch=hb,
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            res = build_partner_traits(ls, gender="nam")
            blob = str(res)
            assert not FORBIDDEN.search(blob), f"Output API còn cụm cấm: {blob[:200]}"
