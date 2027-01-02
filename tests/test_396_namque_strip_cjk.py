# -*- coding: utf-8 -*-
"""Regression tests cho Ca 396 mục [6]: /api/hoang-cuc/nam-que-strip.svg.

Xác nhận trên nhánh hiện tại (sau #1959 nâng sàn now=2027 và #2090 chuyển chữ Hán
phồn thể cho engine/hoang_cuc/*, vốn chưa có mặt trên live Wave 51 @ bcb324387):
1. SVG trả về parse XML hợp lệ trên toàn bộ dải 120+ năm (birth 1900..2083).
2. Toàn bộ 64 tên quẻ Tiên Thiên, 60 quẻ giá trị, chú giải và nguồn trong
   engine/hoang_cuc/*.py đều là chữ Hán phồn thể (0 chữ giản thể; giữ nguyên 丑/乾).
3. Mặc định tham số `now` của `/api/hoang-cuc/nam-que-strip.svg` luôn >= 2027
   và vẫn tôn trọng năm truyền tường minh (vd. `now=2026`).
"""
from __future__ import annotations

from datetime import datetime as _RealDatetime
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api import hoang_cuc
from engine.hoang_cuc.khoi_so import PURE, XIANTIAN, chuoi_60_van, co_che
from engine.hoang_cuc.nam_que import HEX_VI, NAM_QUE_2020_2103, NAM_QUE_CHINH_VAN
from engine.hoang_cuc.nam_que_svg import nam_que_strip_svg

_REPO_ROOT = Path(__file__).resolve().parents[1]
_app = FastAPI()
_app.include_router(hoang_cuc.router)
_client = TestClient(_app)

# 26 ký tự giản thể từng có trong bảng 64 quẻ (trước #2090) + các ký tự giản thể phổ biến
# liên quan Hoàng Cực / Kinh Thế. Không đưa các chữ trùng phồn-giản hoặc chữ chính thể
# như 丑, 乾, 干, 升, 值, 年, 卦, 世.
FORBIDDEN_SIMPLIFIED_CHARS = tuple(
    "壮兑归节损临离丰济贲无随颐复过恒蛊讼涣师遁渐谦晋观剥"
    "贞经极书运会陈抟说数变龟筹图气阳阴时岁历应发体为东长门风鱼鸟龙齐齿实广开乐"
)

EXPECTED_TRADITIONAL_HEXAGRAMS = (
    "復", "遯", "無妄", "臨", "師", "大過", "小過", "隨", "頤", "觀", "離",
    "兌", "豐", "損", "節", "既濟", "未濟", "渙", "漸", "蠱", "訟", "剝",
    "謙", "晉", "大壯", "恆", "歸妹", "賁",
)


def _find_simplified(text: str) -> list[str]:
    return [ch for ch in FORBIDDEN_SIMPLIFIED_CHARS if ch in text]


def _svg_texts(svg: str) -> list[str]:
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg"), f"Root tag không phải SVG: {root.tag}"
    return [el.text for el in root.iter() if el.text]


def test_396_hexagram_tables_and_modules_traditional_only() -> None:
    """Kiểm 64 quẻ Tiên Thiên, 60 quẻ giá trị, bảng nam_que & toàn bộ tệp nguồn."""
    assert len(XIANTIAN) == 64 and len(set(XIANTIAN)) == 64
    assert len(chuoi_60_van()) == 60
    assert set(HEX_VI.keys()) == set(XIANTIAN) - PURE
    assert set(NAM_QUE_CHINH_VAN.values()) <= set(HEX_VI)
    assert set(NAM_QUE_2020_2103.values()) <= set(HEX_VI)

    # Giữ nguyên chữ phồn thể chuẩn, không đổi nhầm 乾 hay 丑.
    assert "乾" in XIANTIAN
    assert "丑" in (_REPO_ROOT / "engine" / "hoang_cuc" / "constants.py").read_text(encoding="utf-8")
    for trad_hex in EXPECTED_TRADITIONAL_HEXAGRAMS:
        assert trad_hex in XIANTIAN, f"Thiếu quẻ phồn thể chuẩn: {trad_hex}"

    # Không có ký tự giản thể trong toàn bộ bảng quẻ, co_che() và tệp nguồn liên quan.
    combined_tables = " ".join(
        [
            *XIANTIAN,
            *chuoi_60_van(),
            *HEX_VI.keys(),
            *NAM_QUE_CHINH_VAN.values(),
            *NAM_QUE_2020_2103.values(),
            str(co_che()),
        ]
    )
    assert _find_simplified(combined_tables) == []
    assert "貞" in str(co_che())

    source_files = [
        _REPO_ROOT / "api" / "hoang_cuc.py",
        *sorted((_REPO_ROOT / "engine" / "hoang_cuc").glob("*.py")),
    ]
    for path in source_files:
        content = path.read_text(encoding="utf-8")
        hits = _find_simplified(content)
        assert hits == [], f"{path.name} còn chữ Hán giản thể: {hits}"


def test_396_nam_que_strip_svg_xml_and_zero_simplified_120_years() -> None:
    """Parse XML + 0 chữ giản thể trên toàn bộ dải >= 120 năm (birth 1900..2083)."""
    for birth in range(1900, 2084):
        svg = nam_que_strip_svg(birth, 2027)
        texts = _svg_texts(svg)
        joined = "\n".join(texts)
        assert "Năm-quẻ đời mình (值年卦)" in joined, f"birth={birth} rơi nhánh fallback"
        hits = _find_simplified(joined)
        assert hits == [], f"birth={birth} còn chữ giản thể trong SVG: {hits}"

    # Kiểm riêng hai mốc mẫu Ca 396 (birth=1990, now=2027 và now=2026).
    texts_2027 = _svg_texts(nam_que_strip_svg(1990, 2027))
    joined_2027 = "\n".join(texts_2027)
    assert "NAY 2027 · 37 tuổi · 遯 Độn" in joined_2027
    assert texts_2027.count("師") == 3
    assert texts_2027.count("大過") == 1
    assert _find_simplified(joined_2027) == []

    texts_2026 = _svg_texts(nam_que_strip_svg(1990, 2026))
    joined_2026 = "\n".join(texts_2026)
    assert "NAY 2026 · 36 tuổi · 師 Sư" in joined_2026
    assert sum(1 for t in texts_2026 if "師" in t) == 4
    assert texts_2026.count("大過") == 1
    assert _find_simplified(joined_2026) == []


def test_396_api_nam_que_strip_default_now_at_least_2027() -> None:
    """Endpoint mặc định now >= 2027, XML hợp lệ, 0 chữ giản thể, tôn trọng explicit now."""
    r_default = _client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990})
    assert r_default.status_code == 200
    assert r_default.headers["content-type"].startswith("image/svg+xml")
    assert r_default.headers.get("x-content-type-options") == "nosniff"
    joined = "\n".join(_svg_texts(r_default.text))
    expected_year = max(2027, _RealDatetime.now().year)
    assert f"NAY {expected_year}" in joined
    assert "NAY 2026" not in joined
    assert _find_simplified(joined) == []

    # Khi đồng hồ hệ thống lùi về 2026, sàn vẫn khóa ở 2027.
    class _FakeDatetime2026(_RealDatetime):
        @classmethod
        def now(cls, tz=None):
            return _RealDatetime(2026, 12, 31, 23, 0, tzinfo=tz)

    with patch.object(hoang_cuc, "datetime", _FakeDatetime2026):
        r_2026_clock = _client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990})
        assert r_2026_clock.status_code == 200
        assert "NAY 2027" in "\n".join(_svg_texts(r_2026_clock.text))

    # Khi đồng hồ hệ thống sang 2028, mặc định tự tiến lên 2028.
    class _FakeDatetime2028(_RealDatetime):
        @classmethod
        def now(cls, tz=None):
            return _RealDatetime(2028, 3, 1, 10, 0, tzinfo=tz)

    with patch.object(hoang_cuc, "datetime", _FakeDatetime2028):
        r_2028_clock = _client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990})
        assert r_2028_clock.status_code == 200
        assert "NAY 2028" in "\n".join(_svg_texts(r_2028_clock.text))

    # Explicit now=2026 vẫn được tôn trọng nhưng hiển thị chữ phồn thể (師 Sư).
    r_explicit = _client.get("/api/hoang-cuc/nam-que-strip.svg", params={"birth": 1990, "now": 2026})
    assert r_explicit.status_code == 200
    joined_explicit = "\n".join(_svg_texts(r_explicit.text))
    assert "NAY 2026 · 36 tuổi · 師 Sư" in joined_explicit
    assert _find_simplified(joined_explicit) == []
