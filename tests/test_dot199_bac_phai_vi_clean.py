# -*- coding: utf-8 -*-
"""Khóa Việt hóa câu hiển thị `quy_luat_v4` & `cung_phuc_duc` trên Bắc phái Phu Thê (P3 Ca 304, Đợt 199)."""
from __future__ import annotations

import re

from engine.tu_vi import an_sao
from engine.tu_vi.phu_the import cung_lien_quan, toan_canh

_BAD_RE = re.compile(r"\bpattern\b|\bcross-bind\b|\bcross\b|\bcombo\b", re.I)


def _walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk_strings(v)


def test_bac_phai_v4_and_lien_quan_no_english_pattern_cross_leaks() -> None:
    for month, day, hour, stem, branch, gender in (
        (5, 15, "Ngọ", "Canh", "Ngọ", "nam"),
        (8, 22, "Tuất", "Nhâm", "Thân", "nữ"),
        (6, 5, "Hợi", "Mậu", "Thìn", "nam"),
        (1, 1, "Mão", "Giáp", "Tý", "nam"),
    ):
        la = an_sao.cast_la_so(
            lunar_month=month, lunar_day=day, hour_branch=hour,
            year_stem=stem, year_branch=branch, gender=gender,
        )
        res_v4 = toan_canh.quy_luat_phu_the(la)
        for s in _walk_strings(res_v4.get("quy_luat_v4", {})):
            assert not _BAD_RE.search(s), f"Rò từ tiếng Anh trong quy_luat_v4: {s}"
        res_lq = cung_lien_quan(la, gender=gender)
        phuc = res_lq.get("cung_phuc_duc", {})
        for s in _walk_strings(phuc.get("canh_bao_cross", [])):
            assert not _BAD_RE.search(s), f"Rò từ tiếng Anh trong canh_bao_cross: {s}"
        assert not _BAD_RE.search(phuc.get("note", ""))
