# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [YICHRONOS-306-P2-06] — quét vét cạn 384/384 tổ hợp Liên Hoa."""
from __future__ import annotations

import re
from pathlib import Path

from engine.lien_hoa import cast_lien_hoa, luan_su

_FORBIDDEN_RE = re.compile(r"\b(?:TA NAM|TA NỮ|TA|KTS)\b")
_VUE_PATH = Path(__file__).resolve().parents[1] / "client/webapp/src/components/LienHoaPanel.vue"


def test_lien_hoa_all_384_combinations_have_no_ta_or_kts_abbreviations() -> None:
    checked = 0
    for p in range(1, 25):
        for t in range(1, 9):
            for gender in ("nam", "nữ"):
                checked += 1
                spread = cast_lien_hoa(number_right_hand=p, number_left_hand=t, gender=gender)
                assert not _FORBIDDEN_RE.search(spread.get("note", "")), spread.get("note")
                for kt in spread["khong_thoi"]:
                    assert not _FORBIDDEN_RE.search(kt["chu_su_name"]), kt["chu_su_name"]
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
                        assert not _FORBIDDEN_RE.search(text), f"Rò ({p},{t},{gender}): {text}"

                deeper = spread["luan_su_deeper"]
                for kn in deeper["per_kts_narratives"]:
                    for field in ("role_in_sequence", "chu_su_full", "phase_meaning", "transition_to_next"):
                        assert not _FORBIDDEN_RE.search(kn[field]), f"Rò deeper ({p},{t},{gender}) {field}: {kn[field]}"
                for reading in deeper["extra_domain_readings"]:
                    for text in [reading["verdict"], reading["explanation"], *reading["evidence"]]:
                        assert not _FORBIDDEN_RE.search(text), f"Rò deeper domain ({p},{t},{gender}): {text}"
                assert not _FORBIDDEN_RE.search(deeper["composed_synthesis_full"]), deeper["composed_synthesis_full"]
    assert checked == 384


def test_lien_hoa_panel_formats_chanh_dang_for_display() -> None:
    src = _VUE_PATH.read_text(encoding="utf-8")
    assert "{{ formatChanhDang(data.luan_su.chanh_dang_tien_de) }}" in src
    assert "{{ data.luan_su.chanh_dang_tien_de }}" not in src
    assert "TA: \"Quẻ Chủ\"" in src
