# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy: làm sạch mã enum Thể–Dụng & nhãn Đợt N trong api/wiki_strata12.py."""
from __future__ import annotations

import re

from api.wiki_strata12 import _build_cached_overview, _clean_public_overview_text


def test_clean_public_overview_text_the_dung_and_dot_stage() -> None:
    samples = [
        ("Chiều Thể sinh Dụng (THE_SINH_DUNG): hao lực", "Chiều Thể sinh Dụng: hao lực"),
        ("Chiều Dụng khắc Thể (DUNG_KHAC_THE): cản trở", "Chiều Dụng khắc Thể: cản trở"),
        ("Chiều Thể khắc Dụng (THE_KHAC_DUNG): nhịp trễ", "Chiều Thể khắc Dụng: nhịp trễ"),
        ("Thế Thể Dụng Tỷ Hòa (TY_HOA): đồng khí", "Thế Thể Dụng Tỷ Hòa: đồng khí"),
        ("THE_SINH_DUNG / DUNG_KHAC_THE / THE_KHAC_DUNG / TY_HOA", "Thể sinh Dụng / Dụng khắc Thể / Thể khắc Dụng / Tỷ Hòa"),
        ("Thực chứng Đợt 1–4 và Đợt 1 & 3 (Đợt 2)", "Thực chứng Chặng 1–4 và Chặng 1 & 3 (Chặng 2)"),
    ]
    for raw, expected in samples:
        assert _clean_public_overview_text(raw) == expected

    # Không phá cụm "đợt biên soạn" (chỉ đổi "Đợt <số>")
    assert _clean_public_overview_text("Từ đợt biên soạn trước") == "Từ đợt biên soạn trước"


def test_public_overview_has_no_dot_number_or_the_dung_enum_leaks() -> None:
    ov = _build_cached_overview()
    blob = repr(ov)
    for token in ("THE_SINH_DUNG", "DUNG_KHAC_THE", "THE_KHAC_DUNG", "TY_HOA"):
        assert token not in blob, token
    assert re.findall(r"\bĐợt\s+\d+", blob) == []
