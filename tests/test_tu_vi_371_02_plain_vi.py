# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [371-TV-02]: holistic-verify Tầng 1 đời thường & case-studies/match sạch Hán/mã."""
from __future__ import annotations

import re

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.case_matcher import _check_pattern, match_cases
from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth

_CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def test_holistic_verify_tier1_plain_vi_no_jargon_or_duplication() -> None:
    for dt in ("1990-05-15T10:30", "1980-01-10T06:30"):
        out = verify_holistic_tu_vi_from_birth(birth_datetime_local=dt, gender="nam")
        t1 = out["tier1_plain_vi"]
        blob = " ".join([t1["headline"], *t1["lines"]])
        for bad in (
            "Tam phương Tứ chính",
            "Tam phương",
            "Tuần/Triệt",
            "Vô Chính Diệu",
            " & Thực tế & ",
            "chậm lại để rà soát ở một góc liên quan — tạo độ chậm lại",
            "hãm và điều chỉnh sớm ngay ở cung trung tâm — đóng vai trò bộ hãm",
            "gắn liền với nhóm cung cốt lõi — trục hành động",
        ):
            assert bad not in blob, f"Lỗi ở tier1_plain_vi ({dt}): {bad!r} -> {blob}"
        assert ", kết hợp " in t1["headline"]


def test_case_matcher_and_studies_clean_371() -> None:
    # Kiểm giữ nguyên khóa CSS polarity + thêm polarity_label_vi tiếng Việt + 0 ✓ / 0 ∈ / 0 vs yêu cầu
    tu_phu = cast_la_so(
        lunar_month=1, lunar_day=6, hour_branch="Tý",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    res_tp = match_cases(tu_phu, top_n=5)
    assert res_tp["matches"]
    for m in res_tp["matches"]:
        assert m["polarity"] in ("cát", "ambiguous_warning", "cát chí thánh", "cát dũng mãnh")
        assert m["polarity_label_vi"] and "_" not in m["polarity_label_vi"]
        assert "✓" not in " ".join(m["reasons"])
        assert "∈" not in " ".join(m["reasons"])
        assert "vs yêu cầu" not in " ".join(m["gaps"])

    gap_chk = _check_pattern(
        cast_la_so(lunar_month=4, lunar_day=21, hour_branch="Tỵ", year_stem="Canh", year_branch="Ngọ", gender="nam"),
        {"menh_branch": "Thân", "tam_hop_required": "Dần-Ngọ-Tuất"},
    )
    assert "vs yêu cầu" not in " ".join(gap_chk["gaps"])

    la_so = cast_la_so(
        lunar_month=4, lunar_day=21, hour_branch="Tỵ",
        year_stem="Canh", year_branch="Ngọ", gender="nam",
    )
    res = match_cases(la_so, top_n=5)
    for m in res["matches"]:
        for bad_han in ("庚戌年", "癸丑年", "土五局", "阳男", "阴男"):
            assert bad_han not in m["lesson_long"], m["lesson_long"]
        assert "Q3 phú lệnh" not in m["lesson_long"]
        assert "Bản chép Q4" not in m["lesson_long"]
        assert "Dương nam" in m["lesson_long"] or "Âm nam" in m["lesson_long"] or "nam" not in m["lesson_long"].lower()
        for fig in m["figures"]:
            assert not _CJK_RE.search(fig["lesson"]), fig["lesson"]
