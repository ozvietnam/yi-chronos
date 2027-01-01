"""Kiểm thử Đợt 287 (`decisions/0055`): cầu nối 10×12=120 Bát Tự × Chu Dịch × Đông Y."""
from __future__ import annotations

import re
import unicodedata

import pytest

from engine.bat_tu.seasonal_bridges import (
    TWELVE_TIEU_TUC_BY_BRANCH,
    get_seasonal_bridge,
    list_all_seasonal_bridges,
)
from engine.ha_lac.menh_hop_cach import NGUYET_LENH_TABLE


def test_12_tieu_tuc_match_canonical_nguyet_lenh_table() -> None:
    assert len(TWELVE_TIEU_TUC_BY_BRANCH) == 12
    for branch, info in TWELVE_TIEU_TUC_BY_BRANCH.items():
        assert info["yang_lines"] + info["yin_lines"] == 6, branch
        assert NGUYET_LENH_TABLE[info["lunar_month"]] == info["short_name"], branch


def test_covers_all_120_unique_bridges_and_iconic_nham_ngo() -> None:
    items = list_all_seasonal_bridges()
    assert len(items) == 120
    assert len({(x["day_stem"], x["month_branch"]) for x in items}) == 120
    assert len({x["tong_hop_vong_3_vi"] for x in items}) == 120

    nham_ngo = get_seasonal_bridge(
        unicodedata.normalize("NFD", "Nhâm"),
        unicodedata.normalize("NFD", "Ngọ"),
    )
    assert nham_ngo["chu_dich"]["full_name_vi"] == "Thiên Phong Cấu"
    assert nham_ngo["chu_dich"]["hex_number"] == 44
    assert "Tâm" in nham_ngo["dong_y_nhip_song"]["organ_ref_vi"]
    assert "không thay thế" in nham_ngo["dong_y_nhip_song"]["medical_guard_vi"]


def test_zero_medical_claims_zero_fortune_zero_snake_case_zero_modern_authors() -> None:
    forbidden = re.compile(
        r"Thiệu\s+Vĩ\s+Hoa|Xuân\s+Cang|Nguyễn\s+Văn\s+Mậu|Dự\s+đoán\s+theo\s+Tứ\s+trụ"
        r"|chữa\s+khỏi|trị\s+bệnh|kê\s+đơn|uống\s+thuốc|giàu\s+sang|nghèo\s+khổ|phát\s+tài",
        re.IGNORECASE,
    )
    snake = re.compile(r"\b[a-z0-9]+_[a-z0-9]+\b")
    for it in list_all_seasonal_bridges():
        prose = " ".join(
            [
                it["tong_hop_vong_3_vi"],
                it["chu_dich"]["lesson_vi"],
                it["dong_y_nhip_song"]["title_vi"],
                it["dong_y_nhip_song"]["routine_vi"],
                it["dong_y_nhip_song"]["element_habit_vi"],
                it["dong_y_nhip_song"]["medical_guard_vi"],
                *it["sources_tier3"],
            ]
        )
        assert not forbidden.search(prose), f"Forbidden in {it['day_stem']}/{it['month_branch']}"
        assert not snake.search(prose), f"Snake case in {it['day_stem']}/{it['month_branch']}: {prose}"


@pytest.mark.parametrize("bad", [("X", "Ngọ"), ("Nhâm", "Z"), ("", "Tý"), (True, "Tý")])
def test_invalid_inputs_raise_value_error(bad: tuple[object, str]) -> None:
    with pytest.raises(ValueError):
        get_seasonal_bridge(bad[0], bad[1])  # type: ignore[arg-type]
