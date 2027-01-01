# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [371-TV-02]: holistic-verify Tầng 1 đời thường & case-studies/match sạch Hán/mã."""
from __future__ import annotations

import re

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.case_matcher import match_cases
from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def test_holistic_verify_tier1_plain_vi_no_jargon() -> None:
    out = verify_holistic_tu_vi_from_birth(birth_datetime_local="1990-05-15T10:30", gender="nam")
    t1 = out["tier1_plain_vi"]
    blob = " ".join([t1["headline"], *t1["lines"]])
    for bad in ("Tam phương Tứ chính", "Tam phương", "Tuần/Triệt", "Vô Chính Diệu", " & Thực tế & "):
        assert bad not in blob, f"Sót thuật ngữ ở tier1_plain_vi: {bad!r} -> {blob}"
    assert ", kết hợp " in t1["headline"]


def test_case_matcher_and_studies_clean_371() -> None:
    # Khổng Tử / Thiên Di Tý–Ngọ
    la_so = cast_la_so(
        lunar_month=4, lunar_day=21, hour_branch="Tỵ",
        year_stem="Canh", year_branch="Ngọ", gender="nam",
    )
    res = match_cases(la_so, top_n=5)
    assert isinstance(res["matches"], list)
    for m in res["matches"]:
        assert m["polarity"] not in ("cát_chí_thánh", "cát_dũng_mãnh", "ambiguous_warning", "cát")
        assert "∈" not in " ".join(m["reasons"])
        assert "✓" not in " ".join(m["reasons"])
        for bad_han in ("庚戌年", "癸丑年", "土五局", "阳男", "阴男"):
            assert bad_han not in m["lesson_long"], m["lesson_long"]
        assert "Q3 phú lệnh" not in m["lesson_long"]
        assert "Bản chép Q4" not in m["lesson_long"]
        for fig in m["figures"]:
            assert not _CJK_RE.search(fig["lesson"]), fig["lesson"]
