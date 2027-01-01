# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy: làm sạch mã enum Thể–Dụng & nhãn Đợt N trong api/wiki_strata12.py."""
from __future__ import annotations

import re

from api.wiki_strata12 import _build_cached_overview, _clean_public_obj, _clean_public_overview_text
from engine.yi_wiki.strata12_packs import get_monograph_detail


def test_clean_public_overview_text_the_dung_and_dot_stage() -> None:
    samples = [
        ("Chiều Thể sinh Dụng (THE_SINH_DUNG): hao lực", "Chiều Thể sinh Dụng: hao lực"),
        ("Chiều Dụng khắc Thể (DUNG_KHAC_THE): cản trở", "Chiều Dụng khắc Thể: cản trở"),
        ("Chiều Thể khắc Dụng (THE_KHAC_DUNG): nhịp trễ", "Chiều Thể khắc Dụng: nhịp trễ"),
        ("Thế Thể Dụng Tỷ Hòa (TY_HOA): đồng khí", "Thế Thể Dụng Tỷ Hòa: đồng khí"),
        ("THE_SINH_DUNG / DUNG_KHAC_THE / THE_KHAC_DUNG / TY_HOA", "Thể sinh Dụng / Dụng khắc Thể / Thể khắc Dụng / Tỷ Hòa"),
        ("Thực chứng Đợt 1–4 và Đợt 1 & 3 (Đợt 2)", "Thực chứng Chặng 1–4 và Chặng 1 & 3 (Chặng 2)"),
        ("So sánh Đợt\u00a03 và Đợt\t2", "So sánh Chặng\u00a03 và Chặng\t2"),
    ]
    for raw, expected in samples:
        assert _clean_public_overview_text(raw) == expected

    # Không phá định danh có gạch dưới & không phá cụm "đợt biên soạn"
    assert _clean_public_overview_text("foo_TY_HOA_bar") == "foo_TY_HOA_bar"
    assert _clean_public_overview_text("Từ đợt biên soạn trước") == "Từ đợt biên soạn trước"


def test_public_overview_and_monograph_have_no_dot_number_or_the_dung_enum_leaks() -> None:
    ov = _build_cached_overview()
    ov_blob = repr(ov)
    assert re.findall(r"\bĐợt\s+\d+", ov_blob) == []

    detail = get_monograph_detail("mai-hoa-ngu-the-the-dung")
    assert detail is not None
    raw_blob = repr(detail)
    for token in ("THE_SINH_DUNG", "DUNG_KHAC_THE", "THE_KHAC_DUNG", "TY_HOA"):
        assert token in raw_blob, f"Kỳ vọng mẫu kiểm tra {token} có trong chuyên khảo gốc"

    cleaned_blob = repr(_clean_public_obj(detail))
    for token in ("THE_SINH_DUNG", "DUNG_KHAC_THE", "THE_KHAC_DUNG", "TY_HOA"):
        assert token not in cleaned_blob, token
    assert re.findall(r"\bĐợt\s+\d+", cleaned_blob) == []
