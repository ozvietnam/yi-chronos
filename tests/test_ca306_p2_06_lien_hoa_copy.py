# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [YICHRONOS-306-P2-06] — Liên Hoa không rò viết tắt TA NAM / TA NỮ / TA / KTS."""
from __future__ import annotations

import re

from engine.lien_hoa import cast_lien_hoa, luan_su

_FORBIDDEN_RE = re.compile(r"\b(?:TA NAM|TA NỮ|TA|KTS)\b")


def test_lien_hoa_user_copy_has_no_ta_or_kts_abbreviations() -> None:
    for p, t in ((1, 8), (3, 2), (2, 7), (5, 4)):
        for gender in ("nam", "nữ"):
            spread = cast_lien_hoa(number_right_hand=p, number_left_hand=t, gender=gender)
            assert not _FORBIDDEN_RE.search(spread.get("note", "")), spread.get("note")
            for kt in spread["khong_thoi"]:
                assert not _FORBIDDEN_RE.search(kt["chu_su_name"]), kt["chu_su_name"]
                # Mã máy nội bộ vẫn giữ nguyên "TA"
                assert kt["chu_su"] in {"TA", "H", "P", "C", "Q", "T"}
                for tag in kt["tagged"]:
                    assert not _FORBIDDEN_RE.search(tag["luc_than_name"]), tag["luc_than_name"]

            ls = luan_su(spread)
            # Giữ nguyên hợp đồng mã máy nội bộ
            assert ls.chanh_dang_tien_de.startswith("TA/")
            assert "TA" in ls.chu_su_counts
            assert not _FORBIDDEN_RE.search(ls.menh_cung_lt_name), ls.menh_cung_lt_name
            assert not _FORBIDDEN_RE.search(ls.composed_summary), ls.composed_summary
            for reading in ls.domain_readings:
                for text in [reading.verdict, reading.explanation, *reading.evidence]:
                    assert not _FORBIDDEN_RE.search(text), f"Rò từ viết tắt ({p},{t},{gender}): {text}"
