# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy 4 điểm P3 từ Ca 371/372."""
from __future__ import annotations

from engine.thiet_ban.verses import DO_TIN
from engine.tu_vi.do_nam_svg import do_nam_svg
from engine.yi_wiki import strata12_research as R


def test_thiet_ban_do_tin_typos_fixed() -> None:
    assert DO_TIN["vi-tri-2"] == "đã đối chiếu ảnh sách"


def test_do_nam_svg_uses_cong_su_not_no_boc() -> None:
    svg = do_nam_svg("1990-05-15T10:30", "nam", 2027)
    assert "Nô Bộc" not in svg
    assert "Cộng sự" in svg


def test_monograph_html_translates_graph_codes_to_vi() -> None:
    mono = R.get_monograph_detail("dln-bat-chuyen-cu-trung-noi-tai")
    assert mono is not None
    debate = R._build_debate_graph_from_mono(mono)
    html = R._build_monograph_html(mono, debate)
    for raw in ("TA_TUONG_NGON_LY", "clm-dln-", "REVERSES_UNDER", "QUALIFIES", "OPPOSES", "SUPPORTS"):
        assert raw not in html, f"Còn mã thô trong PDF chuyên khảo: {raw}"
    assert "Tả tượng ngôn lý" in html or "M1" in html
