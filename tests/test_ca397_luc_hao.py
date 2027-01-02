"""Regression tests for Ca 397 — Lục Hào Kinh Phòng cổ pháp.

Covers:
1. Quẻ Biến keeps its own Nạp Giáp (Can/Chi/Ngũ Hành) while defining Lục Thân
   against the primary hexagram's Bản Cung element (Hỏa Châu Lâm / Tăng San Bốc Dịch /
   Bốc Phệ Chính Tông) across all 64×64 pairs and live `cast_luc_hao()` calls.
2. Six Beasts (Lục Thú) from hào 1 (Sơ hào) to hào 6 (Thượng hào) by day stem,
   with exact spelling "Câu Trần" for Mậu and safe fallback for empty/invalid stems.
3. Clean Vietnamese `symbol` (with Traditional Hanzi in `symbol_han`), Vietnamese
   `trigger_label_vi`, and no leaked copyright/placeholder/simplified-Hanzi strings
   in `engine/luc_hao/*.py`.
"""

from __future__ import annotations

import unicodedata
from pathlib import Path

import pytest

from engine.luc_hao import SIX_BEASTS, InteractionSignal, cast_luc_hao, six_beasts_for_day_stem
from engine.luc_hao.casting import _line_from_coin_sum
from engine.luc_hao.constants import TIMING_FUNNEL_MATRIX_V2
from engine.luc_hao.jingfang import build_jingfang_scaffold, luc_than_of
from engine.luc_hao.timing import calculate_timing

REPO_ROOT = Path(__file__).resolve().parents[1]
LUC_HAO_DIR = REPO_ROOT / "engine" / "luc_hao"


def test_transformed_truan_to_ty_uses_primary_kham_palace_element():
    """Thủy Lôi Truân (010001, cung Khảm thủy) → Thủy Địa Tỷ (010000, cung Khôn thổ)."""
    primary = build_jingfang_scaffold("010001")
    assert primary.palace_trigram == "Khảm"
    assert primary.palace_element == "thủy"

    transformed_own = build_jingfang_scaffold("010000")
    assert transformed_own.palace_trigram == "Khôn"
    assert transformed_own.palace_element == "thổ"

    transformed_fixed = build_jingfang_scaffold(
        "010000",
        reference_palace_element=primary.palace_element,
    )
    assert transformed_fixed.palace_trigram == "Khôn"
    assert transformed_fixed.palace_element == "thổ"
    assert transformed_fixed.luc_than_palace_element == "thủy"

    # Nạp Giáp (stem, branch, element) of Quẻ Biến stays untouched.
    assert [
        (y["stem"], y["branch"], y["element"]) for y in transformed_fixed.najia_per_yao
    ] == [
        (y["stem"], y["branch"], y["element"]) for y in transformed_own.najia_per_yao
    ]

    # Lục Thân follows Khảm (thủy), NOT Khôn (thổ).
    assert [y["luc_than"] for y in transformed_fixed.najia_per_yao] == [
        "Quan Quỷ",  # hào 1: Ất Mùi (thổ) khắc thủy
        "Thê Tài",   # hào 2: Ất Tỵ (hỏa) bị thủy khắc
        "Tử Tôn",    # hào 3: Ất Mão (mộc) được thủy sinh
        "Phụ Mẫu",   # hào 4: Mậu Thân (kim) sinh thủy
        "Quan Quỷ",  # hào 5: Mậu Tuất (thổ) khắc thủy
        "Huynh Đệ",  # hào 6: Mậu Tý (thủy) đồng hành thủy
    ]


def test_transformed_luc_than_exhaustive_64x64_zero_errors():
    """All 4,096 (primary, transformed) pairs have 0 Lục Thân mismatches (24,576 yào)."""
    primary_scaffolds = {f"{i:06b}": build_jingfang_scaffold(f"{i:06b}") for i in range(64)}
    own_scaffolds = primary_scaffolds

    wrong_pairs = 0
    wrong_yao = 0
    for p_bin, p_sc in primary_scaffolds.items():
        for t_bin, own_sc in own_scaffolds.items():
            t_sc = build_jingfang_scaffold(
                t_bin,
                reference_palace_element=p_sc.palace_element,
            )
            assert t_sc.palace_element == own_sc.palace_element
            assert t_sc.luc_than_palace_element == p_sc.palace_element
            assert [
                (y["stem"], y["branch"], y["element"]) for y in t_sc.najia_per_yao
            ] == [
                (y["stem"], y["branch"], y["element"]) for y in own_sc.najia_per_yao
            ]
            diffs = sum(
                1
                for y in t_sc.najia_per_yao
                if y["luc_than"] != luc_than_of(y["element"], p_sc.palace_element)
            )
            if diffs:
                wrong_pairs += 1
                wrong_yao += diffs

    assert wrong_pairs == 0
    assert wrong_yao == 0


def test_build_jingfang_scaffold_rejects_invalid_reference_palace_element():
    with pytest.raises(ValueError, match="Unknown palace element"):
        build_jingfang_scaffold("111111", reference_palace_element="không-hợp-lệ")


def test_six_beasts_all_ten_stems_and_spelling():
    assert SIX_BEASTS == (
        "Thanh Long",
        "Chu Tước",
        "Câu Trần",
        "Đằng Xà",
        "Bạch Hổ",
        "Huyền Vũ",
    )
    expected_starts = {
        "Giáp": ["Thanh Long", "Chu Tước", "Câu Trần", "Đằng Xà", "Bạch Hổ", "Huyền Vũ"],
        "Ất":   ["Thanh Long", "Chu Tước", "Câu Trần", "Đằng Xà", "Bạch Hổ", "Huyền Vũ"],
        "Bính": ["Chu Tước", "Câu Trần", "Đằng Xà", "Bạch Hổ", "Huyền Vũ", "Thanh Long"],
        "Đinh": ["Chu Tước", "Câu Trần", "Đằng Xà", "Bạch Hổ", "Huyền Vũ", "Thanh Long"],
        "Mậu":  ["Câu Trần", "Đằng Xà", "Bạch Hổ", "Huyền Vũ", "Thanh Long", "Chu Tước"],
        "Kỷ":   ["Đằng Xà", "Bạch Hổ", "Huyền Vũ", "Thanh Long", "Chu Tước", "Câu Trần"],
        "Canh": ["Bạch Hổ", "Huyền Vũ", "Thanh Long", "Chu Tước", "Câu Trần", "Đằng Xà"],
        "Tân":  ["Bạch Hổ", "Huyền Vũ", "Thanh Long", "Chu Tước", "Câu Trần", "Đằng Xà"],
        "Nhâm": ["Huyền Vũ", "Thanh Long", "Chu Tước", "Câu Trần", "Đằng Xà", "Bạch Hổ"],
        "Quý":  ["Huyền Vũ", "Thanh Long", "Chu Tước", "Câu Trần", "Đằng Xà", "Bạch Hổ"],
    }
    for stem, expected in expected_starts.items():
        actual = six_beasts_for_day_stem(stem)
        assert actual == expected
        assert "Câu Trận" not in actual

    # NFD / lowercase / whitespace normalization
    assert six_beasts_for_day_stem(unicodedata.normalize("NFD", "  mậu ")) == expected_starts["Mậu"]
    # Safe fallback for missing/invalid stem
    assert six_beasts_for_day_stem(None) == []
    assert six_beasts_for_day_stem("") == []
    assert six_beasts_for_day_stem("KhôngCó") == []


def test_cast_luc_hao_41_moving_cases_fix_luc_than_and_attach_luc_thu():
    """Verify ≥41 real moving casts have 0 Lục Thân errors and full Lục Thú."""
    moving_checked = 0
    seen_stems: set[str] = set()
    i = 0
    while moving_checked < 41:
        day = 1 + (i % 28)
        month = 1 + ((i // 28) % 12)
        r = cast_luc_hao(
            datetime_local=f"2026-{month:02d}-{day:02d}T10:30:00",
            timezone="Asia/Ho_Chi_Minh",
            question_text=f"Kiểm chứng Ca 397 #{i}",
            interaction=InteractionSignal(
                hold_duration_ms=800 + i * 17,
                move_event_count=3 + (i % 9),
                path_length_px=120.0 + i * 3.5,
                release_timestamp_ms=1720000000000 + i * 131,
            ),
        )
        i += 1
        if not r["moving_lines"]:
            continue
        moving_checked += 1

        primary_sc = r["jingfang_scaffold"]
        trans_sc = r["transformed_jingfang_scaffold"]
        p_elem = primary_sc["palace_element"]
        assert trans_sc["luc_than_palace_element"] == p_elem
        for y in trans_sc["najia_per_yao"]:
            assert y["luc_than"] == luc_than_of(y["element"], p_elem)

        day_stem = r["calendar_checks"]["day_stem"]
        seen_stems.add(day_stem)
        expected_beasts = six_beasts_for_day_stem(day_stem)
        assert r["luc_thu"] == expected_beasts
        assert len(r["lines"]) == 6
        for idx, line in enumerate(r["lines"]):
            assert line["luc_thu"] == expected_beasts[idx]
            assert line["luc_thu"] != "Câu Trận"
            assert line["symbol"] in {"Lão Âm", "Thiếu Dương", "Thiếu Âm", "Lão Dương"}
            assert line["symbol_han"] in {"老陰", "少陽", "少陰", "老陽"}

    assert moving_checked == 41
    assert len(seen_stems) >= 5


def test_coin_symbols_and_timing_labels_vietnamese():
    assert _line_from_coin_sum(6) == {"polarity": "yin", "moving": True, "symbol": "Lão Âm", "symbol_han": "老陰"}
    assert _line_from_coin_sum(7) == {"polarity": "yang", "moving": False, "symbol": "Thiếu Dương", "symbol_han": "少陽"}
    assert _line_from_coin_sum(8) == {"polarity": "yin", "moving": False, "symbol": "Thiếu Âm", "symbol_han": "少陰"}
    assert _line_from_coin_sum(9) == {"polarity": "yang", "moving": True, "symbol": "Lão Dương", "symbol_han": "老陽"}

    assert all(entry.get("label_vi") for entry in TIMING_FUNNEL_MATRIX_V2)
    timing = calculate_timing(
        dung_than_chi="Dần",
        current_date_chi="Tý",
        is_moving=False,
        is_tuan_khong=True,
        is_month_break=True,
        is_day_break=False,
        pace_bucket="medium",
        mai_hoa_total=10,
    )
    assert timing["primary_rule_id"] == "void_release"
    assert all(item.get("trigger_label_vi") for item in timing["candidates"])
    void_item = next(item for item in timing["candidates"] if item["trigger_type"] == "void_release")
    assert void_item["trigger_label_vi"] == "Xuất Không (điền thực)"


def test_engine_luc_hao_source_scrubbed():
    forbidden = ("Thiệu Vĩ Hoa", "TA = nguyên tố cung", "chế độ placeholder", "Câu Trận")
    simplified = set("阳阴变动兽腾蛇陈龙宫应孙财纳归亲尅")
    for py_file in sorted(LUC_HAO_DIR.glob("*.py")):
        content = py_file.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in content, f"{py_file.name} leaked {needle!r}"
        bad_chars = sorted(set(content) & simplified)
        assert not bad_chars, f"{py_file.name} contains simplified/variant Hanzi: {bad_chars}"
