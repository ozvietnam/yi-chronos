"""Kiểm thử Đợt 280 (`decisions/0053`): đủ 10×12=120 hình tượng tự nhiên & mạch điều tiết đời thường."""
from __future__ import annotations

import re

import pytest

from engine.bat_tu.constants import FIVE_ELEMENTS, HEAVENLY_STEMS
from engine.bat_tu.seasonal_imagery import (
    ELEMENT_CUE_PLAIN,
    MONTH_CLIMATE_META,
    STEM_NATURE_META,
    get_seasonal_imagery,
    list_all_seasonal_imagery,
)


def test_covers_all_120_unique_combinations() -> None:
    items = list_all_seasonal_imagery()
    assert len(items) == 120
    pairs = {(it["day_stem"], it["month_branch"]) for it in items}
    assert len(pairs) == 120
    titles = {it["title_vi"] for it in items}
    assert len(titles) == 120
    assert set(STEM_NATURE_META.keys()) == set(HEAVENLY_STEMS)
    assert len(MONTH_CLIMATE_META) == 12
    assert set(ELEMENT_CUE_PLAIN.keys()) == set(FIVE_ELEMENTS)


def test_iconic_nham_ngo_and_tier_separation() -> None:
    item = get_seasonal_imagery("Nhâm", "Ngọ")
    assert "Sông lớn" in item["title_vi"]
    assert "mạch ngầm" in item["title_vi"]
    assert item["season_group"] == "hạ"
    assert item["climate_tag"] == "nhiệt"
    assert item["epistemic_tier"] == "TIER_C_HERITAGE_CONSENSUS"
    assert "Cùng Thông Bảo Giám" in " ".join(item["classical_ref_tier3"]["sources"])


def test_zero_fortune_telling_zero_snake_case_zero_modern_authors() -> None:
    forbidden_re = re.compile(
        r"Thiệu\s+Vĩ\s+Hoa|Xuân\s+Cang|Nguyễn\s+Văn\s+Mậu|Dự\s+đoán\s+theo\s+Tứ\s+trụ"
        r"|giàu\s+sang|nghèo\s+khổ|đại\s+phú|yểu\s+mệnh|phát\s+tài",
        re.IGNORECASE,
    )
    snake_re = re.compile(r"\b[a-z0-9]+_[a-z0-9]+\b")
    for it in list_all_seasonal_imagery():
        tier1 = " ".join(
            [
                it["title_vi"],
                it["scene_vi"],
                it["regulation_vi"],
                it["framing_note_vi"],
                *it["supporting_cues_vi"],
            ]
        )
        assert not forbidden_re.search(tier1), f"Forbidden text in {it['day_stem']}-{it['month_branch']}"
        assert not snake_re.search(tier1), f"Snake case in {it['day_stem']}-{it['month_branch']}: {tier1}"
        assert "giữa giữa" not in it["title_vi"].lower(), it["title_vi"]
        assert "giữa đầu" not in it["title_vi"].lower(), it["title_vi"]
        assert "giữa cuối" not in it["title_vi"].lower(), it["title_vi"]
        assert "trẩy nước" not in it["title_vi"].lower(), it["title_vi"]
        words = re.findall(r"[a-zà-ỹđ]+", it["title_vi"].lower())
        adj = [words[i] for i in range(len(words) - 1) if words[i] == words[i + 1]]
        assert not adj, f"Adjacent duplicate in {it['day_stem']}/{it['month_branch']}: {adj} -> {it['title_vi']}"
        bigrams = [" ".join(words[i : i + 2]) for i in range(len(words) - 1)]
        dup_bg = sorted({b for b in bigrams if bigrams.count(b) > 1})
        assert not dup_bg, f"Duplicate bigram in {it['day_stem']}/{it['month_branch']}: {dup_bg} -> {it['title_vi']}"
        assert len(it["supporting_elements"]) >= 1
        for el in it["supporting_elements"]:
            assert el in FIVE_ELEMENTS
        assert not forbidden_re.search(" ".join(it["classical_ref_tier3"]["sources"]))


@pytest.mark.parametrize(
    ("stem", "branch"),
    [("Unknown", "Ngọ"), ("Nhâm", "Invalid"), ("", "Tý"), ("Giáp", "")],
)
def test_invalid_inputs_raise_value_error(stem: str, branch: str) -> None:
    with pytest.raises(ValueError):
        get_seasonal_imagery(stem, branch)
