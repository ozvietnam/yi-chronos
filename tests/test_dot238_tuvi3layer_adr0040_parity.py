# -*- coding: utf-8 -*-
"""Đo kiểm thực tế ADR-0040 (1943–1975) cho lá số đầu vào của TuVi3LayerPanel (_birthBody vs loadThienLuong)."""
from __future__ import annotations

from engine.tu_vi.from_birth import cast_la_so_from_birth


def test_tuvi3layer_cast_input_flips_menh_and_than_on_adr0040_birth() -> None:
    ls_hcm = cast_la_so_from_birth(
        birth_datetime_local="1970-06-15T01:30",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    ls_gmt8 = cast_la_so_from_birth(
        birth_datetime_local="1970-06-15T01:30",
        gender="nam",
        timezone="Etc/GMT-8",
    )
    assert ls_hcm["menh_branch"] == "Tỵ"
    assert ls_hcm["than_branch"] == "Mùi"
    assert ls_gmt8["menh_branch"] == "Ngọ"
    assert ls_gmt8["than_branch"] == "Ngọ"
