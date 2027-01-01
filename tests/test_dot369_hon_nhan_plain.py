"""Kiểm thử gắn Cặp Hình Tượng Kép vào `engine/bat_tu/hon_nhan.py` (Đợt 369)."""

from __future__ import annotations

from engine.bat_tu import analyze_hon_nhan, cast_bat_tu
from engine.bat_tu.than_sat_plain import than_sat_plain_pair


def test_hon_nhan_attaches_plain_duals_both_genders() -> None:
    for gender in ("nam", "nữ"):
        st = cast_bat_tu(birth_datetime_local="1990-03-15T08:00", timezone="Asia/Ho_Chi_Minh", gender=gender)
        hn = analyze_hon_nhan(st)
        cp = hn["cung_phoi"]["branch_element_plain"]
        assert cp is not None and cp["plain_role"] and cp["tuong_doi_song_hien_dai"]

        ps = hn["partner_star"]["partner_element_plain"]
        assert ps is not None and ps["plain_role"] and ps["tuong_doi_song_hien_dai"]

        ts = hn["timing_suggestions"]["partner_element_plain"]
        assert ts is not None and ts["plain_role"] and ts["tuong_doi_song_hien_dai"]

        for _star_name, info in hn["special_stars"].items():
            if info["plain_dual"] is not None:
                assert info["plain_dual"]["plain_label"]
                assert info["plain_dual"]["tuong_doi_song_hien_dai"]


def test_all_five_hon_nhan_special_stars_resolve_in_than_sat_plain() -> None:
    stars = ("Đào Hoa", "Cô Thần", "Quả Tú", "Cô Loan", "Âm Dương Xô Lệch")
    missing = [s for s in stars if than_sat_plain_pair(s) is None]
    assert missing == [], f"Thiếu than_sat_plain cho: {missing}"
